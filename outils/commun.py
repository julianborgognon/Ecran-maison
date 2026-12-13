"""Outils partagés : lecture des exports de l'appli et chiffrement compatible WebCrypto."""
import base64, json, os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITER = 150000

def lire_export(chemin):
    """Export « une ligne JSON par document » -> liste de (id, version, data)."""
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
        if isinstance(o.get("data"), dict) and o.get("id"):
            docs.append((str(o["id"]), o.get("version"), o["data"]))
    return docs

def _cle(code, sel, it):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=sel, iterations=it).derive(code.encode("utf-8"))

def ouvrir(boite, code):
    cle = _cle(code, base64.b64decode(boite["sel"]), int(boite["iter"]))
    return json.loads(AESGCM(cle).decrypt(base64.b64decode(boite["iv"]), base64.b64decode(boite["donnees"]), None))

def sceller(obj, code):
    sel, iv = os.urandom(16), os.urandom(12)
    ct = AESGCM(_cle(code, sel, ITER)).encrypt(iv, json.dumps(obj, ensure_ascii=False).encode("utf-8"), None)
    b = lambda x: base64.b64encode(x).decode()
    return {"v": 1, "iter": ITER, "sel": b(sel), "iv": b(iv), "donnees": b(ct)}
