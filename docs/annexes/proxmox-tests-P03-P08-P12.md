# Tests P03, P08 et P12 (Proxmox)

> **Réalisé par :** Florent

> Relevé du 16/12/2026, 08:20 à 09:45. Tous les chiffres viennent de commandes lancées sur le cluster (durées mesurées côté serveur). Machines de test : conteneurs et VM numérotés 390 à 395 (plage 300-399), **tous supprimés à la fin**.
> **P02 n'est pas fait** : les 5 tâches chronométrées ne sont pas définies dans ce que j'ai (voir « Reste à faire »).

## Synthèse

| Fiche | Résultat | Chiffre clé |
|---|---|---|
| **P03** VLAN, trunk, isolation | **Réussi, avec une réserve** | trunk prouvé par capture des trames 802.1Q ; VLAN 20/30/10 isolés entre eux ; **mais le VLAN 20 atteint le réseau de la salle (Proxmox, PBS)** |
| **P08** sauvegarde et restauration complète | **Réussi vers PBS et vers le stockage local** (après avoir libéré PBS, qui était plein) | CT : perte totale à service rétabli en **52 s** depuis PBS (19 s depuis le local) ; VM : 47 s depuis PBS ; empreintes SHA-256 identiques |
| **P12** import OVF | **Réussi avec un OVF synthétique** | `qm importovf` : 2,0 s pour un disque de 1 Gio ; la carte réseau n'est pas importée |

---

## P03 : VLAN, trunk, isolation

**Montage.** CT 390 (VLAN 20, `192.168.20.50`, host1), CT 391 (VLAN 20, `192.168.20.51`, host2), CT 392 (VLAN 30, `192.168.30.50`, host1). Debian 13, 256 Mo, sur `vmbr1`. Création : 4,4 à 4,5 s chacun ; démarrage : 2,5 s.

**1. Étiquetage sur les ponts** (`bridge vlan show`) : `veth390i0` en VLAN 20, `veth392i0` en VLAN 30, `veth391i0` (host2) en VLAN 20.

**2. Trunk entre les deux hôtes** (CT 390 sur host1 vers CT 391 sur host2, donc host1 → Cisco → host2). Capture sur `bond0` de host1 pendant le ping :

```
08:21:08.190454 bc:24:11:b1:c3:a4 > bc:24:11:ca:b4:b1, ethertype 802.1Q (0x8100), length 102: vlan 20, p 0, ethertype IPv4, 192.168.20.50 > 1...
08:21:08.190649 bc:24:11:ca:b4:b1 > bc:24:11:b1:c3:a4, ethertype 802.1Q (0x8100), length 102: vlan 20, p 0, ethertype IPv4, 192.168.20.51 > 1...
4 packets transmitted, 4 received, 0% packet loss    rtt min/avg/max = 0.225/0.292/0.467 ms
```

Les trames portent bien l'étiquette 802.1Q VLAN 20 sur l'agrégat : le trunk laisse passer le VLAN 20 de bout en bout. Pour comparaison : deux machines du même hôte, 0,055 ms ; passerelle atteinte à travers le trunk, 0,34 ms.

**3. Passerelle, Internet, DNS depuis le VLAN 20**

| Test | Résultat |
|---|---|
| ping `192.168.20.253` (routeur) | 0 % de perte |
| ping `8.8.8.8` (via NAT) | 0 % de perte, 14,6 ms |
| `getent hosts proxmox1.cloud.fr` (DNS `10.202.96.3`) | `10.202.96.4` |

**4. Isolation (ce qui doit être bloqué)**

| Test | Attendu | Résultat |
|---|---|---|
| VLAN 20 → VLAN 30 (`192.168.30.50`) | bloqué | 100 % de perte |
| VLAN 20 → VLAN 10 (`192.168.10.10`, Kuma) | bloqué | 100 % de perte |
| VLAN 30 → VLAN 20 | bloqué | 100 % de perte |
| **Isolation de niveau 2** : une adresse du VLAN 20 donnée à un CT du VLAN 30, ping vers `192.168.20.50` | bloqué | 100 % de perte (les deux CT ne partagent aucun segment) |
| VLAN 10 (admin) → VLAN 20 et VLAN 30 | autorisé | 0 % de perte |

**5. Migration à froid du CT 390 vers host2** (`pct migrate 390 host2 --restart`) : 9,2 s (8 s selon le journal Proxmox). Après migration : CT 391 joignable (même hôte), passerelle joignable à travers le trunk, VLAN 30 toujours bloqué.

**(!) Réserve constatée : l'isolation ne protège pas le réseau de la salle.** Depuis le CT du VLAN 20 :

```
connexion TCP vers 10.202.96.5:8006  → OUVERT   (interface web Proxmox de host1)
connexion TCP vers 10.202.96.5:22    → OUVERT   (SSH de host1)
connexion TCP vers 10.202.96.9:8007  → OUVERT   (interface PBS)
```

Cause : dans le routeur, la règle `iifname { "lan", "lan20", "lan30", "lan40", "lan50" } oifname "wan" accept` autorise **toute destination** côté `wan`, y compris `10.202.0.0/16`. Les VLAN 20 à 50 sont isolés entre eux et du VLAN 10, mais ne sont pas limités à Internet. **Aucune modification faite** ; correctif possible : ajouter avant cette règle un blocage de `10.202.0.0/16` pour les VLAN 20 à 50, avec une exception pour le DNS `10.202.96.3` (à décider).

---

## P08 : sauvegarde et restauration complète

**1. Premier essai vers PBS (`g8-pbs`) : échec, quota atteint (08:23).** Les deux sauvegardes de test ont échoué en 1 s :

```
Error: unable to create backup group "/mnt/datastore/ct/393" - Disk quota exceeded (os error 122)
ERROR: Backup of VM 394 failed - ... unable to create backup group "/mnt/datastore/vm/394" - Disk quota exceeded
```

Le stockage `g8-pbs` était à **100 %** (131 089 536 Kio sur 131 089 536), contre 71,5 % la veille à 15 h. La sauvegarde planifiée de 02:00 avait réussi pour host1 mais **échoué pour la VM 400** (`nas-obs`, host2) : « inserting chunk on store 'g8store' failed ». Cause : la sauvegarde de la nuit a transféré 21,65 Gio pour la VM 104, 10,14 Gio pour la 105, 6,23 Gio pour la 107 et 12,66 Gio pour la 108 (le DC), soit environ 50 Gio de données nouvelles en une nuit, pour un quota de 125 Gio ; la prune quotidienne (7 jours, 4 semaines) ne supprimait encore rien (premières sauvegardes du 10/12) et le ramasse-miettes ne tourne que le samedi.

**Remise en état de PBS (accord de l'utilisateur, 16/12 vers 09:00).**
1. Purge unique : tâche temporaire `tmp-liberer` (`proxmox-backup-manager prune-job create ... --keep-last 3`, lancée avec `prune-job run`, puis supprimée) : **il reste les 3 dernières sauvegardes de chaque machine** (14, 15 et 16/12) ; 37 anciennes sauvegardes supprimées. La prune nocturne (7 j / 4 sem) n'est pas modifiée.
2. Premier nettoyage (`garbage-collection start`) refusé : `atime safety check failed ... EDQUOT: Quota exceeded` (à 100 % PBS ne peut même pas écrire pour démarrer).
3. Quota de `vmpool/pbs` relevé **temporairement** de 125 à 128 Go (`zfs set quota=128G vmpool/pbs`), nettoyage lancé : **2 308 s (38 min), 25,99 Go supprimés**, 16,44 Go « en attente » (PBS ne supprime un morceau qu'après 24 h 05). Quota **remis à 125 Go** ensuite.
4. Résultat : `g8-pbs` à **80,5 %** (24,3 Go libres) ; 16 Go de plus se libéreront demain.

**Reste un risque** : la sauvegarde de 02:00 ajoute environ 50 Gio (surtout les VM Hyper-V 104, 105, 107 et 108), pour 24 Gio libres : elle échouera en cours de route si rien n'est changé (décision à prendre : exclure ces VM le temps des tests, ou les passer en hebdomadaire).

**2. Second essai vers PBS (09:40) : réussi.**

| Étape | CT 393 (200 Mo de données aléatoires) | VM 394 (disque de 4 Gio, 500 Mo de données) |
|---|---|---|
| Sauvegarde complète | **36,0 s** (724 Mio lus, 379 Mio compressés, 21,3 Mio/s) | **51,7 s** (4 Gio, dont 87 % de zéros) |
| Sauvegarde suivante, rien de changé | **3,5 s** (100 % réutilisé : seul le catalogue est renvoyé) | n/a |
| Perte totale (destruction) | 3,2 s | 0,9 s |
| Restauration depuis PBS | **46,9 s** | **47,4 s** (91 Mo/s en lecture virtuelle) |
| Remise en service | démarrage 5,5 s → **52 s en tout** après la perte | (VM sans système, non démarrée) |
| Intégrité | `sha256sum -c` : **OK**, note intacte, réseau OK | SHA-256 des 500 premiers Mo **identique** |

Les trois sauvegardes de test ont ensuite été supprimées du stockage PBS (le jeton Proxmox n'a pas le droit de supprimer ; suppression des dossiers de groupe `ct/393` et `vm/394` dans le conteneur PBS).

**3. Pour comparaison : vers le stockage local de host1 (archives `zstd`), 08:25.**

| Étape | CT 393 (200 Mo de données aléatoires) | VM 394 (disque de 4 Gio, 500 Mo de données) |
|---|---|---|
| Sauvegarde | **10,5 s** (747 Mio lus, archive 360 Mo) | **5,8 s** (87 % du disque est vide, archive 500 Mo) |
| Perte totale (destruction) | 3,2 s | 0,9 s |
| Restauration | **13,1 s** (64 Mio/s) | **6,1 s** |
| Remise en service | démarrage 5,5 s → **19 s en tout** après la perte | (VM sans système, non démarrée) |
| Intégrité | `sha256sum -c` : **OK**, fichier de note intact, réseau OK | SHA-256 des 500 premiers Mo **identique** avant/après |

**4. Débits réels vers PBS** (sauvegarde planifiée du 16/12, lien de g8 à 100 Mbit/s) : VM 104 : 22,1 Mio/s (16 min 45 s) ; VM 105 : 12,3 Mio/s (14 min 5 s) ; VM 107 : 9,0 Mio/s (11 min 47 s) ; VM 108 : 15,6 Mio/s (13 min 54 s) ; conteneurs : 5 à 20 s chacun. Le plafond du lien est d'environ 11,9 Mio/s : à ce débit, **restaurer 1 Gio de données non vides depuis PBS prend environ 1 min 25 s**, ce que confirment les essais (CT de 724 Mio : 47 s ; l'estimation vaut pour les gros disques Windows).

---

## P12 : import depuis vSphere / OVF

**Constat : aucune source OVF disponible** (pas d'export vSphere sur le cluster, pas de fichier fourni). Pour ne pas rester sur du documentaire seul, j'ai testé la chaîne d'import avec un **OVF synthétique** (descripteur écrit à la main, disque VMDK de 1 Gio créé avec `qemu-img`). **Ce n'est pas un export vSphere** : il prouve que l'outil et le stockage fonctionnent, pas la compatibilité d'un invité VMware réel.

```bash
qemu-img create -f vmdk p12-disk.vmdk 1G
qm importovf 395 /var/lib/vz/import/p12/test.ovf local-zfs --dryrun 1   # analyse sans rien créer
qm importovf 395 /var/lib/vz/import/p12/test.ovf local-zfs               # import : 2,0 s
```

L'analyse lit bien 1 processeur, 512 Mo, un contrôleur SCSI, le disque de 1 Gio (`scsi0`), le système (`l26`) et la carte réseau `vmxnet3`. **Mais la VM créée n'a pas de carte réseau** : `qm importovf` ignore les cartes réseau, il faut les ajouter à la main (`qm set <id> --net0 virtio,bridge=vmbr1,tag=<vlan>`). Les 3 lignes de configuration obtenues : `cores: 1`, `memory: 512`, `scsi0: local-zfs:vm-395-disk-0`.

**Procédure documentaire pour un vrai export vSphere**
1. Exporter la VM en OVF (client vSphere : *Exporter le modèle OVF*), ou en OVA puis `tar -xf fichier.ova` pour séparer le `.ovf` et les `.vmdk`.
2. Copier les fichiers dans un stockage de type « import » (ici `/var/lib/vz/import/`, le stockage `local` accepte ce contenu).
3. `qm importovf <id> <fichier.ovf> local-zfs`, puis ajouter la carte réseau, choisir `virtio` (ou garder `vmxnet3`/`e1000` le temps de la migration).
4. Windows : installer les pilotes VirtIO avant de passer le disque en VirtIO ; Linux : généralement sans action. Désinstaller les VMware Tools après démarrage.
5. Alternative sans export : le type de stockage `esxi` de Proxmox (`pvesm add esxi ...`) permet d'importer directement depuis un hôte ESXi ou un vCenter. Il est disponible sur ce cluster (Proxmox VE 9.2.2) ; **non testé** faute de serveur ESXi.

À voir avec Florent : l'origine d'un vrai OVF (sinon cette fiche reste documentaire + le test synthétique ci-dessus).

---

## Reste à faire

- **P02 (VM-L, VM-W et 5 tâches chronométrées)** : j'ai besoin de la liste des 5 tâches, du dimensionnement de VM-L et VM-W et du système Linux à utiliser. Disponible sur le cluster : le modèle Windows `106` (ostype win11), l'ISO Windows Server 2025 d'évaluation, les modèles de conteneur Debian 13 et Alpine. **Aucun disque ou ISO Linux de VM** : en télécharger un demande ton accord (fichier, source, taille).
- **PBS : capacité insuffisante pour la nuit prochaine** (24 Go libres pour environ 50 Go ajoutés) : décision à prendre (exclure ou espacer les sauvegardes des VM Hyper-V, ou agrandir le stockage de g8).
- **Isolation des VLAN 20 à 50 vers `10.202.0.0/16`** : décision à prendre (voir P03).
- **Captures d'écran des vraies interfaces** (Proxmox, Kuma, Grafana) : en attente de ta connexion dans Chrome.

## Documentation officielle (éditeur)

Pour vérification :

- Proxmox VE, guide d'administration (réseau, sauvegarde / restauration) : https://pve.proxmox.com/pve-docs/pve-admin-guide.html
- Proxmox VE, migrer depuis un autre hyperviseur : https://pve.proxmox.com/wiki/Migrate_to_Proxmox_VE
- Proxmox VE, import OVF / OVA (`qm importovf`) : https://pve.proxmox.com/wiki/Advanced_Migration_Techniques_to_Proxmox_VE
- VMware vSphere, documentation (côté source de l'export OVF) : https://docs.vmware.com/en/VMware-vSphere
