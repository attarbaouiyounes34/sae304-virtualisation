# 04. Modèle d'annexe (guide d'installation) et de fiche de test

> Brouillon v0.2, 2026-12-09. Le modèle de **guide** est `docs/annexes/_TEMPLATE.md` (mis à jour : il **garde les titres d'origine** « Objectif », « Architecture / schéma », « Manipulations », « Résultat et preuves », « Problèmes rencontrés et solutions » et en ajoute quelques-uns). Un fichier par solution dans `docs/annexes/`, **même structure pour tous**, pour que les trois guides soient comparables.

## Règles
- Écrire **pendant** la manipulation, pas après de mémoire. Chaque commande est suivie de son **pourquoi** en une phrase.
- Pas de mot de passe, clé, jeton, ISO. Masquer tout secret dans les captures. Rien sur les équipements réseau de la salle.
- Si une IA a aidé : le dire dans l'en-tête (« Aide IA ») et **reformuler avec ses mots** ce qu'on a compris.
- Captures dans `docs/images/<solution>/` avec un nom explicite (`P06-01-migration-ping.png`) ; schémas dans `docs/schemas/`.
- Dates au format `AAAA-MM-JJ` (comme `data/temps.csv`).
- Un guide par solution (`<solution>-guide-installation.md`) et un **journal de tests** (`<solution>-journal-tests.md`) avec une fiche par test P01 à P18.

## Fichiers par solution
| Fichier | Contenu |
|---|---|
| `docs/annexes/xcpng-guide-installation.md`, `hyperv-guide-installation.md`, `proxmox-nested-guide-installation.md` | Installation et configuration (modèle `_TEMPLATE.md`) |
| `docs/annexes/xcpng-journal-tests.md`, `hyperv-journal-tests.md`, `proxmox-nested-journal-tests.md` | Une fiche par test du protocole |
| `docs/annexes/proxmox-socle-guide-installation.md` | Socle Proxmox bare metal (à partir de `docs/Proxmox.md`) |

## Modèle de fiche de test (dans le journal de tests)

````markdown
### Pxx : <titre du test>
| Champ | Valeur |
|---|---|
| Technicien / date / durée | <…> |
| Tâche Jira | <KAN-xx> |
| Critère alimenté | <ex. T2> |
| Version / environnement | <…> |
| Priorité | <M/S/C> ; Nested : <✓/⚠/✗> |

**Préparation :** <…>
**Action / commande (avec le pourquoi) :**
```
<…>
```
**Résultat attendu :** <…>
**Résultat obtenu :** <…>
**Mesures :** <durée, paquets perdus, RTO/RPO réel, essais 1/2/3, médiane>
**Preuves :** <chemins des captures, sorties>
**Écart avec le protocole / réserves :** <ce qui diffère, limites du nested>
**Problèmes et résolution :** <…>
**Note proposée (critère) :** <1 à 5 ou ND> ; **relecteur :** <nom>
````

Chaque mesure chiffrée est aussi ajoutée à `data/resultats-tests.csv` :
`date,technicien,solution,contexte,test_id,mesure,valeur,unite,essai,preuve,commentaire`
(`contexte` = `nested` ou `bare-metal`).

## Lien avec le rapport
Le rapport résume la démarche en une page ; ces annexes en sont les preuves signées (date, temps, technicien). Le tableau comparatif de la page 1 s'appuie sur les notes issues du barème, chacune renvoyant à une fiche.
