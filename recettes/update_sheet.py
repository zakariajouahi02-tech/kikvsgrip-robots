#!/usr/bin/env python3
"""
Anna Recipes : apres la publication, met a jour la ligne du fichier Excel.

- Publie : Statut = published, date, titre, lien Facebook.
- Echec : la ligne reste "pending" (le robot reessaie au prochain passage) et la raison va dans Note.

Usage : python recettes/update_sheet.py build
"""
import datetime
import json
import os
import sys
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "mots-cles.xlsx")
SHEET_NAME = "Mots-clés"


def main():
    build = sys.argv[1] if len(sys.argv) > 1 else "build"
    meta_p, res_p = os.path.join(build, "meta.json"), os.path.join(build, "result.json")
    if not os.path.exists(meta_p):
        print("Pas de meta.json : rien a mettre a jour.")
        return
    with open(meta_p, encoding="utf-8") as fh:
        meta = json.load(fh)
    result = {}
    if os.path.exists(res_p):
        with open(res_p, encoding="utf-8") as fh:
            result = json.load(fh)
    if result.get("dry_run") or os.environ.get("DRY_RUN", "false").lower() == "true":
        print("Test sans publier : le fichier Excel ne change pas.")
        return

    if not meta.get("row"):
        print("Pas de ligne Excel liee a cette video : rien a cocher.")
        return
    wb = load_workbook(SHEET)
    ws = wb[SHEET_NAME]
    hd = {str(c.value).strip(): c.column for c in ws[1] if c.value}
    row = int(meta["row"])
    now = datetime.datetime.now(ZoneInfo("America/Toronto")).strftime("%Y-%m-%d %H:%M")
    url = (result.get("urls") or {}).get("facebook")
    posted = url or result.get("status") in ("published", "partial", "publishing", "scheduled", "pending")
    if posted and not result.get("error"):
        ws.cell(row, hd["Statut"]).value = "published"
        ws.cell(row, hd["Publié le"]).value = now
        ws.cell(row, hd["Recette"]).value = meta["recipe"]
        ws.cell(row, hd["Titre publié"]).value = meta["title"]
        if url:
            ws.cell(row, hd["Lien Facebook"]).value = url
            ws.cell(row, hd["Lien Facebook"]).hyperlink = url
            ws.cell(row, hd["Note"]).value = None
        else:
            ws.cell(row, hd["Note"]).value = "Envoye a Facebook, lien pas encore disponible : verifie dans Zernio."
        print(f"Ligne {row} passee a published.")
    else:
        why = result.get("error") or ("Pas de lien Facebook dans la reponse de Zernio." if result
                                      else "Le robot a plante avant la publication (voir GitHub Actions).")
        ws.cell(row, hd["Note"]).value = f"{now} : {why}"[:250]
        print(f"Ligne {row} laissee en pending : {why}")
    wb.save(SHEET)


if __name__ == "__main__":
    main()
