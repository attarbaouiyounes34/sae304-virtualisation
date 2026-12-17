# Journal de tests : XCP-ng 8.3 (nested)

> **Réalisé par :** Younes
> Un bloc par test (voir `docs/methodologie/03-protocole-test.md`). Technicien : Younes ATTARBAOUI. Solution : **XCP-ng 8.3.0** (nested dans Proxmox). Tickets : KAN-31 (épic XCP-ng), KAN-46. État au 17/12/2026.
> Mesures chiffrées aussi dans `data/resultats-tests.csv`. **Aucun secret** dans ce document (mots de passe saisis avec `read -s`, absents de l'historique et des captures).
> **Réserve (nested) :** toutes les durées sont mesurées en imbriqué (disques et cartes émulés, hôte partagé avec les autres équipes) : elles comparent des ordres de grandeur et des fonctions, pas des performances. Plusieurs mesures n'ont qu'un essai (le protocole en demande trois) ; c'est indiqué à chaque fois.

## Suivi

| Test | Intitulé | Statut | Résultat principal |
|---|---|---|---|
| P01 | Installation | **fait** (14/12) | 0,9 h ; deux hôtes XCP-ng 8.3.0 installés en nested (guide dans `docs/annexes/`) |
| P02 | VM-L, VM-W, 5 tâches | **partiel** (16-17/12) | tâches (a) à (e) : 2,6 / 1,2 / 1,1 / 3,0 / 6,3 s. **Outils invités impossibles à installer sur VM-W** (incident, ~4 h). Second technicien (critère E2) à faire |
| P03 | Réseau, VLAN | **fait** | même VLAN : 0 % de perte ; VLAN différents : 100 % de perte ; changement de VLAN en 1,1 s (CLI) |
| P04 | Pool de 2 hôtes | **fait** (test A) | jonction au pool en quelques minutes. Sans HA, un hôte coupé n'est déclaré mort qu'après ~**8 min**. Panne du maître non testée |
| P05 | Stockage partagé | **partiel** | SR NFS créé en 1,5 s ; disque de 20 Go déplacé à chaud en 1 min 32 s. **Option répliquée (XOSTOR) non testable** : 3 hôtes minimum |
| P06 | Migration à chaud | **fait** | stockage partagé : ~19 s, coupure **3,9 s** (3 essais). Sans stockage partagé : 1 min 50 s, coupure 5,1 s (1 essai) |
| P08 | Sauvegarde / restauration | **partiel** (VM-L) | export 31 s, 2,6 Go ; restauration ~67 s + démarrage ; empreinte SHA-256 identique. Export non chiffré. VM-W non faite |
| P10 | Panne d'hôte + HA | **partiel** (1 essai sur 3) | **RTO = 127 s** (2 min 07 s) avec HA, contre ~8 min de simple détection sans HA |
| P12 | Import vSphere | **en cours** | Xen Orchestra compilé et démarré sur vm-l2 (4 incidents résolus). Pool à ajouter, source VMware à obtenir, import à chronométrer |

## À retenir pour la comparaison avec vSphere

- **Les fonctions du protocole sont toutes disponibles** sous XCP-ng en nested : pool, stockage NFS partagé, migration à chaud (avec et sans stockage partagé), HA avec disque de heartbeat, sauvegarde et restauration complètes.
- **La CLI `xe` couvre tout** et se prête aux scripts chronométrés. Les besoins « de confort » (import OVA/VMDK, V2V depuis vSphere, sauvegardes planifiées) passent par **Xen Orchestra**, à installer à part : l'appliance officielle (XOA) est une offre commerciale ; l'installation depuis les sources, gratuite, n'a ni support ni assurance qualité d'après la documentation de XO. C'est un poste à compter dans le TCO.
- **HA** : une fois activée, la VM est relancée sur l'autre hôte en **127 s** (un seul essai). Sans HA, le pool met environ 8 min à constater la panne et ne relance rien.
- **Stockage réparti à 2 nœuds** : XOSTOR, la réponse XCP-ng à vSAN, demande au moins 3 hôtes. À 2 nœuds, Proxmox a pu faire une réplication ZFS (Florent) ; c'est un avantage de Proxmox dans notre contexte.
- **Sauvegarde native `xe`** : archive `.xva` non chiffrée, écrite par défaut sur le disque du dom0 (18 Go) ; la restauration passe par un modèle à convertir en VM. Fiable (empreinte identique) mais pas industrialisée sans Xen Orchestra.
- **Windows sous XCP-ng** : l'installation du système se passe bien, pas celle des outils invités (voir P02). Sans outils, pas d'opérations à chaud sur la VM.

## Environnement et choix de départ

**Socle.** `host2` : Proxmox VE 9.2.2 (AMD EPYC 7302P, 125 Gio de RAM). Les deux hôtes XCP-ng sont des VM Proxmox de host2.

| | xcpng1 (VM 200) | xcpng2 (VM 210) | nas-obs (VM 400) |
|---|---|---|---|
| Rôle | maître du pool | membre du pool | cible NFS partagée (équipe) |
| Ressources | 8 vCPU, 32 Gio, 100 Go | 4 vCPU, 8 Gio, 50 Go | Debian 13, 2 Gio |
| eth0 (VLAN 20, gestion+VM) | 192.168.20.21 | 192.168.20.22 | - |
| eth1 (VLAN 30, stockage NFS) | 192.168.30.41 | 192.168.30.42 | 192.168.30.30 |

- **Pourquoi XCP-ng.** Plan C retenu par le groupe (Maxime : Hyper-V ; Florent : Proxmox et référent stockage ; Younes : XCP-ng avec pool, stockage partagé et Xen Orchestra). Il est libre et son modèle (pool, SR partagé, migration, HA) est le plus proche de celui de vSphere.
- **Dimensionnement.** xcpng1 : 8 vCPU, 32 Gio, 100 Go. xcpng2 : seulement 4 vCPU, 8 Gio, 50 Go, car host2 n'avait plus qu'une trentaine de Gio libres sur 125 (les VM du projet en occupaient déjà 95). La VM de test HA (2 Gio) est la seule qu'xcpng2 puisse reprendre.
- **Matériel virtuel.** CPU `host` (expose la virtualisation à l'hôte imbriqué), RAM fixe sans ballooning, disque `lsi` et carte `e1000` (matériel émulé qu'XCP-ng reconnaît), pare-feu Proxmox désactivé.
- **Réseau.** Le routeur de la salle (conteneur 101, NAT) n'achemine pas le VLAN 20 vers le VLAN 30. Plutôt que de toucher à un équipement partagé (interdit par le protocole), on a ajouté une **seconde carte virtuelle sur le VLAN 30** à chaque hôte XCP-ng (une carte par VLAN sur la VM ; pas de SR-IOV).
- **Méthode.** Commandes `xe` et scripts `/root/p0X.sh` qui écrivent leurs résultats ; chronométrage par `time` ; l'observateur de ping tourne sur un hôte autre que la VM mesurée (protocole) ; mots de passe saisis avec `read -s` pour qu'ils ne figurent ni dans l'historique ni dans les captures.

---

### P01 : Installation de l'hyperviseur (KAN-39)

**Fait le 14/12 (0,9 h).** XCP-ng 8.3.0 installé depuis l'ISO officielle sur les deux VM nested (pas à pas dans `docs/annexes/xcpng-guide-installation.md`, 19 captures). Deux hôtes opérationnels, prêts pour le pool.

### P02 : VM-L, VM-W et 5 tâches courantes

**Préparation (16/12).** Debian 13.8 (netinst, 758 Mio, 25 s) et Windows Server 2022 en évaluation (4,7 Go, 2 min 35 s) téléchargées dans un dépôt ISO local de xcpng1 (`/iso`). L'outil `sha256sum` du dom0 refuse l'option `--ignore-missing` (version ancienne) : l'empreinte se compare à la main.

- **VM-L** (Debian 13, 2 vCPU, 2 Gio, 20 Go) créée depuis XO Lite puis installée en **31 min 29 s**, incidents compris. Les outils invités viennent du CD `guest-tools.iso` puis de son script `install.sh` : XAPI voit ensuite la version des pilotes (v7.30.0), le système (Debian 13) et l'adresse IP : les outils invités sont actifs.
- **VM-W** (Windows Server 2022, 64-bit) créée en CLI : 4 vCPU, 4 Gio, disque agrandi à 40 Go (`vdi-resize`), ISO en lecteur CD, installation par la console XO Lite (~19 min).

**Incident technique : les outils invités refusent de s'installer sur VM-W.** L'installateur s'arrête sur `Found incompatible devices : PCI\VEN_5853&DEV_C000...` (5853 = identifiant constructeur de Xen) et demande de désactiver la gestion des pilotes PV par Windows Update, puis de désinstaller les pilotes existants (outil XenClean). Le paramètre `has-vendor-device` de la VM a été remis à `false` (relevé : `false`) sans effet ; l'étape XenClean n'a pas été menée à bout. Environ **4 h** y ont été passées. **Décision :** arrêter, documenter l'incident, et mesurer les tâches P02 sur VM-L. Conséquences : VM-W tourne sans outils invités, pas d'opérations à chaud dessus, et la partie VM-W de P08 n'est pas faite.

**Les 5 tâches courantes (17/12)** - mesurées sur VM-L :

| Tâche | Durée | Remarque |
|---|---|---|
| (a) créer une VM depuis un modèle | 2,6 s | création de l'objet VM (sans installer l'OS) |
| (b) ajouter un disque de 10 Go à chaud | 1,2 s | sur VM-L. **Refusé sur une VM sans outils** : « requires PV drivers to be installed but the drivers were not detected » |
| (c) changer le VLAN d'une VM | 1,1 s | sur VM-L (carte rebranchée sur un autre réseau). Refusé sans outils : « currently attached to a running VM » |
| (d) redémarrer | 3,0 s | redémarrage forcé |
| (e) cloner | 6,3 s | clone complet (`vm-copy`). Le clone rapide (`vm-clone`) prend 1,3 s : utilisé en P03 |

**Enseignement :** l'ajout à chaud d'un disque ou d'une carte réseau repose sur l'agent invité, donc **les outils sont obligatoires** pour exploiter une VM allumée. Non fait : le second technicien (critère E2).

### P03 : réseau et isolation par VLAN (17/12, 09:13 à 09:34)

Deux VM sur le VLAN 20 : **vm-l** et **vm-l2**, obtenue par `xe vm-clone` (1,3 s). Le clone garde l'IP de la source : on modifie `/etc/network/interfaces`, `/etc/hosts` et le nom d'hôte (`hostnamectl`) pour éviter un doublon d'adresse. Le script `p03.sh` enchaîne : ping entre VM du même VLAN, bascule de vm-l2 sur un réseau VLAN 200 (créé avec `xe pool-vlan-create`), ping vm-l et depuis xcpng1, puis retour au réseau d'origine.

- **Même VLAN** : 3/3 réponses, 0 % de perte (0,6 à 1,7 ms).
- **Changement de VLAN de vm-l2** : **1,1 s**, entièrement en ligne de commande. Ensuite **100 % de perte** depuis vm-l et depuis xcpng1 : l'isolation fonctionne. Retour au réseau d'origine : ping rétabli.
- **Réserve nested** : le VLAN 200 n'est pas transporté par le socle (pas de trunk autorisé sur le bridge Proxmox, carte e1000 en `tag=20`). On prouve l'isolation au niveau de XAPI, pas un trunk 802.1Q de bout en bout.

### P04 : pool de 2 hôtes (17/12, 10:00 à 10:56)

**Montage de xcpng2.** Une seule commande `qm create` sur host2 (VM 210, mêmes types de matériel que xcpng1), puis installation depuis la console Proxmox (adresse 192.168.20.22).

**Prérequis relevés avant la jonction :** même version (8.3.0, build « cloud »), aucune VM sur le membre à intégrer, même réseau de gestion (192.168.20.0/24), horloges proches (~15 s d'écart). **Jonction :** `xe pool-join master-address=192.168.20.21 master-username=root master-password=...` tapée sur xcpng2 : la commande dure **6,5 s**, l'agent redémarre, et les deux hôtes sont visibles environ 3 minutes plus tard ; xcpng1 est maître.

**Incident : clavier de la console.** Le mot de passe tapé dans la console noVNC de Proxmox est refusé (*Authentication failed*) : la console envoie les touches en disposition QWERTY alors que le mot de passe a été choisi en AZERTY. Solution : ouvrir une session SSH sur xcpng2 depuis le poste, et saisir le mot de passe avec `read -s`. À retenir pour tout test qui demande un secret : éviter la console Proxmox.

**Test A : arrêt brutal d'un membre, sans HA.** xcpng2 est coupé avec `qm stop 210` à 10:44:07. Le ping vers xcpng2 échoue (*Destination Host Unreachable*) mais le maître continue d'afficher `host-metrics-live = true` jusqu'à 10:52:07 : **le passage à `false` a lieu à 10:52:22, soit 8 min 00 s à 8 min 15 s après la coupure.** Ce n'est pas une erreur de configuration : sans HA, le maître ne considère un membre comme mort qu'après l'expiration d'un délai de heartbeat (la documentation Citrix/XenServer, reprise par XCP-ng, parle de 600 s ; un échange sur la liste xen-api de 2010 décrit le heartbeat de l'esclave vers le maître toutes les 30 s). Notre mesure est un peu plus courte que les 600 s documentés ; l'écart n'est pas expliqué et on ne l'interprète pas. Redémarrage (`qm start 210` à 10:53:14) : `live = true` de nouveau à 10:55:53, soit **2 min 39 s**. Sans HA, XAPI ne relance pas les VM du membre tombé. Non fait : le test B (panne du maître), que la documentation traite par `pool-emergency-transition-to-master` puis `pool-recover-slaves`.

