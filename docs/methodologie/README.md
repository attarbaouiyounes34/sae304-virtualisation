# Méthodologie commune : comparaison Proxmox / Hyper-V / XCP-ng (réf. vSphere)

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

> **Statut : Version finale (sources lues le 2026-12-09), à valider par les trois techniciens.**
> Aligné sur l'état réel du dépôt et du Jira (KAN) lus le 2026-12-09. Les prix sont des **points de départ à re-sourcer** (voir `05-cadre-financier.md`).

## Pourquoi ce dossier
Pour que les trois techniciens testent et notent **de la même façon**, avant de toucher aux hyperviseurs : même grille, même barème, même protocole, même modèle de documentation. Sans cela, le tableau de la page 1 du rapport compare des choses qui ne sont pas comparables.

## Contenu

| Fichier | Rôle |
|---|---|
| `01-grille-criteres.md` | 23 critères en 5 familles, type de preuve, qui, pondération Profil A |
| `02-bareme-notation.md` | Ce que valent 1, 3 et 5 pour chaque critère (pour noter pareil) |
| `03-protocole-test.md` | 9 tests retenus (noyau M) sur les 18 du protocole d'origine ; les 9 autres sont optionnels ; validité nested de chacun |
| `04-modele-guide-installation.md` | Modèle unique des annexes et des fiches de test |
| `05-cadre-financier.md` | Méthode de TCO sur 3 et 5 ans pour le Profil A, hypothèses, sources datées |
| `06-plan-repartition.md` | Qui fait quoi, dans quel ordre, lien avec les tickets Jira existants |
| `07-limites-biais.md` | Biais possibles de l'étude (pour la section « Limites » du rapport) |
| `ajustements-depot.md` | Petites corrections à faire à la main sur des fichiers existants (README, CONTRIBUTING, Jira...) |
| `../enquete/methode-mini-enquete.md` | Méthode de la mini-enquête (à faire plus tard) |
| `../annexes/_TEMPLATE.md` | Modèle d'annexe mis à jour (garde les titres d'origine) |

Données : `data/criteres.csv`, `data/mapping-axes.csv`, `data/scores-solutions-detail.csv` (modèle vide), `data/resultats-tests.csv` (modèle vide), `data/enquete.csv` (modèle vide).

## Ce qui existe déjà dans le dépôt et que ces documents réutilisent
- `docs/stockage/comparatif-stockage.md` (Florent, KAN-51) : c'est **le** comparatif de stockage ; il n'est pas dupliqué ici. Il alimente le critère T3.
- `docs/vsphere-reference/` (Florent, KAN-47/KAN-22) : vSphere est une **référence documentaire non testée** (pas de licence). Règle déjà posée : chaque cellule vSphere porte une source datée, un retour d'enquête, ou « non vérifié ». Nous l'adoptons telle quelle.
- `docs/Proxmox.md` (Maxime) : notes brutes du socle ; elles servent de base à l'annexe du socle.
- `docs/images/`, `docs/schemas/`, `docs/enquete/`, `configs/` : on y range captures, schémas, enquête et configurations.
- `data/scores-*.csv` + `scripts/radar.py` : le radar des solutions suivra le même format (`option,critere,score`).

## Rôles (mise à jour du 2026-12-09)

| Technicien | Solution étudiée | Branche existante |
|---|---|---|
| Younes (`attarbaouiyounes34`) | XCP-ng 8.3 LTS + Xen Orchestra, nested dans une VM Proxmox | `younes/xcpng` |
| Maxime (`zombiexcool`) | Hyper-V sur **Windows Server** (pas Windows 11), nested dans une VM Proxmox | `maxime/hyperv` |
| Florent (`florentyoussef-crypto`) | **Proxmox VE dans Proxmox** (nested) + référent stockage + référence vSphere documentaire | `florent/esxi-stockage` (le nom ne correspond plus au contenu ; on peut le garder ou créer `florent/proxmox-stockage`) |
| Tous | Proxmox bare metal = socle commun (cluster `g8cluster`) | |

**Intérêt de Proxmox testé deux fois** (bare metal par le socle, nested par Florent) : première mesure de l'effet du nested, à décrire dans « Limites ».

## Règles de travail (alignées sur `CONTRIBUTING.md`)
- Commits : `type(zone): message [KAN-xx]`. **Types autorisés : `feat`, `docs`, `fix`, `chore`.** Exemple : `docs(xcpng): installation XCP-ng 8.3 et pool de 2 hôtes [KAN-39]`. Prendre la **vraie clé Jira** (le projet est KAN ; `CONTRIBUTING.md` cite encore SAE : voir `ajustements-depot.md`).
- Chacun commit avec **son** compte. Une PR relue par **un autre technicien**, fusionnée avec « Create a merge commit » (jamais squash).
- Temps : une ligne dans `data/temps.csv` à chaque séance (`date,technicien,tache,jira,duree_h,solution` ; la date peut porter l'heure comme dans la ligne existante). Toujours **ajouter** des lignes.
- Chaque annexe est créée depuis `docs/annexes/_TEMPLATE.md`.
- **Jamais** de mot de passe, clé, jeton, ISO ni capture montrant un secret. Rien sur les équipements réseau de la salle.
- Chacun doit savoir expliquer et refaire ses commandes avec ses mots.

## Appliquer les zips
Depuis la racine du dépôt cloné :
```bash
git switch main && git pull
git switch -c younes/methodo
unzip -o ../sae304-commun.zip -d .      # reproduit l'arborescence du dépôt
git status                              # attendu : nouveaux fichiers docs/ et data/, plus docs/annexes/_TEMPLATE.md modifié
git add docs data
git commit -m "docs(methodo): grille, barème, protocole et modèle de guide [KAN-xx]"
git push -u origin younes/methodo       # puis PR vers main, relue par Maxime ou Florent
```
Le seul fichier **existant** que le zip commun modifie est `docs/annexes/_TEMPLATE.md` (relire le diff avant de commiter). Les zips individuels ne contiennent que de nouveaux fichiers sous `docs/annexes/` et ne touchent jamais à `data/temps.csv`.
