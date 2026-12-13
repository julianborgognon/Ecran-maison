#!/usr/bin/env python3
"""Prépare data.json (chiffré) pour l'écran de l'iPad.

Usage : CODE_ECRAN="..." python3 synchro.py taches.txt magasins.txt plan.txt data.json
Écrit data.json seulement si les listes ont changé (code de sortie 0 = écrit, 3 = rien de neuf).
Les fichiers d'entrée sont les exports « une ligne JSON par document » de l'appli Notre maison.
Chiffrement : PBKDF2-SHA256 (150 000 tours) + AES-256-GCM, lisible par WebCrypto (Safari 12).
"""
import base64, json, os, sys, datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 150000

def lire(chemin):
    docs = []
    if not chemin or not os.path.exists(chemin):
        return docs
    for ligne in open(chemin, encoding="utf-8"):
        i = ligne.find("{")
        if i < 0:
            continue
        try:
            o = json.loads(ligne[i:])
        except ValueError:
            continue
        d = o.get("data")
        if isinstance(d, dict):
            d = dict(d)
            d["id"] = o.get("id", "")
            docs.append(d)
    return docs

def s(v, n=160):
    return str(v or "")[:n]

def main():
    code = os.environ.get("CODE_ECRAN", "")
    if not code:
        sys.exit("CODE_ECRAN manquant")
    taches, magasins = lire(sys.argv[1]), lire(sys.argv[2])
    plan = lire(sys.argv[3])
    sortie = sys.argv[4]
    cats = ("courses", "maison", "admin", "rdv", "activite")
    out_t = []
    for t in taches:
        if t.get("status") == "done" or t.get("cat") not in cats or not t.get("title"):
            continue
        out_t.append({k: s(t.get(k)) for k in
                      ("cat", "title", "who", "date", "time", "place", "prio", "qty", "grp", "kind", "status", "rayon", "note")})
    out_g = [{"id": s(g.get("id")), "name": s(g.get("name"), 60), "color": s(g.get("color"), 9),
              "cat": s(g.get("cat")), "ordre": g.get("ordre") or 0} for g in magasins]
    out_p = {s(p.get("date") or p.get("id")): [s(m, 4) for m in (p.get("m") or [])] for p in plan}
    contenu = {"taches": out_t, "magasins": out_g, "plan": out_p}
    if os.path.exists(sortie):
        try:
            f = json.load(open(sortie))
            cle0 = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode(f["sel"]),
                              iterations=f["iter"]).derive(code.encode("utf-8"))
            ancien = json.loads(AESGCM(cle0).decrypt(base64.b64decode(f["iv"]), base64.b64decode(f["donnees"]), None))
            if {k: ancien.get(k) for k in contenu} == contenu:
                sys.exit(3)
        except (ValueError, KeyError, TypeError, Exception) as e:
            if isinstance(e, SystemExit):
                raise
    payload = {"v": 1, "maj": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               "taches": out_t, "magasins": out_g, "plan": out_p}
    sel, iv = os.urandom(16), os.urandom(12)
    cle = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=sel, iterations=ITER).derive(code.encode("utf-8"))
    ct = AESGCM(cle).encrypt(iv, json.dumps(payload, ensure_ascii=False).encode("utf-8"), None)
    b = lambda x: base64.b64encode(x).decode()
    with open(sortie, "w") as f:
        json.dump({"v": 1, "iter": ITER, "sel": b(sel), "iv": b(iv), "donnees": b(ct)}, f)

if __name__ == "__main__":
    main()
