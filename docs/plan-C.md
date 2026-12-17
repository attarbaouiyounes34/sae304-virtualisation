# Récap : Plan C retenu (7 décembre 2026)

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

![Diagramme en araignée du choix du plan](images/radar-plans.png)

*Plan C (ESXi témoin) retenu, total 20/25 (détail dans [evaluation-plans.md](evaluation-plans.md)).*

## Objectif
Comparer plusieurs solutions de virtualisation à vSphere (échapper au vendor lock-in), sur le plan technique et financier, avec un même protocole de test sur chaque solution.

## Architecture
- **Proxmox VE** installé en bare metal sur les Dell : ZFS avec le même nom de pool sur chaque nœud, cluster Corosync + QDevice, bridge VLAN-aware. Plateforme de test et candidat évalué.
- Les autres solutions tournent en **nested** dans des VM Proxmox (CPU type `host`), chacune avec 2-3 services (DNS, DHCP, NTP).
- **Configuration de base de chaque VM hyperviseur (nested)** : **24 Gio de RAM**, **32 vCPU** (4 sockets x 8 coeurs), **type de CPU `host`** pour exposer les extensions de virtualisation nécessaires au nested.
- **Schéma réseau 3D de la salle** : Maxime a généré une carte interactive de l'infrastructure (salle 202 - couches L1 physique, L2 commutation, L3 adressage) avec le logiciel **iso2mesh**, consultable sur **10.202.96.8**. Elle sert de référence pour l'adressage, les VLAN et les liaisons (relevé du 14/12/2026).

## Répartition
| Technicien | Solution | Focus |
|---|---|---|
| Maxime | Hyper-V | Cluster, Hyper-V Replica, Active Directory |
| Younes | XCP-ng | Pool, stockage partagé, Xen Orchestra, réplication |
| Florent | ESXi standalone nested (témoin, éval 60 j, sans vCenter) + référent stockage | Opérations de base mesurées sur un hôte unique ; les fonctions de cluster (HA, vMotion, DRS) restent documentaires faute de vCenter ; comparatif ZFS / Ceph / NFS-iSCSI |
| Tous | Proxmox | Socle commun, évalué comme candidat |

## Écartés (à justifier dans le rapport)
- **Red Hat** : fin de vie ou trop lourd.
- **KVM nu** : doublon avec Proxmox.
- **Incus** : périmètre et temps (bonus possible).

## Protocole de test commun
Création de VM, migration à chaud, snapshot, réplication, panne et bascule, stockage partagé, VLANs. Chrono et captures à chaque fois.

## Limite assumée
Le nested ajoute une couche : on compare les fonctionnalités et la facilité d'exploitation, pas les performances brutes.

## Suivi Jira (projet KAN)
| Épic | Contenu |
|---|---|
| KAN-2 | Infrastructure de base (iDRAC/iLO, specs des Dell, plan d'adressage et VLANs, quorum, partitionnement ZFS) |
| KAN-3 | Plateforme Proxmox (socle commun) |
| KAN-4 | Hyper-V (Maxime) |
| KAN-31 | XCP-ng (Younes) |
| KAN-32 | ESXi témoin vSphere et stockage (Florent) |
| KAN-5 | Comparatif et analyse |
| KAN-6 | Rendu final |

## Points ouverts
- Specs disques des Dell et budget RAM global du nested (base par VM hyperviseur : 24 Gio, 32 vCPU 4x8, CPU `host`) : KAN-33.
- Quorum : QDevice ou 3e nœud du rack : KAN-34.
- Partitionnement ZFS, à décider avant d'installer Proxmox : KAN-35.
- Validé par l'enseignant : ESXi standalone en témoin limité (licence d'évaluation 60 j, sans vCenter ; pas de cluster) : KAN-47.

## Prochaines étapes
1. Récupérer les specs des Dell.
2. Plan d'adressage et VLANs.
3. Installer Proxmox et le cluster, tous ensemble.
4. Phase nested, par technicien.
5. Protocole de test, analyse financière, mini-enquête.
6. Rapport final et remise à blanc des serveurs (**pas d'oral prévu**).
