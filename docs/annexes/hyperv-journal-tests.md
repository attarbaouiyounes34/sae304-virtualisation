# Journal de tests Hyper-V (nested sur Proxmox)

> **Réalisé par :** Maxime

> Annexe : installation d'Hyper-V en imbriqué, cluster, stockage, migration et haute disponibilité (tickets **KAN-17 à KAN-21**).
> Dernière mise à jour : 2026-12-14 (les heures « vers » sont approximatives ; seule l'heure des instantanés, 09:11, est relevée). Ce document sépare strictement ce qui est **constaté** (commande + résultat) de ce qui est **à faire** (commande prête, pas encore exécutée). Aucun résultat n'est inscrit sans avoir été obtenu.
>
> **Réserve sur les tickets :** les tickets KAN-17 à KAN-21 n'ont pas pu être lus (le Jira connecté ne contient que le projet `SS022`). Le découpage ci-dessous suit l'ordre de la demande : 17 = installation nested, 18 = cluster, 19 = stockage, 20 = migration, 21 = HA. À recaler sur les vrais intitulés.

## Synthèse (14/12, fin de journée)

| Ticket (ordre supposé) | Sujet | État | Résultat clé |
|---|---|---|---|
| KAN-17 | Installation d'Hyper-V en imbriqué | **Fait sur HyperV-1 et HyperV-2** ; HyperV-3 à faire | rôle installé, VM imbriquée démarrée sur chaque nœud |
| KAN-18 | Cluster de basculement | **Fait à 2 nœuds** (`HVCLU`, `192.168.40.20`, témoin de partage de fichiers) ; 3e nœud à ajouter | `Test-Cluster` : approuvé avec 1 avertissement réseau ; panne d'un nœud détectée en 45 s |
| KAN-19 | Stockage partagé (S2D) | **Fait à 2 nœuds** (pool 158 Go, `Vol1` 30 Go, `Vol2` 16 Go) | écriture/relecture vérifiées par empreinte ; coupure du propriétaire pendant une écriture : 38 s d'arrêt puis reprise |
| KAN-20 | Migration | **Fait** (VM de test sans système) | live : 4,7 s, indisponibilité 1,0 s ; rapide : 1,9 s ; stockage : 19,5 s |
| KAN-21 | Haute disponibilité | **Fait** | panne brutale : 250 s par défaut, **41 s** avec une période de résilience de 30 s ; retour automatique au propriétaire préféré en 27 s |

**Obstacle principal rencontré :** les 3 VM, clonées sans `sysprep`, avaient le même SID machine, ce qui a empêché un domaine puis un cluster de fonctionner (détail en section 4). Résolu par un contrôleur de domaine généralisé et le `sysprep` des nœuds.

**Reste à faire :** (1) **HyperV-3** : exécuter le script d'accès dans sa console, puis `sysprep`, jonction au domaine, deux disques de 40 Go, ajout au cluster et à S2D, puis refaire les tests à 3 nœuds ; (2) **tests avec une VM disposant d'un système** (ping continu pendant une migration, service qui répond après une panne) ; (3) **séparer les domaines de panne** : les 3 nœuds sont sur host1 ; (4) **nettoyage** (ci-dessous).

**Éléments temporaires ou à nettoyer :**
- instantanés Proxmox `avant-hyperv` (VM 104 et 105) et `avant-sysprep` (VM 104 et 105) : à supprimer une fois le laboratoire validé (`qm delsnapshot <id> <nom>`), ils retiennent de l'espace ZFS ;
- route temporaire sur host1 vers le VLAN 40 (`ip route replace 192.168.40.0/24 via 192.168.10.253 dev vmbr1.10`), perdue au redémarrage ;
- la VM de test `vm-test` et le volume `Vol2` (disque de test de la migration de stockage), dans le cluster ;
- réglage de laboratoire `ResiliencyDefaultPeriod = 30` (valeur par défaut : 240) ;
- les clés SSH d'accès aux VM (`hyperv-tests`) et le serveur SSH des VM Windows : retrait décrit à la section 8 ;
- les mots de passe aléatoires du laboratoire (`/root/hv-secrets` sur host1 : `dsrm`, `svc-lab`, `dc-admin`, `node-admin`) ; le mot de passe de l'administrateur local des nœuds (`node-admin`) a remplacé celui qu'avait choisi le propriétaire des VM lors du `sysprep` ;
- fichier de réponses `unattend.xml` qui contenait un mot de passe, et scripts temporaires copiés sur les VM : **supprimés le 14/12** sur HyperV-1, HyperV-2 et HyperV-DC (y compris les copies de `C:\Windows\Panther`) ; vérification : plus aucun fichier du dossier `Panther` ne contient de mot de passe en clair.

## 1. Environnement (constaté le 2026-12-14)

| | HyperV-1 | HyperV-2 | HyperV-3 |
|---|---|---|---|
| Identifiant Proxmox | 104 | 105 | 107 |
| Nœud physique | host1 | host1 | host1 |
| Adresse IP (VLAN 40) | `192.168.40.10` (fixe, réglée dans Windows) | `192.168.40.11` (DHCP réservé) | `192.168.40.12` (DHCP réservé) |
| Adresse MAC | `BC:24:11:86:F1:57` | `BC:24:11:79:01:50` | `BC:24:11:81:89:F9` |
| Processeur | `host`, 4 sockets × 8 cœurs (32 vCPU) | idem | idem |
| RAM | 24 Go | 24 Go | 24 Go |
| Disque système | 32 Go (`ide0`, ZFS `local-zfs`), environ 10 Go écrits | idem (9,7 Go) | idem (10,6 Go) |
| Firmware / machine | OVMF (UEFI), `q35`, TPM 2.0 | idem | idem |
| Carte réseau | `e1000`, pont `vmbr1`, VLAN 40, pare-feu Proxmox désactivé | idem | idem |
| État | démarrée | démarrée | démarrée |

- **Système (constaté par SSH le 14/12) :** Windows Server 2025 **Datacenter Evaluation**, build 26100, français (ISO `26100.32230...SERVER_EVAL_x64FRE_fr-fr`). L'édition Datacenter permet les Espaces de stockage direct (option A du KAN-19). Compte administrateur local : **`Administrateur`** (Windows en français, pas `Administrator`).
- **Noms d'ordinateur :** les 3 VM, clonées du même modèle, portaient **le même nom** (`WIN-B5216FAQ2CC`), ce qui empêche de créer un cluster. HyperV-1 et HyperV-2 ont été renommées le 14/12 (`HyperV-1`, `HyperV-2`). **HyperV-3 reste à renommer** (`Rename-Computer -NewName HyperV-3`). Les clones partagent aussi probablement le même identifiant de sécurité (SID) : sans effet sur un cluster, mais à connaître avant une jonction à un domaine.
- **Réseau du VLAN 40 :** `192.168.40.0/24`, passerelle `192.168.40.253` (routeur NAT, CT 101), DNS `10.255.255.200`. Internet par NAT. Le VLAN 40 ne peut pas joindre le VLAN 10 ; le VLAN 10 voit le VLAN 40. DHCP du VLAN 40 : plage `.100` à `.199`, réservations `.10`, `.11`, `.12` par adresse MAC.
- **Adresses libres proposées pour la suite :** cluster `192.168.40.20`, contrôleur de domaine éventuel `192.168.40.21`, stockage éventuel `192.168.40.22`.
- **Accès Windows :** pas d'agent invité QEMU. Depuis le 14/12, **SSH par clé dédiée** (`hyperv-tests@host1`) sur **HyperV-1** (`192.168.40.10`) et **HyperV-2** (`192.168.40.11`), compte `Administrateur`, depuis host1 uniquement (section 8). **HyperV-3** n'a pas encore reçu le script (le serveur n'a enregistré que 2 téléchargements) : tant que ce n'est pas fait, ses commandes sont à exécuter dans la console Proxmox.
- **Contrôleur de domaine (créé le 14/12) :** VM **108 `HyperV-DC`** sur **host2** (2 vCPU, 4 Go, `192.168.40.21`, adresse réservée en DHCP), domaine **`hv.lab`** (NetBIOS `HVLAB`, niveau Windows Server 2025), DNS du domaine avec transmission vers `10.255.255.200`. Compte de service `svc-lab` (administrateur du domaine) pour les automatisations. **Les mots de passe sont aléatoires et rangés sur host1, dossier `/root/hv-secrets` (droits 600) : `dsrm` (restauration AD), `svc-lab`, `dc-admin` (mot de passe de l'administrateur du domaine `HVLAB\Administrateur`).** Ils ne figurent pas dans ce document.
- **Disques de stockage (ajoutés le 14/12) :** HyperV-1 et HyperV-2 ont chacune 2 disques SATA de 40 Go (`sata1`, `sata2`, numéros de série `HV1S2D1`/`HV1S2D2` et `HV2S2D1`/`HV2S2D2`, ZFS léger, vus par Windows comme `SATA / SSD`), destinés aux Espaces de stockage direct (KAN-19).
- **Sauvegardes :** les 3 VM sont sauvegardées chaque nuit à 2 h vers PBS (`g8-pbs`) ; la tâche du 14/12 à 02:00 est en succès sur les 3 nœuds physiques. **Point d'attention :** le lien réseau de g8 est négocié à **100 Mbit/s** (relevé le 14/12), ce qui allonge les sauvegardes complètes.

## 2. Historique constaté

| Date | Fait | Source |
|---|---|---|
| 2026-12-09 | VM HyperV-1 créée (modèle 106, clone 104), CPU `x86-64-v2-AES`, VLAN 40 | tâches Proxmox |
| 2026-12-09 | Windows installé sur HyperV-1, IP fixée à la main sur `192.168.40.10` | observé (ARP du routeur) |
| 2026-12-10 | VM HyperV-2 et HyperV-3 en APIPA (aucun DHCP sur le VLAN) ; DHCP du VLAN 40 installé dans le routeur avec réservations `.11` et `.12` ; baux obtenus | journal dnsmasq |
| 2026-12-10 | Relevé : seul HyperV-1 en CPU `host` ; 3 VM à 32 Go de RAM sur host1 (113 Go utilisés sur 125) | `qm config`, `free` |
| 2026-12-14 | Relevé : les 3 VM sont en CPU `host`, RAM ramenée à 24 Go, host1 à 90 Go utilisés (35 Go disponibles) | `qm config`, `free` |
| 2026-12-14 08:50 | Script d'accès SSH exécuté sur 2 VM sur 3 (HyperV-1 et HyperV-2) | journal du serveur web temporaire |
| 2026-12-14 09:11 | Instantanés Proxmox `avant-hyperv` sur les VM 104 et 105 (ZFS, sans la RAM) | `qm snapshot` |
| 2026-12-14 vers 09:12 | HyperV-1 et HyperV-2 renommées, rôle **Hyper-V installé** (`Install-WindowsFeature`, redémarrage) | SSH |
| 2026-12-14 vers 09:15 | Test T17.3 : une VM imbriquée démarre sur HyperV-1 et sur HyperV-2 | SSH |

## 3. KAN-17 : installation d'Hyper-V en imbriqué

**Objectif :** disposer de 3 hôtes Hyper-V fonctionnels, chacun étant une VM Proxmox.

**Prérequis Proxmox (constatés, tous remplis) :**

| Prérequis | Valeur | Commande de vérification | État |
|---|---|---|---|
| Virtualisation imbriquée AMD | `1` sur host1 et host2 | `cat /sys/module/kvm_amd/parameters/nested` | OK |
| Type de processeur de la VM | `host` sur 104, 105 et 107 | `qm config <id> \| grep cpu` | OK |
| Firmware UEFI + `q35` + TPM 2.0 | présent | `qm config <id>` | OK |
| Mémoire disponible sur le nœud | 35 Go libres sur host1 | `free -g` | OK, mais tendu (voir section 9) |

**Procédure dans Windows (à exécuter, PowerShell administrateur) :**
```powershell
# 1. Vérifier que Windows voit la virtualisation
systeminfo | Select-String "Hyper-V"
Get-CimInstance Win32_Processor | Select Name, VirtualizationFirmwareEnabled

# 2. Installer le rôle Hyper-V et redémarrer
Install-WindowsFeature -Name Hyper-V -IncludeManagementTools -Restart

# 3. Après redémarrage
Get-WindowsFeature Hyper-V
Get-VMHost | Select Name, LogicalProcessorCount, MemoryCapacity
```

**Tests :**

| # | Test | Attendu | Résultat |
|---|---|---|---|
| T17.1 | `systeminfo` après installation | « Un hyperviseur a été détecté » | **OK** sur HyperV-1 et HyperV-2 (message obtenu : « Un hyperviseur a été détecté. Les fonctionnalités nécessaires à Hyper-V ne seront pas affichées. ») ; HyperV-3 : à faire |
| T17.2 | `Get-WindowsFeature Hyper-V` | `Installed` sur les 3 VM | **OK** sur HyperV-1 et HyperV-2 (`Installed`, service `vmms` en cours d'exécution, `Get-VMHost` : 32 processeurs logiques, 23,9 Go) ; HyperV-3 : à faire |
| T17.3 | Création d'une VM de test génération 2 (1 Go, sans disque) et démarrage | état `Running` | **OK** sur HyperV-1 et HyperV-2 : état `Running` après 20 s, 1 processeur, 1 024 Mo, puis VM supprimée ; HyperV-3 : à faire |

```powershell
New-VM -Name test-nested -Generation 2 -MemoryStartupBytes 1GB -NoVHD
Set-VMFirmware -VMName test-nested -EnableSecureBoot Off
Start-VM test-nested ; Start-Sleep 10 ; Get-VM test-nested | Select Name, State
Stop-VM test-nested -TurnOff ; Remove-VM test-nested -Force
```

**Constats de l'installation (14/12) :**
- **Un redémarrage suffit** : renommage et rôle Hyper-V installés en une seule fois (`Rename-Computer` puis `Install-WindowsFeature Hyper-V -IncludeManagementTools -Restart`), machines revenues en SSH en moins de 30 secondes d'attente de ma part (le redémarrage lui-même a duré davantage).
- **La sécurité basée sur la virtualisation (VBS) apparaît « en cours d'exécution »** dans `systeminfo` sur les deux VM. Elle ajoute un niveau de virtualisation de plus et peut ralentir les VM imbriquées : à mesurer au KAN-19 (débit) avant de décider de la désactiver.
- **Points de retour :** instantanés Proxmox `avant-hyperv` sur les VM 104 et 105 (à supprimer une fois les tests validés : `qm delsnapshot <id> avant-hyperv`, car ils retiennent de l'espace ZFS tant qu'ils existent). Sauvegardes PBS de la nuit en plus.
- Performances réduites attendues (deux niveaux de virtualisation) ; l'avertissement « Les fonctionnalités nécessaires à Hyper-V ne seront pas affichées » de `systeminfo` est normal quand l'hyperviseur est déjà actif.

## 4. KAN-18 : cluster de basculement (3 nœuds)

**Objectif :** un cluster Windows « Failover Clustering » avec HyperV-1, HyperV-2 et HyperV-3.

**Décision à prendre avant de commencer (voir section 10) :** avec ou sans domaine Active Directory. Un contrôleur de domaine est une 4e VM (2 vCPU, 4 Go). Le cluster **sans domaine** (« workgroup ») existe mais la migration à chaud (KAN-20) n'y est pas supportée ; **avec domaine** tout le scénario est supporté.

**Procédure (à exécuter) :**
```powershell
# Sur les 3 nœuds
Install-WindowsFeature -Name Failover-Clustering -IncludeManagementTools -Restart

# Depuis un nœud : validation puis création
Test-Cluster -Node HyperV-1,HyperV-2,HyperV-3 -Include "Inventory","Network","System Configuration"
New-Cluster -Name HVCLU -Node HyperV-1,HyperV-2,HyperV-3 -StaticAddress 192.168.40.20
Get-ClusterNode | Select Name, State
```

**Tests :**

| # | Test | Attendu | Résultat |
|---|---|---|---|
| T18.1 | `Test-Cluster` | aucun échec bloquant (avertissements réseau et stockage possibles) | **OK avec avertissement** (14/12, 2 nœuds) : résultat `ClusterConditionallyApproved`, un seul avertissement « Réseau - Valider la communication réseau » (une seule carte réseau par nœud). Le test échouait avant le `sysprep` (« Accès refusé », SID identiques). |
| T18.2 | `Get-ClusterNode` | tous les nœuds `Up` | **OK** (2 nœuds : `HyperV-1 = Up`, `HyperV-2 = Up`, réseau `192.168.40.0/24`, témoin de partage de fichiers `\\HyperV-DC.hv.lab\Witness`) ; le 3e nœud (HyperV-3) reste à ajouter |
| T18.3 | Couper un nœud côté Proxmox (`qm stop 105`) | le nœud passe `Down`, le cluster reste en quorum | **OK** : 45 s après la coupure brutale de HyperV-2, `HyperV-2 = Down`, cluster toujours joignable ; après `qm start 105`, `HyperV-2 = Up` |
| T18.4 | Ping du nom `HVCLU` / `192.168.40.20` depuis un poste du VLAN 40 | réponse (le pare-feu Windows autorise le ping du cluster) | **OK** (testé depuis un nœud) : `hvclu.hv.lab` se résout en `192.168.40.20`, ping `True`, port du service de cluster (TCP 3343) joignable |

**Quorum :** 3 nœuds, donc majorité à 2. Un témoin de partage de fichiers (`Set-ClusterQuorum -FileShareWitness`) est utile surtout si un nœud est retiré ; à décider avec le stockage (KAN-19).

### État d'avancement du KAN-18 (14/12) : bloqué par des SID en doublon

**Fait :** domaine `hv.lab` créé et refait avec un SID unique (voir ci-dessous), HyperV-1 et HyperV-2 **jointes au domaine**, rôle « Clustering de basculement » installé sur les deux, 2 disques de 40 Go ajoutés à chacune.

**Problème 1 : les machines clonées portent toutes le même SID machine** (`S-1-5-21-3115819180-1006842125-49766864`), parce qu'elles sont des copies de la même installation Windows, sans `sysprep`. Conséquences constatées :
1. **Un contrôleur de domaine cloné de la même image reprend ce SID comme SID de domaine** : la première version de `hv.lab` avait donc un SID de domaine égal au SID local des nœuds. Windows prenait alors les comptes du domaine pour des comptes locaux : toute connexion réseau avec `svc-lab` échouait (journal de sécurité du contrôleur : événement 4625, code `0xC000006D`, alors que la validation du mot de passe sur le contrôleur lui-même réussissait). Vérification : `(Get-ADDomain).DomainSID` identique au SID machine des nœuds.
   **Correction :** nouveau contrôleur (VM 108 recréée à partir de l'instantané de HyperV-2, passée par `sysprep /generalize` avec un fichier de réponses : nom `HyperV-DC`, fuseau, langue). Nouveau SID machine, donc nouveau SID de domaine : `S-1-5-21-1450248449-980039941-633901654`. La jonction des nœuds a alors réussi.
2. **Entre deux nœuds au même SID, l'accès distant est refusé** : depuis le contrôleur de domaine (SID différent), `svc-lab` administre HyperV-1 et HyperV-2 sans problème ; depuis HyperV-1 vers HyperV-2, `Invoke-Command` et `Test-Cluster` répondent « Accès refusé ». Un cluster de basculement exige des SID uniques sur ses nœuds.

**Problème 2 : pièges rencontrés avec l'accès SSH à Windows** (à retenir pour la suite) :
- les guillemets doubles d'une commande passée à `ssh` sont perdus (sysprep a été lancé sans ses options) : toujours copier un fichier `.ps1` et l'exécuter avec `-File` ;
- **les processus lancés dans une session SSH sont tués à sa fermeture** (un premier `sysprep` a été interrompu à mi-parcours, la copie a dû être refaite) : pour une opération longue, passer par une tâche planifiée sous `SYSTEM` ou sous un compte de service ;
- une connexion SSH par clé n'emporte pas de jeton Kerberos transmissible : les opérations Active Directory (`New-Cluster`, jonction) se lancent par une tâche planifiée sous `HVLAB\svc-lab` avec mot de passe.

**Suite prévue (en attente de décision, section 10) :** appliquer `sysprep /generalize` à chaque nœud pour qu'il ait un SID unique, puis les rejoindre au domaine et créer le cluster. Le sysprep **réinitialise le mot de passe de l'administrateur local** de la VM (mot de passe aléatoire fourni par le fichier de réponses, rangé sur host1).

## 5. KAN-19 : stockage partagé

**Objectif :** un stockage commun visible des 3 nœuds pour héberger les disques des machines virtuelles imbriquées (volume partagé de cluster, CSV).

**Options (non tranchées) :**

| Option | Principe | Avantages | Inconvénients |
|---|---|---|---|
| **A. Espaces de stockage direct (S2D)** | chaque VM reçoit 2 à 4 disques virtuels, Windows en fait un volume répliqué | aucune machine de plus ; scénario standard d'un laboratoire imbriqué | exige l'édition **Datacenter** (**présente**, constaté le 14/12), un domaine, et plus de RAM et de disque |
| **B. Cible iSCSI** | une VM ou un conteneur Linux (LIO) expose 2 LUN (volume + témoin) | léger ; proche d'un vrai SAN | un point unique de défaillance ; LIO ne tourne pas dans un conteneur sans privilèges (il faut une VM) |
| **C. Partage SMB3** | un serveur Samba héberge le volume des VM et un témoin | très simple | Samba n'a pas toutes les fonctions SMB3 de basculement transparent ; authentification des comptes machines à prévoir |

**À faire côté Proxmox selon l'option :**
- **A :** ajouter des disques aux VM : `qm set <id> --scsi1 local-zfs:50,discard=on --scsi2 local-zfs:50,discard=on` (Proxmox crée un disque ZFS de 50 Go pour chaque ligne), puis redémarrer Windows. Espace nécessaire : environ 100 Go par VM, soit 300 Go ; **host1 n'a que 329 Go de ZFS** (37 utilisés) : à répartir sur host2 (1,6 To) avant de commencer.
- **B ou C :** créer la VM ou le conteneur de stockage dans le VLAN 40 (`192.168.40.22`), sur host2.

**Tests (communs) :**

| # | Test | Attendu | Résultat |
|---|---|---|---|
| T19.1 | `Get-ClusterSharedVolume` | volume `Online`, visible sur les 3 nœuds sous `C:\ClusterStorage\` | **OK** (2 nœuds, 14/12) : `Disque virtuel de cluster (Vol1)` `Online`, propriétaire HyperV-2, visible sous `C:\ClusterStorage\Vol1` des deux nœuds ; HyperV-3 reste à ajouter |
| T19.2 | Écriture de 1 Go depuis chaque nœud | succès, le fichier est visible des 3 | **OK** : 1 Go d'octets aléatoires écrit par chaque nœud ; relu par les deux nœuds, **empreintes SHA-256 identiques** (4 relectures sur 4) |
| T19.3 | Débit (`diskspd`) | à relever, aucun seuil imposé | **Relevé, avec réserves** (`diskspd` non installé, mesure faite en PowerShell) : écriture synchrone de 1 Go par blocs de 16 Mo : **64 Mo/s** (HyperV-1, qui n'est pas propriétaire du volume) et **90 Mo/s** (HyperV-2, propriétaire). Lecture d'un fichier local par `Get-FileHash` : 125 Mo/s ; lecture du fichier de l'autre nœud avec les petits blocs de `Get-FileHash` : **2 Mo/s** (433 s pour 1 Go, limitée par la latence des échanges réseau, pas par le débit). Les relectures par blocs de 8 Mo mesurées ensuite (2 à 3 Go/s) viennent du cache et ne sont pas représentatives. |
| T19.4 | Coupure d'un nœud pendant une écriture | le volume reste `Online` sur les 2 autres | **OK** : écriture de 2,5 Go en cours sur HyperV-1, coupure brutale du propriétaire HyperV-2 (`qm stop 105`) à 11:30:51 : l'écriture **se bloque environ 38 s** (de 11:30:45 à 11:31:23), puis **reprend et se termine avec succès** ; le volume repasse `Online` avec HyperV-1 pour propriétaire |

### État d'avancement du KAN-19 (14/12) : S2D en service sur 2 nœuds

Commandes exécutées (tâche planifiée sous `HVLAB\svc-lab`, depuis HyperV-1) :
```powershell
Enable-ClusterStorageSpacesDirect -CacheState Disabled -SkipEligibilityChecks -Confirm:$false
New-Volume -FriendlyName Vol1 -FileSystem CSVFS_ReFS -StoragePoolFriendlyName 'S2D*' -Size 30GB -ResiliencySettingName Mirror
```
- `-CacheState Disabled` : pas de disque de cache (disques virtuels identiques) ; `-SkipEligibilityChecks` : Windows refuse sinon des disques virtuels pour S2D.
- Résultat : pool **`S2D on HVCLU`** de 158 Go, `Healthy`, 4 disques de 40 Go (`MediaType` détecté `SSD`) ; volume miroir **Vol1** de 30 Go en CSVFS ReFS, `Healthy`, plus un volume système `ClusterPerformanceHistory` de 22 Go créé par Windows.
- Le volume est en mode **« redirection du système de fichiers » (`FileSystemReFs`)** sur les deux nœuds : c'est le comportement normal d'un volume ReFS sur S2D, les accès d'un nœud non propriétaire passent par le réseau (SMB) jusqu'au propriétaire. Les cartes réseau (Intel PRO/1000 virtuelles, 1 Gbit/s) sont le facteur limitant.
- Pas de RDMA ni de réseau de stockage séparé : une seule carte réseau pour tout (client, cluster, stockage). C'est ce qui produit l'avertissement de `Test-Cluster` (KAN-18).

## 6. KAN-20 : migration

**Objectif :** déplacer une VM imbriquée d'un hôte Hyper-V à un autre.

**Types à tester :**

| Type | Condition | Interruption attendue |
|---|---|---|
| **Migration à chaud (live)** | domaine AD (délégation Kerberos ou CredSSP), stockage partagé | aucune ou quelques paquets perdus |
| **Migration rapide (quick)** | cluster, stockage partagé | VM suspendue quelques secondes |
| **Migration de stockage** | un seul hôte suffit | aucune |

**Procédure (à exécuter) :**
```powershell
New-VM -Name vm-test -Generation 2 -MemoryStartupBytes 1GB -NewVHDPath C:\ClusterStorage\Volume1\vm-test.vhdx -NewVHDSize 10GB
Add-ClusterVirtualMachineRole -VMName vm-test
# pendant ce temps, depuis un poste du VLAN 40 : ping -t <ip de vm-test>
Move-ClusterVirtualMachineRole -Name vm-test -Node HyperV-2 -MigrationType Live
```

**Tests :**

| # | Test | Attendu | Résultat |
|---|---|---|---|
| T20.1 | Migration live de `vm-test` de HyperV-1 vers HyperV-2 | succès ; paquets perdus pendant le ping : 0 à 2 | **OK** (14/12, 2 nœuds) : `Move-ClusterVirtualMachineRole -MigrationType Live`, **4,7 s au total**, VM `Running` sur HyperV-2. **Indisponibilité mesurée par Hyper-V : 1,0 s** (événement 20415 du journal `Hyper-V-VMMS-Admin` : « migration dynamique correctement effectuée avec une durée d'indisponibilité de 1.0 s »). Pas de test par ping : la VM de test n'a pas de système d'exploitation (elle n'a pas de réseau actif). |
| T20.2 | Migration rapide | succès ; durée de la suspension à relever | **OK** : `-MigrationType Quick`, **1,9 s au total**, de HyperV-2 vers HyperV-1. Les événements confirment le mécanisme : sauvegarde de l'état (id 18510) sur la source, puis restauration (id 18596) sur la destination. |
| T20.3 | Migration de stockage du disque de `vm-test` | succès, VM toujours démarrée | **OK** : `Move-VMStorage` de `C:\ClusterStorage\Vol1` vers `Vol2`, VM restée `Running`, **19,5 s** pour un disque de 10 Go (dynamique, quasi vide) ; événement 20927 « migration du stockage correctement terminée » |
| T20.4 | Temps total de chaque migration | à relever (`Measure-Command`) | **Relevé** : live 4,7 s (indisponibilité 1,0 s), rapide 1,9 s, stockage 19,5 s. |

**À savoir sur la mesure (14/12) :** le compteur `Uptime` de `Get-VM` repart à zéro après chaque migration (il suit le processus de la VM sur l'hôte), il ne prouve donc pas qu'une VM a redémarré ; la preuve d'une migration à chaud est l'événement 20415 et sa durée d'indisponibilité. La VM de test n'a pas de système (`id 18603` : « n'a pas pu démarrer le système d'exploitation ») : le test d'une vraie charge (ping continu, service qui répond) nécessiterait une VM avec un système installé. Les migrations ont été faites avec un seul réseau pour tout (client, cluster, migration), sur des cartes virtuelles de 1 Gbit/s.

## 7. KAN-21 : haute disponibilité

**Objectif :** une VM imbriquée redémarre automatiquement sur un autre hôte quand son hôte tombe.

**Tests :**

| # | Test | Attendu | Résultat |
|---|---|---|---|
| T21.1 | Vidage planifié d'un nœud (`Suspend-ClusterNode -Name HyperV-1 -Drain`) | les VM migrent seules vers les autres nœuds | **OK au 2e essai** (14/12) : la VM passe sur HyperV-2 (migration à chaud, indisponibilité 1,0 s), le nœud devient `Paused` avec `DrainStatus = Completed`, tous les rôles du cluster passent sur HyperV-2 ; `Resume-ClusterNode -Failback Immediate` ramène la VM sur HyperV-1 en moins de 25 s. **Le 1er essai a renvoyé « Échec du drainage de nœud »** alors que la VM avait bien migré (le stockage venait de reprendre un travail de resynchronisation après la panne précédente : `Vol1` était à `InService`) ; le 2e essai, après la fin des travaux de stockage, s'est terminé sans erreur. |
| T21.2 | Panne brutale : `qm stop 104` sur host1 (coupe l'alimentation de HyperV-1) | `vm-test` redémarre sur HyperV-2 ou 3 ; durée de reprise à relever (attendu : moins de 2 minutes) | **OK, avec un réglage nécessaire.** **1er essai (réglage par défaut) : 250 s** entre la coupure (11:39:01) et la VM `Online` sur HyperV-2 (11:43:11). Le cluster détecte la panne en **9 s** (événement 1135 à 11:39:10) mais place le nœud en état **« isolé »** (événement 1673) : les VM d'un nœud isolé restent non surveillées pendant la **période de résilience, 240 s par défaut** (niveau `AlwaysIsolate`), puis sont relancées (événement 1682 à 11:43:10). **2e essai, période réglée à 30 s** (`(Get-Cluster).ResiliencyDefaultPeriod = 30`) : coupure de HyperV-2 à 11:47:03, `vm-test` `Online` sur HyperV-1 à 11:47:44, soit **environ 41 s**. Dépasse l'attendu (moins de 2 minutes) uniquement avec le réglage par défaut. |
| T21.3 | Retour du nœud (`qm start 104`) | le nœud repasse `Up`, la VM peut revenir (`Move-ClusterVirtualMachineRole`) | **OK** : après `qm start 104`, Windows répond en SSH au bout d'environ 30 s et le nœud est `Up` dans le cluster au bout d'environ une minute ; sans réglage de retour automatique, la VM **reste** sur le nœud qui l'a reprise |
| T21.4 | Priorités de démarrage et propriétaire préféré (`Set-ClusterOwnerNode`) | respectés après une panne | **OK** : réglé `Priority = 3000` (haute), propriétaires préférés `HyperV-2` puis `HyperV-1`, retour automatique immédiat (`AutoFailbackType = 1`). Après `qm start 105`, le nœud est `Up` à 11:49:11 et la VM est de nouveau `Online` **sur HyperV-2 à 11:49:38** (environ 27 s plus tard), sans intervention |

**Réglage conseillé à retenir (14/12) :** la période de résilience par défaut (240 s) retarde de 4 minutes la reprise d'une VM après la perte brutale de son nœud. Pour un laboratoire où l'on veut une reprise rapide, `ResiliencyDefaultPeriod` à 30 s a donné environ 41 s au total. En production, la valeur par défaut protège des coupures réseau brèves (la VM n'est pas relancée pour rien) : à choisir selon le besoin.

**Limite à écrire dans le rapport :** les 3 hôtes Hyper-V sont sur le **même serveur physique (host1)**. Ce test valide la logique du cluster Windows, pas la résistance à la perte d'un serveur : si host1 tombe, les 3 tombent ensemble. Pour un test plus réaliste, déplacer HyperV-3 sur host2 (`qm migrate 107 host2 --online --with-local-disks`, environ 24 Go de RAM à transférer par le réseau 10G).

## 8. Accès aux VM Windows pour exécuter les commandes

Les VM Windows n'ont pas d'agent invité : pour y exécuter les commandes depuis l'extérieur, trois moyens, du plus simple au plus lourd :
1. **OpenSSH sur les 3 VM, avec clé** (recommandé, **préparé le 2026-12-14**) : une seule fois, dans la console de chaque VM, en PowerShell administrateur, taper la ligne ci-dessous. Elle télécharge le script `hyperv-acces-ssh.ps1` (même dossier que ce journal) depuis un petit serveur web temporaire de host1 et l'exécute. Le script active `sshd`, autorise **une seule clé publique dédiée** (`hyperv-tests@host1`, créée sur host1 pour cet usage, la clé privée ne quitte pas host1) et n'ouvre le port 22 qu'à host1 (`192.168.10.11`). Ensuite, toutes les commandes passent par SSH depuis host1, sans jamais saisir de mot de passe.
   ```powershell
   irm http://10.202.96.5:8099/hv.txt | iex
   ```
   - Chemin vérifié depuis le VLAN 40 (poste de test temporaire, via le NAT du routeur) : le script est téléchargeable (HTTP 200).
   - Pour le lire avant de l'exécuter : `irm http://10.202.96.5:8099/hv.txt`.
   - Côté host1 : serveur `python3 -m http.server 8099` limité à `10.202.96.5`, arrêt automatique après 2 h, à arrêter dès les 3 VM faites ; route temporaire `ip route replace 192.168.40.0/24 via 192.168.10.253 dev vmbr1.10` (perdue au redémarrage).
   - **Retrait :** les 3 dernières lignes commentées du script (arrêt de `sshd`, suppression de la clé et de la règle de pare-feu).
2. **Session ouverte dans la console Proxmox** : on ouvre une session administrateur sur chaque VM et on tape les commandes dans la console web.
3. **L'utilisateur exécute lui-même** les blocs de ce document et colle les sorties, reportées dans les tableaux de tests.

## 9. Risques et contraintes constatés

| Sujet | Constat | Conséquence |
|---|---|---|
| Mémoire de host1 | 3 VM × 24 Go = 72 Go, 90 Go utilisés sur 125, 35 Go disponibles | Mieux qu'avant (113 Go), mais un contrôleur de domaine et des VM imbriquées au-dessus demandent de déplacer une VM vers host2 |
| Disque de host1 | pool `tank` de 329 Go, 37 Go utilisés | Les disques de stockage partagé (option A) doivent aller sur host2 |
| Même serveur physique | 104, 105 et 107 sont sur host1 | La HA testée n'est pas une vraie HA matérielle |
| Sauvegarde | 3 VM de 32 Go sauvegardées chaque nuit sur g8 à 100 Mbit/s | Les sauvegardes complètes sont lentes ; chaque nuit, seules les modifications sont envoyées |
| Pare-feu Windows | Il bloque ping et ports entrants par défaut | Les tests réseau côté Linux (ping, ports) n'ont pas de sens : tester depuis Windows |

## 10. Décisions en attente

1. ~~Domaine Active Directory ?~~ **Tranché le 14/12 : oui** (domaine `hv.lab`, contrôleur `HyperV-DC`).
2. ~~Option de stockage ?~~ **Tranché le 14/12 : option A, Espaces de stockage direct (S2D)** (édition Datacenter présente).
3. **Déplacer HyperV-3 sur host2** pour séparer les domaines de panne et libérer de la RAM sur host1 ? (en attente)
4. ~~Mode d'accès aux VM Windows ?~~ **Fait pour HyperV-1 et HyperV-2** (SSH par clé). **HyperV-3 :** le script d'accès n'a pas encore été exécuté dans sa console ; le serveur web temporaire qui le distribuait s'est arrêté après 2 h, il faut le relancer.
5. ~~**Sysprep des nœuds (bloquant) :**~~ **Fait le 14/12** pour HyperV-1 et HyperV-2 (autorisé par le propriétaire des VM). L'ancien énoncé suit.
   - Énoncé :  les nœuds ont le même SID, un cluster ne peut pas fonctionner. Il faut les généraliser avec `sysprep`, ce qui **remplace le mot de passe de l'administrateur local de chaque VM par un mot de passe aléatoire** (rangé sur host1). À valider par le propriétaire des VM.

## 11. Journal d'exécution (à compléter au fil des tests)

| Date et heure | Ticket | Test | Commande | Résultat | Remarque |
|---|---|---|---|---|---|
| 2026-12-14 vers 09:05 | KAN-17 | Accès SSH aux VM | `ssh -i hyperv_tests Administrateur@192.168.40.10` (et `.11`, `.12`) | `.10` et `.11` : connexion par clé acceptée ; `.12` : port 22 fermé | Le compte est `Administrateur` (Windows en français) ; HyperV-3 n'a pas exécuté le script |
| 2026-12-14 vers 09:08 | KAN-17 | Relevé initial | `Get-ComputerInfo`, `Get-WindowsFeature` | Datacenter Evaluation, build 26100 ; `Hyper-V` et `Failover-Clustering` : `Available` ; même nom d'ordinateur sur les 2 VM | Renommage nécessaire |
| 2026-12-14 09:11 | KAN-17 | Point de retour | `qm snapshot 104\|105 avant-hyperv` | instantanés créés (dont l'état TPM) | |
| 2026-12-14 vers 09:12 | KAN-17 | Installation du rôle | `Rename-Computer` + `Install-WindowsFeature Hyper-V -IncludeManagementTools -Restart` | `Success: True`, `ExitCode: SuccessRestartRequired` sur HyperV-1 et HyperV-2 | |
| 2026-12-14 vers 09:14 | KAN-17 | T17.1, T17.2 | `systeminfo`, `Get-WindowsFeature Hyper-V`, `Get-VMHost` | `Installed`, `vmms` démarré, 32 processeurs logiques, 23,9 Go | VBS « en cours d'exécution » |
| 2026-12-14 vers 09:15 | KAN-17 | T17.3 | `New-VM` génération 2 + `Start-VM` | `Running` après 20 s sur HyperV-1 et HyperV-2 ; VM de test supprimée | Hyper-V imbriqué fonctionnel |
| 2026-12-14 vers 09:50 | KAN-18 | Première version du contrôleur de domaine | clone de l'instantané de HyperV-1, `Install-ADDSForest -DomainName hv.lab` | domaine créé (niveau Windows Server 2025) | l'adresse fixe `.10` copiée de HyperV-1 provoquait un doublon d'adresse : HyperV-1 éteinte quelques minutes, adresse remplacée par la réservation DHCP `.21` |
| 2026-12-14 vers 10:00 | KAN-18 | Jonction de HyperV-1 et HyperV-2 au domaine | `Add-Computer -DomainName hv.lab -Credential HVLAB\svc-lab` | **échec** : « nom d'utilisateur ou mot de passe incorrect » (journal du contrôleur : `0xC000006D`) | cause : SID de domaine = SID machine des nœuds (voir section 4) |
| 2026-12-14 vers 10:08 | KAN-18 | Diagnostic | `(Get-ADDomain).DomainSID` et SID du compte `-500` de chaque nœud | les trois SID sont identiques (`S-1-5-21-3115819180-1006842125-49766864`) | cause confirmée |
| 2026-12-14 vers 10:10 | KAN-18 | Reconstruction du contrôleur | VM 108 supprimée, recréée depuis l'instantané de HyperV-2 (adresse en DHCP), `sysprep /generalize /oobe /shutdown /unattend` | 1re tentative : `sysprep` lancé sans options (guillemets perdus) ; 2e : tué à mi-parcours à la fermeture de la session SSH ; 3e (tâche planifiée `SYSTEM`) : **réussie**, arrêt de la VM en 220 s | nouveau SID machine `S-1-5-21-1450248449-980039941-633901654` |
| 2026-12-14 vers 10:40 | KAN-18 | Nouveau domaine `hv.lab` | `Install-ADDSForest`, `Set-DnsServerForwarder`, `New-ADUser svc-lab` | domaine créé avec un SID unique, DNS transmis à `10.255.255.200`, `svc-lab` administrateur du domaine, mot de passe validé | |
| 2026-12-14 vers 10:45 | KAN-18 | Jonction de HyperV-1 et HyperV-2 | `Add-Computer` (script copié sur la VM puis supprimé) | **réussie** sur les deux (`PartOfDomain: True`, domaine `hv.lab`) | |
| 2026-12-14 vers 10:47 | KAN-19 | Disques de stockage | arrêt des VM, `qm set 104\|105 --sata1 ... --sata2 ...` (40 Go, numéros de série uniques), redémarrage | `Get-PhysicalDisk` : 2 disques `SATA / SSD` de 40 Go visibles sur HyperV-1 | préparation de S2D |
| 2026-12-14 10:49 | KAN-18 | T18.1 Validation du cluster | `Test-Cluster -Node HyperV-1,HyperV-2` (tâche sous `HVLAB\svc-lab`) | **échec** : « Accès refusé » (aussi pour `Invoke-Command` de HyperV-1 vers HyperV-2) | depuis le contrôleur (SID différent), `svc-lab` administre bien les deux nœuds : le blocage vient des SID identiques entre nœuds |
| 2026-12-14 vers 10:55 | KAN-18 | Sysprep des nœuds (SID uniques) | sortie du domaine, instantané Proxmox `avant-sysprep`, `sysprep /generalize /oobe /shutdown /unattend` par tâche planifiée `SYSTEM`, redémarrage, nettoyage des comptes ordinateurs périmés, nouvelle jonction | **réussi** sur HyperV-1 (`S-1-5-21-69859699-934501707-2367286683`) et HyperV-2 (`S-1-5-21-1408159850-3688606360-4084920983`) ; rôles Hyper-V et Clustering conservés, adresses `.10` et `.11` conservées | le mot de passe de l'administrateur local des nœuds est maintenant un mot de passe aléatoire (fichier `node-admin`, host1) |
| 2026-12-14 11:06 | KAN-18 | T18.1 Validation du cluster | `Test-Cluster -Node HyperV-1,HyperV-2` | `ClusterConditionallyApproved`, 1 avertissement réseau | une carte réseau par nœud |
| 2026-12-14 11:09 | KAN-18 | Création du cluster | `New-Cluster -Name HVCLU -Node HyperV-1,HyperV-2 -StaticAddress 192.168.40.20 -NoStorage` (1re tentative : paramètre `-Confirm` inexistant) | cluster `HVCLU` créé, 2 nœuds `Up` | |
| 2026-12-14 11:10 | KAN-18 | Témoin et tests T18.2, T18.4 | partage `\\HyperV-DC\Witness`, `Set-ClusterQuorum -FileShareWitness` | quorum : témoin de partage de fichiers ; nom, ping et port 3343 OK | |
| 2026-12-14 11:11 | KAN-18 | T18.3 Panne d'un nœud | `qm stop 105` puis `qm start 105` | `HyperV-2 = Down` après 45 s, cluster joignable, puis `Up` | |
| 2026-12-14 11:16 | KAN-19 | Activation de S2D et volume | `Enable-ClusterStorageSpacesDirect`, `New-Volume` | pool 158 Go `Healthy`, `Vol1` 30 Go `Online` | environ 2 min 30 pour l'activation |
| 2026-12-14 11:20 | KAN-19 | T19.2, T19.3 | écriture 1 Go par nœud, relecture croisée avec empreinte SHA-256 | empreintes identiques ; 64 et 90 Mo/s en écriture | relecture croisée lente en petits blocs (2 Mo/s) |
| 2026-12-14 11:30 | KAN-19 | T19.4 Panne du propriétaire pendant une écriture | `qm stop 105` pendant l'écriture de 2,5 Go | écriture suspendue 38 s puis réussie ; volume `Online` sur HyperV-1 | |
| 2026-12-14 11:33 | KAN-20 | VM de test clusterisée | `New-VM -Generation 2 -MemoryStartupBytes 1GB -NewVHDPath C:\ClusterStorage\Vol1\vm-test\...` puis `Add-ClusterVirtualMachineRole` | `vm-test` `Online` sur HyperV-1 ; volume `Vol2` de 15 Go créé pour la migration de stockage | VM sans système d'exploitation |
| 2026-12-14 11:33 | KAN-20 | T20.1 à T20.4 | `Move-ClusterVirtualMachineRole -MigrationType Live` / `Quick`, `Move-VMStorage` | live 4,7 s (indisponibilité 1,0 s), rapide 1,9 s, stockage 19,5 s | durées relevées dans le journal d'événements Hyper-V |
| 2026-12-14 11:36 | KAN-21 | T21.1 Vidage planifié | `Suspend-ClusterNode -Name HyperV-1 -Drain -Wait`, `Resume-ClusterNode -Failback Immediate` | 1er essai : erreur « Échec du drainage de nœud » mais VM migrée ; 2e essai : vidage terminé (`DrainStatus: Completed`), VM sur HyperV-2, retour sur HyperV-1 à la reprise | travail de stockage en cours lors du 1er essai |
| 2026-12-14 11:39 | KAN-21 | T21.2 Panne brutale, réglage par défaut | `qm stop 104` pendant que `vm-test` tourne sur HyperV-1 | nœud détecté absent en 9 s, **VM relancée sur HyperV-2 après 250 s** | période de résilience de 240 s (nœud « isolé ») |
| 2026-12-14 11:44 | KAN-21 | T21.3 Retour du nœud | `qm start 104` | Windows de retour en environ 30 s, nœud `Up` en environ 1 min, la VM reste sur HyperV-2 | |
| 2026-12-14 11:45 | KAN-21 | Réglage de la résilience | `(Get-Cluster).ResiliencyDefaultPeriod = 30` (240 s auparavant) | appliqué | réglage de laboratoire |
| 2026-12-14 11:47 | KAN-21 | T21.2 Panne brutale, période 30 s | `qm stop 105` pendant que `vm-test` tourne sur HyperV-2 | **VM `Online` sur HyperV-1 après environ 41 s** | |
| 2026-12-14 11:48 | KAN-21 | T21.4 Propriétaire préféré et retour automatique | `Set-ClusterOwnerNode -Owners HyperV-2,HyperV-1`, `Priority = 3000`, `AutoFailbackType = 1`, puis `qm start 105` | nœud `Up` à 11:49:11, VM de retour sur HyperV-2 à 11:49:38 | |

## Documentation officielle (éditeur)

Pour vérification :

- Hyper-V sur Windows Server, vue d'ensemble : https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/overview
- Hyper-V, migration à chaud et cluster de basculement (failover clustering) : https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/manage/live-migration-overview
- Hyper-V, SR-IOV (vSwitch `-EnableIov`) : https://learn.microsoft.com/windows-hardware/drivers/network/overview-of-single-root-i-o-virtualization--sr-iov-

## Tests P02, P03, P08, P12 (18/12/2026)

Ces quatre tests, initialement prévus pour Proxmox et XCP-ng (sélection v0.4), ont aussi été réalisés sur Hyper-V pour comparaison. Détail et mesures :

- Compte rendu complet : `docs/annexes/hyperv-tests-P02-P03-P08-P12.md`
- Incident de stockage (VM-W non réalisée, manque de place sur le S2D) : `docs/annexes/hyperv-incident-vm-w-stockage.md`

Statut résumé : P02 partiel (VM-L et 5 tâches en 3 essais ; VM-W ND), P03 fait sur vSwitch privé (pas de trunk physique), P08 VM-L fait en 3 essais (VM-W ND ; chiffrement non testé), P12 synthétique seulement (T7 et F2 restent ND).
