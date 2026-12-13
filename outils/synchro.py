#!/usr/bin/env python3
"""Prépare data.json (chiffré) pour l'iPad.

CODE_ECRAN=... python3 -I synchro.py TASKS GROUPS PLAN CATALOGUE data.json [appliquees.json]
Code de sortie 0 = data.json réécrit, 3 = rien de neuf.
"""
import json, os, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import lire_export, ouvrir, sceller

def main():
    code = os.environ.get("CODE_ECRAN") or sys.exit("CODE_ECRAN manquant")
    f_t, f_g, f_p, f_c, sortie = sys.argv[1:6]
    nouv = json.load(open(sys.argv[6])) if len(sys.argv) > 6 and os.path.exists(sys.argv[6]) else []
    limite = (time.time() - 45 * 86400) * 1000
    taches = []
    for i, _, d in lire_export(f_t):
        if d.get("status") == "done" and (d.get("updated") or d.get("created") or 0) < limite:
            continue
        x = dict(d); x["id"] = i; taches.append(x)
    magasins = [dict(d, id=i) for i, _, d in lire_export(f_g)]
    plan = {str(d.get("date") or i): list(d.get("m") or []) for i, _, d in lire_export(f_p)}
    catalogue = [dict(d, id=i) for i, _, d in lire_export(f_c)]
    ancien = None
    if os.path.exists(sortie):
        try:
            ancien = ouvrir(json.load(open(sortie)), code)
        except Exception:
            ancien = None
    appl = ((ancien or {}).get("appliquees") or [])
    appl = (appl + [a for a in nouv if a not in appl])[-400:]
    contenu = {"taches": taches, "magasins": magasins, "plan": plan, "catalogue": catalogue, "appliquees": appl}
    if ancien and all(ancien.get(k) == v for k, v in contenu.items()):
        sys.exit(3)
    contenu["v"] = 2
    contenu["maj"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    with open(sortie, "w") as f:
        json.dump(sceller(contenu, code), f)

if __name__ == "__main__":
    main()
