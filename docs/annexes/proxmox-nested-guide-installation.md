# Annexe : installation de Proxmox VE (nested) (modèle à compléter)

| Champ | Valeur |
|---|---|
| Technicien | Florent (florentyoussef-crypto) |
| Date | AAAA-MM-JJ (une date par séance) |
| Temps passé | à compléter (détail dans `data/temps.csv`) |
| Tâche Jira | à créer ou re-scoper : KAN-48, KAN-49, KAN-50 (aujourd'hui « ESXi ») ; liés : KAN-51 (comparatif stockage), KAN-16, KAN-36 |
| Solution et version | Proxmox VE (nested dans Proxmox) + référent stockage : version exacte à relever |
| Environnement | VM Proxmox imbriquées dans le cluster `g8cluster`, plage d'ID 400-499 ; CPU `host` ; 2 nœuds nested + arbitre éventuel (à confirmer par vos relevés réels) |
| Aide IA | à compléter : oui/non, pour quoi |
| Branche | `florent/esxi-stockage` |

> Modèle : `docs/annexes/_TEMPLATE.md`. Tout ce qui est écrit ici doit venir de vos manipulations réelles, avec preuve. Ne rien inventer.

## Objectif
*À écrire avec vos mots, en deux phrases.*

## Architecture / schéma
*Schéma dans `docs/schemas/`, lien ici.*
| Nom | Rôle | vCPU | RAM | Disque | VLAN | ID |
|---|---|---|---|---|---|---|
| | | | | | | |

## Prérequis
- ISO Proxmox VE (noter la version exacte ; le socle bare metal est en 9.2.2 d'après le relevé, à comparer).
- 2 nœuds nested au minimum pour cluster, migration, réplication et HA ; prévoir un arbitre (QDevice) pour le quorum.
- Stockage : ZFS (réplication), Ceph (démonstratif, peu de nœuds), NFS/iSCSI ; disques virtuels dédiés ajoutés aux nœuds nested. Les résultats alimentent `docs/stockage/comparatif-stockage.md` (KAN-51).
- Comparer chaque mesure avec le socle bare metal (P18) pour estimer l'effet du nested.
- Outil de migration depuis VMware : assistant d'import ESXi ou `qm importovf` ; noter la version testée.

## Manipulations
### 1. *Titre de l'étape*
- **Commande / action :**
  ```
  à compléter
  ```
- **Pourquoi :** *une phrase*
- **Résultat attendu / obtenu :**
- **Preuve :** `docs/images/proxmox-nested/01-description.png`

## Vérifications

## Résultat et preuves

## Problèmes rencontrés et solutions
| # | Symptôme | Cause trouvée | Résolution | Temps perdu |
|---|---|---|---|---|

## Durée réelle
| Phase | Durée active | Durée d'attente |
|---|---|---|

## Ce qu'on referait différemment

## Jugement
Facilité d'installation (critère E1) : note proposée /5 et justification en une ligne. Note validée par (relecteur, date) :

## Signature
Florent, date, temps passé en heures.
