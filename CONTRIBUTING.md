# Conventions de travail

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

## Branches
- `main` : version stable, modifiée uniquement par Pull Request.
- `prénom/sujet` : une branche par personne et par thème (`younes/xcpng`, `maxime/hyperv`, `florent/esxi-stockage`).

## Commits
Format : `type(zone): message [KAN-xx]`, avec la clé du ticket Jira.
Types : `feat`, `docs`, `fix`, `chore`.

Exemple : `docs(xcpng): installation de xcpng1 [KAN-39]`

## Règles
- Chacun commit avec son propre compte.
- Chaque annexe part de `docs/annexes/_TEMPLATE.md` (date, temps passé, technicien).
- Le temps de chaque session est ajouté dans `data/temps.csv`.
- Pas de mot de passe, clé ni ISO dans le dépôt.
- Une PR est relue par un autre technicien avant la fusion, avec « Create a merge commit ».
