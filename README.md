# Écran de la maison

Tableau de bord pour un vieil iPad mini (iOS 12) : heure, météo de Montélimar, soleil et machines, listes de « Notre maison ».

- `index.html` : la page (compatible Safari 12).
- `data.json` : les listes, **chiffrées** (AES-GCM). Sans le code secret, elles sont illisibles.
- `outils/synchro.py` : prépare `data.json` à partir de l'appli.

Sur l'iPad : appui de 3 secondes sur l'heure pour changer le code, double-tap pour recharger.
