# XCP-ng : fonctions et architecture (d'après la documentation officielle)

> Documentation de preuve **DOC** pour XCP-ng. Brouillon v0.1 du 2026-12-13. Lu sur les pages officielles citées en bas (dates de lecture par source).
> **Aide IA** : première rédaction assistée par IA à partir de ces pages. Le titulaire relit chaque point sur la page officielle, corrige et **reformule avec ses mots** avant de s'en servir dans le rapport. Rien ici n'est un résultat de test : ce qui n'a pas été trouvé dans la documentation est écrit « non trouvé » ou « à vérifier », jamais deviné.

| Champ | Valeur |
|---|---|
| Titulaire de la solution | Younes |
| Notation croisée (qui note ce document) | Maxime |
| Date / temps passé / technicien | 2026-12-13 / à compléter / Younes |
| Critères alimentés | T1, T2, T3, T4, T5, T6 |
| Tests du protocole liés | P04, P05, P06, P08, P10 |

## 1. Version et support
- **XCP-ng 8.3 LTS** : sortie le 2024-10-07, devenue LTS en juin 2025, support jusqu'au **2028-11-30**. La 8.2 LTS est en fin de vie (support prolongé jusqu'au 2025-09-16). Aucune version « standard » actuellement ; la prochaine annoncée est **XCP-ng 9.0** [S1].
- Une version LTS est en général supportée jusqu'à cinq ans ; la 8.3 fait exception pour laisser place à la 9.0 [S1].

## 2. Architecture
- Un **pool** regroupe des hôtes (un maître de pool). Gestion centralisée : **Xen Orchestra (XO)**, qu'on peut compiler soi-même (« from sources ») ou obtenir en appliance **XOA** [S5]. Contrairement à Proxmox, il y a donc un composant de gestion **en plus** des hôtes (point à comparer à vCenter).
- La page d'accueil de la doc ne donne pas de détail sur le pool ; la page « Hosts and pools » existe (`management/hosts-pools`) mais **n'a pas été lue**.

## 3. Haute disponibilité (équivalent vSphere HA)
- **Prérequis :** configurée au niveau du pool ; **3 hôtes** recommandés (2 possibles avec limites) ; **stockage partagé** d'au moins 4 GiB pour le SR de heartbeat (iSCSI, NFS, XOSTOR ou FC ; **SMB et iSCSI avec CHAP exclus**) ; IP statiques ; interface de gestion en bond recommandée. Les disques de la VM protégée doivent être sur stockage partagé, la VM doit supporter la migration à chaud et ne pas avoir de lecteur DVD local [S2].
- **Détection :** deux canaux, le réseau (UDP sur l'interface de gestion) et le stockage (chaque hôte écrit dans le fichier `ha-statefile`) [S2].
- **Fencing :** perte réseau seul sur 3 hôtes ou plus : l'hôte isolé, minoritaire, redémarre brutalement. Sur **2 hôtes**, c'est l'hôte avec le plus petit UUID qui survit [S2].
- **Niveaux de redémarrage :** *restart* (sans garantie), *best-effort* (une tentative), *disabled* ; ordre de démarrage et timeout (60 s par défaut) réglables [S2].
- **Limites écrites par la doc :** avec 2 hôtes un seul échec est tolérable ; passer l'hôte en **maintenance avant mise à jour**, sinon la HA y voit une panne ; ne jamais redémarrer la toolstack avec la HA active ; la doc insiste sur le fait que la HA demande beaucoup de maintenance [S2].
- ⚠ **Pour P10 :** à 2 hôtes, la règle « plus petit UUID » est un **choix arbitraire de la solution** : à noter dans la fiche, car la VM peut redémarrer du « mauvais » côté.

## 4. Stockage (équivalent vSAN et datastores)
Types lus dans la page Storage [S3] :

| SR | Partagé | Provisionnement | Remarque |
|---|---|---|---|
| Local EXT / LVM | non | fin / épais | |
| NFS | oui | fin | recommandé pour la simplicité |
| iSCSI | oui | épais | multipath possible |
| HBA / Fibre Channel | oui | épais | moins recommandé pour du neuf |
| **XOSTOR** | oui | fin | hyperconvergé |
| ZFS | non | fin | **fourni tel quel** ; 16 Go de RAM minimum |
| Ceph (CephFS, RBD, passerelle iSCSI) | oui | variable | **fourni tel quel ou expérimental** |

- Le format **VHD** apporte snapshots, sauvegardes incrémentielles, clonage rapide et migration de stockage à chaud ; le RAW les perd. Limites : VHD 2040 GiB ; **QCOW2** jusqu'à 16 381 GiB (sauf XOSTOR et SMB) ; chaîne de snapshots longue ralentit le « coalescing » (maximum 30 cité) [S3].
- **XOSTOR** (Vates) : réplication des volumes avec LINSTOR et DRBD ; **minimum 3 hôtes, maximum 7** ; nombre de copies 1, 2 ou 3, **non modifiable après création** ; interface dédiée 10 Gb/s ou plus recommandée pour DRBD ; CBT et transfert NBD déconseillés ; volumes VHD de 2040 GiB maximum [S4].
- ⚠ **Pour notre cluster à 2 hôtes :** XOSTOR demande 3 hôtes minimum, il ne pourra donc pas être testé tel quel chez nous. On le **documente (DOC)**, on ne le mesure pas. Pour P05 : tester un SR NFS partagé.

## 5. Migration à chaud et équilibrage
- Pendant une mise à jour tournante, la migration à chaud n'entraîne que **quelques secondes d'interruption par VM** d'après la doc [S6]. Les prérequis détaillés de la migration à chaud ne sont pas dans les pages lues.
- **Load Balancer de XO (équivalent DRS)** : plugin de XO 5 qui migre à chaud les VM selon la charge CPU et la mémoire libre, vérifie chaque minute sur des métriques lissées. Modes : *Performance*, *Density* (concentre les VM et éteint les hôtes vidés), *Simple* (règles d'affinité seulement). Limites : 2 migrations simultanées par défaut, 30 min entre deux migrations d'une même VM, guest tools requis, suspendu pendant une mise à jour tournante. Le plugin n'est **pas encore dispo dans XO 6** ; la page ne précise pas l'édition requise (gratuite ou payante) [S7].

## 6. Ce que cette doc ne tranche pas
Détails pool/maître, réseau (VLAN, bonds), SR NFS/iSCSI pas à pas, quorum formel : **non lus**. À sourcer pendant P04 à P06 (c'est le travail du titulaire).

## Sources
| # | Page officielle | Lue le |
|---|---|---|
| S1 | https://docs.xcp-ng.org/releases/ | 2026-12-13 |
| S2 | https://docs.xcp-ng.org/management/ha/ | 2026-12-13 |
| S3 | https://docs.xcp-ng.org/storage/ | 2026-12-13 (copie du 2026-12-13) |
| S4 | https://docs.xcp-ng.org/xostor/ | 2026-12-13 (copie du 2026-12-13) |
| S5 | https://docs.xcp-ng.org/ | 2026-12-13 ; https://docs.xcp-ng.org/management/backup/ (XOA / sources) |
| S6 | https://docs.xcp-ng.org/management/updates/ | 2026-12-13 (copie du 2026-12-10) |
| S7 | https://docs.xen-orchestra.com/manage-your-infrastructure/load_balancing | 2026-12-13 (copie du 2026-12-12) |

Les prix et les versions changent : à relire sur la page avant de les mettre dans le rapport. Les pages sont parfois lues dans une copie en cache ; la date indiquée est celle de la copie.
