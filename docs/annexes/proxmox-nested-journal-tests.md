# Journal de tests : Proxmox VE (nested)

> **Réalisé par :** Florent

> Un bloc par test (`docs/methodologie/03-protocole-test.md`). Technicien : **Florent** (florentyoussef-crypto). Branche : `florent/esxi-stockage`. Ticket parapluie : KAN-50.
> **Sélection v0.4 (2026-12-13)** : seuls les 9 tests M sont à faire (P01, P02, P03, P04, P05, P06, P08, P10, P12). Les autres fiches restent « retiré (optionnel) ».
> Mesures chiffrées aussi dans `data/resultats-tests.csv`. **Pas de secret** dans les sorties collées. Test non fait = « non réalisé » (critère en ND), jamais une valeur inventée.
> Mesures relevées par le technicien sur le banc ; texte relu et reformulé.

## Environnement commun à tous les tests

- **Socle** : Dell `host2`, Proxmox VE 9.2.2 (cluster `g8cluster` avec host1 et g8), AMD EPYC 7302P, 125 Go RAM, pool ZFS `tank`.
- **Nested** : `pve1` (VM 201) et `pve2` (VM 202), Proxmox VE 9.3, cluster `sae-nested`.
- **Réseaux** : VLAN 30 gestion 192.168.30.0/24 (passerelle .253, avec accès Internet), VLAN 100 cluster/migration 10.10.10.0/24, VLAN 200 stockage 10.10.20.0/24. pve1 = .11, pve2 = .12 sur chaque VLAN.
- **nas-obs** (VM 400 sur host2, Debian 13, 192.168.30.30) : serveur NFS commun (KAN-58), arbitre QDevice et observateur `ping -i 0.2 -D`.
- **VM-L** : VMID 100, Debian 13 cloud, 2 vCPU / 2 Go / 20 Go, 192.168.30.21, qemu-guest-agent actif.
- **VM-W** : pas encore créée au 14/12 (pas d'ISO Windows Server sur host2) ; prévue le 15/12 pour P02 et P08.
- **Réserve nested** : toutes les durées sont mesurées dans des VM imbriquées ; elles servent à comparer les fonctions, pas les performances.


**Incidents du banc (captures) :**

![](../images/proxmox-nested/INC-01-console-login-refuse.png)
![](../images/proxmox-nested/INC-02-dns-bloque.png)
![](../images/proxmox-nested/INC-03-dns-retabli.png)
![](../images/proxmox-nested/INC-04-vm-201-24go-32vcpu.png)
## Suivi

| Test | Intitulé | Critère | Prio | Nested | Jira | Statut | Date | Durée (h) |
|---|---|---|---|---|---|---|---|---|
| P01 | Installation de l'hyperviseur | E1 | M | ✓ | KAN-48 | fait | 2026-12-09 | ~5 h |
| P02 | Création de VM-L et VM-W + 5 tâches courantes chronométrées | E2 | M | ✓ | KAN-74 | VM-L fait ; VM-W prévue le 15/12 | 2026-12-10 / 14 | ~2,5 h |
| P03 | Réseau : VLAN, trunk, isolation | T6 | M | ⚠ | KAN-68 | fait | 2026-12-14 | 0,2 |
| P04 | Cluster/pool de 2 hôtes | T3, T1 | M | ✓ | KAN-49 | fait | 2026-12-09 / 14 | ~1,5 h |
| P05 | Stockage partagé + option répliquée/hyperconvergée | T3 | M | ✓ fonctions / ✗ performances | KAN-49, KAN-51, KAN-58 | fait | 2026-12-14 | ~1,5 h |
| P06 | Migration à chaud (avec et sans stockage partagé) | T2 | M | ⚠ | KAN-75 | fait | 2026-12-10 / 14 | ~1 h |
| P07 | Snapshots | T5 | S | ✓ | à créer | retiré (optionnel) |  |  |
| P08 | Sauvegarde et restauration complète | T5 | M | ✓ fonctions / ✗ débits | KAN-68 | VM-L fait ; VM-W prévue le 15/12 | 2026-12-14 | ~0,5 h |
| P09 | Réplication asynchrone et RPO réel | T4 | S | ✓ | à créer | retiré (optionnel) |  |  |
| P10 | Panne simulée d'un hôte + HA | T1 | M | ⚠ | KAN-75 | fait | 2026-12-14 | ~1,5 h |
| P11 | PRA : reprise sur « site de repli » simulé | T4 | S | ⚠ | à créer | retiré (optionnel) |  |  |
| P12 | Import d'une VM depuis vSphere/OVF | T7, F2 | M | ✓ | KAN-69 | repris par Younes (ND au 14/12) | 2026-12-14 |  |
| P13 | Export et import croisé vers une autre solution | G1 | S | ✓ | à créer | retiré (optionnel) |  |  |
| P14 | Sécurité : 2FA, RBAC, audit, chiffrement, ports exposés | S1 à S3 | S | ✓ | à créer | retiré (optionnel) |  |  |
| P15 | Supervision et alertes | E3 | C | ✓ | à créer | retiré (optionnel) |  |  |
| P16 | API / automatisation | E4 | C | ✓ | à créer | retiré (optionnel) |  |  |
| P17 | Mise à jour d'un hôte sans arrêt des VM | E5 | S | ✓ | à créer | retiré (optionnel) |  |  |
| P18 | Indicateurs de performance (non classant) | aucun | C | ✗ en valeur absolue | à créer | retiré (optionnel) |  |  |

---

### P01 : Installation de l'hyperviseur
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / 2026-12-09 / ~5 h (dont réinstallation des 2 nœuds) |
| Tâche Jira | KAN-48 |
| Critère alimenté | E1 |
| Version / environnement | Proxmox VE 9.3 (ISO `proxmox-ve_9.3-1.iso`), version installée `pve-manager/9.3.1/4cbab754a7da645d`, noyau 7.0.14-30-pve, dans 2 VM du socle host2 (PVE 9.2.2) |
| Priorité | M ; Nested : ✓ |

**Préparation :** ISO déposée sur host2, deux VM-hôtes créées (201 pve1, 202 pve2) avec la virtualisation imbriquée (CPU `host`), une carte sur `vmbr1` en trunk pour porter les VLAN 30, 100 et 200.
**Action / commande (avec le pourquoi) :**
```
# Vérifier l'intégrité de l'ISO avant installation (P01-01)
sha256sum /var/lib/vz/template/iso/proxmox-ve_9.3-1.iso
# Après installation : version exacte installée (P01-03)
ssh root@192.168.30.11 pveversion
```
**Résultat attendu :** hyperviseur installé, interface web accessible.
**Résultat obtenu :** empreinte SHA-256 de l'ISO `cc4fc97b9ac3a5712ad5b665195753571923a18e11f5c2ebb113fdc29a50bd36`, identique à celle publiée par Proxmox (enterprise.proxmox.com/iso). pve1 et pve2 installés et joignables en SSH et en web sur le VLAN 30.
**Mesures :** durée d'installation : ~5 h (dont réinstallation des 2 nœuds) pour les 2 nœuds (1 essai par nœud)
**Preuves :** `P01-01-somme-controle.png`, `P01-02-ecran-final.png`, `P01-03-version.png`, puis les captures d'installation `P01-04` à `P01-13`.
**Écart avec le protocole / réserves (nested) :** installation dans des VM et non sur du matériel nu.
**Problèmes et résolution :** touche morte `^` dans la console noVNC qui a faussé le mot de passe root : réinstallation, puis travail en SSH depuis host2. Case « Automatically reboot » laissée cochée : la VM redémarrait sur l'ISO, corrigé avec `qm set <id> --boot order='scsi0;ide2'`.
**Note proposée (critère) :** 4/5 (proposé, à valider) ; **relecteur :** à valider

### P02 : Création de VM-L et VM-W + 5 tâches courantes chronométrées
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / 2026-12-10 (VM-L) et 2026-12-14 (5 tâches) / ~2,5 h |
| Tâche Jira | KAN-74 |
| Critère alimenté | E2 |
| Version / environnement | Proxmox VE 9.3.1 nested ; VM-L = VMID 100 ; tâches sur une VM de test 300 (nœud pve2, disque sur `nfs-commun`) |
| Priorité | M ; Nested : ✓ |

**Préparation :** VM-L créée à partir de l'image cloud Debian 13 avec cloud-init (IP fixe 192.168.30.21, clé SSH, aucun mot de passe dans les captures). Agent invité installé et actif.
**Action / commande (avec le pourquoi) :**
```
# Outils invités : l'agent répond (sert au gel du disque pendant les sauvegardes)
qm agent 100 ping && echo AGENT-OK
# Les 5 tâches, chronométrées avec time, sur une VM de test 300 (supprimée ensuite)
time (qm create 300 --name vm-p02 --memory 2048 --cores 2 --scsihw virtio-scsi-single \
      --scsi0 nfs-commun:20 --net0 virtio=BC:24:11:AA:03:00,bridge=vmbr2,tag=30 --ostype l26 && qm start 300)  # (a)
time qm set 300 --scsi1 nfs-commun:10                                                    # (b)
time qm set 300 --net0 virtio=BC:24:11:AA:03:00,bridge=vmbr2,tag=200                     # (c)
time qm reset 300                                                                        # (d)
time qm clone 300 301 --name vm-p02-clone --full                                         # (e)
```
**Résultat attendu :** VM-L et VM-W créées avec leurs outils invités ; 5 tâches courantes chronométrées.
**Résultat obtenu :** VM-L créée (2 vCPU, 2 Go, 20 Go), agent invité actif (`AGENT-OK`). Les 5 tâches réussissent du premier coup, sans erreur :

| Tâche | Commande | Durée | Erreurs |
|---|---|---|---|
| (a) créer une VM et la démarrer | `qm create` + `qm start` | 2,6 s | 0 |
| (b) ajouter un disque de 10 Go | `qm set --scsi1` | 1,0 s | 0 |
| (c) changer le VLAN (30 → 200), à chaud | `qm set --net0 ...tag=200` | 0,9 s | 0 |
| (d) redémarrer | `qm reset` | 0,8 s | 0 |
| (e) cloner (clone complet 20 + 10 Go) | `qm clone --full` | 4,2 s | 0 |

**Mesures :** voir le tableau (1 essai, durées d'exécution des commandes). VM-W : ND.
**Preuves :** `P02-01-vm-l-creee.png`, `P02-03-outils-invites.png`, `P02-04-grille-chrono.png` ; `P02-02-vm-w-creee.png` : ND
**Écart avec le protocole / réserves (nested) :**
- Tâches faites **en ligne de commande** et non dans l'interface web : depuis le poste de la salle, l'interface du cluster nested n'est joignable que par un tunnel SSH via host2, et les sessions web de host2 et du nested entraient en conflit (même adresse, cookies partagés). Le nombre de clics n'est donc pas mesuré. Les durées mesurent l'exécution des commandes, pas le temps d'un humain dans l'interface.
- (a) : VM créée vide (sans installation d'OS depuis une ISO).
- (d) : la console n'a pas été ouverte ; redémarrage par `qm reset`.
- Pas de second technicien disponible pour refaire les 5 tâches.
- VM-W : pas d'ISO Windows Server sur host2 le 14/12 ; prévue le 15/12 (ISO à récupérer auprès de Maxime).

**Problèmes et résolution :** lors d'un premier passage, le changement de VLAN sans préciser l'adresse MAC a été mis en attente (nouvelle carte réseau). En gardant la même MAC, il s'applique à chaud, comme au P03. Mot de passe root de l'interface propre à chaque nœud (PAM local) : à connaître pour pve1 et pour pve2.
**Note proposée (critère) :** 4/5 (proposé, à valider) ; **relecteur :** à valider


**Captures :**

![](../images/proxmox-nested/P02-01-vm-l-creee.png)
![](../images/proxmox-nested/P02-02-vm-w-creee.png)
![](../images/proxmox-nested/P02-03-outils-invites-vm-w.png)
![](../images/proxmox-nested/P02-03-outils-invites.png)
![](../images/proxmox-nested/P02-04-grille-chrono.png)
![](../images/proxmox-nested/P02-05-image-debian.png)
![](../images/proxmox-nested/P02-06-import-disque.png)
![](../images/proxmox-nested/P02-07-vm-l-ping.png)
![](../images/proxmox-nested/P02-08-vm-w-iso-telechargees.png)
![](../images/proxmox-nested/P02-09-vm-w-creation.png)
![](../images/proxmox-nested/P02-10-vm-w-installation-langue.png)
![](../images/proxmox-nested/P02-11-vm-w-pilote-vioscsi.png)
![](../images/proxmox-nested/P02-12-vm-w-disque-visible.png)
![](../images/proxmox-nested/P02-13-vm-w-reseau-ping.png)
### P03 : Réseau : VLAN, trunk, isolation
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / 2026-12-14 / environ 10 min de configuration (11:20 à 11:30) |
| Tâche Jira | KAN-68 |
| Critère alimenté | T6 |
| Version / environnement | Proxmox VE 9.3.1 nested ; trunk VLAN 30 + 200 fourni par le socle host2 à pve2 |
| Priorité | M ; Nested : ⚠ |

**Préparation :** au départ, chaque VLAN arrivait dans les nœuds nested par une carte séparée, marquée par le socle (nic0 = VLAN 30, nic1 = VLAN 100, nic2 = VLAN 200). Pour tester le marquage VLAN **par Proxmox lui-même**, la carte nic2 de pve2 est passée en trunk (VLAN 30 et 200) côté socle, et un pont « VLAN aware » est créé dans pve2. Le VLAN 200 était libre (Ceph écarté).
**Action / commande (avec le pourquoi) :**
```
# Socle host2 : la carte net2 de pve2 devient un trunk (VLAN 30 et 200), appliqué à chaud
qm set 202 --net2 virtio=BC:24:11:44:48:E9,bridge=vmbr1,trunks="30;200"
# pve2 : pont VLAN aware sur nic2 + adresse du nœud dans le VLAN 200 (/etc/network/interfaces)
auto vmbr2
iface vmbr2 inet manual
        bridge-ports nic2
        bridge-vlan-aware yes
        bridge-vids 2-4094
auto vmbr2.200
iface vmbr2.200 inet static
        address 10.10.20.12/24
ifreload -a
# Même VLAN : VM 101 (192.168.30.22) placée sur vmbr2 avec tag 30, comme VM-L et nas-obs
qm set 101 --net0 virtio=BC:24:11:7C:E4:31,bridge=vmbr2,tag=30
ssh debian@192.168.30.21 "ping -c 4 192.168.30.22; ping -c 2 192.168.30.30"
# VLAN différent : même VM, même IP, seul le tag change
qm set 101 --net0 virtio=BC:24:11:7C:E4:31,bridge=vmbr2,tag=200
ssh debian@192.168.30.21 "ping -c 4 -W 1 192.168.30.22"
```
**Résultat attendu :** le même VLAN communique, deux VLAN différents sont isolés.
**Résultat obtenu :**
- Trunk et pont `vmbr2` opérationnels : pve2 joint pve1 sur le VLAN 200 via `vmbr2.200` (0 % de perte).
- Même VLAN (tag 30) : VM-L → VM 101 : 4/4 réponses ; VM-L → nas-obs : 2/2 réponses.
- VLAN différent (tag 200) : VM-L → VM 101 : **0/4, 100 % de perte** → isolation confirmée.
- Le changement de VLAN d'une VM se fait à chaud, sans redémarrage de la VM.
- VM 101 remise ensuite sur `vmbr0`.

**Mesures :** configuration ≈ 10 min ; ligne de commande utilisée (le pont VLAN aware et le tag peuvent aussi se régler dans l'interface web : Nœud > Réseau, et VM > Matériel > Carte réseau).
**Preuves :** `P03-01-config-reseau.png`, `P03-02-ping-ok.png`, `P03-03-ping-isole.png`
**Écart avec le protocole / réserves (nested) :** le protocole cite le VLAN 20 ; mon VLAN de travail est le 30 (plan du groupe). Le trunk est autorisé côté socle (host2), conformément à la réserve nested. Seul pve2 a été passé en trunk ; pve1 garde une carte par VLAN.
**Problèmes et résolution :** une commande lancée depuis pve2 au lieu de host2 a échoué (`Permission denied`, la clé SSH de VM-L est celle de host2) ; relancée depuis host2.
**Note proposée (critère) :** 4/5 (proposé, à valider) ; **relecteur :** à valider


**Captures :**

![](../images/proxmox-nested/P03-01-config-reseau.png)
![](../images/proxmox-nested/P03-02-ping-ok.png)
![](../images/proxmox-nested/P03-03-ping-isole.png)
![](../images/proxmox-nested/P03-04-trunk-socle.png)
### P04 : Cluster/pool de 2 hôtes
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / 2026-12-09 (cluster) et 2026-12-14 (QDevice) / ~1,5 h |
| Tâche Jira | KAN-49 |
| Critère alimenté | T3, T1 |
| Version / environnement | Proxmox VE 9.3 nested, cluster `sae-nested`, Corosync sur VLAN 100 |
| Priorité | M ; Nested : ✓ |

**Préparation :** les deux nœuds se joignent sur les VLAN 30 et 100. Le 14/12, la VM nas-obs sert d'arbitre externe : avec seulement 2 nœuds, la perte d'un nœud ferait perdre le quorum, donc toute HA serait impossible.
**Action / commande (avec le pourquoi) :**
```
# Sur pve1 : créer le cluster, Corosync sur le VLAN 100
pvecm create sae-nested --link0 10.10.10.11
# Sur pve2 : rejoindre (par l'IP de gestion, le nom ne se vérifiait pas via 10.10.10.11)
pvecm add 192.168.30.11 --link0 10.10.10.12
# 14/12 : 3e vote avec un QDevice hébergé sur nas-obs (corosync-qnetd)
pvecm qdevice setup 192.168.30.30
pvecm status
```
**Résultat attendu :** cluster de 2 hôtes opérationnel et gérable depuis une seule interface.
**Résultat obtenu :** cluster `sae-nested` à 2 nœuds, puis QDevice actif : `Expected votes: 3`, `Total votes: 3`, `Quorum: 2`, `Flags: Quorate Qdevice`. Migration forcée sur le VLAN 100 (`migration: secure,network=10.10.10.0/24` dans `datacenter.cfg`).
**Mesures :** non chronométré (configuration réalisée une seule fois)
**Preuves :** `P04-01-etat-cluster.png`, `P04-02-deux-noeuds.png`, `P04-03-quorum.png`
**Écart avec le protocole / réserves (nested) :** pas de 3e nœud Proxmox. Il est remplacé par un QDevice (vote seul, aucune VM hébergée), solution prévue par Proxmox pour les clusters à 2 nœuds.
**Problèmes et résolution :** `pvecm add` via 10.10.10.11 échouait (vérification du nom d'hôte), résolu en passant par l'IP de gestion avec `--link0` sur le VLAN 100.
**Note proposée (critère) :** 4/5 (proposé, à valider) ; **relecteur :** à valider


**Captures :**

![](../images/proxmox-nested/P04-01-etat-cluster.png)
![](../images/proxmox-nested/P04-02-deux-noeuds.png)
![](../images/proxmox-nested/P04-03-quorum.png)
![](../images/proxmox-nested/P04-04-creation-cluster.png)
![](../images/proxmox-nested/P04-05-erreur-certificat.png)
![](../images/proxmox-nested/P04-06-etat-cluster-qdevice.png)
### P05 : Stockage partagé + option répliquée/hyperconvergée
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / 2026-12-14 / ~1,5 h |
| Tâche Jira | KAN-49, KAN-51, KAN-58 |
| Critère alimenté | T3 |
| Version / environnement | Proxmox VE 9.3 nested ; NFS v4.2 sur nas-obs (Debian 13) ; ZFS local `zrepl` (disque de 100 Go sur chaque nœud) |
| Priorité | M ; Nested : ✓ fonctions / ✗ performances |

**Préparation :** nas-obs (VM 400 sur host2) avec un disque de données de 200 Go monté sur `/srv/nfs`. Exports `/srv/nfs/proxmox`, `/srv/nfs/xcpng` et `/srv/nfs/sources` (cible commune du groupe, KAN-58). Pour l'option répliquée : pool ZFS `zrepl` sur chaque nœud (Ceph écarté à 2 nœuds, voir `docs/stockage/comparatif-stockage.md`).
**Action / commande (avec le pourquoi) :**
```
# Stockage partagé NFS vu par les deux nœuds
pvesm add nfs nfs-commun --server 192.168.30.30 --export /srv/nfs/proxmox \
  --content images,backup,iso --options vers=4.2
pvesm status
# Déplacer à chaud le disque de VM-L sur le NFS
qm disk move 100 scsi0 nfs-commun --format qcow2 --delete 1
# Option répliquée : réplication ZFS de VM 101 de pve2 vers pve1 toutes les 5 min
pvesr create-local-job 101-0 pve1 --schedule '*/5'
pvesr run --id 101-0 --verbose
```
**Résultat attendu :** stockage partagé accessible par les 2 hôtes ; option répliquée fonctionnelle.
**Résultat obtenu :** `nfs-commun` actif sur pve1 et pve2. Disque de VM-L déplacé à chaud sur le NFS en 9,4 s sans arrêt de la VM. Réplication ZFS 101-0 opérationnelle (première synchro complète, puis incrémentales).
**Mesures :**
- Mise en service de nas-obs jusqu'au NFS prêt : environ 4 min (08:58 à 09:02)
- Déplacement à chaud du disque VM-L vers NFS : 9,4 s (1 essai)
- Réplication ZFS : essai 1 = 5,9 s (complète) / essai 2 = 3,1 s / essai 3 = 4,1 s ; médiane 4,1 s
- `dd` 1 Gio dans VM-L sur NFS : écriture 0,71 s, lecture 0,16 s (caches, **non classant**)

**Preuves :** `P05-01-stockage-partage.png`, `P05-02-vm-sur-stockage.png`, `P05-03-option-repliquee.png`, `P05-04-lecture-ecriture.png`
**Écart avec le protocole / réserves (nested) :** le serveur NFS est une VM sur le même Dell : pas de redondance du stockage, débits sans valeur. L'essai 2 de réplication a pu coïncider avec un passage automatique (planifié toutes les 5 min). Hyper-V ne peut pas utiliser cette cible NFS (il faudrait SMB ou iSCSI) : point ouvert avec Maxime.
**Problèmes et résolution :** aucun blocage majeur (détail dans le journal d'exécution).
**Note proposée (critère) :** 3/5 (proposé, à valider) ; **relecteur :** à valider


**Captures :**

![](../images/proxmox-nested/P05-01-stockage-partage.png)
![](../images/proxmox-nested/P05-02-vm-sur-stockage.png)
![](../images/proxmox-nested/P05-03-option-repliquee.png)
![](../images/proxmox-nested/P05-04-lecture-ecriture.png)
![](../images/proxmox-nested/P05-05-nas-obs-nfs-qnetd.png)
![](../images/proxmox-nested/P05-06-pools-zrepl.png)
![](../images/proxmox-nested/P05-07-creation-replication.png)
![](../images/proxmox-nested/P05-08-creation-nas-obs.png)
### P06 : Migration à chaud (avec et sans stockage partagé)
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / 2026-12-10 (sans) et 2026-12-14 (avec) / ~1 h |
| Tâche Jira | KAN-75 |
| Critère alimenté | T2 |
| Version / environnement | Proxmox VE 9.3 nested, migration sur VLAN 100, VM-L 2 Go RAM |
| Priorité | M ; Nested : ⚠ |

**Préparation :** observateur sur nas-obs, sur le même VLAN que VM-L : `ping -i 0.2 -D 192.168.30.21 | tee /tmp/P06-essaiN.log`. Une migration à la fois, le ping est arrêté entre deux essais.
**Action / commande (avec le pourquoi) :**
```
# Avec stockage partagé (disque sur nfs-commun) : seule la RAM est copiée
qm migrate 100 pve1 --online
# Sans stockage partagé (10/12, disque local) : RAM + disque copiés
qm migrate 100 pve2 --online --with-local-disks
```
**Résultat attendu :** VM déplacée sans arrêt de service perceptible.
**Résultat obtenu :** les 6 migrations réussissent sans redémarrage de VM-L.

| Essai (14/12, avec NFS) | Sens | Durée totale | RAM copiée | Arrêt QEMU | Paquets perdus | Coupure max |
|---|---|---|---|---|---|---|
| 1 | pve2 → pve1 | 10,4 s | 606 Mo | 38 ms | 0 | 0,21 s |
| 2 | pve1 → pve2 | 9,2 s | 607 Mo | 54 ms | 0 | 0,21 s |
| 3 | pve2 → pve1 | 11,3 s | 606 Mo | 43 ms | 5 | 1,22 s |
| **Médiane** | | **10,4 s** | | **43 ms** | **0** | **0,21 s** |

**Mesures :** sans stockage partagé (10/12, voir compte rendu P06) : 45,8 s, 16 paquets perdus, coupure 3,53 s.
**Preuves :** `P06-01-tache-migration.png`, `P06-02-ping-pendant.png`, `P06-03-ping-sans-stockage.png`
**Écart avec le protocole / réserves (nested) :** une coupure de 0,21 s correspond à un seul intervalle de ping (0,2 s) : aucune perte visible. L'essai 3 (5 paquets, 1,22 s) est isolé, sans cause identifiée. Sans stockage partagé, la VM est mise en pause pendant la fin de la copie du disque, d'où environ 3,5 s de coupure (comportement confirmé par l'équipe Proxmox sur son forum).
**Problèmes et résolution :** `local-lvm` trop petit pour la migration avec disques locaux : disque système de pve agrandi de 40 Go puis `pvresize` et `lvextend`.
**Note proposée (critère) :** 4/5 (proposé, à valider) ; **relecteur :** à valider


**Captures :**

![](../images/proxmox-nested/P06-01-tache-migration-essai2.png)
![](../images/proxmox-nested/P06-01-tache-migration-essai3.png)
![](../images/proxmox-nested/P06-01-tache-migration-nfs-essai1.png)
![](../images/proxmox-nested/P06-01-tache-migration-nfs-essai2.png)
![](../images/proxmox-nested/P06-01-tache-migration-nfs-essai3.png)
![](../images/proxmox-nested/P06-01-tache-migration.png)
![](../images/proxmox-nested/P06-02-ping-pendant-essai2.png)
![](../images/proxmox-nested/P06-02-ping-pendant-essai3.png)
![](../images/proxmox-nested/P06-02-ping-pendant.png)
![](../images/proxmox-nested/P06-03-ping-sans-stockage-essai2.png)
![](../images/proxmox-nested/P06-03-ping-sans-stockage-essai3.png)
![](../images/proxmox-nested/P06-03-ping-sans-stockage.png)
![](../images/proxmox-nested/P06-04-reseau-migration.png)
![](../images/proxmox-nested/P06-05-echec-place.png)
![](../images/proxmox-nested/P06-06-stockage-agrandi.png)
### P07 : Snapshots
| Champ | Valeur |
|---|---|
| Technicien / date / durée | - / non réalisé (optionnel) |
| Tâche Jira | à créer |
| Critère alimenté | T5 |
| Version / environnement | - (optionnel, non réalisé) |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
Test optionnel non réalisé (voir sélection v0.4).
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P07-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

### P08 : Sauvegarde et restauration complète
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / 2026-12-14 / ~0,5 h |
| Tâche Jira | KAN-68 |
| Critère alimenté | T5 |
| Version / environnement | Proxmox VE 9.3 nested, `vzdump` vers `nfs-commun`, compression zstd |
| Priorité | M ; Nested : ✓ fonctions / ✗ débits |

**Préparation :** fichiers témoins créés dans VM-L, avec leur empreinte SHA-256 relevée avant la sauvegarde (`temoin.txt` : `bd6acf12...c725c3`, `temoin.bin` : `1fecfb4e...3ec4cc3`).
**Action / commande (avec le pourquoi) :**
```
# Sauvegarde à chaud ; l'agent invité gèle le système de fichiers (fs-freeze/thaw)
vzdump 100 --storage nfs-commun --mode snapshot --compress zstd
# Restauration sur l'autre nœud sous un nouvel ID, pour ne pas écraser l'original
qmrestore /mnt/pve/nfs-commun/dump/vzdump-qemu-100-<date>.vma.zst 101 --storage zrepl
# Contrôle dans la VM restaurée
sha256sum temoin.txt temoin.bin
```
**Résultat attendu :** restauration complète et données identiques.
**Résultat obtenu :** 3 sauvegardes et 3 restaurations réussies. Après restauration, les empreintes des deux témoins sont **identiques** à celles d'origine.
**Mesures :**
- Sauvegarde : 14,1 / 14,2 / 14,3 s ; médiane 14,2 s (479 / 479 / 484 Mo)
- Restauration : 9,0 / 7,7 / 9,7 s ; médiane 9,0 s
- VM-W : ND au 14/12 (prévue le 15/12)

**Preuves :** `P08-01-tache-sauvegarde.png`, `P08-02-tache-restauration.png`, `P08-03-empreintes.png`
**Écart avec le protocole / réserves (nested) :** VM-W pas encore testée (prévue le 15/12). Les débits n'ont pas de valeur (NFS sur le même Dell). Le chiffrement n'est pas disponible avec vzdump vers NFS ; il l'est côté client avec Proxmox Backup Server (preuve DOC).
**Problèmes et résolution :** PVE 9.3 refuse d'écraser un invité différent par `qmrestore --force` (protection d'identité) : la VM 101 est supprimée avant chaque restauration.
**Note proposée (critère) :** 4/5 (proposé, à valider) ; **relecteur :** à valider


**Captures :**

![](../images/proxmox-nested/P08-01-tache-sauvegarde-essais2-3.png)
![](../images/proxmox-nested/P08-01-tache-sauvegarde.png)
![](../images/proxmox-nested/P08-02-tache-restauration-essais2-3.png)
![](../images/proxmox-nested/P08-02-tache-restauration.png)
![](../images/proxmox-nested/P08-03-empreintes-avant.png)
![](../images/proxmox-nested/P08-03-empreintes.png)
![](../images/proxmox-nested/P08-04-refus-identite-invite.png)
![](../images/proxmox-nested/P08-05-vm-w-empreintes-avant.png)
![](../images/proxmox-nested/P08-06-vm-w-sauvegardes-serie2.png)
![](../images/proxmox-nested/P08-06-vm-w-sauvegardes.png)
![](../images/proxmox-nested/P08-07-vm-w-restauration.png)
![](../images/proxmox-nested/P08-08-vm-w-empreintes-apres.png)
### P09 : Réplication asynchrone et RPO réel
| Champ | Valeur |
|---|---|
| Technicien / date / durée | - / non réalisé (optionnel) |
| Tâche Jira | à créer |
| Critère alimenté | T4 |
| Version / environnement | - (optionnel, non réalisé) |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
Test optionnel non réalisé (voir sélection v0.4).
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P09-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

### P10 : Panne simulée d'un hôte + HA
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / 2026-12-14 / ≈ 1,5 h |
| Tâche Jira | KAN-75 |
| Critère alimenté | T1 |
| Version / environnement | Proxmox VE 9.3 nested, cluster 2 nœuds + QDevice (nas-obs), VM-L sur `nfs-commun` |
| Priorité | M ; Nested : ⚠ |

**Préparation :** QDevice actif (3 votes, voir P04), indispensable pour garder le quorum avec un seul nœud. VM-L sur le stockage partagé NFS. Observateur : `ping -i 0.2 -D 192.168.30.21` lancé depuis host2 (adresse 192.168.30.6 sur le VLAN 30).
**Action / commande (avec le pourquoi) :**
```
# Mettre VM-L sous la protection de la HA
ha-manager add vm:100 --state started
# Panne : arrêt brutal (pas un arrêt propre) de la VM-hôte qui porte VM-L, depuis le socle host2
(sleep 5; date +%s > /tmp/P10-stop; qm stop 201) & ping -i 0.2 -D 192.168.30.21 | tee /tmp/P10-essai.log
# Ce que la HA a décidé (sur le nœud survivant)
ha-manager status; journalctl -u pve-ha-crm --since '-15 min' | grep -iE 'fence|recover|vm:100'
```
**Résultat attendu :** VM-L redémarrée automatiquement sur le nœud survivant.
**Résultat obtenu :** sur les 3 essais, VM-L est relancée automatiquement sur l'autre nœud, **sans aucune intervention manuelle**. Le journal montre à chaque fois : nœud `unknown` → `fence` → `recover service 'vm:100' from fenced node ... to node ...` → `started`. Le quorum est conservé grâce au QDevice.

| Essai | Nœud coupé | Rôle du nœud coupé | VM-L relancée sur | RTO |
|---|---|---|---|---|
| 1 | pve1 (`qm stop 201`) | nœud simple (maître CRM = pve2) | pve2 | 153,9 s |
| 2 | pve2 (`qm stop 202`) | maître CRM | pve1 | 184,2 s |
| 3 | pve1 (`qm stop 201`) | maître CRM | pve2 | 192,5 s |
| **Médiane** | | | | **184,2 s (≈ 3 min)** ; min 153,9 / max 192,5 |

**Mesures :** voir le tableau. Décomposition de l'essai 1 d'après le journal : détection de la panne ≈ 16 s, attente du fencing ≈ 2 min, démarrage de VM-L ≈ 18 s.
**Preuves :** `P10-01-config-ha.png`, `P10-02-ping-coupure.png`, `P10-03-journal-ha.png`, `P10-04-vm-redemarree.png`
**Écart avec le protocole / réserves (nested) :**
- Pas de watchdog matériel ni de fencing réel (IPMI) : Proxmox utilise un watchdog logiciel et attend l'expiration du verrou du nœud perdu (≈ 2 min) avant de relancer la VM. C'est ce qui fait l'essentiel du RTO.
- Quand le nœud coupé est aussi le maître de la HA (essais 2 et 3), le survivant doit d'abord reprendre ce rôle, d'où environ 30 s de plus.
- Observateur lancé depuis host2 (même VLAN 30) et non depuis la VM nas-obs.
- Méthode de mesure : essai 1 = plus longue coupure du ping (dernière réponse → première réponse) ; essais 2 et 3 = arrêt (`qm stop`) → première réponse. L'écart entre les deux méthodes est inférieur à 1 s (essai 3 : 191,6 s contre 192,5 s).
- Le nombre de paquets perdus n'est pas retenu : pendant la coupure, `ping` ralentit à cause des erreurs « Destination Host Unreachable ».

**Problèmes et résolution :**
- Le 14/12 vers 10:08, un `qmreboot` de la VM 202 (pve2) a été lancé depuis le socle (compte partagé `root@pam`) pendant que pve1 était encore coupé : VM-L indisponible environ 3 min hors test. Des modifications non appliquées (24 Go, 32 vCPU) étaient aussi en attente sur la 202 ; elles ont été annulées (`qm set 202 --revert memory,sockets`) pour garder la même configuration sur les 3 essais. Leçon : prévenir le groupe avant un test de panne sur un socle partagé.
- Un premier essai 2 a été annulé : pve2 avait été relancé avant la fin du basculement.

**Note proposée (critère) :** 4/5 (proposé, à valider) ; **relecteur :** à valider


**Captures :**

![](../images/proxmox-nested/P10-02-ping-coupure-essai2.png)
![](../images/proxmox-nested/P10-02-ping-coupure-essai3.png)
![](../images/proxmox-nested/P10-02-ping-coupure.png)
![](../images/proxmox-nested/P10-03-journal-ha-essai2.png)
![](../images/proxmox-nested/P10-03-journal-ha-essai3.png)
![](../images/proxmox-nested/P10-03-journal-ha.png)
![](../images/proxmox-nested/P10-04-vm-redemarree.png)
![](../images/proxmox-nested/P10-05-incident-modifs-en-attente-202.png)
![](../images/proxmox-nested/P10-06-incident-taches-pve2.png)
![](../images/proxmox-nested/P10-07-incident-qmreboot-202.png)
### P11 : PRA : reprise sur « site de repli » simulé
| Champ | Valeur |
|---|---|
| Technicien / date / durée | - / non réalisé (optionnel) |
| Tâche Jira | à créer |
| Critère alimenté | T4 |
| Version / environnement | - (optionnel, non réalisé) |
| Priorité | S ; Nested : ⚠ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
Test optionnel non réalisé (voir sélection v0.4).
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P11-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

### P12 : Import d'une VM depuis vSphere/OVF
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / 2026-12-14 / - |
| Tâche Jira | KAN-69 (lié : KAN-47) |
| Critère alimenté | T7, F2 |
| Version / environnement | Proxmox VE 9.3.1 nested |
| Priorité | M ; Nested : ✓ |

**Préparation :** il faut une VM-L et une VM-W exportées depuis VMware (OVF, OVA ou VMDK). Aucun membre du groupe n'en dispose (question posée sur Discord le 14/12). Pour en produire une, il faudrait installer un ESXi témoin (image 7.0 de l'IUT), ce qui demande l'accord de l'enseignant (KAN-47, l'ESXi ayant été barré au tableau).
**Action / commande (avec le pourquoi) :**
```
non réalisé
```
**Résultat attendu :** VM importée, démarrée et joignable sur le réseau.
**Résultat obtenu :** **non réalisé** au 14/12 : pas d'export VMware disponible. **Test repris par Younes** (import depuis vSphere), résultat à reporter ici.
**Mesures :** ND (T7 et F2 en ND pour Proxmox à ce stade, jamais 0)
**Preuves :** aucune (ND)
**Écart avec le protocole / réserves (nested) :** test reporté. Si l'ESXi témoin est autorisé, deux outils officiels Proxmox seront testés : l'assistant d'import ESXi (stockage de type `esxi`, connexion directe à l'hôte) et `qm importovf` pour un export OVF.
**Problèmes et résolution :** test non réalisé (optionnel).
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

### P13 : Export et import croisé vers une autre solution
| Champ | Valeur |
|---|---|
| Technicien / date / durée | - / non réalisé (optionnel) |
| Tâche Jira | à créer |
| Critère alimenté | G1 |
| Version / environnement | - (optionnel, non réalisé) |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
Test optionnel non réalisé (voir sélection v0.4).
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P13-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

### P14 : Sécurité : 2FA, RBAC, audit, chiffrement, ports exposés
| Champ | Valeur |
|---|---|
| Technicien / date / durée | - / non réalisé (optionnel) |
| Tâche Jira | à créer |
| Critère alimenté | S1 à S3 |
| Version / environnement | - (optionnel, non réalisé) |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
Test optionnel non réalisé (voir sélection v0.4).
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P14-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

### P15 : Supervision et alertes
| Champ | Valeur |
|---|---|
| Technicien / date / durée | - / non réalisé (optionnel) |
| Tâche Jira | à créer |
| Critère alimenté | E3 |
| Version / environnement | - (optionnel, non réalisé) |
| Priorité | C ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
Test optionnel non réalisé (voir sélection v0.4).
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P15-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

### P16 : API / automatisation
| Champ | Valeur |
|---|---|
| Technicien / date / durée | - / non réalisé (optionnel) |
| Tâche Jira | à créer |
| Critère alimenté | E4 |
| Version / environnement | - (optionnel, non réalisé) |
| Priorité | C ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
Test optionnel non réalisé (voir sélection v0.4).
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P16-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

### P17 : Mise à jour d'un hôte sans arrêt des VM
| Champ | Valeur |
|---|---|
| Technicien / date / durée | - / non réalisé (optionnel) |
| Tâche Jira | à créer |
| Critère alimenté | E5 |
| Version / environnement | - (optionnel, non réalisé) |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
Test optionnel non réalisé (voir sélection v0.4).
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P17-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

### P18 : Indicateurs de performance (non classant)
| Champ | Valeur |
|---|---|
| Technicien / date / durée | - / non réalisé (optionnel) |
| Tâche Jira | à créer |
| Critère alimenté | aucun |
| Version / environnement | - (optionnel, non réalisé) |
| Priorité | C ; Nested : ✗ en valeur absolue |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
Test optionnel non réalisé (voir sélection v0.4).
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P18-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** ND (test non réalisé) ; **relecteur :** -

## Documentation officielle (éditeur)

Pour vérification :

- Proxmox VE, gestionnaire de cluster (pvecm, quorum, QDevice) : https://pve.proxmox.com/wiki/Cluster_Manager
- Proxmox VE, haute disponibilité (ha-manager) : https://pve.proxmox.com/wiki/High_Availability
- Proxmox VE, guide d'administration (stockage, migration, sauvegarde) : https://pve.proxmox.com/pve-docs/pve-admin-guide.html
