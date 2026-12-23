#!/usr/bin/env python3
"""Liste les comptes branches dans Zernio (plateforme, nom, etat). Ne change rien."""
import os
import requests

r = requests.get("https://zernio.com/api/v1/accounts", timeout=60,
                 headers={"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"})
r.raise_for_status()
for a in r.json().get("accounts", []):
    etat = "A RECONNECTER" if a.get("needsReconnection") else ("actif" if a.get("isActive", True) else "inactif")
    print(f"{a.get('platform'):10s} {a.get('displayName')!r:35s} @{a.get('username')}  {etat}")
