# Compte rendu des tests Hyper-V : P02, P03, P08, P12

SAÉ 3.04 · Infrastructure virtualisée · Technicien : Maxime · Tests menés et rédigés le 2026-12-18 (08:30 à 09:10)

**Périmètre.** La sélection v0.4 attribuait P02, P03, P08 et P12 à Proxmox et XCP-ng ; ils sont ici faits **aussi sur Hyper-V** à la demande du technicien, pour comparer. Mesures **dans le nested** (hôtes Hyper-V = VM Proxmox sur host1) : on compare des fonctions, pas des performances. Règle du protocole : non fait = **ND**, jamais 0.

---

## 1. Synthèse

| Test | Sujet | Critère | Statut | Chiffre clé |
|---|---|---|---|---|
| P02 | VM-L et 5 tâches courantes | E2 | **Partiel** : VM-L et 5 tâches faites (3 essais, PowerShell) ; **VM-W ND** | a 10,8 s · b 3,6 s · c 1,5 s · d 1,1 s · e 9,8 s (médianes), 0 erreur |
| P03 | VLAN et isolation | T6 | **Fait sur un vSwitch privé** (pas de trunk physique) | Même VLAN : 0 % de perte ; VLAN différent : 100 % de perte ; config 1,3 à 2,0 s |
| P08 | Sauvegarde et restauration (export/import natif) | T5 | **VM-L fait** (3 essais) ; **VM-W ND** ; chiffrement non testé | Export 67,6 s, 1 641 Mo ; restauration sur l'autre nœud 10,4 s ; empreintes identiques (3/3) |
| P12 | Import depuis vSphere/OVF | T7, F2 | **Synthétique seulement** : ne remplace pas un vrai export vSphere ; **T7/F2 restent ND** | VMDK -> VHDX 3,8 s ; VM démarrée et joignable ~2 min après la copie |

Notes à proposer au relecteur : P02 3/5, P03 3/5, P08 3/5 (VM-W manquante, 1 seul technicien, nested). P12 : ND.

---

## 2. Montage commun

- **Hôtes** : HyperV-1 (`192.168.40.10`) et HyperV-2 (`.11`), Windows Server 2025 Datacenter Evaluation (build 26100), cluster `HVCLU` à **2 nœuds `Up`** (relevé 18/12, HyperV-3 non intégré), CSV `Vol1` et `Vol2` en ligne. Ce sont des VM Proxmox sur host1 (VLAN 40).
- **Accès** : SSH par clé depuis host1, compte administrateur du domaine `svc-lab` (la clé autorisée vaut pour les comptes administrateurs, pas pour un compte `hyperv-tests`). Aucun mot de passe utilisé.
- **Création de commutateurs** : `sw-ext` (externe, VLAN 40, partage la carte de l'hôte) et `sw-test` (privé) créés sur **les deux nœuds** (n'existaient pas). Le cluster est resté `Up` pendant la création.
- **Image Linux** : Debian 13 « genericcloud » (342 Mo, `cloud.debian.org`, téléchargée sur host1, sha256 début `43939202`), convertie en VHDX dynamique (`qemu-img`), agrandie à 20 Go (`Resize-VHD`), configurée au premier démarrage par **cloud-init** (ISO `cidata` : compte `debian`, clé SSH publique, réseau).
- **VM-L** : Hyper-V génération 2, 2 vCPU, 2 Go, 20 Go, Secure Boot avec le modèle « Microsoft UEFI Certificate Authority », MAC fixe, adresse en DHCP (`192.168.40.165`). Debian 13.8, services d'intégration actifs (pulsation, arrêt, VSS, synchronisation de l'heure ; échange de paires clé-valeur : « Aucun contact », donc l'adresse IP n'est pas visible côté Hyper-V).
- **Observateur** : `ping -i 0.2 -D` lancé depuis une VM Linux (pas depuis l'hôte).
- **Fichiers** : `C:\ClusterStorage\Vol1\hv-tests` (modèle VHDX + ISO cloud-init) ; scripts et image sur host1 dans `/root/hv-vml` (hors dépôt).

---

## 3. P02 · VM-L et 5 tâches courantes (E2)

**Commandes (PowerShell sur HyperV-1)**, chronométrées avec `Measure-Command`, 3 essais, VM jetable supprimée après chaque essai :

```
a  Copy-Item modèle.vhdx ; Resize-VHD ; New-VM ; Set-VM/Firmware/NetworkAdapter ; Add-VMDvdDrive ; Start-VM
b  New-VHD -SizeBytes 10GB -Dynamic ; Add-VMHardDiskDrive
c  Set-VMNetworkAdapterVlan -Access -VlanId 200   (à chaud)
d  Restart-VM -Force
e  Stop-VM ; Export-VM ; Import-VM -Copy -GenerateNewId   (clone complet)
```

| Tâche | Essai 1 / 2 / 3 | Médiane | Erreurs |
|---|---|---|---|
| a. créer une VM depuis un modèle et la démarrer | 18,5 / 10,8 / 10,8 s | **10,8 s** | 0 |
| b. ajouter un disque de 10 Go | 3,6 / 3,6 / 3,6 s | **3,6 s** | 0 |
| c. changer le VLAN à chaud | 1,5 / 1,5 / 1,5 s | **1,5 s** | 0 |
| d. redémarrer | 1,1 / 1,1 / 1,1 s | **1,1 s** | 0 |
| e. cloner (arrêt + export + import) | 9,8 / 9,6 / 9,8 s | **9,8 s** | 0 |

**Résultat VM-L.** VM-L démarre et répond en SSH environ 40 s après la création ; cloud-init `status: done` ; DHCP obtenu ; services d'intégration actifs.

**Limites / réserves.**
- **CLI, pas l'interface** (Windows Admin Center ni Hyper-V Manager non utilisés) : les durées mesurent l'exécution des commandes, pas un humain. Nombre de clics : ND.
- (a) = création **depuis un modèle** (copie d'un VHDX de 1,3 Go), pas depuis une ISO : l'essai 1 est plus long (copie non encore en cache). Aucune installation d'OS testée.
- (b) disque ajouté mais pas formaté dans l'invité ; (c) le VLAN 200 ne passe pas sur le réseau physique (voir P03) ; (d) la console n'a pas été ouverte (durée du seul redémarrage) ; (e) clone à froid.
- Pas de second technicien : E2 reste subjectif.
- **VM-W : ND.** Seul média Windows : l'ISO Windows Server montée en `D:` sur HyperV-1 (DVD de la VM Proxmox, pas un fichier ISO) ; appliquer `install.wim` (Server Core : 11,3 Go) sur un VHDX demanderait ~12 Go, alors que les volumes partagés n'ont que 12 et 15 Go libres (relevé 18/12), sans place pour l'export de P08. Non fait plutôt que partiel.

---

## 4. P03 · Réseau, VLAN et isolation (T6)

**Montage.** Deux VM Linux `p03-a` et `p03-b` sur HyperV-1, chacune avec deux cartes : `eth0` sur `sw-ext` (gestion, SSH) et `eth1` sur **`sw-test`** (commutateur **privé**), adresses `10.99.0.1` et `10.99.0.2`. Le VLAN de `eth1` est posé côté hôte (`Set-VMNetworkAdapterVlan -Access`). Observateur : `p03-a`.

**Résultats.**

| Étape | Résultat |
|---|---|
| Même VLAN (40/40), `ping -c 4 -i 0.2` de a vers b | 4/4 réponses, 0 % de perte, 0,63 à 1,37 ms |
| VLAN différents (a = 40, b = 50) | 0/4, **100 % de perte** : isolation confirmée |
| Retour de b en VLAN 40 | 4/4 réponses, 0 % de perte (preuve que la coupure vient bien du VLAN) |
| Durée de configuration d'une carte | 1,3 à 2,0 s (PowerShell) |

**Limites / réserves.**
- **Pas de trunk vers le réseau physique.** Le test porte sur un commutateur privé d'un seul nœud ; les VM ne sont pas sur deux nœuds. Un vrai trunk demande de modifier la carte de la VM Proxmox 104/105 sur host1 (elle est en accès simple, VLAN 40 sans étiquette) ; **non fait**, car cela touche aux hôtes du cluster. Pas de test sur les équipements réseau partagés.
- Les VLAN 40 et 50 sont des repères du commutateur privé. Le protocole cite le **VLAN 20**, qui est celui d'XCP-ng dans le plan d'adressage du groupe ; le VLAN de travail Hyper-V est le **VLAN 40**.
- Ligne de commande obligatoire ici (interface non testée). 1 seul essai.
- Le pare-feu Windows n'intervient pas (les VM de test sont Linux).

---

## 5. P08 · Sauvegarde et restauration (T5, G3)

**Outil.** Outil **natif** Hyper-V : `Export-VM` (à chaud, la VM tourne) puis `Import-VM -Copy -GenerateNewId` sur **l'autre nœud** (HyperV-2). Windows Server Backup est disponible mais non installé et **non testé** (DOC) ; PBS non utilisé (stockage `g8-pbs` plein au 18/12, hors périmètre Hyper-V).

**Montage.** Deux fichiers témoins posés dans VM-L (`temoin.txt`, `temoin.bin` de 50 Mo aléatoires), sha256 relevés avant. Pour chaque essai : export à chaud sur `Vol2` (CSV), **arrêt de VM-L** (simule la perte du nœud et évite un doublon de MAC/IP), import et démarrage sur HyperV-2, relevé des empreintes, suppression de la copie restaurée, redémarrage de VM-L.

**Résultats VM-L (3 essais).**

| Mesure | Essai 1 / 2 / 3 | Médiane |
|---|---|---|
| Durée de sauvegarde (export à chaud) | 67,6 / 79,5 / 60,8 s | **67,6 s** |
| Taille de la sauvegarde | 1 695 / 1 599 / 1 641 Mo | **1 641 Mo** |
| Restauration (import + démarrage) sur HyperV-2 | 22,7 / 9,1 / 10,4 s | **10,4 s** |
| VM joignable en SSH après l'import | 0 / 9 / 1 s | |
| Empreintes avant / après | identiques, identiques, identiques | |

**Limites / réserves.**
- **VM-W : ND** (voir P02).
- Débits sans valeur (stockage partagé sur le même serveur physique, nested). Taille d'export proche de la taille de l'image (1,3 Go + témoins) car pas de compression ni de déduplication.
- **Chiffrement : non testé.** Export/Import natif ne chiffre pas ; Windows Server Backup et Veeam à vérifier dans la documentation officielle (DOC, date de consultation à noter).
- L'export à chaud est « cohérent après crash » sans agent ; ici VSS est actif (services d'intégration) mais la cohérence applicative n'a pas été vérifiée.
- 1 seul volume de destination ; pas de sauvegarde planifiée testée.

---

## 6. P12 · Import depuis vSphere/OVF (T7, F2)

**Résultat : essai synthétique, sans export VMware.** Aucun export vSphere n'est disponible. Pour tester la **chaîne d'import** (disque VMDK vers Hyper-V), j'ai fabriqué un VMDK à partir de l'image Debian (format `streamOptimized`, comme dans un OVA), puis converti et importé. **Cet essai ne remplace pas un vrai export vSphere** (pas de pilotes VMware Tools, de contrôleur ni de firmware d'origine à traiter) : T7 et F2 restent **ND**.

| Étape | Durée |
|---|---|
| Création du VMDK de test (hors import) | 27,3 s |
| Conversion VMDK -> VHDX (`qemu-img` sur host1) | 3,8 s |
| Copie du VHDX vers le CSV | 59,8 s |
| Création de la VM Hyper-V (agrandissement, Secure Boot, carte, disque) | 30,3 s |
| Démarrage jusqu'à la réponse SSH | 25 s |
| **Total de l'import (sans la création du VMDK)** | **environ 2 min** |

**Interventions manuelles** : outil tiers (`qemu-img`, pas d'outil Microsoft sur ce banc), choix génération 2 et modèle Secure Boot, ISO cloud-init pour le réseau et la clé SSH (propre à l'image de test). Pas de souci de pilote : Debian embarque les pilotes Hyper-V. **Retour arrière** : le VMDK source reste intact (import par copie).

**Limites / réserves.**
- Convertisseur Microsoft (Virtual Machine Converter) retiré ; l'extension de conversion de Windows Admin Center n'a **pas** été testée (DOC).
- Pas d'extrapolation à ~40 VM possible sur un seul essai synthétique.

---

## 7. Modifications laissées sur le banc

- Commutateurs `sw-ext` et `sw-test` créés sur HyperV-1 et HyperV-2 (conservés).
- VM `vm-l` laissée en marche sur HyperV-1 (non clusterisée) ; modèle VHDX et ISO cloud-init dans `Vol1\hv-tests` (12 Go libres sur `Vol1`, 15 Go sur `Vol2`).
- VM de test P02/P03/P12 et exports P08 supprimés.
- host1 : image et scripts dans `/root/hv-vml` ; clé d'hôte de HyperV-3 ajoutée au fichier `known_hosts_hyperv`.
- Aucune modification des Dell, du cluster `HVCLU` ni des équipements réseau partagés ; aucun secret dans ce fichier.

## 8. Reste à faire

| # | Action / décision | Test | Qui |
|---|---|---|---|
| 1 | VM-W : libérer de la place sur un CSV (ou ajouter un disque) et fournir un VHDX/ISO Windows Server, puis refaire P02 et P08 avec | P02, P08 | Maxime |
| 2 | Refaire P02 par un second technicien et dans Windows Admin Center / Hyper-V Manager (clics, console) | P02 | Maxime + relecteur |
| 3 | Trunk VLAN vers le réseau physique, sur deux nœuds : décider s'il faut modifier la carte des VM 104/105 | P03 | Groupe |
| 4 | Vrai export vSphere (accord enseignant, KAN-47) ; tester l'extension de conversion de Windows Admin Center | P12 | Groupe |
| 5 | Sauvegarde Windows Server Backup / Veeam, chiffrement : vérifier dans la doc officielle | P08 | Maxime |
| 6 | Reporter ces mesures dans `hyperv-journal-tests.md` (la sélection v0.4 ne prévoyait pas ces 4 tests pour Hyper-V) ; relecture croisée et fusion « Create a merge commit » | tous | Relecteur |
