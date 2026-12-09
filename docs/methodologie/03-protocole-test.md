# 03. Protocole de test commun

> Brouillon v0.2, 2026-12-09. Les commandes citées sont des **pistes à vérifier dans la documentation officielle de votre version** : ce document fixe *quoi* tester et *quoi* mesurer, pas la recette exacte de chaque hyperviseur.

## Principe
Les 18 tests (P01 à P18) sont **identiques** pour Proxmox (nested, Florent), Hyper-V sur Windows Server (Maxime) et XCP-ng (Younes). Le socle Proxmox bare metal sert de point de comparaison pour estimer l'effet du nested (voir P18). Objectif : comparer **les fonctionnalités et la facilité d'exploitation**, pas les performances brutes.

## Conditions communes
- **VM de test.** `VM-L` : Linux Debian stable, 2 vCPU, 2 Go, 20 Go. `VM-W` : Windows Server (licence/évaluation fournie par le responsable), 4 vCPU, 4 Go, 40 Go, avec les pilotes/outils invités de la solution. Même spécification pour tout le monde.
- **Hôtes de test.** Au moins **2 hôtes** par solution (nested) pour migration, réplication, HA ; plus un arbitre/témoin si la solution l'exige (quorum). Dimensionnement exact à arbitrer dans `06-plan-repartition.md` (RAM des Dell).
- **Observateur.** Un conteneur ou une VM Linux sur le même VLAN lance les `ping` : `ping -i 0.2 -D <IP-VM> | tee /tmp/Pxx-ping.log` (horodatage) puis coller les lignes utiles dans la fiche de test (les journaux bruts ne vont pas dans le dépôt). On compte les paquets perdus, on n'utilise pas un ping lancé depuis la VM qui migre.
- **Chronométrage.** `date +%s` avant/après, ou `time`. Séparer **durée active** (nos manipulations) et **durée d'attente** (copie, redémarrage).
- **Répétitions.** Quand c'est possible, **3 essais** ; on garde la médiane et min/max (une seule mesure ne dit rien du bruit).
- **Quorum du socle.** Ne pas redémarrer ni mettre à jour les Dell tant que le QDevice n'est pas installé. Tout ce qui redémarre se fait **dans les VM nested**.
- **Sécurité du labo.** Aucun scan du réseau de la salle ; seulement vos propres hôtes nested depuis votre propre VM. Rien sur les équipements réseau partagés. Aucun secret dans les captures ni les journaux commités.
- **Preuves.** Nom : `docs/images/<solution>/Pxx-NN-description.png`, sorties de commande collées en bloc de code dans la fiche. Résultats chiffrés → `data/resultats-tests.csv`.

## Priorités et validité en nested
Priorité : **M** = indispensable, **S** = souhaitable, **C** = si le temps le permet. Validité nested : ✓ valable, ⚠ valable avec réserve (à écrire), ✗ non valable.

| ID | Test | Critère | Prio | Nested | Durée est. |
|---|---|---|---|---|---|
| P01 | Installation de l'hyperviseur | E1 | M | ✓ (durées non comparables au physique) | 1,5 à 3 h |
| P02 | Création de VM-L et VM-W + 5 tâches courantes chronométrées | E2 | M | ✓ | 1 h |
| P03 | Réseau : VLAN, trunk, isolation | T6 | M | ⚠ (trunk à autoriser côté socle) | 1 h |
| P04 | Cluster/pool de 2 hôtes | T3, T1 | M | ✓ | 1,5 h |
| P05 | Stockage partagé (NFS/iSCSI) + option répliquée/hyperconvergée | T3 | M | ✓ fonctions, ✗ performances | 2 h |
| P06 | Migration à chaud (avec et sans stockage partagé) | T2 | M | ⚠ (durées gonflées) | 1 h |
| P07 | Snapshots | T5 | S | ✓ | 45 min |
| P08 | Sauvegarde et restauration complète | T5 | M | ✓ fonctions, ✗ débits | 2 h |
| P09 | Réplication asynchrone et RPO réel | T4 | S | ✓ | 2 h |
| P10 | Panne simulée d'un hôte + HA | T1 | M | ⚠ (pas de vraie panne matérielle, watchdog/fencing virtuels) | 2 h |
| P11 | PRA : reprise sur « site de repli » simulé | T4 | S | ⚠ | 1,5 h |
| P12 | Import d'une VM depuis vSphere/OVF | T7, F2 | M | ✓ | 2 h |
| P13 | Export et import croisé vers une autre solution | G1 | S | ✓ | 1,5 h |
| P14 | Sécurité : 2FA, RBAC, audit, chiffrement, ports exposés | S1 à S3 | S | ✓ | 2 h |
| P15 | Supervision et alertes | E3 | C | ✓ | 1,5 h |
| P16 | API / automatisation : créer et supprimer une VM par script | E4 | C | ✓ | 1,5 h |
| P17 | Mise à jour d'un hôte sans arrêt des VM | E5 | S | ✓ | 1,5 h |
| P18 | Indicateurs de performance (non classant) | aucun (mesure du biais nested) | C | ✗ en valeur absolue | 1,5 h |

**Noyau indispensable (M) ≈ 14,5 h par technicien**, ensemble complet ≈ 29 h, hors rédaction. À comparer avec le temps réellement disponible ; si trop long, on coupe par priorité, on le note et on met **ND** sur les critères concernés.

## Fiches de test

### P01 Installation de l'hyperviseur
- **Préparation :** ISO officielle, somme de contrôle vérifiée ; VM nested créée (CPU `host`, VLAN 20, pare-feu de la carte décoché).
- **Action :** installer en suivant le guide ; relever chaque étape manuelle.
- **Attendu :** interface de gestion et SSH/accès distant joignables ; version relevée.
- **Mesure :** durée active, durée totale, nombre d'incidents, nombre d'étapes manuelles.
- **Preuve :** écran final + sortie de la commande de version ; capture de la somme de contrôle.

### P02 VM-L, VM-W et 5 tâches courantes
- **Préparation :** ISO Debian et Windows Server disponibles dans la solution.
- **Action :** créer `VM-L` et `VM-W`, installer pilotes/outils invités. Chronométrer 5 tâches : (a) créer une VM depuis ISO/modèle, (b) ajouter un disque de 10 Go, (c) changer le VLAN d'une VM, (d) ouvrir la console et redémarrer, (e) cloner. Un second technicien refait les 5 tâches (voir barème E2).
- **Attendu :** les deux VM démarrent, réseau OK, outils invités actifs.
- **Mesure :** durée de chaque tâche, nombre de clics/commandes, erreurs, temps avant le premier succès.
- **Preuve :** captures, journal chronométré, grille remplie dans la fiche.

### P03 Réseau : VLAN, trunk, isolation
- **Préparation :** deux VM sur le VLAN 20 ; une VM sur un autre VLAN du projet ; observateur Linux.
- **Action :** placer chaque VM sur son VLAN depuis l'interface de la solution.
- **Attendu :** VM d'un même VLAN communiquent ; VLAN différents isolés.
- **Mesure :** durée de configuration, nécessité d'utiliser la ligne de commande.
- **Preuve :** sortie de `ping` positive/négative, capture de la configuration réseau.

### P04 Cluster/pool de 2 hôtes
- **Préparation :** deux hôtes nested installés (+ arbitre/témoin si requis).
- **Action :** constituer le cluster (Proxmox : cluster Corosync ; XCP-ng : pool ; Hyper-V : cluster de basculement Windows Server).
- **Attendu :** deux nœuds visibles, quorum compris et documenté (que se passe-t-il si un nœud disparaît).
- **Mesure :** durée, prérequis (licence, DNS/AD, stockage témoin), incidents.
- **Preuve :** sortie d'état du cluster, capture de l'interface.

### P05 Stockage partagé
- **Préparation :** une cible NFS (et iSCSI si possible) commune ; disques virtuels dédiés au stockage sur les hôtes nested.
- **Action :** (1) brancher le stockage partagé et y placer le disque de `VM-L` ; (2) mettre en place **l'option répliquée/hyperconvergée** propre à la solution (ZFS + réplication, Ceph, Storage Spaces Direct selon l'édition Windows Server, stockage XCP-ng à évaluer).
- **Attendu :** une VM démarre depuis le stockage partagé ; l'option répliquée fonctionne.
- **Mesure :** durée de mise en place, prérequis (édition/licence, nombre de disques/nœuds minimum), comportement à la perte d'un nœud.
- **Preuve :** configuration du stockage, test de lecture/écriture, panne d'un nœud (voir P10).
- *Référent : Florent (comparatif de stockage commun, voir `docs/annexes`).*

### P06 Migration à chaud
- **Préparation :** `VM-L` sur stockage partagé ; `ping` observateur en marche.
- **Action :** migrer à chaud vers l'autre hôte (Proxmox : migration en ligne ; XCP-ng : migration live ; Hyper-V : Live Migration), puis **sans** stockage partagé (migration du disque en même temps).
- **Attendu :** VM continue de répondre.
- **Mesure :** durée, paquets perdus, interruption maximale (3 essais).
- **Preuve :** journal de `ping`, capture de la tâche.

### P07 Snapshots
- **Action :** créer un snapshot de `VM-L` allumée (avec et sans mémoire si possible), modifier un fichier témoin, revenir en arrière.
- **Attendu :** fichier témoin revenu à l'état initial.
- **Mesure :** durée de création et de retour, impact sur la VM, limites documentées.
- **Preuve :** sortie de la liste des snapshots, contenu du fichier avant/après.

### P08 Sauvegarde et restauration
- **Préparation :** fichier témoin avec empreinte connue (`sha256sum`) dans `VM-L` et `VM-W`.
- **Action :** sauvegarde avec l'**outil natif ou officiel** de la solution, restauration complète sur un autre hôte.
- **Attendu :** VM restaurée démarre, empreinte identique.
- **Mesure :** durée de sauvegarde, taille, durée de restauration (c'est la brique du RTO), chiffrement possible.
- **Preuve :** journal de la tâche, empreintes avant/après.

### P09 Réplication asynchrone et RPO réel
- **Préparation :** `VM-L` avec une écriture horodatée toutes les secondes (script).
- **Action :** configurer la réplication entre les deux hôtes à l'intervalle **le plus court raisonnable** (vérifier la valeur minimale dans la doc de votre version), couper l'hôte source brutalement, redémarrer sur le réplica.
- **Attendu :** VM disponible sur le réplica.
- **Mesure :** **RPO réel** = écart entre la dernière écriture présente sur le réplica et l'instant de la panne ; intervalle minimal configurable.
- **Preuve :** dernier horodatage retrouvé, configuration de la réplication.

### P10 Panne simulée d'un hôte + HA
- **Préparation :** cluster P04, stockage P05, HA activée pour `VM-L` (Proxmox : gestionnaire HA ; XCP-ng : HA avec stockage de heartbeat ; Hyper-V : rôle clusterisé), `ping` observateur.
- **Action :** couper **brutalement** l'hôte hébergeant la VM (arrêt forcé de la VM-hôte dans le socle, pas un arrêt propre).
- **Attendu :** la VM redémarre seule sur l'autre hôte.
- **Mesure :** **RTO réel** (de la coupure à la réponse au ping), 3 essais, intervention manuelle éventuelle.
- **Preuve :** journal de `ping`, journaux de l'événement HA.
- *Réserve nested : pas de watchdog matériel ni de vrai fencing ; à écrire dans les limites.*

### P11 PRA : reprise sur « site de repli » simulé
- **Préparation :** deuxième cluster/pool ou hôte isolé simulant le site de repli ; sauvegarde ou réplica disponible.
- **Action :** reconstruire le service à partir de la sauvegarde/du réplica comme après un sinistre complet.
- **Attendu :** service rétabli.
- **Mesure :** **durée totale** de reprise, étapes manuelles, comparaison au RTO de 4 h.
- **Preuve :** journal chronométré, capture finale.

### P12 Import depuis vSphere
- **Préparation :** `VM-L` et `VM-W` exportées au format OVF/OVA (ou VMDK) depuis un environnement VMware/ESXi, empreinte notée ; **pas de fichier dans le dépôt**.
- **Action :** importer avec l'outil officiel de la solution (Proxmox : assistant d'import ESXi ou `qm importovf` ; XCP-ng : import OVF/VMDK ou outil V2V de Xen Orchestra ; Hyper-V : extension de conversion de Windows Admin Center ou conversion de disque) et noter ce qui est manuel.
- **Attendu :** la VM démarre, réseau fonctionnel.
- **Mesure :** durée active et totale, interventions manuelles, problèmes de pilotes, possibilité de retour arrière.
- **Preuve :** captures, sorties de commande ; **ces durées alimentent F2** (extrapolation à ~40 VM avec incertitude).
- *Si un ESXi nested est disponible, tester aussi la connexion directe à l'hôte ESXi ; sinon documenter l'outil (DOC) et le dire.*

### P13 Export et import croisé
- **Action :** exporter une VM dans un format ouvert (qcow2/VHD/VHDX/OVF) et la faire importer par un autre technicien dans sa solution. Anneau proposé : XCP-ng → Hyper-V → Proxmox → XCP-ng.
- **Attendu :** VM démarre dans la solution d'arrivée.
- **Mesure :** durée, conversion nécessaire, perte de configuration (réseau, pilotes), étapes manuelles.
- **Preuve :** formats et commandes utilisés ; **alimente G1 et le coût de sortie**.

### P14 Sécurité
- **Action :** (a) activer la 2FA pour un compte admin ; (b) créer un rôle limité et vérifier ses droits ; (c) trouver et exporter le journal d'audit ; (d) activer un chiffrement (disque/sauvegarde) si disponible ; (e) lister les ports ouverts **sur votre propre hôte nested** depuis votre propre VM.
- **Attendu :** chaque fonction active ou documentée comme absente.
- **Mesure :** disponible natif / prérequis / absent, durée.
- **Preuve :** captures, liste des ports (sans secret).

### P15 Supervision et alertes
- **Action :** relever les métriques natives, configurer une alerte « VM arrêtée », brancher sur Uptime Kuma/Prometheus du socle si l'intégration existe.
- **Mesure :** natif / via composant, délai d'alerte.
- **Preuve :** captures de l'alerte reçue.

### P16 API / automatisation
- **Action :** créer puis supprimer une VM par script (API REST/CLI ; vérifier l'existence d'un provider Terraform/Ansible officiel ou maintenu).
- **Mesure :** nombre de lignes, durée, authentification par jeton (**ne pas committer le jeton**).
- **Preuve :** script nettoyé de tout secret, sortie.

### P17 Mise à jour d'un hôte sans arrêt des VM
- **Action :** vider un hôte nested (maintenance), appliquer des mises à jour, redémarrer, remettre en service ; les VM doivent migrer sans arrêt.
- **Mesure :** durée, interventions manuelles, interruption des VM.
- **Preuve :** journal, captures.
- *Seulement sur des hôtes nested, jamais sur les Dell avant le QDevice.*

### P18 Indicateurs de performance (non classant)
- **Action :** `sysbench`, `fio`, `iperf3` identiques dans `VM-L` sur la solution testée **et** sur le socle Proxmox bare metal (même VM).
- **Attendu :** écart nested vs bare metal mesuré.
- **Mesure :** deux colonnes dans le rapport : « mesuré (nested) » et « estimé sans nesting » avec l'incertitude. **Jamais** utilisé pour noter une solution.
- **Preuve :** sorties brutes, fichier `data/resultats-tests.csv`.

## Valeur de chaque test pour le rapport
Chaque test alimente un critère de `01-grille-criteres.md` (colonne « Critère »). Le rapport décrit la démarche en une page, les fiches détaillées vont en annexe (modèle dans `04-modele-guide-installation.md`).
