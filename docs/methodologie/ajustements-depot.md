# Ajustements à faire à la main sur le dépôt et le Jira

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

> Relevé du 2026-12-09 (lecture du dépôt, des branches `main`, `younes/xcpng`, `maxime/hyperv`, `florent/esxi-stockage` et du Jira KAN). Ces corrections portent sur des fichiers **existants** : elles ne sont volontairement pas dans les zips, pour que chacun relise avant de commiter.

## README.md (racine)
- Tableau « Équipe et suivi » : ligne Florent → **Proxmox VE nested + référent stockage + référence vSphere documentaire** (au lieu de « ESXi (témoin vSphere) »).
- Section 4 « Plan retenu : plan C » : même correction (plus d'ESXi nested ; la référence vSphere est documentaire, voir `docs/vsphere-reference/README.md`). Garder la justification du témoin comme **historique** si vous voulez montrer l'évolution de la décision.
- Section 5 : la phrase « Les autres hyperviseurs tournent dans des VM Proxmox » reste vraie ; ajouter que **Proxmox est aussi testé en nested** (Florent) pour estimer l'effet du nested.
- Section 6 et 7 : plusieurs éléments sont dépassés (cluster, stockage, dépôt de paquets) ; à mettre à jour avec les relevés réels et en renvoyant aux annexes.
- Section 8 « Points ouverts » : cocher ou retirer ce qui est fait (cluster, ZFS, adressage) **après vérification** ; ajouter « valider la méthode commune (`docs/methodologie/`) ».

## CONTRIBUTING.md
- Exemples de commits `[SAE-4]`, `[SAE-7]`, `[SAE-9]` → `[KAN-xx]` (le projet Jira s'appelle KAN).
- Branches : ajouter `florent/<sujet>` à côté de `younes/<sujet>` et `maxime/<sujet>`.
- Types de commit : `feat`, `docs`, `fix`, `chore` (pas de type `data`).
- « Une Pull Request relue par l'autre technicien » → « par un autre technicien », et ajouter « fusion avec *Create a merge commit* ».
- `docs/annexes/_TEMPLATE.md` : « Tâche Jira SAE-? » → « KAN-? » (déjà corrigé dans la version fournie par le zip commun).

## docs/stockage/comparatif-stockage.md (Florent, KAN-51)
- « Ce qui est testé réellement (par Younes et Maxime) » → ajouter **Florent (Proxmox nested)**.
- La grille compare ZFS, Ceph, NFS/iSCSI : ajouter une colonne ou une note pour les options propres à **Hyper-V** (cluster de basculement, stockage hyperconvergé selon l'édition Windows Server) et à **XCP-ng** (SR NFS/iSCSI, option hyperconvergée éventuelle), car T3 compare les trois solutions.
- Renvoyer vers le protocole P05 (`docs/methodologie/03-protocole-test.md`).

## docs/Proxmox.md (notes du socle)
- Ce sont des notes brutes : les transformer en annexe signée (`docs/annexes/proxmox-socle-guide-installation.md`, modèle fourni) avec captures, date, temps, nom.
- Points de vigilance à reporter dans « Limites » (esprit critique, sans toucher aux équipements réseau de la salle) : le QDevice décrit sur un Raspberry Pi avec connexion SSH root par mot de passe ; le dépôt « no-subscription » utilisé pour les mises à jour (pas de support) ; l'absence de notification d'alerte.

## Jira (KAN)
| Ticket | Action proposée |
|---|---|
| KAN-13 « cluster Corosync + QDevice » (Terminé) | Vérifier l'état réel du QDevice ; rouvrir si non installé |
| KAN-12 à KAN-15 (Terminé) | Ajouter le lien vers les annexes quand elles existent ; temps déclaré |
| KAN-27 « Soutenance » | Fermer ou transformer en « Section Limites et points de vigilance du rapport » (plus d'oral) |
| KAN-32, KAN-48, KAN-49, KAN-50 (ESXi nested) | Re-scoper en « Proxmox nested » (installation, 2 services, protocole commun) |
| KAN-23 « TCO sur 3 ans » | Étendre à 3 et 5 ans, renvoyer vers `05-cadre-financier.md` |
| KAN-9 « Répartir les tâches » (en revue) | Clore une fois `06-plan-repartition.md` validé |
| Tickets à créer | Voir le tableau N1 à N10 de `06-plan-repartition.md` |

## data/temps.csv
Il ne contient que la ligne de test. Chacun y ajoute ses séances **passées** avec une estimation honnête (la note individuelle s'appuie dessus), en le disant dans la colonne `tache` (ex. « estimé après coup »).

## scripts/radar.py (plus tard, pour les diagrammes en araignée)
- Les travaux sont listés dans `JOBS` : pour le radar des solutions, ajouter une ligne vers un fichier agrégé (8 axes) `data/scores-solutions.csv`.
- La palette n'a que **3 couleurs et 3 marqueurs** : avec Proxmox, Hyper-V, XCP-ng et vSphere (4 options), il faut en ajouter une quatrième, sinon deux séries auront la même couleur.
- Le script lit `float(row["score"])` : une cellule vide (ND) fera échouer l'exécution ; gérer ND avant de lancer.
- Les scores détaillés (`data/scores-solutions-detail.csv`) sont des notes par critère, pas les axes du radar ; une moyenne pondérée par axe (voir `data/mapping-axes.csv`) produira le fichier du radar.
