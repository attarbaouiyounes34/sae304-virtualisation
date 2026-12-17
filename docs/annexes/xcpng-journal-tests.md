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


**Captures :**

![VM-L : XAPI voit les pilotes PV, le systeme et l'IP](../images/xcpng/P02-01-pv-detected.png)
![VM-W creee en ligne de commande](../images/xcpng/P02-02-vmw-cli.png)
![Outils invites : Found incompatible devices](../images/xcpng/P02-03-tools-error.png)
![Taches (b) et (c) refaites sur VM-L (p02b.sh)](../images/xcpng/P02-04-script-b.png)
![Script p02.sh : erreurs (b) et (c) sur VM sans outils](../images/xcpng/P02-05-script.png)
### P03 : réseau et isolation par VLAN (17/12, 09:13 à 09:34)

Deux VM sur le VLAN 20 : **vm-l** et **vm-l2**, obtenue par `xe vm-clone` (1,3 s). Le clone garde l'IP de la source : on modifie `/etc/network/interfaces`, `/etc/hosts` et le nom d'hôte (`hostnamectl`) pour éviter un doublon d'adresse. Le script `p03.sh` enchaîne : ping entre VM du même VLAN, bascule de vm-l2 sur un réseau VLAN 200 (créé avec `xe pool-vlan-create`), ping vm-l et depuis xcpng1, puis retour au réseau d'origine.

- **Même VLAN** : 3/3 réponses, 0 % de perte (0,6 à 1,7 ms).
- **Changement de VLAN de vm-l2** : **1,1 s**, entièrement en ligne de commande. Ensuite **100 % de perte** depuis vm-l et depuis xcpng1 : l'isolation fonctionne. Retour au réseau d'origine : ping rétabli.
- **Réserve nested** : le VLAN 200 n'est pas transporté par le socle (pas de trunk autorisé sur le bridge Proxmox, carte e1000 en `tag=20`). On prouve l'isolation au niveau de XAPI, pas un trunk 802.1Q de bout en bout.


**Captures :**

![Sortie de p03.sh : meme VLAN / VLAN differents](../images/xcpng/P03-01-script.png)
### P04 : pool de 2 hôtes (17/12, 10:00 à 10:56)

**Montage de xcpng2.** Une seule commande `qm create` sur host2 (VM 210, mêmes types de matériel que xcpng1), puis installation depuis la console Proxmox (adresse 192.168.20.22).

**Prérequis relevés avant la jonction :** même version (8.3.0, build « cloud »), aucune VM sur le membre à intégrer, même réseau de gestion (192.168.20.0/24), horloges proches (~15 s d'écart). **Jonction :** `xe pool-join master-address=192.168.20.21 master-username=root master-password=...` tapée sur xcpng2 : la commande dure **6,5 s**, l'agent redémarre, et les deux hôtes sont visibles environ 3 minutes plus tard ; xcpng1 est maître.

**Incident : clavier de la console.** Le mot de passe tapé dans la console noVNC de Proxmox est refusé (*Authentication failed*) : la console envoie les touches en disposition QWERTY alors que le mot de passe a été choisi en AZERTY. Solution : ouvrir une session SSH sur xcpng2 depuis le poste, et saisir le mot de passe avec `read -s`. À retenir pour tout test qui demande un secret : éviter la console Proxmox.

**Test A : arrêt brutal d'un membre, sans HA.** xcpng2 est coupé avec `qm stop 210` à 10:44:07. Le ping vers xcpng2 échoue (*Destination Host Unreachable*) mais le maître continue d'afficher `host-metrics-live = true` jusqu'à 10:52:07 : **le passage à `false` a lieu à 10:52:22, soit 8 min 00 s à 8 min 15 s après la coupure.** Ce n'est pas une erreur de configuration : sans HA, le maître ne considère un membre comme mort qu'après l'expiration d'un délai de heartbeat (la documentation Citrix/XenServer, reprise par XCP-ng, parle de 600 s ; un échange sur la liste xen-api de 2010 décrit le heartbeat de l'esclave vers le maître toutes les 30 s). Notre mesure est un peu plus courte que les 600 s documentés ; l'écart n'est pas expliqué et on ne l'interprète pas. Redémarrage (`qm start 210` à 10:53:14) : `live = true` de nouveau à 10:55:53, soit **2 min 39 s**. Sans HA, XAPI ne relance pas les VM du membre tombé. Non fait : le test B (panne du maître), que la documentation traite par `pool-emergency-transition-to-master` puis `pool-recover-slaves`.


**Captures :**

![Creation de xcpng2 (VM 210)](../images/xcpng/P04-01-qm-create.png)
![Jonction au pool (6,5 s)](../images/xcpng/P04-02-join.png)
![Ping xcpng2 en echec, live=true encore affiche](../images/xcpng/P04-03-unreachable.png)
![Pool : xcpng1 maitre, deux hotes](../images/xcpng/P04-04-hosts.png)
![Passage a live=false a 10:52](../images/xcpng/P04-05-live-false.png)
### P05 : stockage partagé NFS (17/12, 11:00 à 12:40)

**Cible.** nas-obs (VM 400, Debian 13, 192.168.30.30, VLAN 30) exporte `/srv/nfs/xcpng` avec `rw, sync, no_subtree_check, no_root_squash` (KAN-58, Florent). **Problème :** les hôtes sont sur le VLAN 20 et n'atteignent pas le VLAN 30. **Choix :** une 2ᵉ carte virtuelle par hôte (`qm set 210 --net1 e1000,bridge=vmbr1,firewall=0,tag=30`, idem VM 200), adresses 192.168.30.41 et .42 (la plage .40 à .49 est réservée à XCP-ng par Florent).

**Incident : une carte ajoutée à chaud ne se « branche » pas.** XAPI enregistre la nouvelle carte sous un nom `side-6857-eth1` et `xe pif-plug` répond « unknown error ». Cause probable : le pont OVS créé à partir de ce nom (`brside-6857-eth1`, 16 caractères) dépasse la limite de 15 caractères d'un nom d'interface Linux (hypothèse déduite des noms, non confirmée dans les journaux). Correction : renommer l'interface du noyau (`ip link set dev side-7912-eth1 name eth1`), faire oublier la PIF (`xe pif-forget`), la redécouvrir (`xe pif-scan`) sous le nom `eth1`, puis `pif-reconfigure-ip mode=static` et `pif-plug` : nas-obs répond. Ajouter la carte VM éteinte devrait éviter le problème (hypothèse non testée).

**SR NFS et déplacement du disque.** `xe sr-create type=nfs shared=true ... device-config:server=192.168.30.30 device-config:serverpath=/srv/nfs/xcpng` : **1,5 s** ; les deux hôtes ont leur PBD attaché (SR de 210 Go, dont 72,8 déjà occupés par d'autres équipes). Le disque de vm-l (20 Gio, 2,7 Go réellement écrits) passe sur ce SR **à chaud** avec `xe vdi-pool-migrate` en **1 min 32 s** (~30 Mo/s effectifs) ; la VM reste allumée. Une écriture de 1 Gio dans la VM affiche 1,4 Go/s : valeur écartée, irréaliste pour le NFS imbriqué (cache ou `/tmp` en mémoire), cohérent avec « pas de performances en nested ».

**Option répliquée / hyperconvergée : non testée.** XOSTOR, le stockage répliqué de XCP-ng (équivalent de vSAN), exige au moins 3 hôtes, un réseau dédié et davantage de mémoire pour le dom0 (documentation officielle) ; nous avons 2 hôtes. À documenter comme limite (preuve DOC). Point de comparaison : Florent a pu réaliser une réplication ZFS à 2 nœuds sous Proxmox, ce qui est un avantage de Proxmox dans notre contexte. Une solution tierce à 2 nœuds existe côté XCP-ng (StarWind VSAN) : à citer comme alternative, sans l'avoir testée.


**Captures :**

![PIF creee a chaud : side-6857-eth1](../images/xcpng/P05-01-pif-side.png)
![Correction : rename, forget/scan, IP statique, plug](../images/xcpng/P05-02-fix.png)
![Creation du SR NFS partage (1,5 s)](../images/xcpng/P05-03-sr-create.png)
![Deplacement du disque vers NFS (1 min 32 s)](../images/xcpng/P05-04-migrate.png)
### P06 : migration à chaud (17/12, 12:51 à 13:52)

**Protocole.** L'observateur est un `ping -i 0.2 -D` lancé depuis xcpng1 vers vm-l (jamais depuis la VM qui migre). La coupure est le plus grand écart entre deux réponses, extrait du journal. Les migrations vont et viennent entre xcpng1 et xcpng2 avec `xe vm-migrate live=true`.

| Cas | Durée | Coupure max | Essais |
|---|---|---|---|
| Disques sur NFS, série 1 (sans journal de ping) | 20,5 / 18,9 / 19,7 s | - | 3 |
| Disques sur NFS, série 2 (avec journal) | 18,8 / 19,7 / 18,8 s | 3,90 / 3,46 / 3,88 s (~17 à 20 paquets perdus) | 3, médiane 18,8 s et 3,88 s |
| Sans stockage partagé (disques sur SR locaux) | 1 min 50 s (110,2 s) | 5,10 s | 1 |

**Sans stockage partagé**, les deux disques sont d'abord ramenés sur les SR locaux, puis `xe vm-migrate ... remote-master=192.168.20.21 remote-username=root remote-password=... vdi:<disque>=<SR cible>` déplace mémoire et disques d'un coup. Particularités relevées : même **à l'intérieur d'un pool**, cette migration exige les identifiants du maître et **refuse le mappage de carte réseau** (« VIF mapping is not allowed for intra-pool migration ») ; une première tentative a échoué sur un mot de passe mal collé, refaite avec `read -s`. Valeurs gonflées par le nested (réserve du protocole) : on retient l'ordre de grandeur, une coupure de quelques secondes dans les deux cas, et le coût de la copie des disques sans stockage partagé.


**Captures :**

![Serie 1 (script p06.sh)](../images/xcpng/P06-01-run1.png)
![Coupures de la serie 2](../images/xcpng/P06-02-gaps.png)
![Migration avec disques : 1 min 50 s](../images/xcpng/P06-03-storage-migration.png)
### P08 : sauvegarde et restauration complète (17/12, 14:03 à 14:58)

**Principe.** Un fichier témoin de 100 Mo aléatoire est créé dans vm-l, son SHA-256 est noté, la VM est sauvegardée avec l'outil natif, puis restaurée sur **l'autre hôte**, et l'empreinte est comparée.

| Étape | Commande (extrait) | Durée |
|---|---|---|
| Instantané de vm-l allumée | `xe vm-snapshot` | 3,5 s |
| Export en archive | `xe snapshot-export-to-template` → `.xva` de **2,6 Go** | 31,0 s (~85 Mo/s) |
| Import sur xcpng1 | `xe vm-import ... sr-uuid=<SR local xcpng1>` → un modèle | 23,3 s |
| Création de la VM | `xe vm-install template-uuid=...` (copie des disques) | 43,5 s |
| Démarrage sur xcpng1 | `xe vm-start on=<hôte>`, SSH joignable | < 40 s |
| Vérification | `sha256sum` du témoin avant / après | **identiques** |

- **Pourquoi un instantané d'abord.** `xe vm-export` ne sélectionne que des VM : sur un instantané il répond « No matching VMs found ». On exporte donc l'instantané avec `snapshot-export-to-template`, ce qui sauvegarde la VM sans l'arrêter.
- **Étape manuelle propre à l'outil.** L'archive importée devient un **modèle** : il faut en créer une VM. Autre piège : `xe vm-start` prend `on=`, pas `host=`. La VM restaurée garde la même IP, donc vm-l d'origine a été éteinte pour éviter un conflit.
- **RTO.** La chaîne mesurée (import + création) fait ~67 s, plus le démarrage. Pas de bout en bout automatisé : à la main, de l'import (14:25) à la VM joignable (14:33), il s'est écoulé 8 minutes, dont une erreur de commande. Le RTO réel dépend donc de l'automatisation.
- **Chiffrement : non, avec l'outil natif.** `tar tf` montre `ova.xml` et des blocs `Ref:...` avec leur `.xxhash` (contrôle d'intégrité, pas de chiffrement). Les sauvegardes de Xen Orchestra peuvent être chiffrées : à vérifier dans leur documentation avant de l'écrire.
- **Où l'export est écrit.** Par défaut sur le disque du dom0 (18 Go, 61 % utilisés après cet export de 2,6 Go) : à ne pas faire en production, il faudrait un NFS dédié ou Xen Orchestra.
- **Non fait :** la partie VM-W (fichier témoin sous Windows), faute d'outils invités.


**Captures :**

![Fichier temoin et empreinte avant sauvegarde](../images/xcpng/P08-01-witness.png)
![Export de l'instantane : 31 s, 2,6 Go](../images/xcpng/P08-02-export.png)
![Import de l'archive : 23,3 s (un modele est cree)](../images/xcpng/P08-03-import.png)
![Empreintes identiques avant et apres restauration](../images/xcpng/P08-04-hash.png)
![Contenu de l'archive : ova.xml, aucun chiffrement](../images/xcpng/P08-05-tar.png)
### P10 : panne brutale d'un hôte avec HA (17/12, 14:59 à 15:22)

**Prérequis de HA relevés.** Toutes les VM protégées doivent avoir leurs disques sur un SR partagé : les deux disques de vm-l-restauree sont déplacés à chaud sur NFS (**13,5 s** pour 10 Go, **1 min 23 s** pour 20 Go). La VM fait 2 Gio ; xcpng2 a 4,5 Gio libres, donc on ne protège que cette VM. Le SR NFS commun sert de disque de heartbeat.

`xe pool-ha-enable heartbeat-sr-uuids=<SR NFS>` réussit en **33,9 s** : l'activation n'est pas bloquée par le nested. Juste après, `ha-host-failures-to-tolerate` et `ha-plan-exists-for` valent 0 : **aucune VM n'est encore protégée**, HA n'a rien à garantir. On marque la VM avec `xe vm-param-set ha-restart-priority=restart order=1`, et on fixe la tolérance à 1 panne (le calcul théorique de XAPI donne 2) : le plan existe alors (`ha-plan-exists-for = 1`).

**Panne brutale et RTO.** La VM tourne sur xcpng2. Un ping horodaté tourne en tâche de fond sur xcpng1 (qui reste allumé). À **15:14:49**, `qm stop 210` coupe xcpng2 brutalement. La VM réapparaît sur xcpng1 (`sur = 75f55112...`) ; le journal de ping donne une coupure de **127,093 s**, reprise à 15:16:57. La coupure commence 15:14:50, en accord avec l'heure de la panne : les horloges de host2 et xcpng1 sont cohérentes. Le démarrage de la VM elle-même pèse peu (quelques secondes mesurées lors d'un démarrage direct) : l'essentiel du **RTO de 2 min 07 s** est le temps de détection et de décision de HA. Comparaison : sans HA, 8 minutes pour seulement constater la panne (P04). La seconde coupure de 3,5 s du journal (15:20:37) est la migration de retour vers xcpng2 : sans rapport avec la panne.

**Réserve : 1 essai sur 3 seulement.** Pas de watchdog matériel en nested : l'activation de HA n'a pas échoué, mais l'auto-redémarrage d'un hôte qui perd le heartbeat (fencing) n'a pas été éprouvé. Le disque de heartbeat est sur un NFS partagé avec d'autres équipes (les premiers pings vers nas-obs ont pris de 0,4 à 1,4 s) : risque de fausse alerte à noter. Avant la bascule, vm-l-restauree s'était éteinte sans qu'on en connaisse la cause (non reproduit). HA reste activé sur le pool et doit être désactivé (`xe pool-ha-disable`) en fin de session.


**Captures :**

![Disques de la VM deplaces vers NFS](../images/xcpng/P10-01-disks.png)
![Activation de HA (33,9 s)](../images/xcpng/P10-02-ha-enable.png)
![Priorite restart, plan HA existant](../images/xcpng/P10-03-ha-plan.png)
![Journal de ping : coupure de 127 s](../images/xcpng/P10-04-rto.png)
### P12 : import depuis vSphere (17/12, en cours)

**Choix de l'outil.** L'import d'OVA ou de VMDK, et l'outil V2V depuis vSphere, passent par **Xen Orchestra** (le protocole le cite pour XCP-ng). Le gratuit se compile depuis les sources : l'appliance XOA est l'offre commerciale, et la documentation de XO précise que l'installation par les sources n'a ni support ni assurance qualité ; le bandeau de l'interface le répète. On l'installe sur vm-l2 (Debian 13, 4 Gio, utilisateur non root, port 8080).

**4 incidents résolus pendant la compilation :**

| Incident | Cause | Résolution |
|---|---|---|
| `yarn` échoue après 3 min 45 s | Node 20.19.2 (celui de Debian 13) refusé par `vitest@5.1.2` : il exige Node ≥ 22.12, 24 ou ≥ 26 | Node 24 installé dans `~/node` depuis l'archive officielle, SHA-256 vérifié |
| `yarn build` : « JavaScript heap out of memory » | L'étape `type-check` de la nouvelle interface (`@xen-orchestra/web`, v6) atteint ~1,9 Go de tas : limite par défaut de V8, pas la RAM de la VM (4 Gio) | Non corrigé : l'interface v5 (complète) suffit. Piste : `NODE_OPTIONS=--max-old-space-size` |
| `yarn start` : `libfuse.so.2` introuvable | Le module `fuse-native` (montage des sauvegardes) a besoin de la bibliothèque FUSE | Paquet `libfuse2t64` (nom sous Debian 13) |
| Interface web introuvable | Les chemins relatifs du fichier de configuration (`v5 → ../xo-web/dist`) sont résolus depuis `~/.config/xo-server/`, vers un dossier inexistant | Chemins absolus ; port 8080 (non root) ; dossier `/var/lib/xo-server` créé |

Résultat : l'interface v5 est compilée (36 tâches réussies sur 37, le type-check de la v6 s'arrête sur la limite de tas V8), XO 5.217.0 écoute sur `http://192.168.20.32:8080/v5` (bandeau : version sans support ni mises à jour). Aucun pool n'est encore ajouté.

**Reste pour P12 :** ajouter le pool (xcpng1 en maître, certificat auto-signé accepté), obtenir la **source**, importer en chronométrant (durée active et totale, étapes manuelles, pilotes, retour arrière), vérifier que la VM démarre, puis captures. Aucun export VMware réel n'est disponible (note de Florent du 14/12). Plan de repli : un VMDK produit avec `qemu-img` à partir d'une image Debian officielle, à présenter comme **pas un export vSphere** : il testerait le chemin d'import VMDK vers XCP-ng, pas la compatibilité d'une VM issue de vSphere (pilotes VMware Tools, contrôleur disque, carte réseau).


**Captures :**

![Node 20 refuse par vitest](../images/xcpng/P12-01-vitest.png)
![Build web v6 : JavaScript heap out of memory](../images/xcpng/P12-02-oom.png)
![Demarrage refuse : libfuse.so.2 manquante](../images/xcpng/P12-03-fuse.png)
![XO 5.217.0 ecoute sur le port 8080](../images/xcpng/P12-04-start.png)
![Xen Orchestra operationnel (v5, aucun pool ajoute)](../images/xcpng/P12-05-xo-home.png)
## Limites à écrire dans le rapport

- **Nested** : disques et cartes émulés, hôte partagé avec les autres équipes ; durées gonflées, aucune valeur de performance n'est exploitable.
- **Pas de trunk VLAN** de bout en bout (P03) ; **pas de watchdog ni de vrai fencing** (P10) ; heartbeat sur un NFS partagé.
- **Essais uniques** : P06 sans stockage partagé (1 sur 3), P10 (1 sur 3), P04 test B non fait.
- **VM-W** sans outils invités : pas d'opérations à chaud, pas de test P08 sous Windows ; second technicien de P02 (critère E2) non fait.
- **Stockage répliqué** (XOSTOR) non testé : 3 hôtes minimum ; documenté sur la documentation officielle.
- **Source VMware** absente pour P12 : le résultat, s'il est obtenu avec un VMDK converti, ne vaut pas migration vSphere réelle.
- **Xen Orchestra depuis les sources** : pas de support ; à comparer à l'offre XOA dans le TCO.

## Reste à faire (ordre proposé)

- **P12** : ajouter le pool dans XO, produire ou obtenir la source, importer et chronométrer, captures.
- **Compléments rapides** si le temps le permet : P10 essais 2 et 3 ; P06 sans stockage partagé, essais 2 et 3 ; P04 test B.
- **P02** : second technicien (E2) ; reprise éventuelle de VM-W (XenClean) seulement si le temps le permet.
- **Données** à reporter : `data/resultats-tests.csv` (annexe A), `data/temps.csv` (durées réelles par tâche, à renseigner), images `docs/images/xcpng/Pxx-NN-description.png`.
- **Avant la remise à blanc** : rapatrier les fichiers de résultats des hôtes (annexe B), désactiver HA, supprimer VM de test, instantanés, modèle importé, archive `.xva`, VM vm-l2 (XO), retirer la clé SSH `id_p03` de vm-l.

## Annexe B : identifiants et état à la fin de la journée

| Élément | Valeur |
|---|---|
| Hôtes | xcpng1 192.168.20.21 (maître ; VLAN 30 : 192.168.30.41) ; xcpng2 192.168.20.22 (VLAN 30 : 192.168.30.42) |
| Réseau | passerelle 192.168.20.253 (routeur NAT, conteneur 101) ; DNS 10.255.255.200 ; nas-obs 192.168.30.30, export `/srv/nfs/xcpng` |
| SR | NFS-commun (210 Go) ; stockage local xcpng1 ; stockage local xcpng2 |
| VM | **vm-l-restauree** (HA, disques sur NFS, en marche) ; **vm-w** (sans outils) ; **vm-l2** (192.168.20.32, héberge Xen Orchestra, 4 Gio) ; vm-l d'origine éteinte ; vm-p02 et vm-p02-clone éteintes |
| Pool | HA **activé** (heartbeat sur NFS-commun, tolérance 1) : à désactiver ; réseau VLAN200 créé pour P03 |

> Aucun mot de passe, jeton ni clé privée ne figure dans ce document.

## Sources documentaires

- Citrix / XenServer : documentation sur les pannes de machine et le heartbeat d'un pool (détection d'un membre sans HA, délai de 600 s).
- Liste de diffusion xen-api (2010) : heartbeat des esclaves vers le maître, champ `live`.
- Documentation XCP-ng : haute disponibilité (heartbeat SR), XOSTOR (prérequis), installation et migration.
- Documentation Xen Orchestra : installation depuis les sources (Node.js, Yarn, Redis, 4 Go de RAM pour compiler, pas de support) ; dépôt `vatesfr/xen-orchestra`.
- Protocole commun du dépôt : `docs/methodologie/03-protocole-test.md` (v0.4) et plan C : `docs/plan-C.md`.
