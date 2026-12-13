# Écran de la maison

Version iPad (iOS 12) de l'appli « Notre maison » : même présentation, et on peut ajouter, cocher et modifier.

- `index.html` : l'appli pour Safari 12 (construite à partir de l'appli du téléphone).
- `data.json` : les listes, **chiffrées** (AES-GCM). Sans le code secret, elles sont illisibles.
- `config.json` : la clé GitHub de l'iPad, chiffrée elle aussi.
- `actions/` : les changements faits sur l'iPad, chiffrés, en attente de recopie vers l'appli.
- `outils/` : scripts de la recopie horaire (`appliquer.py`, `synchro.py`).

Sur l'iPad : appui de 3 secondes sur l'heure pour changer le code.
