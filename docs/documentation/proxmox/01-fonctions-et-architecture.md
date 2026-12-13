# Proxmox VE : fonctions et architecture (d'après la documentation officielle)

> Documentation de preuve **DOC** pour Proxmox VE. Brouillon v0.1 du 2026-12-13. Lu sur les pages officielles citées en bas (dates de lecture par source).
> **Aide IA** : première rédaction assistée par IA à partir de ces pages. Le titulaire relit chaque point sur la page officielle, corrige et **reformule avec ses mots** avant de s'en servir dans le rapport. Rien ici n'est un résultat de test : ce qui n'a pas été trouvé dans la documentation est écrit « non trouvé » ou « à vérifier », jamais deviné.

| Champ | Valeur |
|---|---|
| Titulaire de la solution | Florent |
| Notation croisée (qui note ce document) | Younes |
| Date / temps passé / technicien | 2026-12-13 / à compléter / Florent |
| Critères alimentés | T1, T2, T3, T4, T5, T6 |
| Tests du protocole liés | P04, P05, P06, P08, P10 |

## 1. Version lue
La page Roadmap annonce **Proxmox VE 9.3** (sortie indiquée le 2026-11-25), basée sur Debian « Trixie », noyau 7.0 par défaut, QEMU 11.1, ZFS 2.4, Ceph « Tentacle » 20.2.5 [S6]. La date exacte de publication n'est pas donnée par la page elle-même : **à revérifier**. Notre socle et nos tests tournent peut-être sur une autre version : écrire la version réellement installée dans chaque annexe.

## 2. Cluster et quorum
- Le cluster repose sur **Corosync** ; la configuration est partagée par **pmxcfs**, un système de fichiers en base SQLite monté sur `/etc/pve`, copié en mémoire (limite actuelle 128 MiB). Sans quorum il passe **en lecture seule** [S1, S2].
- Exigences : latence **inférieure à 5 ms** entre nœuds, ports UDP 5405 à 5412 pour Corosync, SSH entre nœuds, heure synchronisée, carte réseau dédiée recommandée (1 Gbit suffit). Pas de limite de nœuds explicite ; la page cite des clusters de plus de 50 nœuds (donnée de 2021) [S2].
- Chaque nœud a une voix ; un changement d'état demande la majorité. **Cluster à 2 nœuds** : un **QDevice** (démon `corosync-qnetd` sur un serveur externe, port TCP 5403) apporte la voix manquante. Installation : `pvecm qdevice setup <IP>` puis `pvecm status` pour vérifier ; il faut retirer le QDevice avant d'ajouter ou de retirer un nœud [S2]. *C'est exactement le point du ticket KAN-13.*

## 3. Haute disponibilité (équivalent vSphere HA)
- **Prérequis :** au moins **3 nœuds** pour un quorum fiable, stockage partagé pour les VM, watchdog matériel optionnel (repli sur le module logiciel `softdog`) [S3].
- **Fencing :** par auto-fencing avec watchdog ; un nœud qui perd le quorum redémarre au bout de 60 s s'il porte des services actifs [S3].
- **Règles :** depuis la 9.0 les groupes HA sont remplacés par des règles d'affinité de nœud (positives ou négatives, strictes ou non) et d'affinité de ressources [S3]. La 9.3 ajoute des règles négatives et un mode maintenance HA dans l'interface [S6].
- **Panne :** après fencing, le service est relancé d'abord sur le même nœud (`max_restart` = 1) puis relocalisé (`max_relocate` = 1) ; si tout échoue, état `error` et intervention manuelle [S3].
- ⚠ **Question pour P10 :** la page dit 3 nœuds minimum, alors que nous aurons **2 nœuds + QDevice**. Elle ne dit pas si le QDevice remplace le troisième nœud pour le HA. **À tester et à écrire dans la fiche P10**, sans conclure avant.

## 4. Migration à chaud (équivalent vMotion)
- Les CPU des nœuds doivent être du même fabricant (le reste n'est pas garanti). Le mode « secure » chiffre le flux ; « insecure » est plus rapide mais expose la RAM de la VM. Un réseau de migration dédié se définit dans `datacenter.cfg`. La migration de stockage utilise toujours un canal sécurisé [S2].
- Avec stockage partagé, la migration à chaud ne copie pas les disques ; sans stockage partagé, il faut déplacer le disque en même temps (à mesurer en P06) [S4].

## 5. Stockage (équivalent vSAN et datastores)
Types lus dans la page Storage [S4] :

| Type | Partagé | Snapshots |
|---|---|---|
| ZFS local, Directory, LVM-thin, BTRFS (preview) | non | oui (selon type) |
| NFS, CIFS | oui | oui (qcow2) |
| iSCSI, NVMe-oF, FC/SAS | oui (LVM par-dessus) | oui (chaînes de volumes depuis PVE 9 sur LVM) |
| Ceph/RBD, ZFS over iSCSI | oui | oui |
| CephFS | oui | non applicable |

- **Réplication de stockage (ZFS uniquement) :** asynchrone, basée sur des snapshots ZFS (deltas après la copie initiale), intervalle de **1 minute à 1 semaine**, **15 minutes par défaut**. Un job en erreur réessaie toutes les 30 minutes. Si le nœud source ne revient pas, la reprise est **manuelle** (vérifier le quorum, déplacer la configuration de la VM). Compatible HA avec risque de perte de données [S5].
- La page Storage ne parle pas de la réplication : le lien Storage ↔ réplication vient de S5.
- Pour le critère T4 : le **RPO tenable** correspond au plus à l'intervalle choisi (la page ne donne pas de RPO officiel). L'objectif du Profil A (15 min) correspond à la valeur par défaut, **à confirmer par une mesure (P09, optionnel)**.

## 6. Équilibrage de charge (équivalent DRS)
La page Roadmap indique que l'équilibrage de charge tient compte de la mémoire hôte utilisée par les VM (9.3) [S6]. Le fonctionnement détaillé (déclenchement automatique ou recommandation) n'est **pas** dans les pages lues : **non trouvé, à vérifier**.

## 7. Réseau
SDN : zones, VRF pour zones simples avec routes statiques, interfaces et pairs WireGuard visibles (9.3) ; pare-feu basé sur nftables sorti de la préversion mais **optionnel** (iptables reste le défaut) [S6]. Le VLAN-aware bridge du socle (KAN-12) n'est pas décrit dans les pages lues.

## 8. Ce que cette doc ne dit pas (à ne pas affirmer)
- Qualité réelle du HA à 2 nœuds + QDevice, durées de bascule, performances nested : **à mesurer**.
- Ordonnanceur de charge : fonctionnement exact non trouvé.
- Capacités maximales d'une VM : non lues.

## Sources
| # | Page officielle | Lue le |
|---|---|---|
| S1 | https://pve.proxmox.com/wiki/Proxmox_Cluster_File_System_(pmxcfs) | 2026-12-13 |
| S2 | https://pve.proxmox.com/wiki/Cluster_Manager | 2026-12-13 (copie du 2026-10-27) |
| S3 | https://pve.proxmox.com/wiki/High_Availability | 2026-12-13 |
| S4 | https://pve.proxmox.com/wiki/Storage | 2026-12-13 |
| S5 | https://pve.proxmox.com/wiki/Storage_Replication | 2026-12-13 (copie du 2026-10-26) |
| S6 | https://pve.proxmox.com/wiki/Roadmap | 2026-12-13 (copie du 2026-12-12) |

Les prix et les versions changent : à relire sur la page avant de les mettre dans le rapport. Les pages sont parfois lues dans une copie en cache ; la date indiquée est celle de la copie.
