# Annexe : installation de Hyper-V (nested)

> **Réalisé par :** Maxime

| Champ | Valeur |
|---|---|
| Technicien | Maxime (zombiexcool) |
| Date | 2026-12-14 |
| Temps passé | voir `data/temps.csv` |
| Tâche Jira | KAN-17 (installation nested), puis KAN-18/19/20 (épique KAN-4) |
| Solution et version | Hyper-V sur **Windows Server 2025 Datacenter Evaluation**, build 26100 (fr) |
| Environnement | 3 VM nested dans Proxmox (ID 104, 105, 107) sur host1 ; CPU `host`, UEFI + `q35` + TPM 2.0 |
| Branche | `maxime/hyperv` |

> Modèle : `docs/annexes/_TEMPLATE.md`. Tout vient de manipulations réelles, avec preuve. Mesures détaillées dans `hyperv-journal-tests.md`.

## Objectif

Installer le rôle Hyper-V sur trois Windows Server imbriqués (chacun une VM Proxmox), pour qu'ils servent d'hôtes de virtualisation et, ensuite, de nœuds à un cluster de basculement (P04) avec stockage S2D (P05).

## Architecture / schéma

| Nom | Rôle | vCPU | RAM | Disque | VLAN | ID |
|---|---|---|---|---|---|---|
| HyperV-1 | hôte Hyper-V (nœud 1) | 32 (4×8) | 24 Go | 32 Go + 2×40 Go (S2D) | 40 | 104 |
| HyperV-2 | hôte Hyper-V (nœud 2) | 32 (4×8) | 24 Go | 32 Go + 2×40 Go (S2D) | 40 | 105 |
| HyperV-3 | hôte Hyper-V (nœud 3, à intégrer) | 32 (4×8) | 24 Go | 32 Go | 40 | 107 |
| HyperV-DC | contrôleur de domaine `hv.lab` | 2 | 4 Go | - | 40 | 108 |

## Prérequis

- Virtualisation imbriquée AMD active sur l'hôte Proxmox (`cat /sys/module/kvm_amd/parameters/nested` = `1`).
- Type de processeur de la VM réglé sur `host` (sinon Windows ne voit pas les extensions de virtualisation).
- Firmware UEFI, machine `q35`, TPM 2.0 (requis par Windows Server 2025).
- Édition **Datacenter** : nécessaire pour les Espaces de stockage direct (S2D) utilisés en P05.
- Un moyen de piloter Windows à distance : ici **SSH par clé dédiée** (pas d'agent invité QEMU).

## Manipulations

### 1. Mettre en place l'accès distant (SSH par clé)
- **Action :** dans la console de chaque VM, exécuter une fois le script d'accès (il active `sshd`, autorise **une seule clé publique** `hyperv-tests@host1` et n'ouvre le port 22 qu'à host1).
- **Pourquoi :** piloter l'installation depuis host1 sans jamais saisir de mot de passe.
- **Résultat obtenu :** HyperV-1 et HyperV-2 joignables en SSH par clé ; HyperV-3 reste à raccorder.
- **Preuve :** ![](../images/hyperv/hyperv-3-script-acces-execute.png)

### 2. Vérifier que Windows voit la virtualisation
- **Commande :**
  ```powershell
  systeminfo | Select-String "Hyper-V"
  Get-CimInstance Win32_Processor | Select Name, VirtualizationFirmwareEnabled
  ```
- **Résultat obtenu :** extensions de virtualisation présentes (CPU `host`).

### 3. Installer le rôle Hyper-V et redémarrer
- **Commande :**
  ```powershell
  Rename-Computer -NewName HyperV-1
  Install-WindowsFeature -Name Hyper-V -IncludeManagementTools -Restart
  ```
- **Pourquoi :** renommage (noms identiques après clonage) et rôle installés en un seul redémarrage.
- **Résultat obtenu :** `Success: True`, `ExitCode: SuccessRestartRequired` ; machine revenue en SSH en moins de 30 s.
- **Preuve :** ![](../images/hyperv/hyperv-1-apres-redemarrage.png)

### 4. Vérifier l'installation
- **Commande :**
  ```powershell
  Get-WindowsFeature Hyper-V
  Get-VMHost | Select Name, LogicalProcessorCount, MemoryCapacity
  New-VM -Name test-nested -Generation 2 -MemoryStartupBytes 1GB -NoVHD
  Set-VMFirmware -VMName test-nested -EnableSecureBoot Off
  Start-VM test-nested ; Start-Sleep 10 ; Get-VM test-nested | Select Name, State
  Stop-VM test-nested -TurnOff ; Remove-VM test-nested -Force
  ```
- **Résultat obtenu :** `Installed`, service `vmms` démarré, 32 processeurs logiques, 23,9 Go ; VM de test `Running` après 20 s, puis supprimée.

## Vérifications

| # | Test | Attendu | Résultat |
|---|---|---|---|
| T17.1 | `systeminfo` après installation | « Un hyperviseur a été détecté » | OK sur HyperV-1 et HyperV-2 |
| T17.2 | `Get-WindowsFeature Hyper-V` | `Installed` | OK (service `vmms` en cours) |
| T17.3 | VM de test génération 2 démarrée | état `Running` | OK (20 s) |

## Résultat et preuves

Rôle Hyper-V installé et fonctionnel sur HyperV-1 et HyperV-2 ; une VM imbriquée démarre sur chaque nœud. Les nœuds ont ensuite servi à monter le cluster `HVCLU` (P04).

![](../images/hyperv/30-hyperv-cluster-HVCLU.png)

## Problèmes rencontrés et solutions

| # | Symptôme | Cause trouvée | Résolution | Temps perdu |
|---|---|---|---|---|
| 1 | Écran bleu `HYPERVISOR_ERROR` au démarrage | Pile de virtualisation imbriquée instable | Redémarrage ; surveiller, désactiver VBS si récurrent | ~15 min |
| 2 | Les 3 VM ont le même nom et le même SID | Clonées sans `sysprep` | Renommage + `sysprep /generalize` sur les nœuds | voir journal P04 |
| 3 | Commandes longues coupées en SSH | Session SSH fermée = processus tué ; guillemets perdus | Passer par un `.ps1` et une tâche planifiée `SYSTEM` | - |

![](../images/hyperv/hyperv-1-ecran-bleu-HYPERVISOR_ERROR.png)

## Durée réelle

| Phase | Durée active | Durée d'attente |
|---|---|---|
| Accès SSH + installation du rôle (2 nœuds) | voir `data/temps.csv` | redémarrages |

## Ce qu'on referait différemment

Faire le `sysprep` **avant** tout clonage, pour éviter le blocage des SID identiques qui a retardé le domaine et le cluster.

## Jugement

Facilité d'installation (critère E1) : **4/5** - rôle installé en un redémarrage, mais virtualisation imbriquée fragile (écran bleu) et pilotage à distance à monter à la main (pas d'agent invité). Note validée par (relecteur, date) :

## Signature

Maxime, 2026-12-14, temps dans `data/temps.csv`.

## Documentation officielle (éditeur)

Pour vérification :

- Hyper-V sur Windows Server, vue d'ensemble (rôle, prérequis) : https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/overview
- Hyper-V, migration à chaud (live migration) : https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/manage/live-migration-overview
