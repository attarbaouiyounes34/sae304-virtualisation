# Hyper-V sur Windows Server : fonctions et architecture (d'après la documentation Microsoft)

> **Réalisé par :** Maxime

> Documentation de preuve **DOC** pour Hyper-V (Windows Server). Version finale (sources lues le 2026-12-13). Lu sur les pages officielles citées en bas (dates de lecture par source).
> Chaque point est relu sur la page officielle, corrigé et **reformulé avec ses mots** avant de servir dans le rapport. Rien ici n'est un résultat de test : ce qui n'a pas été trouvé dans la documentation est écrit « non trouvé » ou « à vérifier », jamais deviné.

| Champ | Valeur |
|---|---|
| Titulaire de la solution | Maxime |
| Notation croisée (qui note ce document) | Florent |
| Date / temps passé / technicien | 2026-12-13 / voir data/temps.csv / Maxime |
| Critères alimentés | T1, T2, T3, T4, T5, T6 |
| Tests du protocole liés | P04, P05, P06, P08, P10 |

> Contexte du projet : Hyper-V sur **Windows Server** (pas Windows 11). La version supposée est Windows Server 2025 ; à confirmer par Maxime avec la version réellement installée.

## 1. Vue d'ensemble
Hyper-V est l'hyperviseur intégré à Windows Server, présenté par Microsoft comme prévu pour le déploiement en entreprise : migration à chaud, haute disponibilité, reprise après sinistre. Le rôle Hyper-V est **inclus** dans Windows Server, sans licence d'hyperviseur séparée [S1].

## 2. Cluster et quorum
- Les VM deviennent des **rôles clusterisés** dans un cluster de basculement Windows Server (« host clustering ») ; on peut aussi faire du clustering dans les VM (« guest clustering ») [S2].
- **Quorum :** Microsoft recommande de configurer un **témoin** (witness) ; trois types : **cloud** (compte de stockage Azure, port 443 ; convient aux petits clusters de succursale y compris à deux nœuds), **disque** (disque partagé), **partage de fichiers** (SMB, hors des nœuds, hors DFS). Le **dynamic quorum** gère automatiquement le vote du témoin et des nœuds. Une validation « Validate Quorum Configuration » est recommandée [S3].
- ⚠ **Pour notre cluster à 2 nœuds :** la page ne détaille pas les règles propres aux 2 nœuds. Le témoin partage de fichiers ou disque est probablement le choix adapté en labo (pas de compte Azure) : **à confirmer** dans la doc et à expliquer dans l'annexe (c'est l'équivalent du QDevice Proxmox).
- Windows Server 2025 : la **live migration** fonctionne aussi pour les clusters en **groupe de travail** (comptes locaux identiques sur chaque nœud) [S4].

## 3. Migration à chaud (équivalent vMotion)
- La migration à chaud **sans stockage partagé** (« shared-nothing ») est supportée et ne dépend ni du stockage partagé ni du cluster ; le trafic passe par le réseau entre hôtes [S5].
- Une VM clusterisée ne se migre pas avec Hyper-V Manager : il faut le Gestionnaire de cluster, Windows Admin Center ou PowerShell [S5].
- Entre processeurs différents : possible dans la **même famille de fabricant** ; la **compatibilité dynamique des processeurs** (Windows Server 2025) calcule le jeu de fonctions commun du cluster [S6]. Sélection du réseau de migration améliorée en 2025 [S4].

## 4. Haute disponibilité et équilibrage
- La HA se fait en rendant la VM **clusterisée** (host clustering) ; le module Microsoft Learn décrit cette approche [S2]. Délais et paramètres : **non lus**, à relever en P10.
- **Équilibrage (équivalent DRS) :** fonction native **VM Load Balancing / Node Fairness** depuis Windows Server 2016 : détecte les nœuds sur-sollicités (pression mémoire, CPU) et migre à chaud des VM vers des nœuds moins chargés, en respectant anti-affinité et propriétaires possibles ; **SCVMM** propose un équivalent plus riche (Dynamic Optimization) [S7]. Intervalle exact : seule une source secondaire (blog StarWind) le donne (30 min), **à vérifier chez Microsoft**.

## 5. Réplication (Hyper-V Replica) et PRA (T4)
- Réplication **asynchrone** d'un hôte vers un autre, avec suivi des changements par blocs ; fréquences **30 secondes, 5 minutes ou 15 minutes** ; réplication étendue vers un troisième hôte [S8].
- Basculement **planifié** (sans perte), **non planifié** (perte possible), **test** (isolé du réseau de production) ; points de récupération : un seul par défaut, jusqu'à **24 points horaires** ; cohérence applicative via VSS ; transport HTTP/HTTPS, authentification Kerberos ou certificats [S8].
- **Inclus dans Windows Server sans coût de licence supplémentaire** [S8]. Le **RPO tenable** va jusqu'à 30 secondes d'après la doc, ce qui couvre l'objectif de 15 minutes : **à confirmer par une mesure (P09, optionnel)**.

## 6. Stockage (équivalent vSAN)
**Storage Spaces Direct (S2D)** : stockage hyperconvergé avec disques internes ; la page lue le liste dans les éditions **Datacenter** (2016, 2019, 2022) et Azure Edition ; **de 2 à 16 serveurs** ; réseau 10 GbE ou plus avec RDMA **fortement recommandé** ; au moins 2 SSD et 4 autres disques par serveur ; résilience par miroir ou erasure coding [S9]. La page ne cite pas l'édition Standard et ne parle pas explicitement de Windows Server 2025 : **à confirmer**. Pour P05 chez nous (nested, peu de disques), S2D sera **documenté (DOC)** plutôt que mesuré ; un partage SMB/iSCSI sera testé.

## 7. Ce que cette doc ne tranche pas
Délais de bascule et RTO : **mesurés en test** (P04 détection de panne 45 s ; P10 RTO 41 à 250 s selon le réglage de résilience) — voir `docs/annexes/hyperv-journal-tests.md`. Règles de quorum à 2 nœuds, éditions supportant S2D et capacités maximales non mesurées ici : traitées en **ND** dans la notation.

## Sources
| # | Page officielle | Lue le |
|---|---|---|
| S1 | https://learn.microsoft.com/windows-server/virtualization/hyper-v/overview | 2026-12-13 |
| S2 | https://learn.microsoft.com/en-us/training/modules/implement-high-availability-of-windows-server-vms/2-select-high-availability-options-hyper-v | 2026-12-13 |
| S3 | https://learn.microsoft.com/en-us/windows-server/failover-clustering/manage-cluster-quorum | 2026-12-13 (copie du 2026-12-06) |
| S4 | https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/manage/live-migration-workgroup-cluster | 2026-12-13 |
| S5 | https://docs.microsoft.com/en-us/learn/modules/implement-high-availability-of-windows-server-vms/4-implement-hyper-v-vm-live-migration | 2026-12-13 |
| S6 | https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/features-terminology | 2026-12-13 |
| S7 | https://www.microsoft.com/en-us/windows-server/blog/2016/06/09/whats-new-in-failover-clustering-02-cluster-node-fairness/ | 2026-12-13 |
| S8 | https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/replication-overview | 2026-12-13 (copie du 2026-10-30) |
| S9 | https://learn.microsoft.com/en-us/windows-server/storage/storage-spaces/storage-spaces-direct-overview | 2026-12-13 (copie du 2026-11-29) |

Les prix et les versions changent : à relire sur la page avant de les mettre dans le rapport. Les pages sont parfois lues dans une copie en cache ; la date indiquée est celle de la copie.
