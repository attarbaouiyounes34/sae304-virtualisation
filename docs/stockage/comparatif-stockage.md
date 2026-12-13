# Comparatif stockage : ZFS, Ceph, NFS/iSCSI (KAN-51)

> Technicien : Florent YOUSSEF. Date : 2026-12-10. Temps passé : X h.
> Contexte : cluster Proxmox de 2 nœuds Dell + QDevice (**état du QDevice à vérifier**). Ceph demande au moins 3 nœuds.
> **Aucune mesure à ce stade** : cette grille vient de la documentation. Les mesures iront dans la dernière colonne du tableau de suivi.

## Question de fond

Quel stockage permet la migration à chaud et le PRA avec nos 2 nœuds, et à quel prix en complexité ?

## Grille

| Critère | ZFS + réplication | Ceph | NFS / iSCSI |
|---|---|---|---|
| Nombre minimum de nœuds | 2 (un 3e vote, QDevice, pour le quorum) [S1][S2] | 3 ; au moins 12 OSD recommandés [S3] | 2 hyperviseurs + **1 serveur de stockage** [S4] |
| Migration à chaud | Possible : Proxmox copie les disques locaux vers la cible ; un réplica existant raccourcit le transfert [S1][S5]. À vérifier en test (P06) | Oui, stockage partagé [S4] | Oui, stockage partagé [S4] |
| Perte de données en cas de panne (RPO) | Depuis la dernière réplication : 1 min au mieux, 15 min par défaut [S1] | Panne d'un nœud : pas de perte des écritures confirmées (réplication synchrone) [S6] | Panne d'un hyperviseur : disques intacts sur le serveur. Panne du serveur de stockage : arrêt, et perte jusqu'à la dernière sauvegarde si ses disques sont perdus (analyse) |
| Complexité d'installation (estimation, à mesurer) | Faible | Élevée : MON, OSD, réseau dédié [S3] | Moyenne : un serveur à monter et à protéger |
| Consommation en disques / RAM | Une copie complète par nœud répliqué. ARC : 2 GiB + 1 GiB par TiB conseillés [S7] | 3 copies par défaut ; 8 GiB de RAM par OSD conseillés ; réseau 10 Gb/s dédié au minimum [S3] | Peu de RAM côté hyperviseurs ; disques sur le serveur de stockage |
| Support par Proxmox | Intégré. Seul stockage accepté par la réplication [S1] | Intégré (RBD) [S3][S4] | Intégré [S4] |
| Support par XCP-ng | ZFS **local, sans support officiel**, sans la réplication de Proxmox [S8]. Alternative : réplication incrémentale de Xen Orchestra [S9] | **Sans support officiel** [S8]. Alternative supportée : XOSTOR (3 à 7 hôtes, réseau 10 Gb/s conseillé) [S10] | Officiellement supporté [S8] |
| Équivalent côté vSphere | vSphere Replication (RPO 5 min à 24 h, 1 min sous conditions) [V1] | vSAN (2 nœuds possibles avec témoin) [V2] | Datastores NFS 3/4.1 ou VMFS sur iSCSI [V3][V4] |
| Source | [S1] [S2] [S5] [S7] | [S3] [S6] | [S4] |

## Application au Profil A (3 hôtes, ~10 Tio utiles, RPO 15 min, RTO 4 h) : notre calcul

| Option | Besoin brut approximatif | Remarque |
|---|---|---|
| ZFS + réplication | ~20 Tio (2 copies, hors parité locale) | Le RPO par défaut (15 min) est pile à la limite : planifier plus court, par exemple toutes les 5 min |
| Ceph (3 copies) | ~30 Tio, plus la marge de reconstruction | Aucune marge de nœud avec 3 hôtes seulement |
| NFS / iSCSI | Selon le RAID de la baie | La baie reste un point de défaillance unique si elle n'est pas redondée |

## Position provisoire (à confirmer par nos mesures)

- **Sur la maquette (2 Dell)** : ZFS + réplication + QDevice. Ceph est exclu à 2 nœuds.
- **Pour le Profil A (3 hôtes)** : Ceph devient possible, à comparer avec ZFS sur le coût en disques et la complexité.
- Un essai Ceph reste envisageable avec un 3e serveur du rack équipé de SSD, ou en nested (fonctionnel seulement, pas de mesure de performance).

## Questions que le CTO peut poser

1. Avec la réplication ZFS, que perd-on exactement si un nœud tombe à h+14 min ?
2. Que se passe-t-il si le QDevice et un nœud tombent en même temps ?
3. Pourquoi ne pas garder une baie SAN, plus simple à exploiter ?

## Ce qui est testé réellement (par Younes et Maxime) et ce qui est théorique

| Élément | Statut | Annexe / technicien | Mesure |
|---|---|---|---|
| Migration à chaud (P06) | théorique | | |
| Réplication et bascule (P09, P10) | théorique | | |
| Ceph à 3 nœuds | théorique | | |
| NFS / iSCSI partagé (P05) | théorique | | |

## Recommandation (à rédiger à la fin, avec nos mesures)

...

## Sources (consultées le 10/12/2026)

| Réf. | URL |
|---|---|
| S1 | https://pve.proxmox.com/pve-docs/chapter-pvesr.html |
| S2 | https://pve.proxmox.com/pve-docs/chapter-pvecm.html |
| S3 | https://pve.proxmox.com/pve-docs/chapter-pveceph.html |
| S4 | https://pve.proxmox.com/pve-docs/chapter-pvesm.html |
| S5 | https://pve.proxmox.com/pve-docs/chapter-qm.html |
| S6 | https://docs.ceph.com/en/reef/dev/peering/ |
| S7 | https://pve.proxmox.com/wiki/ZFS_on_Linux |
| S8 | https://docs.xcp-ng.org/storage/ |
| S9 | https://docs.xen-orchestra.com/replication/incremental_replication |
| S10 | https://docs.vates.tech/products/add-ons/xostor/ |
| V1 | https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-do-i-protect-my-environment/replicating-virtual-machines/using-vsphere-replication-with-srm/configure-replication.html |
| V2 | https://www.vmware.com/docs/vmw-vsan-2-node-cluster-guide |
| V3 | https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/nfs-datastore-concepts-and-operations-in-vsphere-environment.html |
| V4 | https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/vsphere-vmfs-datastore-concepts-and-operations.html |

> Recherche des sources assistée par une IA : relire chaque page avant de la citer dans le rapport.
