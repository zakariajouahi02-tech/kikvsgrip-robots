#!/usr/bin/env python3
"""
Dit au robot Kik vs Grip quels episodes fabriquer a ce passage.

GitHub lance ses horaires en retard ou pas du tout. Alors a chaque passage, le robot remplit
d'avance les creneaux des prochaines heures (programmes dans Zernio a la bonne heure), et
rattrape le dernier creneau s'il a ete saute.

Reglages dans robot/config.json :
  creneaux_locaux     heures de publication a Montreal (defaut 07:07, 12:07, 18:07)
  fuseau              defaut America/Toronto (meme heure que Montreal)
  horizon_heures      jusqu'ou remplir d'avance (defaut 26)
  rattrapage_heures   un creneau saute depuis moins que ca est publie tout de suite (defaut 4)
  max_par_passage     nombre maximum d'episodes par passage (defaut 3)

Imprime une heure UTC par ligne (AAAA-MM-JJTHH:MM:SSZ). Une heure deja passee veut dire :
publier tout de suite.

Usage : python robot/creneaux.py [programmer | maintenant | test]
"""
import datetime
import json
import os
import sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "state", "history.json")
CONFIG = os.path.join(ROOT, "robot", "config.json")
UTC = datetime.timezone.utc


def load(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return default


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "programmer"
    now = datetime.datetime.now(UTC)
    if mode in ("maintenant", "test"):
        print(iso(now))
        return

    cfg = load(CONFIG, {})
    hist = load(HISTORY, {"published": []})
    tz = ZoneInfo(cfg.get("fuseau", "America/Toronto"))
    times = cfg.get("creneaux_locaux", ["07:07", "12:07", "18:07"])
    horizon = datetime.timedelta(hours=float(cfg.get("horizon_heures", 26)))
    catch_up = datetime.timedelta(hours=float(cfg.get("rattrapage_heures", 4)))
    max_n = int(cfg.get("max_par_passage", 3))

    slots = []
    today = now.astimezone(tz).date()
    for d in range(-1, 3):
        day = today + datetime.timedelta(days=d)
        for t in times:
            h, m = (int(x) for x in t.split(":"))
            slots.append(datetime.datetime(day.year, day.month, day.day, h, m, tzinfo=tz).astimezone(UTC))
    slots.sort()

    taken = {e.get("slot") for e in hist["published"] if e.get("slot")}
    # Anciennes publications sans creneau note : on regarde a quelle heure elles sont sorties
    loose = []
    for e in hist["published"]:
        if e.get("slot") or not e.get("date"):
            continue
        try:
            loose.append(datetime.datetime.strptime(e["date"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC))
        except ValueError:
            pass

    # Chaque ancienne publication compte pour un seul creneau : le dernier commence avant elle
    # (30 min de marge si elle est sortie un peu avant l'heure)
    for t in loose:
        before = [s for s in slots if s <= t + datetime.timedelta(minutes=30)]
        if before:
            taken.add(iso(before[-1]))

    todo = []
    for i, s in enumerate(slots):
        nxt = slots[i + 1] if i + 1 < len(slots) else s + datetime.timedelta(hours=8)
        if s > now + horizon:
            break
        if iso(s) in taken:
            continue
        if s <= now:
            if now - s <= catch_up and nxt > now:  # seulement le dernier creneau saute, s'il est recent
                todo.append(s)
        else:
            todo.append(s)

    for s in todo[:max_n]:
        print(iso(s))
    local = ", ".join(s.astimezone(tz).strftime("%d/%m %Hh%M") for s in todo[:max_n]) or "rien"
    print(f"A faire a ce passage (heure de Montreal) : {local}", file=sys.stderr)


if __name__ == "__main__":
    main()
