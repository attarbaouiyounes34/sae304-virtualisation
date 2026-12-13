#!/bin/sh
# Marque les tests P07, P09, P11, P13 à P18 comme « retiré (optionnel) » dans les journaux de tests,
# sans toucher à ce que vous avez déjà rempli. Idempotent. À lancer depuis la racine du dépôt.
set -e
for f in docs/annexes/*-journal-tests.md; do
  [ -f "$f" ] || continue
  sed -i -E '/^\| P(07|09|11|13|14|15|16|17|18) /s/\| à faire \|/| retiré (optionnel) |/' "$f"
  grep -q "Sélection v0.3" "$f" || sed -i '3a\
> **Sélection v0.3 (2026-12-13)** : seuls les 9 tests M sont à faire (P01, P02, P03, P04, P05, P06, P08, P10, P12). Les autres fiches sont optionnelles : ne les remplir que si le temps le permet, sinon laisser « retiré » (le critère passe en preuve DOC).' "$f"
  echo "mis à jour : $f"
done
