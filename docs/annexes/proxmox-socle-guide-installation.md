# Annexe : socle Proxmox VE (bare metal, commun)

> **Réalisé par :** équipe (socle commun). Détail des manipulations et captures dans `docs/infra-reseau-cr.md`.

| Champ | Valeur |
|---|---|
| Techniciens | Équipe (socle commun) |
| Date / temps passé | 2026-12-07 au 2026-12-14 ; temps dans `data/temps.csv` |
| Tâches Jira | KAN-12, KAN-13, KAN-14, KAN-15 (épique KAN-3) |
| Solution | Proxmox VE 9.x bare metal sur serveurs Dell |
| Environnement | cluster `g8cluster`, 3 votes (2 nœuds + QDevice sur nas-obs) |

## Objectif
Installer Proxmox VE sur les Dell comme **socle commun** : il héberge les hyperviseurs testés (XCP-ng, Hyper-V, Proxmox nested) en VM imbriquées, et sert lui-même de candidat évalué.

## Ce qui a été mis en place (preuves dans le CR réseau)
- **Cluster Corosync** à 3 votes : 2 nœuds Dell plus un **QDevice** (`corosync-qnetd` sur nas-obs) pour le quorum ; état `quorate`.
- **Nested** : type de CPU `host` exposé aux VM et module KVM réglé, pour faire tourner des hyperviseurs en imbriqué.
- **Réseau** : bridge **VLAN-aware**, VLAN d'administration, de cluster/migration et de stockage ; routeur NAT en conteneur (point unique de défaillance assumé en labo).
- **Stockage** : pool **ZFS** au même nom sur chaque nœud, réplication ZFS, et stockage partagé **NFS** (`nfs-commun`) ; **PBS** pour la sauvegarde.
- **HA et migration à chaud** (KAN-15) : testées sur le socle et en nested (voir journaux).
- **SR-IOV** : disponible seulement dans le BIOS de host2, **aucune VF créée** ; traité en DOC (voir `sr-iov-documentation.md`).
- **Supervision** : Prometheus et Uptime-Kuma (voir CR réseau) ; pas de notification d'alerte configurée.

## Détail et preuves
Câblage, VLAN, agrégats LACP, routeur/NAT, DNS, PBS, carte 3D de la salle et captures : **`docs/infra-reseau-cr.md`**. Mesures en nested : `docs/annexes/proxmox-nested-journal-tests.md`.

## Jugement
Installation du socle (E1) : classique et rapide. Les points de vigilance (QDevice, RAID matériel contre ZFS, routeur NAT unique) sont notés dans la section « Limites ».

## Signature
Équipe, décembre 2026 ; temps dans `data/temps.csv`.
