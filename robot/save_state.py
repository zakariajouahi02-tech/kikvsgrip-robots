"""Save scoped robot state without force push. Resolve only compatible JSON changes."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
from reliability import atomic_json

MISSING = object()


def identity(row):
    if not isinstance(row, dict):
        return ("value", json.dumps(row, sort_keys=True, ensure_ascii=False))
    if row.get("comment_id"):
        return ("comment", row.get("platform"), str(row["comment_id"]))
    if row.get("zernio_post_id"):
        return ("post", str(row["zernio_post_id"]))
    if row.get("post_id"):
        return ("post", str(row["post_id"]))
    return ("value", json.dumps(row, sort_keys=True, ensure_ascii=False))


def merge(base, remote, local, path=()):
    if remote == local:
        return remote
    if local == base:
        return remote
    if remote == base:
        return local
    if isinstance(remote, dict) and isinstance(local, dict) and (base is MISSING or isinstance(base, dict)):
        base = {} if base is MISSING else base
        result = {}
        for k in dict.fromkeys([*remote, *local, *base]):
            val = merge(base.get(k, MISSING), remote.get(k, MISSING), local.get(k, MISSING), path + (k,))
            if val is not MISSING:
                result[k] = val
        return result
    if isinstance(remote, list) and isinstance(local, list) and (base is MISSING or isinstance(base, list)):
        base = [] if base is MISSING else base
        # Only known append/move history types are safe to merge.
        if not path or path[-1] not in {"repondus", "signales", "published", "en_attente", "faits", "vus", "seen", "premiers"}:
            raise ValueError("liste non fusionnable: " + "/".join(path))
        maps = [{identity(v): v for v in seq} for seq in (base, remote, local)]
        out = []
        for k in dict.fromkeys([*maps[1], *maps[2]]):
            # Keep successful reply IDs if another writer trimmed an older entry.
            if path[-1] in {"repondus", "signales"}:
                out.append(maps[1].get(k, maps[2].get(k)))
                continue
            val = merge(*(m.get(k, MISSING) for m in maps), path + ("entry",))
            if val is not MISSING:
                out.append(val)
        return out
    if path and path[-1] == "date" and any(x in path for x in ("en_attente", "faits")) and isinstance(remote, str) and isinstance(local, str):
        # The same comment may be detected by both read-only scanners.
        return min(remote, local)
    raise ValueError("conflit non resolu: " + "/".join(path))


def merge_file(path, base, remote, local):
    data = merge(base, remote, local)
    if path.endswith("/demandes.json"):
        done = {identity(x) for x in data.get("faits", [])}
        data["en_attente"] = [x for x in data.get("en_attente", []) if identity(x) not in done]
    return data


def git(*args, check=True):
    return subprocess.run(["git", *args], check=check, text=True, capture_output=True)


def stage_json(path, stage):
    p = git("show", f":{stage}:{path}", check=False)
    return json.loads(p.stdout) if p.returncode == 0 else MISSING


def resolve():
    paths = git("diff", "--name-only", "--diff-filter=U").stdout.splitlines()
    if not paths:
        return False
    for path in paths:
        if not path.startswith("state/") or not path.endswith(".json"):
            raise ValueError("conflit hors etat JSON: " + path)
        data = merge_file(path, *(stage_json(path, n) for n in (1, 2, 3)))
        if data is MISSING:
            git("rm", "--", path)
        else:
            atomic_json(path, data)
            git("add", "--", path)
    return True


def main():
    p = argparse.ArgumentParser()
    p.add_argument("message")
    p.add_argument("paths", nargs="+")
    args = p.parse_args()
    git("config", "user.name", "kikgrip-robot")
    git("config", "user.email", "kikgrip-robot@users.noreply.github.com")
    paths = [x for x in args.paths if Path(x).exists() or git("ls-files", "--", x).stdout.strip()]
    if not paths:
        print("Aucune trace modifiee")
        return
    git("add", "--", *paths)
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        print("Rien a sauver")
        return
    git("commit", "-m", args.message)
    # All production writers run on the default branch. A dry-run on a branch
    # must not write state to main; use the checked out branch instead.
    branch = git("symbolic-ref", "--short", "HEAD", check=False).stdout.strip()
    if not branch:
        branch = os.environ.get("GITHUB_REF_NAME", "")
        if os.environ.get("GITHUB_REF_TYPE") != "branch" or not branch:
            raise SystemExit("Ecriture etat refusee hors branche")
        git("checkout", "-B", branch)
    original = git("rev-parse", "HEAD").stdout.strip()
    for attempt in range(5):
        shallow = git("rev-parse", "--is-shallow-repository").stdout.strip() == "true"
        args_fetch = ["fetch", "--deepen=50", "origin", branch] if shallow else ["fetch", "origin", branch]
        if git(*args_fetch, check=False).returncode:
            time.sleep(3 + attempt * 3)
            continue
        r = git("rebase", "FETCH_HEAD", check=False)
        try:
            if r.returncode:
                if not resolve():
                    raise ValueError("rebase bloque sans conflit fusionnable")
                r = git("-c", "core.editor=true", "rebase", "--continue", check=False)
            if r.returncode:
                raise ValueError("rebase non termine")
        except (ValueError, subprocess.CalledProcessError) as exc:
            git("rebase", "--abort", check=False)
            raise SystemExit(f"::error::Sauvegarde non fusionnable: {exc}. Ne pas relancer la publication.")
        if git("push", "origin", f"HEAD:refs/heads/{branch}", check=False).returncode == 0:
            print("Trace sauvegardee et confirmee sur GitHub")
            return
        time.sleep(3 + attempt * 3)
    raise SystemExit(f"::error::Sauvegarde non poussee (commit local {original}); ne pas relancer sans reconciler Zernio.")


if __name__ == "__main__":
    main()
