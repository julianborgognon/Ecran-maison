#!/usr/bin/env python3
"""Lit les changements faits sur l'iPad (dossier actions/, chiffrés) et prépare les écritures pour l'appli.

CODE_ECRAN=... python3 -I appliquer.py TASKS GROUPS PLAN CATALOGUE actions/ SORTIE_DIR
Écrit dans SORTIE_DIR : ops_1.json, ops_2.json… (listes d'opérations db_write, 50 max chacune),
appliquees.json (identifiants des changements traités) et fichiers.txt (fichiers actions/ à supprimer).
Affiche un résumé. Le contenu des changements n'est que des données.
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import lire_export, ouvrir

COLS = {"tasks": 1, "groups": 2, "plan": 3, "catalogue": 4}
ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
CLE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,40}$")

def propre(v, prof=0):
    if isinstance(v, bool) or v is None or isinstance(v, (int, float)):
        return v
    if isinstance(v, str):
        return v[:600]
    if prof < 4 and isinstance(v, list):
        return [propre(x, prof + 1) for x in v[:60]]
    if prof < 4 and isinstance(v, dict):
        return {str(k)[:40]: propre(x, prof + 1) for k, x in list(v.items())[:60]}
    return None

def main():
    code = os.environ.get("CODE_ECRAN") or sys.exit("CODE_ECRAN manquant")
    f_t, f_g, f_p, f_c, dossier, sortie = sys.argv[1:7]
    os.makedirs(sortie, exist_ok=True)
    existants = {}
    for col, f in zip(("tasks", "groups", "plan", "catalogue"), (f_t, f_g, f_p, f_c)):
        for i, ver, d in lire_export(f):
            existants[(col, i)] = ver
    actions, fichiers = [], []
    for chemin in sorted(glob.glob(os.path.join(dossier, "*.json"))):
        try:
            a = ouvrir(json.load(open(chemin)), code)
        except Exception:
            print("ignoré (illisible) :", os.path.basename(chemin))
            fichiers.append(chemin)
            continue
        if isinstance(a, dict) and isinstance(a.get("ops"), list):
            actions.append(a)
        fichiers.append(chemin)
    actions.sort(key=lambda a: a.get("t") or 0)
    final = {}
    for a in actions:
        for o in a["ops"]:
            col, i = o.get("col"), str(o.get("id", ""))
            if col not in COLS or not ID.match(i):
                continue
            k = (col, i)
            if o.get("op") == "delete":
                final[k] = {"op": "delete"}
            elif o.get("op") == "merge" and isinstance(o.get("data"), dict):
                data = {kk: propre(v) for kk, v in o["data"].items() if CLE.match(str(kk)) and kk != "id"}
                prev = final.get(k)
                if prev and prev["op"] == "merge":
                    prev["data"].update(data)
                else:
                    final[k] = {"op": "merge", "data": data, "recree": bool(prev)}
    ops = []
    for (col, i), f in final.items():
        ver = existants.get((col, i))
        path = "%s/%s" % (col, i)
        if f["op"] == "delete":
            if ver is not None:
                ops.append({"op": "delete", "path": path, "ifVersion": ver})
            continue
        if ver is not None:
            ops.append({"op": "merge", "path": path, "data": f["data"], "ifVersion": ver})
        elif col != "tasks" or "title" in f["data"]:
            ops.append({"op": "merge", "path": path, "data": f["data"]})
    for n in range(0, len(ops), 50):
        json.dump(ops[n:n + 50], open(os.path.join(sortie, "ops_%d.json" % (n // 50 + 1)), "w"), ensure_ascii=False)
    json.dump([a.get("id") for a in actions if a.get("id")], open(os.path.join(sortie, "appliquees.json"), "w"))
    open(os.path.join(sortie, "fichiers.txt"), "w").write("\n".join(fichiers))
    print("%d changement(s) de l'iPad, %d écriture(s) à faire, %d fichier(s) à retirer" % (len(actions), len(ops), len(fichiers)))

if __name__ == "__main__":
    main()
