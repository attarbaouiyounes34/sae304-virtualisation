# Installer proxmox

> **Réalisé par :** Florent


# Post-Install
- default port : 8006 , default username : root , mdp choisi à l'installation 

# Le mettre direct dans un vlan 
Édite le fichier :

```
nano /etc/network/interfaces
```

Remplace le bloc `vmbr0` par ceci :

```
auto lo
iface lo inet loopback

iface nic0 inet manual

auto vmbr0
iface vmbr0 inet manual
        bridge-ports nic0
        bridge-stp off
        bridge-fd 0
        bridge-vlan-aware yes
        bridge-vids 2-4094

auto vmbr0.201
iface vmbr0.201 inet static
        address 192.168.201.11/24
        gateway 192.168.201.254

iface nic1 inet manual

source /etc/network/interfaces.d/*
```

vmbr0 le pont, nic0 le port ethernet 


# Mettre a jour les sources de majs
## Supprimer les lignes de ces fichiers (payant)
```
nano /etc/apt/sources.list.d/ceph.sources 
nano /etc/apt/sources.list.d/pve-enterprise.sources
```


## Ajouter le dépôt "No-Subscription" (Gratuit)


```
nano /etc/apt/sources.list.d/pve-no-sub.list
```

Colle cette ligne à l'intérieur :

```
deb http://download.proxmox.com/debian/pve trixie pve-no-subscription
```


# Création du Cluster Proxmox

Avant d'ajouter le Raspberry Pi, tes deux serveurs Proxmox doivent former un cluster.

Sur le **Nœud A** (le principal) : 
- Va dans **Datacenter** > **Cluster** > **Create Cluster**
- Donne-lui un nom (ex: `MonCluster`) et clique sur **Create**.
- Une fois créé, clique sur **Join Information** et copie le code (Join Config).
Sur le **Nœud B** :
- Va dans **Datacenter** > **Cluster** > **Join Cluster**.
- Colle les informations du Nœud A, saisis le mot de passe `root` du Nœud A et valide


## Connexion entre les noeuds :

## Corum 

sur le raspberry pi : 
- apt install corosync-qnetd
sur les proxmox :
- apt install corosync-qdevice

https://wiki.blablalinux.be/fr/pve-corosync-external-vote




## Créer un user root sur le raspberry 
```
sudo passwd root

sudo nano /etc/ssh/sshd_config
Cherche la ligne `#PermitRootLogin prohibit-password` (ou similaire).
Remplace-la par : `PermitRootLogin yes` (enlève bien le `#` au début).
```

reboot le pi 


pour installer le pi , depuis un des servs : 
	pvecm qdevice setup IP -f


voir si c'est bon :
```
pvecm status
```


# Créer un user root 

aller dans datacenter user add 

aller sur le proxmox concerné et taper 

```
pveum acl modify / --users monadmin@pve --roles Administrator

```

# Load balancer

# 1 : Créer les disques ZFS 

sur chacun des proxmox, dans disques et ZFS, créer un stockage, AVEC LE MEME NOM SUR LES 2 

# 2. Déclarer le storage ZFS dans Proxmox (si pas déjà fait)

`Datacenter → Storage → Add → ZFS`, coché sur les deux nœuds. Un seul storage ID commun.


# Dans la vm , passer le disque sur le zfs 

puis dans replication, l'activer 


```bash
pvesr run --id 100-0 --verbose
```