# Grille de référence vSphere (documentaire, non testé)

> **vSphere n'a pas été testé, faute de licence.** Toutes les valeurs ci-dessous viennent de sources citées.
> Technicien : Florent YOUSSEF. Dernière mise à jour : 2026-12-10.
> Nature des sources : **[O]** officielle (Broadcom/VMware) · **[T]** tiers (revendeur, conseil, éditeur concurrent) · **[P]** presse.
> Broadcom ne publie pas de grille tarifaire : **tous les prix sont des [T], à confirmer par un devis.**

## 0. Ce qu'il faut retenir

- Le sujet parle de « vSphere Enterprise ». Nous l'assimilons à **vSphere Enterprise Plus 8** (hypothèse à confirmer). Cette édition n'existe pas en version 9 et n'est vendue en Europe (EEE) que jusqu'au **31/10/2027**.
- Rester chez VMware impose donc un **changement d'édition** à moyen terme (VVF ou vSphere Express).
- Le prix annoncé varie du simple au double selon la source et la date : nous donnons une **fourchette**, pas un chiffre.

## 1. Coûts

| Critère | vSphere | Source | Date |
|---|---|---|---|
| Modèle de licence | Abonnement par cœur physique. Fin des licences perpétuelles depuis le 11/12/2023 | source : [T] https://glaeser-it.com/en/ratgeber/vmware-broadcom-lizenzaenderungen-kmu | consultée le 10/12/2026 |
| Éditions vendues | VCF, VVF et **vSphere Express** (v9, lancé le 04/11/2026). Standard 8 et Enterprise Plus 8 : en vente dans l'EEE jusqu'au 31/10/2027 | source : [O] https://blogs.vmware.com/cloud-foundation/2026/11/04/broadcom-vcf-portfolio-updates/ et https://www.vmware.com/docs/vmw-version-comparison et https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-1/vsphere-express.html | consultée le 10/12/2026 |
| Disponibilité de VVF | Retiré dans « certains pays » EMEA (décembre 2025). **Cas de la France : non vérifié** | source : [P] https://www.techzine.eu/news/infrastructure/137261/broadcom-discontinues-vmware-vsphere-foundation-in-parts-of-emea/ | consultée le 10/12/2026 |
| Minimum par CPU | **16 cœurs** facturés par processeur, même s'il en a moins | source : [O] https://knowledge.broadcom.com/external/article?legacyId=95927 (KB 313548) | consultée le 10/12/2026 |
| Minimum par commande | 72 cœurs : annoncé puis retiré en avril 2025. 96 cœurs depuis novembre 2026 : **rapporté par un seul revendeur, aucun document Broadcom** | source : [T] https://www.stackscale.com/blog/vmware-licensing-2026/ et https://acemq.com/blogs/vmware-licensing-cost/ | consultée le 10/12/2026 |
| Prix VVF, par cœur et par an | Liste rapportée : ~135 $ (relevé du 20/10/2026). Devis 2026 : 117 à 196 $ (1 an), 100 à 160 $ (3 ans). Après novembre 2026 : ~275 $ | source : [T] https://acemq.com/blogs/vmware-licensing-cost/ et https://www.c4cgroup.co.uk/vmware-price-rises-november-2026/ | consultée le 10/12/2026 |
| Prix vSphere Express | ~9 600 $/an, forfait de **128 cœurs maximum** (liste d'un distributeur américain). Prix non publié par Broadcom | source : [P] https://www.techzine.eu/blogs/infrastructure/145578/vsphere-express-a-return-to-an-affordable-vmware/ ; plafond : [O] https://blogs.vmware.com/cloud-foundation/2026/11/04/broadcom-vcf-portfolio-updates/ | consultée le 10/12/2026 |
| Prix vSphere Standard 8 | ~50 $ par cœur et par an (liste rapportée) | source : [T] https://acemq.com/blogs/vmware-licensing-cost/ | consultée le 10/12/2026 |
| Support : délais (première réponse) | Fiche Broadcom Production Support : sévérité 1 en 30 min (24/7) ; 2 en 4 h ouvrées ; 3 en 8 h ouvrées ; 4 en 12 h ouvrées. Un guide distributeur de 2025 annonce des délais différents (2 en 2 h) : **à faire préciser au devis** | source : [O] https://docs.broadcom.com/doc/vmware-production-support-datasheet ; [T] https://www.tdsynnex.com/na/us/vmware/wp-content/uploads/sites/77/2025/01/TDS-VMware-by-Broadcom-Resource-Guide-2025.pdf | consultée le 10/12/2026 |
| Support : prix | Inclus dans l'abonnement (VVF, Standard, Enterprise Plus). **Niveau de support d'Express : non vérifié** | source : [T] https://www.schneider.im/vmware-by-broadcom-portfolio-simplification-and-transition-to-subscription/ | consultée le 10/12/2026 |
| Édition pour migration à chaud, HA, stockage partagé | Express, Standard, Enterprise Plus ou VVF. **Pas l'ESXi gratuit** (ni vCenter, ni vMotion, ni HA) | source : [O] https://knowledge.broadcom.com/external/article/399823 et https://blogs.vmware.com/cloud-foundation/2026/11/04/broadcom-vcf-portfolio-updates/ | consultée le 10/12/2026 |

### Prix indicatif pour notre parc (calcul, pas un devis)

**Hypothèses** (fiche Profil A, fictive) : 3 serveurs × 1 CPU × 16 cœurs = **48 cœurs** ; prix constants ; ni remise, ni taxe, ni conversion de devise ; licences et support seulement.

| Scénario | Par an | 3 ans | 5 ans | Réserve |
|---|---|---|---|---|
| VVF, 48 cœurs à 135 $ | 6 480 $ | 19 440 $ | 32 400 $ | VVF peut-être indisponible dans le pays |
| VVF, 48 cœurs à 275 $ | 13 200 $ | 39 600 $ | 66 000 $ | idem |
| VVF si minimum 96 cœurs (135 à 275 $) | 12 960 à 26 400 $ | 38 880 à 79 200 $ | 64 800 à 132 000 $ | minimum non confirmé |
| vSphere Express (forfait) | 9 600 $ | 28 800 $ | 48 000 $ | éligibilité à confirmer, pas de DRS ni de vSAN |
| vSphere Standard 8, 48 cœurs à 50 $ | 2 400 $ | sans objet | sans objet | fin de vente le 31/10/2027 (EEE) |

Sources des prix : voir le tableau ci-dessus. Contrat Express rapporté sur 12 mois : les colonnes 3 et 5 ans supposent un renouvellement au même prix, ce qui n'est pas garanti.

## 2. Fonctionnalités clés (celles de notre protocole de test)

| Fonction | vSphere (ce que dit la doc) | Source | Date |
|---|---|---|---|
| Création de VM | Assistant « New Virtual Machine » (CPU, mémoire, disques, réseau), depuis vCenter ou le Host Client (page de la doc 7.0) | source : [O] https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/virtual-machine-management-with-the-vsphere-host-client-vSphereSingleHostManagementVMwareHostClient/create-a-virtual-machine-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html | consultée le 10/12/2026 |
| Migration à chaud | vMotion, avec ou sans stockage partagé. Pour les prérequis (licence vMotion), voir la page voisine « Requirements and Limitations » (doc 7.0) | source : [O] https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vcenter-and-host-management/migrating-virtual-machines-host-management/migration-with-vmotion-host-management/migration-with-vmotion-in-environments-without-shared-storage-host-management.html | consultée le 10/12/2026 |
| Snapshots | 32 maximum par chaîne, 2 à 3 conseillés, pas plus de 72 h. Ne remplacent pas une sauvegarde | source : [O] (†) https://knowledge.broadcom.com/external/article/318825 | consultée le 10/12/2026 |
| Réplication / PRA | vSphere Replication : RPO de 5 min à 24 h ; 1 min avec « Enhanced replication » et un abonnement complémentaire | source : [O] https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-do-i-protect-my-environment/replicating-virtual-machines/using-vsphere-replication-with-srm/configure-replication.html | consultée le 10/12/2026 |
| Haute disponibilité | vSphere HA **redémarre** les VM sur un autre hôte (il y a donc une coupure). VM sur stockage partagé obligatoire | source : [O] https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/creating-a-vsphere-ha-cluster/vmware-ha-checklist.html | consultée le 10/12/2026 |
| Stockage partagé | NFS 3 et 4.1 ; VMFS sur iSCSI ou Fibre Channel | source : [O] https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/nfs-datastore-concepts-and-operations-in-vsphere-environment.html et https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-storage/working-with-datastores-in-vsphere-storage-environment/vsphere-vmfs-datastore-concepts-and-operations.html et https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-storage/getting-started-with-a-traditional-storage-model-in-vsphere-environment/what-types-of-physical-storage-does-esxi-support/comparing-types-of-storage.html (doc 7.0) | consultée le 10/12/2026 |
| vSAN (stockage réparti) | Possible à 2 nœuds avec un témoin géré par le même vCenter | source : [O] https://www.vmware.com/docs/vmw-vsan-2-node-cluster-guide | consultée le 10/12/2026 |
| vSAN inclus avec VVF | 0,25 TiB **brut** par cœur. Au-delà : option payante. Pas de vSAN avec Express (source [T]) | source : [O] https://www.vmware.com/docs/vmware-vsphere-foundation-faqs ; [T] https://wz-it.com/en/blog/vsphere-express-vs-proxmox-comparison/ | consultée le 10/12/2026 |
| VLANs / réseau | 802.1Q, trois modes de marquage : commutateur physique (EST), virtuel (VST), invité (VGT) | source : [O] (†) https://knowledge.broadcom.com/external/article/311764 | consultée le 10/12/2026 |
| DRS (équilibrage de charge) | Dans VVF et Enterprise Plus. Pas dans Standard ni (d'après les revendeurs) dans Express | source : [O] https://www.vmware.com/docs/vmware-vsphere-foundation-feature-comparison ; [T] https://acemq.com/compare/vsphere-standard-vs-vvf-vs-vcf/ | consultée le 10/12/2026 |

**Remarque de dimensionnement (notre calcul).** Avec VVF sur 48 cœurs, le vSAN inclus représente 48 × 0,25 = **12 TiB bruts**. En miroir (2 copies), cela fait environ **6 TiB utiles**, moins que les ~10 Tio du Profil A. Il faudrait donc une option vSAN ou une baie externe.

## 3. Pérennité et dépendance

| Critère | Constat | Source | Date |
|---|---|---|---|
| Évolution des licences depuis Broadcom | Abonnement seul, éditions regroupées ; règles de vente modifiées plusieurs fois (2024 à 2026) | source : [T] https://www.stackscale.com/blog/vmware-licensing-2026/ | consultée le 10/12/2026 |
| Fin de support vSphere 8 | Fin du support général le **11/10/2027** | source : [O] (†) https://knowledge.broadcom.com/external/article/459135 | consultée le 10/12/2026 |
| Standard 8 / Enterprise Plus 8 (EEE) | Vente jusqu'au 31/10/2027 ; support étendu au plus tard jusqu'au 31/10/2028 | source : [O] https://blogs.vmware.com/cloud-foundation/2026/11/04/broadcom-vcf-portfolio-updates/ | consultée le 10/12/2026 |
| ESXi gratuit | 8.0 U3e : sans support, 2 CPU par hôte, 8 vCPU par VM, ni vCenter, ni vMotion, ni HA. Usage visé : maquette et tests | source : [O] https://knowledge.broadcom.com/external/article/399823 | consultée le 10/12/2026 |
| Compatibilité de nos CPU (AMD EPYC 7302P, série 7002) | Version 9 : **« deprecated »** (encore supporté, avec avertissement). Retrait prévu à la version majeure suivante | source : [O] https://knowledge.broadcom.com/external/article/318697/cpu-support-deprecation-and-discontinuat.htm | consultée le 10/12/2026 |
| Compatibilité de nos serveurs Dell | **non vérifié** : relever le modèle exact (iDRAC) et le chercher dans le Broadcom Compatibility Guide | non vérifié | |

## 4. Ce que dit la mini-enquête

| Contact (anonymisé si besoin) | Solution utilisée | Pourquoi | Date |
|---|---|---|---|
| non vérifié (enquête non réalisée, KAN-25) | | | |

## 5. Limites (à garder dans le rapport)

- Pas de test réel : pas de mesure de performance, ni de temps de migration.
- Tarifs issus de tiers, qui vendent parfois des licences ou des migrations : les prix négociés peuvent différer.
- Les règles de Broadcom ont changé en novembre 2026 : **revérifier les sources avant le rendu**.
- (†) Article Broadcom chargé en JavaScript : valeur relevée dans un extrait de moteur de recherche, **page à ouvrir et confirmer à la main**.
- Recherche des sources assistée par une IA : chaque lien doit être rouvert et relu par l'équipe avant d'être cité.
