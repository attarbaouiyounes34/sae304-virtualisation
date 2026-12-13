# Ressources : vSphere / ESXi (et stockage)

> Technicien : Florent YOUSSEF.
> Une ligne = un lien lu + ce que j'en ai retenu. Pas de lien sans commentaire.
> Pour un prix ou une licence : préférer la source officielle (Broadcom). Quand elle ne publie rien, le tiers est nommé comme tel.
> **Les résumés ont été préparés avec une IA : à relire et reformuler avec mes mots après ouverture de chaque lien.**

| Date | Titre | URL | Ce que j'en retiens | Utilisé dans |
|---|---|---|---|---|
| 2026-12-10 | Glaeser IT : changements de licence VMware | https://glaeser-it.com/en/ratgeber/vmware-broadcom-lizenzaenderungen-kmu | Fin des licences perpétuelles le 11/12/2023, abonnement seul | grille-comparaison.md |
| 2026-12-10 | VCF Blog, 04/11/2026 | https://blogs.vmware.com/cloud-foundation/2026/11/04/broadcom-vcf-portfolio-updates/ | Lancement de vSphere Express ; fin de vente de Standard 8 et Enterprise Plus 8 dans l'EEE | grille-comparaison.md |
| 2026-12-10 | VMware : vSphere Version Comparison | https://www.vmware.com/docs/vmw-version-comparison | vSphere se décline en Express et VVF (et dans VCF) | grille-comparaison.md |
| 2026-12-10 | Techzine : VVF retiré dans une partie de l'EMEA | https://www.techzine.eu/news/infrastructure/137261/broadcom-discontinues-vmware-vsphere-foundation-in-parts-of-emea/ | Broadcom confirme le retrait dans certains pays, sans les nommer | grille-comparaison.md |
| 2026-12-10 | Broadcom KB 313548 : comptage des cœurs | https://knowledge.broadcom.com/external/article?legacyId=95927 | 16 cœurs minimum par CPU ; 0,25 TiB de vSAN par cœur VVF | grille-comparaison.md |
| 2026-12-10 | Stackscale : licences VMware en 2026 | https://www.stackscale.com/blog/vmware-licensing-2026/ | Chronologie ; le minimum de 72 cœurs a été retiré | grille-comparaison.md |
| 2026-12-10 | AceMQ : prix des licences VMware | https://acemq.com/blogs/vmware-licensing-cost/ | Fourchettes de prix par cœur ; minimum de 96 cœurs rapporté. Vend des devis VMware | grille-comparaison.md |
| 2026-12-10 | C4C : hausse de novembre 2026 | https://www.c4cgroup.co.uk/vmware-price-rises-november-2026/ | VVF autour de 275 $ par cœur (estimation indicative) | grille-comparaison.md |
| 2026-12-10 | Techzine : vSphere Express | https://www.techzine.eu/blogs/infrastructure/145578/vsphere-express-a-return-to-an-affordable-vmware/ | 9 600 $ les 128 cœurs chez TD SYNNEX | grille-comparaison.md |
| 2026-12-10 | Broadcom TechDocs : vSphere Express | https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-1/vsphere-express.html | Composants obligatoires (ESX, vCenter, VCF Operations, serveur de licences) ; vSphere Replication optionnel | grille-comparaison.md |
| 2026-12-10 | TD SYNNEX : guide du support (2025) | https://www.tdsynnex.com/na/us/vmware/wp-content/uploads/sites/77/2025/01/TDS-VMware-by-Broadcom-Resource-Guide-2025.pdf | Délais de première réponse par sévérité | grille-comparaison.md |
| 2026-12-10 | Schneider IT : guide des licences | https://www.schneider.im/vmware-by-broadcom-portfolio-simplification-and-transition-to-subscription/ | Production Support inclus dans l'abonnement | grille-comparaison.md |
| 2026-12-10 | Broadcom KB 399823 : ESXi gratuit | https://knowledge.broadcom.com/external/article/399823 | Limites de la version gratuite, pas de support | grille-comparaison.md |
| 2026-12-10 | VMware Docs : créer une VM (Host Client) | https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/virtual-machine-management-with-the-vsphere-host-client-vSphereSingleHostManagementVMwareHostClient/create-a-virtual-machine-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html | Assistant de création de VM | grille-comparaison.md |
| 2026-12-10 | VMware Docs : vMotion sans stockage partagé | https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vcenter-and-host-management/migrating-virtual-machines-host-management/migration-with-vmotion-host-management/migration-with-vmotion-in-environments-without-shared-storage-host-management.html | La migration à chaud n'exige pas de stockage partagé | grille-comparaison.md |
| 2026-12-10 | Broadcom KB 318825 : snapshots | https://knowledge.broadcom.com/external/article/318825 | 32 maximum, 72 h au plus, pas une sauvegarde (†) | grille-comparaison.md |
| 2026-12-10 | TechDocs : configurer la réplication | https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-do-i-protect-my-environment/replicating-virtual-machines/using-vsphere-replication-with-srm/configure-replication.html | RPO de 5 min à 24 h, 1 min sous conditions | comparatif-stockage.md, grille-comparaison.md |
| 2026-12-10 | TechDocs : checklist vSphere HA | https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/creating-a-vsphere-ha-cluster/vmware-ha-checklist.html | Stockage partagé obligatoire pour la bascule | grille-comparaison.md |
| 2026-12-10 | TechDocs : datastores NFS | https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/nfs-datastore-concepts-and-operations-in-vsphere-environment.html | NFS 3 et 4.1 | comparatif-stockage.md, grille-comparaison.md |
| 2026-12-10 | TechDocs : datastores VMFS | https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/vsphere-vmfs-datastore-concepts-and-operations.html | VMFS sur stockage en mode bloc | comparatif-stockage.md, grille-comparaison.md |
| 2026-12-10 | Guide vSAN à 2 nœuds | https://www.vmware.com/docs/vmw-vsan-2-node-cluster-guide | Un témoin départage les deux nœuds | comparatif-stockage.md, grille-comparaison.md |
| 2026-12-10 | VMware : FAQ vSphere Foundation | https://www.vmware.com/docs/vmware-vsphere-foundation-faqs | vSAN inclus compté en capacité brute | grille-comparaison.md |
| 2026-12-10 | WZ-IT : Express contre Proxmox | https://wz-it.com/en/blog/vsphere-express-vs-proxmox-comparison/ | Exclusions d'Express rapportées par les revendeurs. Vend des migrations Proxmox | grille-comparaison.md |
| 2026-12-10 | Broadcom KB 311764 : VLAN | https://knowledge.broadcom.com/external/article/311764 | Modes EST, VST et VGT (†) | grille-comparaison.md |
| 2026-12-10 | VMware : comparaison VCF / VVF 9.1.2 | https://www.vmware.com/docs/vmware-vsphere-foundation-feature-comparison | vMotion, HA, DRS, réplication inclus dans VVF | grille-comparaison.md |
| 2026-12-10 | AceMQ : comparaison des éditions | https://acemq.com/compare/vsphere-standard-vs-vvf-vs-vcf/ | DRS à partir d'Enterprise Plus | grille-comparaison.md |
| 2026-12-10 | Broadcom KB 459135 : fin de support vSphere 8 | https://knowledge.broadcom.com/external/article/459135 | 11/10/2027 (†) | grille-comparaison.md |
| 2026-12-10 | Broadcom KB 318697 : CPU supportés | https://knowledge.broadcom.com/external/article/318697/cpu-support-deprecation-and-discontinuat.htm | EPYC 7002 « deprecated » en version 9 | grille-comparaison.md |
| 2026-12-10 | Proxmox : réplication de stockage | https://pve.proxmox.com/pve-docs/chapter-pvesr.html | ZFS local seulement, 1 min au mieux, perte possible à la bascule | comparatif-stockage.md |
| 2026-12-10 | Proxmox : cluster et QDevice | https://pve.proxmox.com/pve-docs/chapter-pvecm.html | QDevice conseillé à 2 nœuds | comparatif-stockage.md |
| 2026-12-10 | Proxmox : Ceph | https://pve.proxmox.com/pve-docs/chapter-pveceph.html | 3 nœuds, 10 Gb/s, 8 GiB par OSD | comparatif-stockage.md |
| 2026-12-10 | Proxmox : types de stockage | https://pve.proxmox.com/pve-docs/chapter-pvesm.html | Quels stockages sont partagés | comparatif-stockage.md |
| 2026-12-10 | Proxmox : machines virtuelles | https://pve.proxmox.com/pve-docs/chapter-qm.html | Migration en ligne avec disques locaux | comparatif-stockage.md |
| 2026-12-10 | Ceph : peering | https://docs.ceph.com/en/reef/dev/peering/ | Une écriture est confirmée quand tout l'acting set l'a enregistrée | comparatif-stockage.md |
| 2026-12-10 | Proxmox wiki : ZFS | https://pve.proxmox.com/wiki/ZFS_on_Linux | Dimensionnement de l'ARC | comparatif-stockage.md |
| 2026-12-10 | XCP-ng : stockage | https://docs.xcp-ng.org/storage/ | Support officiel NFS, iSCSI, XOSTOR ; ZFS et Ceph sans support | comparatif-stockage.md |
| 2026-12-10 | Xen Orchestra : réplication incrémentale | https://docs.xen-orchestra.com/replication/incremental_replication | Réplication planifiée, indépendante du stockage | comparatif-stockage.md |
| 2026-12-10 | Vates : XOSTOR | https://docs.vates.tech/products/add-ons/xostor/ | 3 à 7 hôtes | comparatif-stockage.md |
| 2026-12-10 | Broadcom : fiche Production Support | https://docs.broadcom.com/doc/vmware-production-support-datasheet | Délais de première réponse par sévérité | grille-comparaison.md |
| 2026-12-10 | TechDocs 7.0 : types de stockage ESXi | https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-storage/getting-started-with-a-traditional-storage-model-in-vsphere-environment/what-types-of-physical-storage-does-esxi-support/comparing-types-of-storage.html | VMFS sur Fibre Channel et iSCSI ; NFS à part | grille-comparaison.md |

(†) Page chargée en JavaScript, non lue en entier : à ouvrir à la main.
