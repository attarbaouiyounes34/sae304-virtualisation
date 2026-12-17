# SAÉ 3.04 : installation de XCP-ng 8.3 LTS

> **Réalisé par :** Younes

*Réalisé par ATTARBAOUI Younes*

## Introduction

Ce guide permet à un technicien d'installer un hôte XCP-ng 8.3 LTS dans une machine virtuelle Proxmox VE, puis de vérifier qu'il est utilisable. XCP-ng est un hyperviseur libre basé sur Xen. Faute de serveur dédié, il est installé ici en **virtualisation imbriquée** : un hyperviseur tourne dans une VM d'un autre hyperviseur.

Ce montage convient pour tester les fonctions (pool, stockage partagé, migration, haute disponibilité). Il ne convient ni à la production ni à des mesures de performance, car le disque et la carte réseau sont émulés.

```
host2 (Proxmox VE 9.2.2, AMD EPYC 7302P, 192.168.10.12)
 └── VM 200 "xcpng1" : 8 vCPU, 32 Gio de RAM, disque 100 Go
      carte E1000 sur vmbr1, VLAN 20
      IP 192.168.20.21/24, passerelle 192.168.20.253
```

### Prérequis

- un accès `root` à l'hôte Proxmox (interface web et shell) ;
- au moins 32 Gio de RAM et 100 Go de stockage disponibles ;
- un bridge Proxmox qui transporte le VLAN prévu, et un routeur sur ce VLAN ;
- un accès Internet depuis l'hôte Proxmox pour télécharger l'ISO.

### Paramètres à adapter

| Paramètre | Valeur utilisée |
|---|---|
| Identifiant et nom de la VM | 200, xcpng1 |
| Stockage du disque virtuel | local-zfs |
| Bridge et VLAN | vmbr1, tag 20 |
| Adresse, masque, passerelle | 192.168.20.21, 255.255.255.0, 192.168.20.253 |
| Serveur DNS | 10.255.255.200 |
| Serveur NTP | pool.ntp.org |

## 1.1 Préparation sur Proxmox

Les commandes de cette partie se tapent dans le shell de l'hôte Proxmox (*host2 > Shell* dans l'interface web).

### 1. Vérifier l'hôte

L'objectif est d'éviter un échec en cours d'installation : virtualisation imbriquée absente, mémoire insuffisante ou identifiant déjà pris.

```
cat /sys/module/kvm_amd/parameters/nested
free -h
pvesm status
qm list; pct list
pvecm status
```

| Commande | Résultat attendu |
|---|---|
| `cat .../nested` | `1` ou `Y` : le nested est actif (sur Intel, le module est `kvm_intel`) |
| `free -h` | la colonne *available* dépasse la RAM prévue pour la VM |
| `pvesm status` | le stockage visé est actif et a assez de place |
| `qm list; pct list` | l'identifiant choisi n'apparaît pas |
| `pvecm status` | en cluster, la ligne *Quorate* indique `Yes` |

`qm list` ne montre que les VM du nœud courant. En cluster, l'identifiant doit être libre sur tous les nœuds.

Depuis un poste d'administration, vérifier ensuite que la passerelle répond et que l'adresse prévue est libre :

```
ping -c 3 192.168.20.253
ping -c 3 192.168.20.21
```

![](../images/xcpng/P01-01-verif-reseau.png)

*Figure 1 : la passerelle répond, l'adresse .21 ne répond pas*

La passerelle doit répondre. L'absence de réponse de `.21` indique qu'aucune machine active ne semble utiliser cette adresse.

### 2. Télécharger et contrôler l'ISO

L'ISO est placée dans le répertoire des images de Proxmox. La somme de contrôle SHA256 permet de vérifier que le fichier n'a pas été corrompu ou modifié.

```
cd /var/lib/vz/template/iso/
wget -O xcp-ng-8.3.0-20260806.iso \
 "https://mirrors.xcp-ng.org/isos/8.3/xcp-ng-8.3.0-20260806.iso?https=1"
wget -qO- "https://mirrors.xcp-ng.org/isos/8.3/SHA256SUMS?https=1" | grep 20260806
sha256sum xcp-ng-8.3.0-20260806.iso
```

Comparer la ligne du fichier `xcp-ng-8.3.0-20260806.iso` (et non celle de la version *netinstall*) avec le résultat de `sha256sum`. Les deux doivent être identiques :

```
1d06e2d88a0fbf9a38384aa46637fd5d1ad568ba0df7ab3ed95fb047655f22e6
```

En cas de différence, supprimer le fichier et le télécharger à nouveau.

### 3. Créer la VM

La VM est créée en une seule commande, ce qui permet de la reproduire à l'identique.

```
qm create 200 --name xcpng1 --ostype l26 --bios seabios \
  --cpu host --sockets 1 --cores 8 --memory 32768 --balloon 0 \
  --scsihw lsi --scsi0 local-zfs:100 \
  --ide2 local:iso/xcp-ng-8.3.0-20260806.iso,media=cdrom \
  --net0 e1000,bridge=vmbr1,tag=20,firewall=0 \
  --boot 'order=scsi0;ide2'
qm start 200
qm config 200
```

| Option | Rôle |
|---|---|
| `--ostype l26` | système invité de type Linux |
| `--cpu host` | transmet à XCP-ng les instructions de virtualisation du processeur |
| `--memory 32768 --balloon 0` | 32 Gio fixes : la RAM d'un hyperviseur ne doit pas varier |
| `--bios seabios` | démarrage BIOS classique |
| `--scsihw lsi`, `e1000` | matériel émulé reconnu par XCP-ng, qui ne gère pas VirtIO ici |
| `--scsi0 local-zfs:100` | crée un disque neuf de 100 Go, sans toucher aux disques existants |
| `tag=20` | place la carte réseau dans le VLAN 20 |
| `firewall=0` | évite le filtrage des futures VM imbriquées |
| `order=scsi0;ide2` | le disque vide est ignoré, la VM démarre donc sur l'ISO |

La commande `qm config 200` affiche la configuration : la relire avant de continuer.

![](../images/xcpng/P01-02-config-vm.png)

*Figure 2 : création et configuration de la VM 200*

## 1.2 Installation de XCP-ng

Ouvrir *VM 200 > Console* dans l'interface Proxmox. L'installateur se pilote uniquement au clavier :

- `Tab` passe d'un élément à l'autre ;
- les flèches parcourent une liste ;
- `Espace` coche une case ou un choix ;
- `Entrée` valide le bouton sélectionné.

Au premier écran, choisir le clavier `fr`. Sinon le mot de passe risque d'être saisi en QWERTY.

### 1. Accueil et licence

L'écran d'accueil rappelle que les disques sélectionnés seront effacés. Dans la VM, seul le disque virtuel est visible. Valider avec *Ok*.

![](../images/xcpng/P01-03-accueil.png)

*Figure 3 : écran d'accueil de l'installateur*

Lire la licence puis choisir *Accept EUA*.

![](../images/xcpng/P01-04-licence.png)

*Figure 4 : acceptation du contrat de licence*

### 2. Disque d'installation

Choisir `sda` (100 Go, *QEMU HARDDISK*). C'est le disque système de XCP-ng.

![](../images/xcpng/P01-05-disque.png)

*Figure 5 : choix du disque système*

### 3. Stockage des machines virtuelles

Laisser `sda` coché : un dépôt de stockage (*Storage Repository*) sera créé dans l'espace restant pour accueillir les disques des VM.

![](../images/xcpng/P01-06-stockage-vm.png)

*Figure 6 : disque utilisé pour le stockage des VM*

Choisir le type **EXT** :

| Type | Fonctionnement |
|---|---|
| EXT | allocation fine : un disque de VM n'occupe que l'espace réellement écrit |
| LVM | allocation épaisse : tout l'espace est réservé dès la création |

![](../images/xcpng/P01-07-type-stockage.png)

*Figure 7 : choix du type de stockage EXT*

### 4. Source d'installation

Choisir *Local media* : les paquets sont lus depuis l'ISO.

![](../images/xcpng/P01-08-source.png)

*Figure 8 : installation depuis le média local*

La vérification du média peut être ignorée (*Skip verification*) puisque l'empreinte de l'ISO a déjà été contrôlée.

![](../images/xcpng/P01-09-verif-media.png)

*Figure 9 : vérification du média ignorée*

### 5. Mot de passe root

Saisir deux fois un mot de passe robuste. Il sert à la console, à SSH et à l'interface web. Le conserver dans un gestionnaire de mots de passe, jamais dans la documentation.

### 6. Configuration réseau

Cette interface est l'interface de gestion de l'hôte. Choisir **IPv4**.

![](../images/xcpng/P01-10-ipv4.png)

*Figure 10 : choix du protocole IPv4*

L'écran propose DHCP par défaut. Un hyperviseur doit garder la même adresse : se placer sur *Static configuration*, appuyer sur `Espace`, puis remplir l'adresse, le masque et la passerelle.

Laisser `Use VLAN` **décoché**. Proxmox ajoute déjà le tag 20 sur la carte de la VM ; un second tag dans XCP-ng couperait le réseau (double étiquetage). Sur un serveur physique relié à un port *trunk*, ce serait différent.

![](../images/xcpng/P01-11-ip-statique.png)

*Figure 11 : adresse fixe de l'interface de gestion*

### 7. Nom d'hôte et DNS

Saisir le nom `xcpng1` et le serveur DNS. Chaque hôte d'un futur pool doit avoir un nom différent.

![](../images/xcpng/P01-12-nom-dns.png)

*Figure 12 : nom d'hôte et serveur DNS*

### 8. Fuseau horaire et NTP

Choisir la région *Europe*, puis la ville *Paris*.

![](../images/xcpng/P01-13-fuseau-region.png)

*Figure 13 : choix de la région*

![](../images/xcpng/P01-14-fuseau-ville.png)

*Figure 14 : choix de la ville*

Les hôtes d'un pool doivent avoir des horloges synchronisées. Choisir *Provide NTP servers manually*.

![](../images/xcpng/P01-15-ntp-mode.png)

*Figure 15 : configuration manuelle du NTP*

Saisir `pool.ntp.org`, ou le serveur NTP de l'établissement s'il y en a un.

![](../images/xcpng/P01-16-ntp-serveur.png)

*Figure 16 : serveur NTP*

### 9. Lancer l'installation

Confirmer avec *Install XCP-ng* et attendre la fin de la copie, puis redémarrer. La VM démarre alors sur le disque. Si l'installateur réapparaît, retirer l'ISO depuis le shell Proxmox :

```
qm set 200 --ide2 none,media=cdrom
```

## 1.3 Vérifications après installation

### 1. Console de l'hôte

Au démarrage, l'écran `xsconsole` s'affiche. Vérifier l'adresse, le masque et la passerelle dans la partie droite. En cas d'erreur, ils se corrigent dans le menu *Network and Management Interface*.

![](../images/xcpng/P01-17-console.png)

*Figure 17 : console xsconsole après redémarrage*

### 2. Interface web XO Lite

Depuis un poste d'administration, ouvrir `https://192.168.20.21`. Le navigateur signale un certificat auto-signé : c'est attendu sur une installation neuve. Se connecter avec `root`.

Le tableau de bord doit montrer un hôte actif, avec le nombre de CPU et la mémoire attribués à la VM.

![](../images/xcpng/P01-18-xolite.png)

*Figure 18 : tableau de bord XO Lite*

### 3. Contrôles en SSH

```
ssh root@192.168.20.21
cat /etc/redhat-release
xl info | grep virt_caps
xe sr-list type=ext
```

À la première connexion, SSH demande de valider l'empreinte de l'hôte.

![](../images/xcpng/P01-19-controles.png)

*Figure 19 : version, capacités de virtualisation et stockage*

| Commande | Résultat attendu |
|---|---|
| `cat /etc/redhat-release` | XCP-ng release 8.3.0 |
| `xl info` | `virt_caps` contient `hvm` : l'hôte peut lancer des VM |
| `xe sr-list type=ext` | le dépôt *Local storage* est présent |

### 4. Avant de former un pool

Contrôler la synchronisation de l'heure ; une source précédée de `^*` est celle utilisée :

```
chronyc sources
```

Mettre aussi l'hôte à jour et s'assurer que tous les hôtes du futur pool ont le même niveau de mise à jour.

## Conclusion

L'hôte `xcpng1` est installé, joignable en SSH et par XO Lite, et capable d'exécuter des machines virtuelles. La suite consiste à déployer Xen Orchestra pour l'administrer, à créer des VM de test, puis à ajouter un second hôte pour former un pool.

## Documentation officielle (éditeur)

Pour vérification :

- XCP-ng, documentation générale : https://docs.xcp-ng.org/
- XCP-ng, prérequis et installation : https://docs.xcp-ng.org/installation/install-xcp-ng/
- XCP-ng, réseau (VLAN, Open vSwitch, bonds) : https://docs.xcp-ng.org/networking/
