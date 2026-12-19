# 06. Plan de répartition (aligné sur le Jira KAN lu le 2026-12-09)

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

> Version finale, 2026-12-13 : **sélection réduite aux 9 tests M** (P01, P02, P03, P04, P05, P06, P08, P10, P12). Version finale. Les durées sont des **estimations** à recaler après la première séance (les vraies vont dans `data/temps.csv`). On réutilise les tickets existants ; seuls les manques sont à créer.

## Jalons connus (Jira)
- **KAN-54** : envoyer le compte rendu par mail au prof **jeudi soir 10/12** (en cours).
- **KAN-53** : compte rendu avec le prof **vendredi 11/12**, hors cours (en cours).
→ Pour ces dates, ce dossier de méthode est le contenu naturel du compte rendu : ce qu'on a décidé (grille, barème, protocole), ce qui est fait (socle Proxmox) et ce qui reste, avec les hypothèses et limites écrites. Le détail des tests viendra après.

## Écarts constatés entre Jira, dépôt et relevés (à régler, voir `ajustements-depot.md`)
| Constat | Pourquoi c'est important |
|---|---|
| KAN-12 à KAN-15 (Proxmox : installation, cluster + QDevice, ZFS/réplication/NFS-iSCSI, HA et migration à chaud) sont « Terminé », mais `docs/annexes/` ne contient que le modèle et `data/temps.csv` ne contient que la ligne de test. | La note individuelle repose sur les commits, les annexes signées et le temps : le travail fait doit être **documenté avec preuves** et le temps **déclaré**. |
| KAN-13 « cluster Corosync + QDevice » est « Terminé » alors que le relevé du 8-9 décembre indique un quorum à 2 nœuds **sans QDevice installé**. | Un ticket fermé à tort est une erreur de gestion de projet ; vérifier l'état réel avant de redémarrer un nœud. |
| KAN-27 « Soutenance » existe, mais il n'y a plus d'oral. | À fermer ou transformer en « Section Limites et points de vigilance du rapport ». |
| L'épique KAN-32 et les tickets KAN-48 à KAN-50 parlent d'ESXi nested ; Florent est sur **Proxmox nested** et la référence vSphere est documentaire. | À re-scoper, sinon le Jira ne reflète plus le travail. |
| KAN-23 prévoit un TCO sur 3 ans ; le cadre retenu le calcule sur **3 et 5 ans**. | À aligner dans le ticket. |

## Répartition des solutions
| Solution | Titulaire (installe, mesure) | Documente prix et stratégie du voisin (notation croisée) |
|---|---|---|
| XCP-ng + Xen Orchestra | Younes | Maxime |
| Hyper-V (Windows Server) | Maxime | Florent |
| Proxmox VE (nested) | Florent ; socle bare metal : équipe | Younes |
| vSphere (référence documentaire, non testée) | Florent a déjà commencé (`docs/vsphere-reference/`, KAN-22, KAN-47) | Relecture : Younes |

Cette rotation garantit que personne ne documente seul sa propre solution sur les critères DOC (voir `01-grille-criteres.md`).

## Tickets Jira existants et tests du protocole

| Test | Younes (XCP-ng) | Maxime (Hyper-V) | Florent (Proxmox nested) |
|---|---|---|---|
| P01 installation | KAN-39 | KAN-17 | à créer |
| P02 VM + tâches courantes | KAN-45 (services) | KAN-37 (AD + services) | à créer |
| P03 VLAN | à créer | à créer | à créer |
| P04 cluster/pool | KAN-40 | KAN-18 | à créer |
| P05 stockage partagé | KAN-41 | KAN-19 | KAN-51 (comparatif) |
| P06 migration à chaud | KAN-44 | KAN-20 | à créer |
| P07 snapshots, P08 sauvegarde | à créer | à créer | KAN-16 (socle, non assigné) |
| P09 réplication | KAN-43 | KAN-21 | à créer |
| P10 HA | KAN-44 | KAN-20 | à créer |
| P11 PRA | à créer | KAN-21 | à créer |
| P12 import vSphere, P13 export croisé | à créer | à créer | à créer |
| P14 à P18 | à créer | à créer | à créer |
| Protocole commun (ticket parapluie) | KAN-46 | KAN-38 | KAN-50 (à re-scoper) |
| Socle Proxmox (déjà fait) | | KAN-12 à KAN-15 : annexes de rattrapage | KAN-36 (protocole Proxmox) |

Tickets communs existants à utiliser : KAN-22 (vSphere référence), KAN-23 (TCO), KAN-24 (courbe d'apprentissage et pérennité), KAN-25 (mini-enquête), KAN-26 (rapport), KAN-28 (remise à blanc), KAN-9 (répartition, en revue), KAN-10 (nested), KAN-34 (quorum), KAN-35 (partitionnement ZFS).

## Tickets à créer (proposition)
| # | Tâche | Responsable | Est. | Rattaché à |
|---|---|---|---|---|
| N1 | Valider grille, barème, protocole et modèle d'annexe | Les trois | 1 h chacun | KAN-1 |
| N2 | Annexes de rattrapage du socle Proxmox (à partir de `docs/Proxmox.md`) et temps passé déclaré | Maxime | 3 h | KAN-3 |
| N3 | Dimensionnement nested (RAM, vCPU par solution) | Younes + Florent | 1 h | KAN-2 |
| N4 | Cible NFS/iSCSI commune et OVF/OVA sources `VM-L`/`VM-W` (hors dépôt) | Florent | 4 h | KAN-32 (re-scopé) |
| N5 | P03, P08 : VLAN, sauvegarde/restauration | Chacun | 3 h chacun | épique de chacun |
| N6 | P12 : import vSphere | Chacun | 2 h chacun | épique de chacun |
| N7 | OPTIONNEL : P07, P09, P11, P13 à P17 (seulement si temps libre) | Chacun | à la carte | épique de chacun |
| N8 | OPTIONNEL : P18, mesure du biais nested | Florent + chacun | 1,5 h | KAN-5 |
| N9 | Notation croisée, scores `data/scores-solutions-detail.csv`, radar | Les trois | 3 h | KAN-5 |
| N10 | Aligner le Jira : KAN-13, KAN-27, KAN-32/48/49/50, KAN-23 | Younes | 0,5 h | KAN-1 |

## Ordre des travaux

| Phase | Contenu | Pour qui | Condition de passage |
|---|---|---|---|
| 0 | Valider la méthode ; compte rendu du 10/12 ; vérifier le QDevice ; dimensionner le nested ; NFS/iSCSI commun ; OVF/OVA source | Équipe | Les trois ont validé |
| 1 | P01 installation, P02 VM + tâches, P03 VLAN | Chacun en parallèle | Annexe d'installation commitée |
| 2 | P04 cluster, P05 stockage, P06 migration à chaud | Chacun ; Florent référent stockage | Cluster à 2 hôtes OK |
| 3 | P08 sauvegarde/restauration, P10 HA | Chacun | Mesures dans `data/resultats-tests.csv` |
| 4 | P12 import vSphere | Chacun | OVF source prête |
| 5 | **Optionnel** : P09, P07, P17, P14, P13, P11, P15, P16, P18 (dans cet ordre) | Chacun | Seulement si les phases 1 à 4 sont finies |
| 6 | Notation croisée, radar, TCO, mini-enquête, « Limites », assemblage du rapport | Équipe | |
| 7 | **Remise à blanc des serveurs** (KAN-28) | Équipe | Rapport remis |

**Si le temps manque :** couper par priorité (M avant S avant C, voir `03-protocole-test.md`), mettre **ND** sur les critères non testés et le dire dans « Limites ».

## Estimations par technicien
Noyau retenu (9 tests) ≈ 14,5 h ; les tests optionnels ≈ 14,5 h de plus, non planifiés ; + rédaction des annexes ≈ 6 h ; + tâches transverses ≈ 4 à 6 h. À comparer avec le temps réellement disponible de chacun (je ne connais pas le nombre de séances restantes).

## Rythme git
- Commits petits et fréquents (un test, un guide, un lot de preuves), message `type(zone): message [KAN-xx]`, types `feat`, `docs`, `fix`, `chore`.
- Une PR par lot terminé vers `main`, relue par un autre technicien, fusion « Create a merge commit ».
- Avant de commencer une phase : `git fetch && git merge origin/main` dans sa branche pour récupérer les documents communs.

## Conséquence de la sélection (2026-12-13)
Les critères dont le test est retiré (T4, S1 à S3, E3 à E5, G1, et les snapshots de T5) sont notés sur DOC avec notation croisée. Le rapport le dit dans « Limites » (B17).
