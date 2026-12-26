"""Lecture seule : publications d'un compte Zernio (programmees + publiees des dernieres 36 h).
COMPTE = morceau du nom du compte (ex. vexo). Rien n'est modifie."""
import datetime as dt, os, sys, requests
from zoneinfo import ZoneInfo
API = "https://zernio.com/api/v1"; TZ = ZoneInfo("America/Toronto")
H = {"Authorization": "Bearer " + os.environ["ZERNIO_API_KEY"]}
cle = os.environ.get("COMPTE", "vexo").lower()
accs = requests.get(API + "/accounts", headers=H, timeout=45).json().get("accounts", [])
cibles = {str(a.get("_id") or a.get("id")): f'{a.get("platform")} {a.get("username") or a.get("displayName")}'
          for a in accs if cle in (str(a.get("username")) + str(a.get("displayName"))).lower()}
print("Comptes :", cibles)
now = dt.datetime.now(dt.timezone.utc)
for statut in ("scheduled", "published", "failed"):
    lignes = []
    for page in range(1, 40):
        d = requests.get(API + "/posts", headers=H, timeout=45, params={"status": statut, "page": page, "limit": 40}).json()
        rows = d.get("posts") or []
        for p in rows:
            for pl in p.get("platforms", []):
                acc = pl.get("accountId"); acc = acc.get("_id") if isinstance(acc, dict) else acc
                if str(acc) not in cibles:
                    continue
                w = p.get("scheduledFor") or p.get("publishedAt") or p.get("createdAt")
                try:
                    t = dt.datetime.fromisoformat(w.replace("Z", "+00:00"))
                except Exception:
                    continue
                if statut != "scheduled" and now - t > dt.timedelta(hours=36):
                    continue
                titre = ((pl.get("platformSpecificData") or {}).get("title") or p.get("title") or p.get("content") or "")[:70]
                lignes.append((t, f'{t.astimezone(TZ):%a %d %b %H:%M} | {cibles[str(acc)]} | {pl.get("status", statut)} | {titre!r} | {p.get("_id")}'))
        if not rows or (d.get("pagination") or {}).get("hasMore") is False:
            break
    print(f"\n== {statut} ({len(lignes)})")
    for _, l in sorted(lignes):
        print(l)
