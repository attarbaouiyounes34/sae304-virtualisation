# Documentation - SAÉ 3.04

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

Index central de toute la documentation. Chaque sous-dossier possède aussi son propre README.

## Choix du projet
| Fichier | Contenu |
|---|---|
| [plan-C.md](plan-C.md) | Plan C retenu : architecture, répartition, protocole, limites du nested |
| [pourquoi-plan-C.md](pourquoi-plan-C.md) | Pourquoi les plans A et B ont été écartés |
| [evaluation-plans.md](evaluation-plans.md) | Choix du plan noté sur 5 critères (diagramme en araignée) |
| [evaluation-scenarios.md](evaluation-scenarios.md) | Choix du scénario d'entreprise noté sur 5 critères (diagramme) |

## Méthode commune
| Fichier | Contenu |
|---|---|
| [methodologie/](methodologie/) | Dossier complet (voir son README) |
| [methodologie/01-grille-criteres.md](methodologie/01-grille-criteres.md) | 23 critères en 5 familles, pondération |
| [methodologie/02-bareme-notation.md](methodologie/02-bareme-notation.md) | Ce que valent 1, 3 et 5 pour chaque critère |
| [methodologie/03-protocole-test.md](methodologie/03-protocole-test.md) | 9 tests retenus, validité en nested |
| [methodologie/05-cadre-financier.md](methodologie/05-cadre-financier.md) | Méthode de TCO (3 et 5 ans) |
| [methodologie/07-limites-biais.md](methodologie/07-limites-biais.md) | Biais de l'étude (section « Limites ») |

## Fiches par solution (preuves DOC)
| Solution | Dossier |
|---|---|
| Proxmox | [documentation/proxmox/](documentation/proxmox/) |
| Hyper-V | [documentation/hyperv/](documentation/hyperv/) |
| XCP-ng | [documentation/xcpng/](documentation/xcpng/) |

Chaque dossier contient `01-fonctions-et-architecture.md`, `02-securite-et-exploitation.md`, `03-licences-ecosysteme-migration.md`. Vue d'ensemble : [documentation/](documentation/).

## Spécialités
| Fichier | Contenu |
|---|---|
| [stockage/](stockage/) | Comparatif ZFS / Ceph / NFS-iSCSI |
| [vsphere-reference/](vsphere-reference/) | Référence vSphere documentaire (grille, sources, question au prof) |
| [enquete/](enquete/) | Mini-enquête auprès de professionnels + veille web |

## Mise en place et preuves
| Fichier | Contenu |
|---|---|
| [Proxmox.md](Proxmox.md) | Socle Proxmox : installation, ZFS, cluster |
| [tailscale-config.md](tailscale-config.md) | Accès distant au labo (subnet routers LXC) |
| [annexes/](annexes/) | Guides d'installation et journaux de tests (une preuve par manip) |
| [rapport.md](rapport.md) | Rapport final (source du PDF) |

## Données et scripts (hors docs/)
| Chemin | Contenu |
|---|---|
| `../data/temps.csv` + `temps-<nom>.csv` | Suivi du temps (complet et par personne) |
| `../data/criteres.csv`, `../data/scores-*.csv` | Grille de notation et scores (source des radars) |
| `../scripts/radar.py` | Génère les diagrammes en araignée |
