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

