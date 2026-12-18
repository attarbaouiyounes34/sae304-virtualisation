# Compte rendu : infra Proxmox / Cisco 2960X / HPE 5710

> **Auteur : Maxime Maura**
> Date : 2026-12-08. Document tenu à jour au fil de la session.
> Aucun mot de passe ni clé n'est écrit ici.
> **Règle de la session : le HPE 5710 gère toute la salle (autres utilisateurs). Il n'est modifié qu'en ajout, uniquement pour ce qui nous concerne. Rien n'a été modifié sur le HPE pendant cette session.**

## Schémas d'ensemble

Trois vues pour lire la suite plus facilement : la topologie physique et les agrégats, le plan d'adressage VLAN, et la virtualisation imbriquée du banc de test.

![Topologie physique et agrégats LACP](images/schemas/schema-physique.png)

![Plan VLAN, adressage et routeur NAT](images/schemas/schema-vlan.png)

![Virtualisation imbriquée du banc de test](images/schemas/schema-nested.png)

## 0. Topologie et rôles

| Équipement | Rôle | Accès utilisé |
|---|---|---|
| host1 (`10.202.96.5`) | Proxmox 1, nœud du cluster `g8cluster` | SSH par clé |
| host2 (`10.202.96.6`) | Proxmox 2, nœud du cluster ; porte les 2 adaptateurs série | SSH par clé |
| Cisco 2960X (`WS-C2960X-48LPD-L`, IOS 15.2(7)E10) | switch L2 entre les Proxmox et le HPE | console série `/dev/ttyUSB0` de host2 |
| HPE 5710 24XGT (Comware 7.1.070) | switch de la salle, gère tout le monde | console série `/dev/ttyUSB1` de host2 |
| `10.202.255.254` | routeur amont (Internet), **hors de notre contrôle** | aucun |

Câblage réel constaté (via LACP, voir section Cisco) :

| Port Cisco | Branché sur |
|---|---|
| Gi1/0/1 | host2 `nic0` |
| Gi1/0/14 | host2 `nic1` |
| Gi1/0/13 | host1 `nic0` |
| Gi1/0/2 | host1 `nic1` |
| Gi1/0/47-48 | HPE (ports XGE1/0/5 et XGE1/0/20) |

Les 2es câbles de chaque Proxmox sont donc croisés par rapport à ce qui était prévu.

## 1. Accès série (méthode)

Les deux adaptateurs USB-série sont sur host2 (`ttyUSB0` = Cisco, `ttyUSB1` = HPE, 9600 8N1). Python 3 étant déjà sur host2, j'utilise un petit script (`/tmp/serial_cmds.py` sur host2) qui ouvre le port, envoie les commandes ligne à ligne et lit la réponse. Aucun paquet installé.

```bash
ls -l /dev/ttyUSB*
```
Liste les ports série vus par host2.

```bash
printf 'commande\n' | ssh root@10.202.96.6 "python3 /tmp/serial_cmds.py /dev/ttyUSB0 3"
```
Envoie `commande` sur la console du Cisco (`ttyUSB0`) et affiche la réponse. Remplacer par `ttyUSB1` pour le HPE.

## 2. Cisco 2960X

### 2.1 Lecture seule

```
terminal length 0
show version | include IOS|uptime|Model number|System image
show etherchannel summary
show lacp neighbor
show interfaces trunk
show vlan brief
show vtp status
show spanning-tree summary
show spanning-tree mst 0
show running-config
show startup-config
```
- `terminal length 0` : désactive la pagination pour la session (pas un changement de config).
- `show etherchannel summary` : état des port-channels et de leurs ports (`P` = agrégé, `s` = suspendu).
- `show lacp neighbor` : qui est à l'autre bout de chaque port (adresse MAC du partenaire).
- `show interfaces trunk` : VLANs autorisés et actifs sur chaque trunk.
- `show vlan brief`, `show vtp status` : VLANs existants, mode VTP (transparent).
- `show spanning-tree ...` : état du STP et racine.
- `show running-config` et `show startup-config` : sauvegarde des configs (copies gardées).

### 2.2 Constat

- `Gi1/0/2` et `Gi1/0/14` étaient **suspendus** (`s`) : un seul lien actif par Proxmox.
- `show lacp neighbor` montre la cause : `Gi1/0/2` est relié à **host1** et `Gi1/0/14` à **host2**, alors que la config les rangeait avec l'autre serveur. Un port-channel ne peut contenir que des ports reliés au même partenaire, d'où la suspension.
- `Po11` : port-channel résiduel, sans port.
- `Gi1/0/14` : résidu `switchport access vlan 102` (VLAN « Minecraft », ancienne config).
- STP : le Cisco est en `mst`, priorité 61440 : il n'est pas la racine, la racine de la salle est un autre switch (`a49b.cdf6.c3b1`, priorité 32768) vu via Po3.
- `Gi1/0/25` et `Gi1/0/26` ont `allowed vlan 101-103` : **ce ne sont pas nos ports, non modifiés**.

### 2.3 Correction (appliquée)

```
configure terminal
interface GigabitEthernet1/0/2
no channel-group
description PROXMOX1-nic1
channel-group 2 mode active
exit
interface GigabitEthernet1/0/14
no channel-group
no switchport access vlan
description PROXMOX2-nic1
channel-group 1 mode active
exit
```
Au lieu de recâbler, on range chaque port dans le bon port-channel : `Gi1/0/2` (host1) rejoint `Po2` avec `Gi1/0/13` (host1) ; `Gi1/0/14` (host2) rejoint `Po1` avec `Gi1/0/1` (host2). `no channel-group` retire le port de son ancien groupe, `channel-group N mode active` le met dans le nouveau en LACP actif. `no switchport access vlan` retire le résidu VLAN 102. Ces deux ports étaient déjà suspendus : aucun trafic actif n'a été touché.

```
interface GigabitEthernet1/0/1
description PROXMOX2-nic0
exit
interface GigabitEthernet1/0/13
description PROXMOX1-nic0
exit
interface Port-channel1
description PROXMOX2
spanning-tree portfast edge trunk
exit
interface Port-channel2
description PROXMOX1
exit
no interface Port-channel11
end
```
Descriptions corrigées pour refléter la réalité. `portfast edge trunk` sur Po1 pour l'aligner sur Po2. Suppression du port-channel résiduel `Po11`.

### 2.4 Vérification et sauvegarde

```
show etherchannel summary
write memory
```
Résultat : `Po1(SU) Gi1/0/1(P) Gi1/0/14(P)`, `Po2(SU) Gi1/0/2(P) Gi1/0/13(P)`, `Po3(SU) Gi1/0/47(P) Gi1/0/48(P)`. `write memory` : enregistre la config (elle contient aussi les corrections faites avant : retrait de `allowed vlan 101-103` sur Po1/Po2 et priorité STP 61440).

### 2.5 Adresse de gestion (pour la supervision)

```
enable
configure terminal
interface Vlan10
description GESTION-CISCO
ip address 192.168.10.5 255.255.255.0
no shutdown
exit
ip default-gateway 192.168.10.253
end
write memory
```
- `enable` : repasse en mode privilégié (la console y retombe après quelques minutes d'inactivité).
- `interface Vlan10` + `ip address` : donne au switch une adresse dans le VLAN 10, pour qu'on puisse le surveiller par le réseau. Le switch reste en L2 : il ne route rien.
- `ip default-gateway 192.168.10.253` : sa sortie (le routeur NAT), nécessaire car un switch L2 n'a pas de table de routage.
- Résultat : `Vlan10 192.168.10.5 up/up`, ping depuis host1 OK, config enregistrée.

**Constat de sécurité (non modifié) :** le mode `enable` n'a **pas de mot de passe** (la console passe directement en mode privilégié) et les lignes `vty` n'ont ni utilisateur ni mot de passe. L'accès réseau (SSH) est donc inutilisable aujourd'hui, mais n'importe qui ayant accès à la console a tous les droits.

## 3. HPE 5710 : lecture seule uniquement

```
screen-length disable
display current-configuration
display saved-configuration
```
- `screen-length disable` : désactive la pagination (réglage de session).
- `display ...` : affichent la config en cours et celle enregistrée en flash.

Comparaison avec ta config d'origine (fichier `startup.cfg`), **la config en cours = l'origine + nos ajouts, rien d'autre** :

| Ajout | Détail |
|---|---|
| VLANs | `vlan 10, 20, 30, 40, 50` |
| Agrégat | `Bridge-Aggregation1`, trunk, `permit vlan all`, LACP dynamique |
| Ports | `XGE1/0/5` et `XGE1/0/20` : trunk + membres de l'agrégat (XGE1/0/20 a perdu `stp edged-port` et `bpdu-protection`, volontaire) |
| Passerelles | `Vlan-interface10` à `50`, `192.168.N.254/24` |

**À savoir :** la config **enregistrée en flash** ne contient pas le compte local `sae`, alors qu'il est dans la config en cours et dans ton fichier d'origine. Un `save` le persisterait. **Je n'ai rien enregistré sur le HPE.** Cette décision est à toi.

## 4. host1 et host2 (Proxmox)

### 4.1 Lecture seule

```bash
cat /etc/network/interfaces ; ip -br a ; bridge vlan show ; ip route
cat /proc/net/bonding/bond0
pvecm status ; corosync-cfgtool -s ; cat /etc/pve/corosync.conf
qm list ; pct list ; pct config 100 ; pvesm status ; zpool status
df -h ; free -h ; systemctl --failed ; timedatectl
journalctl -p err -b --no-pager | tail -12
```
État des interfaces, du bond, du cluster, du stockage, des services en échec et des erreurs. Constats : cluster `g8cluster` en quorum mais 2 votes sur 2 (pas de marge), un seul lien corosync, ZFS sur LVM sur RAID matériel.

### 4.2 Correction des dépôts sur host2 (appliquée)

```bash
mkdir -p /root/backup-apt-20261208
cp -a /etc/apt/sources.list.d/pve-enterprise.sources /etc/apt/sources.list.d/ceph.sources /root/backup-apt-20261208/
sed -i "s/^\([A-Za-z-]*:\)/#\1/" /etc/apt/sources.list.d/pve-enterprise.sources /etc/apt/sources.list.d/ceph.sources
echo "deb https://download.proxmox.com/debian/pve trixie pve-no-subscription" > /etc/apt/sources.list.d/pve-no-sub.list
apt-get update
```
host2 interrogeait les dépôts « enterprise » (payants) sans abonnement : erreurs 401 et liste de mises à jour fausse. On sauvegarde les 2 fichiers, on les commente (comme sur host1) et on ajoute le dépôt `no-subscription`. Résultat : `apt update` sans erreur, 233 paquets à mettre à jour sur les deux nœuds (identique). **Aucune mise à jour installée.**

### 4.3 Test de panne du bond (host1)

```bash
ping -i 0.2 -c 280 192.168.10.12 &
ip link set nic0 down ; sleep 10 ; ip link set nic0 up
sleep 12
ip link set nic1 down ; sleep 10 ; ip link set nic1 up
```
Coupe un lien après l'autre pendant un ping continu vers host2 en VLAN 10. Résultat : **4 paquets perdus sur 280** (environ 1 s au total pour deux pannes), bond revenu à 2 liens agrégés. Les deux hôtes affichent maintenant `Number of ports: 2`, `port state: 61` (agrégation complète).

### 4.4 Test temporaire des VLANs 20, 30 et 40

```bash
bridge vlan add vid 20 dev vmbr1 self
ip link add link vmbr1 name tst20 type vlan id 20
ip addr add 192.168.20.11/24 dev tst20 ; ip link set tst20 up
ping -c 2 -I tst20 192.168.20.12      # l'autre Proxmox (couche 2 via le Cisco)
ping -c 2 -I tst20 192.168.20.254     # passerelle du HPE
ip link del tst20 ; bridge vlan del vid 20 dev vmbr1 self
```
Crée une interface temporaire dans le VLAN, lui donne une IP, teste l'autre Proxmox et la passerelle du HPE, puis supprime tout (répété pour 30 et 40, avec `.12` sur host2). Résultat : **les trois VLANs passent de bout en bout** (Proxmox, bond, Cisco, HPE) ; le HPE répond sur `.254` ; le routeur NAT n'a pas encore de patte dans ces VLANs (`.253` ne répond pas, normal). Plus aucune interface de test ne reste.

### 4.5 Incident cluster : nœud `host3` ajouté à la main (corrigé)

**Constat** (`pvecm status`, `journalctl -u corosync`) : à 15:24, `Expected votes` passe à 3 et corosync se reforme toutes les ~7 secondes (« Token has not been received », « A new membership was formed », numéro d'anneau de 1.9 à 1.7f en quelques heures). Cause : le fichier **local** `/etc/corosync/corosync.conf` des deux nœuds a été modifié à la main (`nano`) pour ajouter `host3` (`10.202.96.7`, 1 vote), alors que cette machine n'est pas un nœud Proxmox et ne répond pas à corosync. Le fichier de référence du cluster `/etc/pve/corosync.conf` n'avait pas changé.

```bash
diff /etc/pve/corosync.conf /etc/corosync/corosync.conf          # montre l'ajout de host3
cp -a /etc/corosync/corosync.conf /root/corosync.conf.modifie-15h24   # sauvegarde de la version modifiée
cp /etc/pve/corosync.conf /etc/corosync/corosync.conf            # retour à la config du cluster
systemctl restart corosync                                       # host1 puis host2, à la suite
pvecm expected 2                                                 # host1 gardait « 3 votes attendus »
```
`diff` compare le fichier local à celui du cluster. On sauvegarde la version modifiée avant de la remplacer, puis on restaure la version du cluster sur les deux nœuds et on redémarre corosync (coupure de quelques secondes de l'interface, sans effet sur les VM et LXC qui tournent). `pvecm expected 2` ramène le nombre de votes attendus à 2 sur host1.

**Résultat :** anneau stable (`1.565`, aucun événement « Token has not been received » sur 45 s), 2 nœuds, quorum, tous les conteneurs actifs.

**La bonne méthode pour un 3e vote :** une machine qui n'est pas un nœud Proxmox s'ajoute comme **QDevice** (`corosync-qnetd` sur cette machine, `corosync-qdevice` sur les deux nœuds, puis `pvecm qdevice setup <IP>`), et non en l'ajoutant comme nœud dans corosync.conf. Le paquet n'est pas dans les dépôts de CachyOS (`pacman -Si corosync-qdevice` : introuvable) : il vient de l'AUR ou d'un conteneur Debian.

### 4.6 Constats du 9 décembre (changements faits par d'autres, lecture seule)

```bash
pvesh get /cluster/resources --type vm
ha-manager status ; ha-manager config
pvesh get /cluster/tasks
```
Affichent les VM et conteneurs du cluster, la configuration de la haute disponibilité (HA) et les tâches récentes. Constats :
- Le **routeur NAT (CT 101) est maintenant sur host1** (migré le 9 décembre à 08:08 par `root@pam`, tâche `vzmigrate`). Ses interfaces et ses règles n'ont pas changé : les services répondent. Partout dans ce compte rendu où le routeur est dit « sur host2 », lire host1 depuis cette date. Le conteneur `monitoring` (CT 103) reste sur host2.
- De nouvelles VM existent : `HyperV-1` (104, démarrée, et 106 modèle arrêté, sur host1) et `pve1`/`pve2` (201 et 202, sur host2).
- **La haute disponibilité (HA) est configurée** pour les conteneurs 100 à 103 et la VM 106, avec le « fencing » armé (chien de garde du cluster actif sur les deux nœuds). Ce n'est pas nous qui l'avons configurée.

**Risque :** avec seulement 2 nœuds et sans QDevice, l'arrêt ou le redémarrage d'un nœud fait perdre le quorum à l'autre ; avec la HA active, le nœud restant se fait redémarrer par son chien de garde au bout d'environ une minute (comportement documenté de Proxmox). Les deux nœuds peuvent alors redémarrer. À traiter avant tout redémarrage de nœud : ajouter le QDevice, ou retirer les ressources HA en attendant.

### 4.7 Constats du 10 décembre : 3e nœud `g8`, stockage, VM HyperV

```bash
pvecm nodes ; pvecm status ; pvesr list ; pvesr status
pvesh get /nodes/g8/status ; pvesh get /nodes/g8/disks/zfs/vmpool ; pvesh get /nodes/g8/apt/repositories
cat /etc/pve/storage.cfg ; qm config 104 ; qm config 105 ; qm config 107 ; free -g
```
Lectures seules (la dernière série passe par l'API du cluster pour interroger `g8` sans SSH direct).

- **Le 3e vote est un vrai nœud Proxmox** : `g8` (`10.202.96.7`, PC Intel i5-3470, 4 cœurs, 8 Go de RAM) a rejoint le cluster (config_version 3, 3 votes, quorum à 2). Le QDevice n'est donc plus nécessaire et le risque « un nœud arrêté fait perdre le quorum » est levé.
- **Pool ZFS de g8 : `vmpool`**, en `raidz1` sur 3 disques de 75 Go, `ONLINE`, 0 erreur. Il n'est pas déclaré comme stockage Proxmox : le seul stockage ZFS (`local-zfs`) vise le pool `tank`, qui n'existe pas sur g8, d'où l'état « inconnu » de `local-zfs` sur ce nœud.
- **Dépôts de g8 :** « enterprise » activés sans abonnement (comme host2 avant correction).
- **Réplication** des conteneurs en place (100, 101, 102 vers host2 ; 103 vers host1, toutes les 5 minutes, état OK).
- **VM HyperV-1, 2 et 3** (104, 105, 107, sur host1) : 32 Go de RAM et 32 vCPU chacune (96 Go et 96 vCPU pour 125 Go et 32 threads). **host1 est à 113 Go utilisés, 12 Go disponibles.** Seule la 104 est en CPU `host` (105 et 107 : `x86-64-v2-AES`). Pas d'agent invité installé.

**Adresses des VM HyperV (DHCP limité au VLAN 40, dans le routeur, CT 101).** Les VM 105 et 107 envoyaient des demandes DHCP sans réponse (vues avec `tcpdump -i tap105i0`), d'où l'adresse APIPA. On ne peut pas modifier Windows (pas d'agent invité) : le routeur donne donc des adresses fixes selon l'adresse MAC.
```bash
# /etc/dnsmasq.d/vlan40.conf (dans le CT 101)
port=0                       # pas de DNS, seulement DHCP
interface=lan40              # uniquement le VLAN 40, jamais le WAN
bind-interfaces
dhcp-authoritative
dhcp-range=192.168.40.100,192.168.40.199,255.255.255.0,12h
dhcp-option=option:router,192.168.40.253
dhcp-option=option:dns-server,10.255.255.200
dhcp-host=bc:24:11:86:f1:57,192.168.40.10,hyperv-1
dhcp-host=bc:24:11:79:01:50,192.168.40.11,hyperv-2
dhcp-host=bc:24:11:81:89:f9,192.168.40.12,hyperv-3
apt-get install -y --no-install-recommends dnsmasq
# nftables (chaîne input) : iifname "lan40" udp dport 67 accept      [copie : /root/nftables.conf.avant-dhcp40]
nft -c -f /etc/nftables.conf && systemctl restart nftables ; systemctl restart dnsmasq
```
Le fichier crée un serveur DHCP seulement sur la patte `lan40` du routeur, avec une adresse réservée par VM (`.10`, `.11`, `.12`) et une plage `.100` à `.199` pour le reste. La règle nftables laisse entrer les demandes DHCP (port UDP 67) du VLAN 40, que la politique par défaut du routeur refusait. Résultat : HyperV-2 a reçu `192.168.40.11` et HyperV-3 `192.168.40.12` dès la mise en service. HyperV-1 garde sa `.10` fixe (réservée aussi, pour éviter qu'une autre machine la prenne).

**Mis à jour le 14/12 (voir 4.12) :** l'option DNS de ce DHCP n'est plus `10.255.255.200` mais `192.168.40.21` (le contrôleur de domaine), et une 4e réservation `.21` (`hyperv-dc`) a été ajoutée. Le bloc de configuration ci-dessus décrit l'état du 10/12.

**Tests :** baux DHCP (2 baux corrects), ARP (les 3 adresses résolues), poste de test temporaire dans le VLAN 40 (passerelle OK, Internet OK via le NAT, VLAN 10 bloqué comme prévu). Le ping et les ports 135/445/3389 des VM ne répondent pas : le pare-feu de Windows bloque les connexions entrantes par défaut.

### 4.8 Corrections faites sur le stockage et les dépôts de g8

```bash
cp /etc/pve/storage.cfg /root/storage.cfg.avant-g8
pvesm set local-zfs --nodes host1,host2
pvesm add zfspool g8-zfs --pool vmpool --nodes g8 --content images,rootdir --sparse 1
```
Sauvegarde la config des stockages, limite le stockage `local-zfs` (pool `tank`) aux deux nœuds qui ont ce pool, et déclare le pool `vmpool` de g8 comme stockage `g8-zfs`, valable seulement sur g8. Résultat : `local-zfs` n'est plus « inconnu » sur g8, et `g8-zfs` est actif (143 Gio disponibles, après la redondance `raidz1`). Les conteneurs, la réplication et la HA n'ont pas bougé.

```bash
pvesh set    /nodes/g8/apt/repositories --handle no-subscription
pvesh create /nodes/g8/apt/repositories --path /etc/apt/sources.list.d/pve-enterprise.sources --index 0 --enabled 0
pvesh create /nodes/g8/apt/repositories --path /etc/apt/sources.list.d/ceph.sources --index 0 --enabled 0
```
Interroge l'API du cluster (sans SSH vers g8) : ajoute le dépôt gratuit `pve-no-subscription` et désactive les deux dépôts payants (Proxmox et Ceph « enterprise »). Dans cette API, `set` ajoute un dépôt standard et `create` modifie un dépôt existant. Le dépôt ajouté utilise `http://download.proxmox.com` ; les paquets sont vérifiés par signature (host1 et host2 utilisent `https`). **Non fait :** le rafraîchissement de la liste des paquets de g8 (`pvesh create /nodes/g8/apt/update` restait bloquée, les tâches se terminent en « broken pipe »). À faire par l'interface : g8, « Updates », « Refresh ».

### 4.9 Sauvegardes sur g8 : Proxmox Backup Server (PBS)

**But :** sauvegarder les VM et conteneurs du cluster sur g8, sur son pool ZFS `vmpool` (`raidz1`, disques bruts).

**Choix d'architecture.** Installer PBS directement sur l'hôte g8 a été simulé (`apt-get -s install proxmox-backup-server`) : il aurait mis à jour **48 paquets**, dont `pve-manager` (9.2.2 vers 9.3.1), `pve-cluster`, `qemu-server` et `pve-ha-manager`, faisant passer g8 en avance sur host1 et host2. Refusé. PBS tourne donc dans **un conteneur sur g8** (CT 120), dont le système n'est pas modifié.

**1. Préparatifs sur g8 (accès SSH entre nœuds depuis host1, avec les clés du cluster)**
```bash
pvesh set /nodes/g8/dns --search iutbeziers.fr --dns1 10.255.255.200
```
Le serveur DNS de g8 était `10.202.255.200`, qui ne répondait pas (ni `apt update`, ni téléchargements ne marchaient). On le met sur le même que host1 et host2.

```bash
ssh -o HostKeyAlias=g8 -o UserKnownHostsFile=/etc/pve/priv/known_hosts -o StrictHostKeyChecking=accept-new root@10.202.96.7
```
Connexion de host1 vers g8 : la clé de g8 n'était pas dans le fichier des clés connues du cluster ; elle y est maintenant enregistrée au premier accès (comme le fait Proxmox).

```bash
pveam download local debian-13-standard_13.6-1_amd64.tar.zst
zfs create -o atime=off -o quota=125G vmpool/pbs
chown 100034:100034 /vmpool/pbs
```
Télécharge le modèle de conteneur Debian 13 (miroir officiel, somme de contrôle vérifiée). Crée un espace `vmpool/pbs` sur le ZFS de g8, limité à 125 Go (pour laisser de la place aux autres disques), sans mise à jour de l'heure d'accès. L'identifiant `100034` correspond à l'utilisateur `backup` du conteneur (décalage des identifiants des conteneurs sans privilèges), pour qu'il puisse écrire dedans.

**2. Le conteneur PBS (g8, CT 120, `10.202.96.9`)**
```bash
pct create 120 local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst --hostname pbs --cores 2 --memory 2048 --swap 512 \
  --rootfs g8-zfs:8 --unprivileged 1 --features nesting=1 --onboot 1 --nameserver 10.255.255.200 \
  --net0 name=eth0,bridge=vmbr0,ip=10.202.96.9/16,gw=10.202.255.254 --mp0 /vmpool/pbs,mp=/mnt/datastore
```
Conteneur sans privilèges, 2 cœurs, 2 Go de RAM, disque système sur `g8-zfs`, démarrage automatique. `--mp0` monte le dossier ZFS de g8 dans le conteneur (`/mnt/datastore`). Il est dans le réseau `10.202.96.x` (le seul que g8 ait : une seule carte réseau), comme les nœuds.

```bash
pct push 120 /usr/share/keyrings/proxmox-archive-keyring.gpg /usr/share/keyrings/proxmox-archive-keyring.gpg
# /etc/apt/sources.list.d/pbs.sources : http://download.proxmox.com/debian/pbs trixie pbs-no-subscription
apt-get install --no-install-recommends proxmox-backup-server
```
La clé de signature des dépôts est copiée depuis l'hôte (installée par `dpkg`, pas téléchargée). La simulation dans le conteneur : 0 mise à jour, 35 nouveaux paquets. Résultat : PBS 4.2.15, interface sur `https://10.202.96.9:8007`.

**3. Configuration de PBS (commandes `proxmox-backup-manager` dans le CT 120)**
```bash
datastore create g8store /mnt/datastore --gc-schedule "sat 03:30"
prune-job create nuit --store g8store --schedule daily --keep-daily 7 --keep-weekly 4
verify-job create hebdo --store g8store --schedule "sun 04:30" --ignore-verified true --outdated-after 30
user create backup@pbs --comment "Sauvegardes Proxmox VE"
user generate-token backup@pbs pve
acl update /datastore/g8store DatastoreBackup --auth-id backup@pbs
acl update /datastore/g8store DatastoreBackup --auth-id 'backup@pbs!pve'
```
Crée le datastore (nettoyage de l'espace chaque samedi), la rétention côté PBS (7 jours et 4 semaines, chaque nuit), un contrôle d'intégrité chaque dimanche, un utilisateur dédié **sans mot de passe** et un jeton d'accès pour Proxmox VE. Le jeton hérite des droits de son utilisateur : il faut donc donner le rôle `DatastoreBackup` aux deux (sauvegarder et restaurer, rien d'autre ; erreur rencontrée au début : « Cannot find datastore »). Le secret du jeton n'est écrit nulle part dans ce document.

**4. Côté Proxmox VE (host1)**
```bash
cp /etc/pve/storage.cfg /root/storage.cfg.avant-pbs
pvesm add pbs g8-pbs --server 10.202.96.9 --datastore g8store --username 'backup@pbs!pve' --password <secret du jeton> --fingerprint <empreinte du certificat PBS> --content backup
pvesh create /cluster/backup --id backup-nuit --schedule "02:00" --storage g8-pbs --mode snapshot --all 1 --exclude 106 --enabled 1 --prune-backups keep-all=1
```
Déclare PBS comme stockage de sauvegarde pour tout le cluster, avec l'empreinte de son certificat (pour vérifier à qui on parle). La tâche sauvegarde **toutes** les VM et conteneurs chaque nuit à 2 h, en mode instantané, sauf le modèle 106 (volontairement). Pour ne pas supprimer d'anciennes sauvegardes à deux endroits, c'est PBS qui gère la rétention (`keep-all=1` côté Proxmox).

**Tests faits :**
- Sauvegarde du conteneur 102 : 7 secondes, apparue dans `pvesm list g8-pbs`.
- Restauration dans un conteneur temporaire 902 (non démarré, pour éviter un doublon d'adresse IP) : contenu correct (`index.html` présent). Conteneur de test supprimé ensuite.
- Deuxième sauvegarde : **98,4 % des données réutilisées** (incrémental), 3 secondes.
- Aucun invité hors tâche, sauf le modèle 106 (exclu).

**À savoir :** le conteneur n'a pas de mot de passe `root` : pour se connecter à l'interface web de PBS, définir un mot de passe avec `pct exec 120 -- passwd` sur g8. Les sauvegardes des VM Windows sont « cohérentes après un crash » (pas d'agent invité). La première sauvegarde complète de chaque VM, cette nuit, sera la plus longue.

### 4.10 Carte des couches 1, 2 et 3 avec iso2mesh (CT 121, host2)

**But :** un « iso2mesh » de l'infrastructure : trois plans de maillage empilés (physique, commutation, adressage), générés avec le dépôt `https://github.com/fangq/iso2mesh`.

**1. Relevé des trois couches (lecture seule)**
```bash
pvesh get /cluster/resources --type vm            # + la configuration réseau de chaque VM et conteneur
cat /sys/class/net/nic*/speed ; cat /sys/class/net/nic*/address      # vitesse et adresse MAC de chaque carte
pct exec 101 -- ip -br a ; ip route ; nft list table ip nat         # routeur : pattes, routes, NAT
```
Côté switchs, par la console série (lecture seule) : HPE `display interface brief`, `display link-aggregation summary`, `display stp root`, `display lldp neighbor-information list`, `display mac-address` ; Cisco `show interfaces status`, `show etherchannel summary`, `show spanning-tree root`, `show vlan brief`, `show mac address-table`. Les adresses MAC vues sur chaque port du HPE donnent le câblage réel : **host1 sur XGE1/0/15, host2 sur XGE1/0/16, g8 derrière un switch intermédiaire sur XGE1/0/4, amont (racine STP) sur XGE1/0/1**.

**2. Constats**
- **g8 : liaison à 100 Mbit/s** (`/sys/class/net/nic0/speed` = 100), alors que le port du HPE est à 1G. Le chemin vers PBS est donc limité à environ 11 Mo/s : la première sauvegarde complète des 3 VM Windows prendra plusieurs heures, et je m'étais trompé en annonçant un lien à 1 Gbit/s.
- Les deuxièmes câbles de chaque Proxmox sont croisés (déjà corrigé dans la configuration du Cisco, section 2.3).
- `nic3` (10G) de host1 et host2 non branchée ; `Te1/0/1` et `Te1/0/2` du Cisco vides.
- VM 201 et 202 : cartes en **VLAN 100 et 200**, qui n'existent ni sur le Cisco ni sur le HPE (trafic limité à host2).
- Nouveaux conteneurs de vos collègues : 110 `ts-router` et 111 `ts-router2` (VLAN 10). LLDP ne montre pas notre Cisco (LLDP désactivé sur le Cisco).

**3. Conteneur iso2mesh (CT 121, `192.168.10.60`, VLAN 10)**
```bash
pct create 121 local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst --hostname iso2mesh --cores 2 --memory 3072 --rootfs local-zfs:10 \
  --unprivileged 1 --net0 name=eth0,bridge=vmbr1,tag=10,ip=192.168.10.60/24,gw=192.168.10.253
apt-get install -y --no-install-recommends octave git ca-certificates tetgen gnuplot-nox zip unzip fonts-dejavu-core fonts-freefont-otf
git clone --depth 1 https://github.com/fangq/iso2mesh.git /opt/iso2mesh     # commit f1b06e2 du 2026-10-26, iso2meshver = 1.9.8-Rev
```
Conteneur sans privilèges dans le VLAN 10 avec GNU Octave 9.4, `git`, `tetgen`, `gnuplot` (tracé), `zip` (format `.jmsh`) et des polices (tracé de texte). Le dépôt iso2mesh est cloné tel quel ; ses exécutables fournis (`cgalmesh`, `tetgen`...) sont ceux que la bibliothèque appelle.

**4. Génération des maillages**
```bash
python3 make_model.py                 # (sur le poste) modèle de l'infrastructure -> model.json
octave --no-gui gen_mesh.m            # (dans le CT 121) iso2mesh construit les maillages -> mesh.json + dossier maillages/
python3 build_page.py                 # (sur le poste) assemble la page index.html avec le maillage intégré
```
`gen_mesh.m` utilise les fonctions iso2mesh `meshgrid6` et `volface` (plans et boîtes des machines), `meshasphere` et `meshresample` (sphères des invités, simplifiées), `meshacylinder` (câbles, liens, traits verticaux), puis `saveoff`, `savestl`, `savejmesh` (exports) et `plotmesh` (tracé). Résultat : **128 objets, 7 436 sommets, 10 964 triangles**.

**5. Mise en ligne**
```bash
pct push 102 index.html /var/www/html/index.html          # page d'accueil (l'ancienne est conservée dans le vault : infra-web/index-ancienne.html)
tar ... maillages | pct exec 102 -- tar -C /var/www/html -xf -   # fichiers à télécharger
```
Page : `http://10.202.96.8/` (vue isométrique : tourner, zoomer, isoler une couche, exporter une image PNG). Fichiers natifs d'iso2mesh : `http://10.202.96.8/maillages/` (`.off`, `.stl`, `.jmsh` par couche et pour l'ensemble, plus `trace-plotmesh.png`, tracé par `plotmesh`). Sources dans le vault : `infra-web/iso2mesh-src/` et fichiers dans `infra-web/maillages/`. **C'est un instantané du 14 décembre 2026** : pour le mettre à jour, il faut refaire le relevé puis relancer les trois commandes de l'étape 4.

### 4.11 DNS : 10.202.96.3 partout (14 décembre 2026)

**Contexte.** Le serveur DNS de la salle est le conteneur 109 `technitiumdns` (Technitium, host1, `10.202.96.3`). Il fait autorité sur la zone `cloud.fr`, dont l'enregistrement est un joker : tout nom en `*.cloud.fr` renvoie `10.202.96.4`, qui est le conteneur 112 `npmplus` (reverse proxy). NPMplus a un seul « proxy host » : `proxmox1.cloud.fr` → `10.202.96.5:8006` (host1). Pour tous les autres noms, il affiche sa « Default Page ». Le serveur 109 résout aussi Internet (récursif).

**Avant.** host1, host2 et les conteneurs utilisaient l'ancien DNS de l'IUT `10.255.255.200` ; g8 utilisait déjà `10.202.96.3` (avec le domaine de recherche `cloud.fr`).

**Test préalable (lecture seule).** Mêmes réponses des deux serveurs pour `download.proxmox.com`, `enterprise.proxmox.com`, `deb.debian.org`, `apt.grafana.com`, `0.debian.pool.ntp.org` (la première requête de ce nom, à froid, a dépassé 2 s ; ensuite OK). Seule différence connue : `iutbeziers.fr` (l'ancien DNS donne l'adresse interne, le nouveau l'adresse publique).

**Commandes.** Sauvegarde de `/etc/resolv.conf` dans `/root/resolv.conf.avant-dns3` (hôtes et conteneurs), anciennes valeurs dans `/root/dns-avant-dns3.txt` (host1) :
```bash
# 3 noeuds (API Proxmox : réécrit /etc/resolv.conf du noeud)
pvesh set /nodes/host1/dns --dns1 10.202.96.3 --dns2 10.255.255.200 --search g8.fr
pvesh set /nodes/host2/dns --dns1 10.202.96.3 --dns2 10.255.255.200 --search g8.fr
pvesh set /nodes/g8/dns    --dns1 10.202.96.3 --dns2 10.255.255.200 --search cloud.fr
# Conteneurs à nous : 100 uptimekuma, 101 router-nat, 102 web-admin (host1), 103 monitoring, 121 iso2mesh (host2), 120 pbs (g8)
pct set <id> --nameserver "10.202.96.3 10.255.255.200" --searchdomain g8.fr   # durable (pris en compte à chaque démarrage)
# application immédiate, sans redémarrer : réécriture de /etc/resolv.conf dans le conteneur (pct exec)
```
`10.202.96.3` est le DNS principal ; `10.255.255.200` reste en **secours** (utilisé seulement si le 109 ne répond pas), pour que les hôtes gardent un DNS si host1 tombe, puisque le 109 tourne sur host1. Pour le retirer : `pvesh set /nodes/<noeud>/dns --dns1 10.202.96.3 --delete dns2`.

**Non modifié volontairement.**
- Les machines Windows HyperV-1/2/3 et le contrôleur de domaine `HyperV-DC` (VM 108) : le DHCP du routeur (lan40) leur donne `192.168.40.21`, le contrôleur de domaine, qui est indispensable à l'annuaire `HVLAB` et au cluster. Les passer sur `10.202.96.3` casserait le domaine. La bonne méthode est de mettre `10.202.96.3` en **redirecteur** dans le DNS du contrôleur de domaine.
- Les conteneurs des collègues : 109 (le DNS lui-même), 110/111 `ts-router` (Tailscale), 112 `npmplus` ; et les VM 200, 201, 202, 400.

**Résultat.** `getent hosts proxmox1.cloud.fr` donne `10.202.96.4` depuis host1, host2, g8 et tous nos conteneurs. `http://proxmox1.cloud.fr/` affiche la console de host1 (« host1 - Proxmox Virtual Environment »). Le quorum du cluster reste à 3 sur 3.

**Limite connue.** En `https://proxmox1.cloud.fr/`, NPMplus n'a pas de certificat pour ce nom et répond par sa « Default Page » : seul le port 80 est servi par le proxy host. Réglage à faire dans l'interface de NPMplus (certificat, ou redirection https), pas dans le DNS.

### 4.12 Hyper-V imbriqué : domaine `hv.lab`, cluster et S2D (14 décembre 2026)

**But et renvoi.** Installer Hyper-V dans les VM HyperV-1/2/3, puis un cluster de basculement, du stockage partagé (Espaces de stockage direct), la migration et la haute disponibilité. **Le détail des tests, des résultats et des commandes PowerShell est dans `docs/annexes/hyperv-journal-tests.md`** ; ci-dessous, seulement les changements faits sur l'infrastructure (Proxmox, routeur), équipement par équipement. Aucun mot de passe n'est écrit ici.

**host1 : accès aux VM Windows et préparatifs**
```bash
ssh-keygen -t ed25519 -N "" -C hyperv-tests@host1 -f /root/.ssh/hyperv_tests
```
Crée une clé SSH **dédiée** aux VM du laboratoire (la clé privée reste sur host1) ; sa partie publique est autorisée dans les VM par un script (`docs/annexes/hyperv-acces-ssh.ps1`).
```bash
cd /root/hv-bootstrap && timeout 7200 python3 -m http.server 8099 --bind 10.202.96.5
```
Serveur web **temporaire** (arrêt automatique après 2 h, déjà arrêté) qui distribuait ce script : dans chaque VM, `irm http://10.202.96.5:8099/hv.txt | iex`. Il n'écoute que sur l'adresse du 10G de host1. HyperV-3 ne l'a pas encore exécuté.
```bash
ip route replace 192.168.40.0/24 via 192.168.10.253 dev vmbr1.10
```
Route **temporaire** (perdue au redémarrage) : host1, dans le VLAN 10, joint le VLAN 40 par le routeur, qui autorise le VLAN 10 vers les autres VLANs.
```bash
qm snapshot 104 avant-hyperv ; qm snapshot 105 avant-hyperv      # avant l'installation du rôle
qm snapshot 104 avant-sysprep ; qm snapshot 105 avant-sysprep    # avant le sysprep
qm set 104 --sata1 local-zfs:40,serial=HV1S2D1,ssd=1 --sata2 local-zfs:40,serial=HV1S2D2,ssd=1
qm set 105 --sata1 local-zfs:40,serial=HV2S2D1,ssd=1 --sata2 local-zfs:40,serial=HV2S2D2,ssd=1
```
Points de retour ZFS (sans la RAM), puis 2 disques SATA de 40 Go par nœud (ZFS léger, numéros de série uniques exigés par S2D) ; les VM ont été éteintes avant, car un disque SATA ne se branche pas à chaud. `qm stop` / `qm start` 104 et 105 ont servi aux tests de panne. Les mots de passe aléatoires du laboratoire sont dans `/root/hv-secrets` (droits 700, fichiers 600 : `dsrm`, `svc-lab`, `dc-admin`, `node-admin`).

**host2 : contrôleur de domaine (VM 108 `HyperV-DC`)**
`qm clone` refuse de copier cet instantané (disque EFI) et de cloner vers un autre nœud avec un stockage local. La copie se fait donc par ZFS, depuis un instantané **de HyperV-2** :
```bash
zfs send tank/vm-105-disk-N@avant-hyperv | ssh -o HostKeyAlias=host2 -o UserKnownHostsFile=/etc/pve/nodes/host2/ssh_known_hosts root@10.202.96.6 zfs receive tank/vm-108-disk-N     # N = 0, 1, 2
qm create 108 --name HyperV-DC --memory 4096 --sockets 1 --cores 2 --cpu host --bios ovmf --machine pc-q35-11.0 --ostype win11 \
  --net0 e1000=BC:24:11:92:B8:71,bridge=vmbr1,tag=40 --ide0 local-zfs:vm-108-disk-1 \
  --efidisk0 local-zfs:vm-108-disk-0,efitype=4m,pre-enrolled-keys=1,ms-cert=2023k --tpmstate0 local-zfs:vm-108-disk-2,version=v2.0 --boot order=ide0 --onboot 0
```
`zfs send | zfs receive` copie les 3 disques (système, EFI, TPM) ; `qm create` assemble la VM à partir de ces volumes existants, avec l'adresse MAC réservée en DHCP. (L'accès SSH de host1 vers host2 passe par le fichier de clés propre au nœud, `/etc/pve/nodes/host2/ssh_known_hosts`, car le fichier partagé `/etc/pve/priv/known_hosts` ne contient pas host2.) La VM est généralisée avec `sysprep` (voir le journal) pour obtenir un SID unique.

*Historique de cette VM, à retenir :* une première copie, faite depuis HyperV-1, portait son adresse IP fixe `.10` : doublon d'adresse, Windows a désactivé l'adresse (HyperV-1 a été éteinte quelques minutes pour récupérer la copie). Surtout, ce premier contrôleur avait le **même SID** que les nœuds, ce qui empêchait toute connexion au domaine : la VM a été supprimée (`qm destroy 108 --purge`) et refaite depuis HyperV-2 (adresse en DHCP) avec `sysprep`.

**Routeur (CT 101, `/etc/dnsmasq.d/vlan40.conf`)**
```
dhcp-host=bc:24:11:92:b8:71,192.168.40.21,hyperv-dc
dhcp-option=option:dns-server,192.168.40.21
```
Réservation de l'adresse `192.168.40.21` pour le contrôleur de domaine, et le DHCP du VLAN 40 donne désormais **le contrôleur de domaine comme DNS** (il faisait autorité sur `hv.lab` ; il transmet le reste à `10.255.255.200`, à remplacer par `10.202.96.3` comme redirecteur, voir 4.11). Copies de secours dans le CT 101 : `/root/vlan40.conf.avant-dc`, `/root/vlan40.conf.avant-dns-dc`. La règle `iifname "lan40" udp dport 67 accept` (4.7) est toujours en place.

**Résumé côté Windows (détail dans le journal)**
- Domaine **`hv.lab`** (NetBIOS `HVLAB`, niveau Windows Server 2025), contrôleur `HyperV-DC` (`192.168.40.21`), compte de service `svc-lab` (administrateur du domaine).
- **HyperV-1 et HyperV-2 passées par `sysprep`** (SID uniques), jointes au domaine ; **le mot de passe de l'administrateur local de ces VM a été remplacé** par un mot de passe aléatoire (`node-admin`, host1).
- Cluster **`HVCLU`** (`192.168.40.20`) à 2 nœuds avec témoin de partage de fichiers `\\HyperV-DC.hv.lab\Witness` ; S2D (pool de 158 Go), volumes `Vol1` (30 Go) et `Vol2` (16 Go) ; VM de test `vm-test`.
- Réglage de laboratoire : `(Get-Cluster).ResiliencyDefaultPeriod = 30` (240 s par défaut), qui ramène la reprise d'une VM après une panne brutale de 250 s à environ 41 s.
- Fichiers de réponses et scripts temporaires contenant des mots de passe : supprimés des VM.

**Constats importants :** des VM clonées sans `sysprep` ont toutes le même SID machine : impossible d'y monter un domaine puis un cluster ; les processus lancés dans une session SSH Windows sont tués à sa fermeture (utiliser une tâche planifiée) ; les 3 nœuds Hyper-V sont sur le même serveur physique (host1).

### 4.13 Captures pour le rapport et plantage de HyperV-1 (15 décembre 2026)

**Captures.** Dossier `~/Images/Captures d'écran/SAE-salle202-captures/` et zip du même nom (32 images après l'ajout des sondes HyperV, explications dans `LISEZ-MOI.txt`). Méthodes, toutes en lecture seule :
```bash
# écran d'une VM (vraie capture, depuis le moniteur QEMU de Proxmox), puis conversion PPM -> PNG
echo "screendump /tmp/vm104.ppm" | qm monitor 104
# écran « endormi » (noir) : une touche Maj le réveille, sans rien saisir d'autre
echo "sendkey shift" | qm monitor 105
# pages web : Firefox sans fenêtre
firefox --headless --no-remote --profile <dossier> --window-size=1700,1050 --screenshot <fichier.png> <url>
# sorties de commandes : relevées en SSH (pvecm status, ha-manager status, pvesr status, pvesm status, nft list ruleset...)
#   et sur les consoles série (Cisco, HPE), puis mises en image ; l'image le précise en bas
```
Les captures de Prometheus passent par un tunnel SSH temporaire (`ssh -N -L 19090:192.168.10.30:9090 root@10.202.96.5`), refermé ensuite.

**HyperV-1 (VM 104) plantée.** Son écran affichait un écran bleu figé, `HYPERVISOR_ERROR (0x20001)` à 100 %. La VM ne répondait plus (ni ping, ni SSH) : le cluster `HVCLU` tournait sans ce nœud, sans alerte (Prometheus ne surveille pas les VM). Elle n'est pas gérée par la HA Proxmox. Redémarrage, avec accord :
```bash
qm reset 104        # équivalent du bouton Reset : arrêt immédiat puis démarrage de la VM
```
Environ 40 s plus tard : ping et SSH (port 22) répondent, `ClusSvc` est `Running` et `Get-ClusterNode` donne HyperV-1 et HyperV-2 `Up`. L'événement Windows 1001 confirme la vérification d'erreur `0x00020001` (un fichier d'image mémoire est enregistré dans `C:\WINDOWS\MEMORY.DMP`). **La cause n'est pas établie** : à surveiller si cela se reproduit (virtualisation imbriquée sous KVM, CPU `host`, 8 cœurs, 24 Go).

**Sondes Uptime Kuma pour les VM Windows (ids 16 à 20).** Cause : HyperV-1 est restée plantée sans aucune alerte. Le compte administrateur de Kuma n'est pas utilisé ici : j'ai donc ajouté les sondes directement dans la base de données de Kuma, dans le conteneur 100, en copiant une sonde TCP existante (id 11) :
```bash
pct exec 100 -- systemctl stop uptime-kuma                    # arrêt propre : la base est consolidée
pct exec 100 -- cp -a /opt/uptime-kuma/data/kuma.db* /root/kuma-avant-hyperv/    # sauvegarde (retour arrière : la recopier)
pct exec 100 -- python3 /root/kuma_add.py                     # 5 lignes ajoutées à la table monitor, contrôle d'intégrité : ok
pct exec 100 -- chown -R kuma:kuma /opt/uptime-kuma/data      # propriétaire de service
pct exec 100 -- systemctl start uptime-kuma                   # relance : Kuma ne relit la base qu'au démarrage (coupure d'environ 10 s)
```
| id | Sonde | Cible | État |
|---|---|---|---|
| 16 | HyperV-1 | `192.168.40.10:5985` (WinRM) | UP |
| 17 | HyperV-2 | `192.168.40.11:5985` | UP |
| 18 | HyperV-3 | `192.168.40.12:5985` | **en pause** |
| 19 | HyperV-DC (contrôleur de domaine) | `192.168.40.21:53` (DNS) | UP |
| 20 | Cluster HVCLU | `192.168.40.20:5985` | UP |

Pourquoi le port 5985 et pas le ping ou le SSH : Windows bloque le ping par défaut, et le SSH des VM n'est ouvert que depuis host1. HyperV-3 n'a encore aucun port ouvert vers le VLAN 10 (pas dans le domaine) : sa sonde est créée **en pause** ; à reprendre dans Kuma une fois la VM dans le domaine. Les 15 sondes d'origine continuent de répondre.

**Notification Discord (préparée le 15 décembre, à terminer dans Kuma).** Sauvegarde préalable à chaud : `/root/kuma-avant-discord.db` (conteneur 100). Dans la base de Kuma : une notification « Discord (salle 202) » (id 1, type `discord`, activée par défaut pour les nouvelles sondes) et ses 20 liens avec les 20 sondes (table `monitor_notification`). Le lien du webhook n'est **volontairement pas saisi** : c'est un secret (quiconque l'a peut écrire dans le salon), il se colle dans Kuma, jamais dans ce compte rendu. Tant qu'il est vide, Kuma note une erreur d'envoi à chaque changement d'état et rien n'arrive sur Discord. Pour terminer, dans Discord : *Paramètres du salon → Intégrations → Webhooks → Nouveau webhook → Copier l'URL du webhook*, puis dans Kuma : *Paramètres → Notifications → Discord (salle 202) → Modifier → coller l'URL → Tester → Enregistrer*.

### 4.14 Tests P03, P08 et P12 (16 décembre 2026)

Fiche détaillée avec toutes les sorties : [docs/annexes/proxmox-tests-P03-P08-P12.md](annexes/proxmox-tests-P03-P08-P12.md). Machines de test 390 à 395 créées puis supprimées (aucune trace dans le cluster). Résumé :

- **P03 (VLAN, trunk, isolation)** : trunk prouvé (`tcpdump -nn -e -i bond0 'vlan 20 and icmp'` montre des trames 802.1Q VLAN 20 entre un CT de host1 et un CT de host2, 0,29 ms) ; VLAN 20, 30 et 10 isolés entre eux, le VLAN 10 voit tout ; migration d'un CT entre hôtes en 9 s. **Réserve** : les VLAN 20 à 50 atteignent tout `10.202.0.0/16` par le NAT du routeur (interface Proxmox `:8006`, SSH, PBS `:8007` ouverts depuis le VLAN 20). Rien modifié.
- **P08 (sauvegarde, restauration)** : **PBS était plein** (`g8-pbs` à 100 %, « Disk quota exceeded » ; la VM 400 n'avait pas pu être sauvegardée la nuit du 16/12). Remise en état, avec accord : purge unique `--keep-last 3` (37 anciennes sauvegardes supprimées), quota de `vmpool/pbs` relevé de 125 à 128 Go le temps du nettoyage (`garbage-collection start`, 38 min, 26 Go supprimés) puis remis à 125 Go : `g8-pbs` à 80,5 %. Ensuite test réussi vers PBS : CT remis en service 52 s après la perte totale, VM restaurée en 47 s, empreintes SHA-256 identiques ; vers le stockage local : 19 s et 6 s. **Risque restant** : la sauvegarde de 02:00 ajoute environ 50 Gio (VM Hyper-V) pour 24 Gio libres.
- **P12 (import OVF)** : `qm importovf` testé avec un OVF synthétique (2,0 s pour 1 Gio) ; la carte réseau n'est pas importée ; import direct depuis ESXi (`pvesm add esxi`) disponible mais non testé.
- **P02** non fait : les 5 tâches chronométrées ne sont pas définies.

## 5. Routeur NAT, serveur web et Uptime Kuma (VLAN 10)

**Pourquoi un routeur :** le routeur amont `10.202.255.254` ne connaît pas `192.168.x.x` et n'est pas à nous, et le HPE ne fait pas de NAT. Un LXC fait donc le NAT. Sa patte WAN est dans le VLAN 1 (seule sortie possible), sa patte LAN dans le VLAN 10. **Aucune commande n'a été tapée sur le HPE ni sur le Cisco pour ça** (les VLANs et trunks existaient déjà).

### 5.1 host2 : préparation et routeur (CT 101)

```bash
pveam download local debian-13-standard_13.6-1_amd64.tar.zst
```
Télécharge le modèle de conteneur Debian 13 depuis le miroir officiel Proxmox (environ 124 Mo, somme de contrôle vérifiée).

```bash
modprobe nf_nat ; modprobe nft_nat ; modprobe nft_masq ; modprobe nft_chain_nat
printf "nf_nat\nnft_nat\nnft_masq\nnft_chain_nat\n" > /etc/modules-load.d/nft-nat.conf
```
Charge les modules noyau nécessaires au masquerade (NAT) et les rend permanents au redémarrage. Seul changement fait sur l'hôte.

```bash
pct create 101 local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst \
  --hostname router-nat --cores 1 --memory 256 --swap 0 \
  --rootfs local-zfs:2 --unprivileged 1 --features nesting=1 --onboot 1 \
  --nameserver 10.255.255.200 --searchdomain g8.fr \
  --net0 name=wan,bridge=vmbr0,ip=10.202.96.8/16,gw=10.202.255.254 \
  --net1 name=lan,bridge=vmbr1,tag=10,ip=192.168.10.253/24
pct start 101
```
Crée le conteneur sans privilèges. `wan` est sur `vmbr0` (le 10G, VLAN 1) avec l'IP libre `10.202.96.8`. `lan` est sur `vmbr1` avec le tag VLAN 10 (passe par le bond vers le Cisco). Démarrage automatique au boot.

Dans le conteneur (`pct exec 101 -- ...`) :
```bash
apt-get install -y nftables
echo "net.ipv4.ip_forward = 1" > /etc/sysctl.d/99-routeur.conf ; sysctl -p /etc/sysctl.d/99-routeur.conf
```
Installe nftables et active le routage entre les deux pattes.

```nft
table inet filter {
  chain input   { type filter hook input priority 0; policy drop;
                  iif lo accept; ct state established,related accept; ct state invalid drop; ip protocol icmp accept }
  chain forward { type filter hook forward priority 0; policy drop;
                  ct state established,related accept; ct state invalid drop
                  iifname "lan" oifname "wan" accept
                  iifname "wan" oifname "lan" ct status dnat accept }
}
table ip nat {
  chain prerouting  { type nat hook prerouting priority -100;
                      iifname "wan" tcp dport 80 dnat to 192.168.10.20:80 }
  chain postrouting { type nat hook postrouting priority 100;
                      oifname "wan" ip saddr 192.168.0.0/18 masquerade }
}
```
Fichier `/etc/nftables.conf`, chargé par `systemctl restart nftables`. En entrée, tout est refusé sauf les réponses et le ping. Le VLAN peut sortir vers le WAN, rien d'autre ne peut entrer sauf la redirection du port 80 vers le serveur web. Le `masquerade` fait apparaître les machines `192.168.x.x` sous l'adresse `10.202.96.8`, la seule que le réseau amont connaît.

### 5.2 host1 : serveur web (CT 102)

```bash
pct create 102 local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst \
  --hostname web-admin --cores 1 --memory 512 --swap 256 \
  --rootfs local-zfs:4 --unprivileged 1 --features nesting=1 --onboot 1 \
  --nameserver 10.255.255.200 --searchdomain g8.fr \
  --net0 name=eth0,bridge=vmbr1,tag=10,ip=192.168.10.20/24,gw=192.168.10.253
pct start 102
pct exec 102 -- apt-get install -y nginx
pct push 102 index.html /var/www/html/index.html --perms 0644
```
Crée le conteneur d'administration dans le VLAN 10, avec le routeur comme passerelle. Installe `nginx` et dépose la page. La page (HTML, CSS et JavaScript sans dépendance externe, maillage de Delaunay animé) est conservée dans `infra-web/index.html` de ce vault.

Accès : `http://10.202.96.8/` (le routeur redirige le port 80 vers `192.168.10.20`). Résultat : HTTP 200 depuis un poste de la salle.

Redirection ajoutée ensuite pour Uptime Kuma, dans `/etc/nftables.conf` du routeur (CT 101), chaîne `prerouting` :
```nft
iifname "wan" tcp dport 3001 dnat to 192.168.10.10:3001
```
```bash
cp /etc/nftables.conf /root/nftables.conf.avant-3001   # copie de secours
nft -c -f /etc/nftables.conf && systemctl restart nftables
```
Une connexion vers `10.202.96.8:3001` est renvoyée vers Uptime Kuma. La copie de secours permet de revenir en arrière, et `nft -c` vérifie la syntaxe avant d'appliquer. Résultat : redirection vers la page de configuration d'Uptime Kuma (`/setup-database`). Accès : `http://10.202.96.8:3001/`.

### 5.3 CT 100 (Uptime Kuma)

```bash
pct set 100 --net0 name=eth0,bridge=vmbr1,tag=10,ip=192.168.10.10/24,gw=192.168.10.253,hwaddr=BC:24:11:72:C7:E2,type=veth,ip6=auto
pct resize 100 rootfs +3G
pct reboot 100
```
La passerelle passe du HPE (`.254`, sans Internet) au routeur NAT (`.253`) pour que l'installation puisse télécharger. Disque agrandi de 3 Go.

Dans le conteneur (`pct exec 100 -- ...`) :
```bash
apt-get install -y git nodejs npm curl ca-certificates
cd /opt && git clone https://github.com/louislam/uptime-kuma.git
cd uptime-kuma && npm run setup
```
Installe Node.js 20 (dépôts Debian), récupère Uptime Kuma depuis GitHub, puis `npm run setup` installe les dépendances et télécharge l'interface précompilée. Version installée : 2.5.12.

```bash
useradd -r -m -d /var/lib/kuma -s /usr/sbin/nologin kuma
chown -R kuma:kuma /opt/uptime-kuma
# /etc/systemd/system/uptime-kuma.service : User=kuma, ExecStart=/usr/bin/node server/server.js, Restart=on-failure
systemctl daemon-reload ; systemctl enable --now uptime-kuma
```
Crée un utilisateur système sans connexion pour faire tourner le service (pas en root), puis un service systemd qui démarre au boot et redémarre en cas de plantage. Uptime Kuma écoute sur `192.168.10.10:3001` et attend la première configuration (choix de la base de données et création du compte administrateur, **à faire par toi**).

### 5.4 Sondes Uptime Kuma (14)

Correctif du ping : le service tourne sans droits root et ne pouvait pas envoyer de ping (« missing cap_net_raw »). On ajoute la capacité réseau brute au service :
```bash
sed -i "/^User=kuma/a AmbientCapabilities=CAP_NET_RAW" /etc/systemd/system/uptime-kuma.service
systemctl daemon-reload ; systemctl restart uptime-kuma
```
Donne uniquement `CAP_NET_RAW` au service (envoi de ping), sans le passer en root.

Sondes créées dans l'interface (compte administrateur créé à la première connexion) :

| Sonde | Type | Cible |
|---|---|---|
| host1 ping (10G) | Ping | `10.202.96.5` |
| host1 interface Proxmox (8006) | TCP | `10.202.96.5:8006` |
| host1 lien 1G (VLAN 10) | Ping | `192.168.10.11` |
| host2 ping (10G) | Ping | `10.202.96.6` |
| host2 interface Proxmox (8006) | TCP | `10.202.96.6:8006` |
| host2 lien 1G (VLAN 10) | Ping | `192.168.10.12` |
| HPE 5710 (switch salle) | Ping | `10.202.255.251` |
| Routeur amont (sortie salle) | Ping | `10.202.255.254` |
| DNS salle | Ping | `10.255.255.200` |
| Internet (depuis VLAN 10 via NAT) | Ping | `8.8.8.8` |
| router-nat (LAN VLAN 10) | Ping | `192.168.10.253` |
| router-nat (WAN 10G) | Ping | `10.202.96.8` |
| Page infra (nginx, VLAN 10) | HTTP | `http://192.168.10.20` |
| Uptime Kuma (lui-même) | HTTP | `http://192.168.10.10:3001` |

| Cisco 2960X (gestion VLAN 10) | Ping | `192.168.10.5` |

Les sondes « lien 1G » passent par le bond, le Cisco et le VLAN 10 : elles tombent si un trunk ou le LACP a un problème. Le Cisco est surveillé par son adresse de gestion (section 2.5). La disponibilité de `host1 ping (10G)` n'est pas à 100 % uniquement à cause des 3 premières minutes, avant le correctif du ping.

### 5.5 Routeur : VLANs 20, 30, 40 et 50 (host2, CT 101)

```bash
cp /etc/pve/lxc/101.conf /root/101.conf.avant-vlans
pct set 101 --net2 name=lan20,bridge=vmbr1,tag=20,ip=192.168.20.253/24 \
            --net3 name=lan30,bridge=vmbr1,tag=30,ip=192.168.30.253/24 \
            --net4 name=lan40,bridge=vmbr1,tag=40,ip=192.168.40.253/24 \
            --net5 name=lan50,bridge=vmbr1,tag=50,ip=192.168.50.253/24
pct reboot 101
```
Ajoute une carte réseau par VLAN au routeur (une patte dans chaque VLAN, `.253`), après une copie de secours de sa config. Le redémarrage coupe quelques secondes la sortie du VLAN 10.

Règles `/etc/nftables.conf` du routeur, chaîne `forward` (le reste est inchangé) :
```nft
iifname "lan" oifname { "lan20", "lan30", "lan40", "lan50" } accept
iifname { "lan", "lan20", "lan30", "lan40", "lan50" } oifname "wan" accept
iifname "wan" oifname "lan" ct status dnat accept
```
Le VLAN 10 (administration) voit tous les autres VLANs ; les VLANs 20 à 50 ont Internet mais ne se voient pas entre eux et ne joignent pas le VLAN 10 (les réponses aux connexions du VLAN 10 repassent). Copie de secours : `/root/nftables.conf.avant-vlans20-50`. Test (interfaces temporaires sur un Proxmox) : Internet OK depuis les VLANs 20 et 50, accès au VLAN 10 bloqué.

### 5.6 Supervision détaillée : Prometheus + Grafana (CT 103, host2)

```bash
pct create 103 local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst --hostname monitoring \
  --cores 2 --memory 2048 --swap 512 --rootfs local-zfs:20 --unprivileged 1 --features nesting=1 --onboot 1 \
  --net0 name=eth0,bridge=vmbr1,tag=10,ip=192.168.10.30/24,gw=192.168.10.253
pct start 103
```
LXC dédié en VLAN 10 (`192.168.10.30`), 2 cœurs, 2 Go de RAM, 20 Go.

Dans le conteneur :
```bash
apt-get install -y prometheus prometheus-snmp-exporter curl gnupg ca-certificates
curl -fsSL https://apt.grafana.com/gpg.key | gpg --dearmor -o /etc/apt/keyrings/grafana.gpg
echo "deb [signed-by=/etc/apt/keyrings/grafana.gpg] https://apt.grafana.com stable main" > /etc/apt/sources.list.d/grafana.list
apt-get update && apt-get install -y grafana
```
Prometheus et l'exporteur SNMP viennent des dépôts Debian. Grafana n'est pas dans Debian : on ajoute son dépôt officiel **dans ce conteneur seulement** (clé de signature vérifiée par `signed-by`).

**Agents sur les Proxmox (host1 et host2) :**
```bash
apt-get install -y --no-install-recommends --no-upgrade prometheus-node-exporter
# /etc/default/prometheus-node-exporter : ARGS="--web.listen-address=192.168.10.11:9100"   (.12 sur host2)
# /etc/systemd/system/prometheus-node-exporter.service.d/override.conf : After=network-online.target, Restart=always
systemctl daemon-reload ; systemctl enable --now prometheus-node-exporter
```
Installe l'agent seul (la simulation montrait que sans ces options, 14 paquets système auraient été mis à jour : refusé). Il n'écoute que sur l'adresse du VLAN 10, pas sur le 10G, et ne fait que lire des compteurs. Il expose notamment `node_bonding_active` (liens actifs du bond, attendu : 2), disque, RAM, CPU, ZFS, réseau.

**SNMP sur le Cisco (limité au monitoring) :**
```
configure terminal
ip access-list standard SNMP-MONITORING
permit host 192.168.10.30
exit
snmp-server community <communauté aléatoire, non écrite ici> RO SNMP-MONITORING
snmp-server location salle202
end
write memory
```
Autorise la lecture SNMP (lecture seule) uniquement depuis le LXC monitoring grâce à la liste d'accès. La communauté est une chaîne aléatoire de 24 caractères, stockée uniquement dans la config du Cisco et dans `/etc/prometheus/snmp.yml` du CT 103. Le Debian ne fournit pas de `snmp.yml` prêt à l'emploi (licences des MIB) : le fichier est écrit à la main avec des OID numériques (état et trafic des ports) et lu sans erreur (Po1 à Po3 = up).

**Prometheus (`/etc/prometheus/prometheus.yml`, copie d'origine en `.origine`) :** cibles `nodes` (les 2 Proxmox, toutes les 30 s), `snmp_cisco` (toutes les 60 s) et lui-même. **Alertes** (`/etc/prometheus/alerts.yml`, 7 règles) : agrégat dégradé (moins de 2 liens actifs), lien réseau coupé, nœud injoignable, disque à plus de 80 %, RAM à plus de 90 %, port-channel Cisco down, Cisco injoignable en SNMP. Aucune notification (mail, etc.) n'est encore configurée : elles s'affichent dans Prometheus (`/alerts`) et Grafana.

**Grafana :** source de données `Prometheus` et tableau de bord « Infrastructure salle 202 » (18 panneaux : agrégats, port-channels Cisco, RAM, disque, ZFS, CPU, trafic) chargés par fichiers (`/etc/grafana/provisioning`, `/var/lib/grafana/dashboards`). Statistiques anonymes et inscription désactivées dans `/etc/default/grafana-server`. Le mot de passe administrateur est aléatoire et stocké dans `/root/grafana-admin.txt` du CT 103 (droits 600) : pour le lire, `pct exec 103 -- cat /root/grafana-admin.txt` sur host2. Le changement du mot de passe par défaut se fait par l'API de Grafana (`PUT /api/user/password`), car l'outil en ligne de commande échouait à ouvrir la base ; mes premiers essais ont déclenché le verrouillage anti-bruteforce de 5 minutes, d'où quelques minutes d'attente.

Redirection du port 3000 ajoutée sur le routeur **après** le changement du mot de passe, pour ne jamais exposer Grafana avec le mot de passe par défaut :
```bash
cp /etc/nftables.conf /root/nftables.conf.avant-3000
# chaîne prerouting : iifname "wan" tcp dport 3000 dnat to 192.168.10.30:3000
nft -c -f /etc/nftables.conf && systemctl restart nftables
```
Accès : `http://10.202.96.8:3000/`. Vérification : les 18 panneaux du tableau de bord retournent des données (agrégats à 2, Po1 à Po3 up, RAM, disque, trafic) ; les pools ZFS sont presque vides (0 % selon `zpool list`).

## 6. Reste à faire

- Décider du `save` sur le HPE (compte `sae`).
- Cluster : 3e voix (QDevice) dès que la machine arrive ; 2e lien corosync sur le VLAN 10.
- Mises à jour des 233 paquets : après le 3e vote (un redémarrage de nœud coupe le quorum à 2 nœuds).
- Les Proxmox dans le VLAN 10 : bascule de l'IP de management à faire après le QDevice.
- Notifications des alertes (mail, etc.) : à brancher quand un canal aura été choisi.
- Mot de passe `enable` et accès SSH du Cisco : à configurer.
- Hyper-V : ajouter **HyperV-3** (script d'accès, `sysprep`, domaine, disques S2D, cluster) et refaire les tests à 3 nœuds ; tests avec une VM ayant un système ; séparer les nœuds sur plusieurs serveurs physiques (voir 4.12 et le journal).
- Hyper-V, nettoyage : instantanés `avant-hyperv` et `avant-sysprep` (VM 104 et 105), `vm-test` et `Vol2`, route temporaire de host1, redirecteur DNS du contrôleur de domaine vers `10.202.96.3`.

## 7. Limites connues et points de vigilance (à signaler dans le rapport)

| Sujet | Constat | Conséquence |
|---|---|---|
| Quorum du cluster | 2 nœuds, 2 votes sur 2, pas de QDevice (prévu sur `10.202.96.7`). Un nœud avait été ajouté à la main dans `corosync.conf` (voir 4.5), corrigé. | Un nœud arrêté ou redémarré fait perdre le quorum à l'autre. Mises à jour et redémarrages à faire après le QDevice. |
| Stockage | ZFS posé sur un volume LVM, lui-même sur un disque virtuel du RAID matériel PERC H730P. | ZFS ne voit pas les disques physiques : il détecte les erreurs mais ne peut pas se réparer seul. Aucune réplication entre nœuds. |
| Services exposés à la salle | Le routeur NAT redirige les ports 80 (page de l'infra), 3000 (Grafana) et 3001 (Uptime Kuma) vers le VLAN 10. | Accessibles depuis tout `10.202.0.0/16`, protégés par un compte, **mais en HTTP sans chiffrement** : les mots de passe circulent en clair sur le réseau de la salle. Acceptable en laboratoire. |
| Cisco | Pas de mot de passe `enable`, pas d'utilisateur ni de SSH. SNMP en lecture seule avec une communauté (v2c), limitée à `192.168.10.30` par liste d'accès. | Accès complet pour quiconque a la console. SNMP v2c n'est pas chiffré (SNMPv3 serait mieux). |
| HPE | Config enregistrée en flash différente de la config en cours : le compte `sae` n'y figure pas. Nos ajouts (VLANs, agrégat, ports 5 et 20) ne sont pas enregistrés. | Un redémarrage du HPE perd l'agrégat vers le Cisco. À trancher par le responsable du switch (équipement de toute la salle). |
| Alertes | Les 7 règles Prometheus n'envoient aucune notification. | Il faut ouvrir Grafana pour les voir. |
| SR-IOV | Disponible sur host2 seulement (BIOS de host1 : non exposé). Aucune VF créée. `nic2` porte l'administration, `nic3` est sans câble. | Pas utilisable en l'état pour la VM XCP-ng sur host1. |
| Disponibilité du routeur | Le routeur NAT (CT 101) est sur host2, sans haute disponibilité. | Si host2 tombe, les VLANs perdent Internet jusqu'à son retour. |


## 8. Captures (preuves)

Relevées le 15/12/2026. Aucune ne contient de mot de passe.

### Cluster, haute disponibilité et réplication
![Cluster Proxmox](images/infra/proxmox-routeur-dns/01-cluster-proxmox.png)
![Haute disponibilité](images/infra/proxmox-routeur-dns/02-haute-disponibilite.png)
![Réplication ZFS](images/infra/proxmox-routeur-dns/03-replication-zfs.png)
![Ressources des noeuds](images/infra/proxmox-routeur-dns/14-ressources-noeuds-proxmox.png)

### Réseau du socle (agrégats LACP, ponts VLAN)
![Bond LACP host1](images/infra/proxmox-routeur-dns/04-bond-lacp-host1.png)
![Bond LACP host2](images/infra/proxmox-routeur-dns/05-bond-lacp-host2.png)
![Ponts VLAN host1](images/infra/proxmox-routeur-dns/06-ponts-vlan-host1.png)

### Stockage et sauvegardes
![Stockage Proxmox](images/infra/proxmox-routeur-dns/07-stockage-proxmox.png)
![Pool ZFS tank](images/infra/proxmox-routeur-dns/08-zfs-pool-tank.png)
![Sauvegardes PBS](images/infra/proxmox-routeur-dns/09-sauvegardes-pbs.png)
![Planification des sauvegardes](images/infra/proxmox-routeur-dns/15-sauvegardes-planification.png)
![Machines virtuelles](images/infra/proxmox-routeur-dns/10-machines-virtuelles.png)

### Routeur : NAT, DHCP, DNS
![NAT nftables](images/infra/proxmox-routeur-dns/11-routeur-nat-nftables.png)
![DHCP VLAN 40](images/infra/proxmox-routeur-dns/12-routeur-dhcp-vlan40.png)
![DNS proxmox1.cloud.fr](images/infra/proxmox-routeur-dns/13-dns-proxmox1-cloud-fr.png)

### Commutateurs Cisco et HPE
![Cisco EtherChannel / trunk](images/infra/switchs-cisco-hpe/20-cisco-etherchannel-trunk.png)
![Cisco STP / VLANs](images/infra/switchs-cisco-hpe/21-cisco-stp-vlans.png)
![HPE agrégat / STP](images/infra/switchs-cisco-hpe/22-hpe-agregat-stp.png)

### Supervision (Prometheus)
![Cibles toutes UP](images/infra/supervision/prometheus-cibles-toutes-UP.png)
![Règles d'alerte](images/infra/supervision/prometheus-regles-alertes.png)

### Carte réseau 3D (iso2mesh)
![Toutes les couches](images/infra/carte-iso2mesh/carte-1-toutes-les-couches.png)
![Couche 1 - physique](images/infra/carte-iso2mesh/carte-2-couche1-physique.png)
![Couche 2 - commutation](images/infra/carte-iso2mesh/carte-3-couche2-commutation.png)
![Couche 3 - adressage](images/infra/carte-iso2mesh/carte-4-couche3-adressage.png)
![Toutes les couches avec étiquettes](images/infra/carte-iso2mesh/carte-5-toutes-couches-avec-etiquettes.png)
