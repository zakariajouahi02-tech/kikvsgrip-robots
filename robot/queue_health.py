"""Read-only Zernio queue audit. No posts, deletes, comments, or state writes."""
import collections
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo
import requests

API = "https://zernio.com/api/v1"
TZ = ZoneInfo("America/Toronto")
ACCOUNTS = {"youtube": {"kikvsgrip"}, "facebook": {"kik.vs.grip", "kikvsgrip"},
            "tiktok": {"kik.vs.grip"}}


def normalized(name):
    return str(name or "").strip().lstrip("@").lower()


def posts(headers):
    seen = set()
    for page in range(1, 101):
        r = requests.get(API + "/posts", headers=headers, timeout=45,
                         params={"status": "scheduled", "page": page, "limit": 40})
        if not r.ok:
            raise RuntimeError(f"Liste Zernio HTTP {r.status_code}")
        data = r.json()
        rows = data.get("posts")
        if not isinstance(rows, list):
            raise RuntimeError("Reponse Zernio non reconnue")
        fresh = 0
        for post in rows:
            pid = post.get("_id") or post.get("id")
            if pid and pid not in seen:
                seen.add(pid)
                fresh += 1
                yield post
        pagination = data.get("pagination") or {}
        if not rows or pagination.get("hasMore") is False or (
            pagination.get("totalPages") is not None and page >= int(pagination["totalPages"])
        ) or len(rows) < 40:
            return
        if not fresh:
            raise RuntimeError("Pagination repetee: rapport incomplet")
    raise RuntimeError("Pagination trop longue: rapport incomplet")


def report(rows, targets, now):
    days = [now.astimezone(TZ).date() + dt.timedelta(days=n) for n in range(1, 8)]
    counts = collections.Counter()
    slots = collections.Counter()
    for item in rows:
        if item.get("status") != "scheduled":
            continue
        try:
            when = dt.datetime.fromisoformat(item["scheduledFor"].replace("Z", "+00:00"))
        except (KeyError, ValueError, TypeError):
            continue
        if when.tzinfo is None or when < now:
            continue
        for pl in item.get("platforms", []):
            account = pl.get("accountId")
            if isinstance(account, dict):
                account = account.get("_id") or account.get("id")
            p = pl.get("platform")
            if p not in targets or str(account) != targets[p]:
                continue
            if (pl.get("platformSpecificData") or {}).get("contentType") == "story":
                continue
            local = when.astimezone(TZ)
            if local.date() in days:
                counts[p, local.date()] += 1
                slots[p, local.strftime("%Y-%m-%d %H:%M")] += 1
    lines = ["## Stock Kik vs Grip (7 prochains jours, Montreal)",
             "| Jour | Facebook | TikTok | YouTube |", "|---|---:|---:|---:|"]
    for day in days:
        lines.append(f"| {day} | " + " | ".join(str(counts[p, day]) for p in ("facebook", "tiktok", "youtube")) + " |")
    warnings = [f"{p} {d}: {counts[p,d]}/3 publications programmees" for d in days for p in targets if counts[p,d] < 3]
    for (p, slot), n in slots.items():
        if n > 1:
            warnings.append(f"{p} {slot}: {n} posts au meme creneau, controler les doublons")
    lines.extend(["", "Les Stories ne comptent pas. Les videos programmees directement dans les reseaux ne sont pas visibles ici."])
    return "\n".join(lines), warnings


def main():
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        sys.exit("Secret ZERNIO_API_KEY absent")
    headers = {"Authorization": "Bearer " + key}
    r = requests.get(API + "/accounts", headers=headers, timeout=45)
    if not r.ok:
        sys.exit(f"Comptes Zernio HTTP {r.status_code}")
    targets = {}
    for p, names in ACCOUNTS.items():
        match = [a for a in r.json().get("accounts", []) if a.get("platform") == p and
                 normalized(a.get("username")) in names and a.get("isActive", True) and not a.get("needsReconnection")]
        if len(match) != 1:
            sys.exit(f"Compte {p}: absent, deconnecte ou ambigu.")
        targets[p] = str(match[0].get("_id") or match[0].get("id"))
    summary, warnings = report(posts(headers), targets, dt.datetime.now(dt.timezone.utc))
    print(summary)
    for msg in warnings:
        print("::warning::" + msg)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(summary + "\n\n" + "\n".join("- " + x for x in warnings) + "\n")


if __name__ == "__main__":
    main()
