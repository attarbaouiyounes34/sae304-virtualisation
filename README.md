# SAÉ 3.04 — Mise en place d'une infrastructure virtualisée

Étude comparative d'alternatives à **VMware vSphere Enterprise**, pour échapper au vendor lock-in, sur le plan technique **et** financier.

## Équipe et suivi

| Technicien | GitHub | Solution suivie |
|---|---|---|
| Younes | [@attarbaouiyounes34](https://github.com/attarbaouiyounes34) | XCP-ng |
| Maxime | [@zombiexcool](https://github.com/zombiexcool) | Hyper-V |
| Florent | [@florentyoussef-crypto](https://github.com/florentyoussef-crypto) | ESXi (témoin vSphere) + référent stockage |

- Tâches : [Jira (projet KAN)](https://attarbaouiyounes34.atlassian.net/jira/software/projects/KAN/boards/1)
- Rédaction : Markdown dans ce dépôt, compilé en PDF
- Contribution individuelle : commits GitHub, **chacun avec son propre compte** (voir `CONTRIBUTING.md`)

> Vocabulaire : un **profil** (A, B, C) désigne l'entreprise fictive sur laquelle on appuie l'étude. Un **plan** (A, B, C) désigne la répartition des solutions entre nous.

---

## 1. Contexte

Nous sommes une *task force* de trois techniciens. Notre CTO veut savoir si l'entreprise peut quitter VMware vSphere Enterprise. Le sujet nous demande :

- d'étudier au moins deux solutions parmi Proxmox VE, Hyper-V, Incus et XCP-ng, et de les comparer à vSphere ;
- d'argumenter sur la technique **et** sur la finance (licences, support, TCO, courbe d'apprentissage, pérennité) ;
- de traiter le stockage réparti ou partagé (Ceph, Corosync, ZFS, NFS…), la haute disponibilité, la migration à chaud et la reprise après panne ;
- de travailler en virtualisation imbriquée (nested) sur nos serveurs Dell, puis de les **remettre à blanc**.

## 2. Scénario retenu : l'usine (profil A)

Un comparatif n'est crédible que s'il répond à un besoin précis. Nous nous appuyons donc sur une entreprise fictive.

**L'entreprise.** Une usine de 250 personnes qui fabrique des pièces mécaniques sur mesure. Son informatique tourne sous VMware avec environ 40 VM : ERP, comptes utilisateurs, fichiers, bureau d'études. Si l'informatique s'arrête, l'usine s'arrête. Le matériel de stockage arrive en fin de contrat, et le CTO profite de ce moment pour chercher une alternative. Les plans et procédés de fabrication sont confidentiels (secret industriel).

**Hypothèses de travail** (à justifier dans le rapport) :

| Élément | Valeur retenue |
|---|---|
| Parc | ~40 VM (~85 vCPU, ~190 Gio de RAM, ~10 Tio utiles) |
| Infrastructure actuelle | vSphere Enterprise sur 3 hôtes (1 socket, 16 cœurs, 128 Go), baie SAN partagée en fin de contrat |
| Disponibilité visée | RTO 4 h, RPO 15 min, pas de site de repli |
| Budget IT | ~350 k€/an, dont ~60 k€ d'infrastructure |
| Contrainte | secret industriel : chiffrement, comptes admin et 2FA, séparation des réseaux, souveraineté |

### Pourquoi ce scénario

- Parc classique (Windows, ERP, base de données) : **réaliste pour les trois solutions**, sans avantage de départ pour l'une d'elles.
- Il couvre tout ce que le sujet demande : migration à chaud, haute disponibilité, reprise après panne, stockage partagé.
- Le problème de stockage est simple à expliquer : **remplacer la baie par un stockage réparti**, un des axes imposés.
- Le budget est facile à chiffrer, donc le TCO aussi.
- Le secret industriel ajoute un angle sécurité et souveraineté **sans élargir le périmètre**.

### Pourquoi pas les autres

- **Profil B (clinique).** Les données de santé ajoutent une réglementation spécifique : nous passerions du temps sur la conformité plutôt que sur la virtualisation. Techniquement, la clinique n'apporte rien de plus que l'usine, et elle serait déjà bien remplie avec 2 serveurs.
- **Profil C (éditeur de logiciels).** Des développeurs qui créent et détruisent des VM toute la journée avantagent Proxmox dès le départ. Hyper-V y serait peu crédible, et le CTO pourrait nous reprocher un comparatif orienté.

## 3. Objectif

Comparer plusieurs solutions de virtualisation à vSphere, sur **2 serveurs Dell**, en testant **les mêmes fonctionnalités** sur chacune, puis recommander une solution au CTO avec un tableau technique et financier en première page du rapport.

## 4. Plan retenu : plan C

| Technicien | Solution | Focus |
|---|---|---|
| Maxime | Hyper-V | Cluster, Hyper-V Replica, Active Directory |
| Younes | XCP-ng | Pool, stockage partagé, Xen Orchestra, réplication |
| Florent | ESXi en nested (témoin vSphere) + référent stockage | Mêmes tests que les autres sur la référence ; comparatif ZFS / Ceph / NFS-iSCSI |
| Tous | Proxmox VE | Socle commun, évalué aussi comme candidat |

**Ce que le plan C apporte.** Un ESXi en nested sert de **témoin** : nous déroulons le même protocole de test sur toutes les solutions, et notre tableau de synthèse repose sur des essais comparables, pas seulement sur de la documentation et des prix.

### Pourquoi pas les plans A et B

- **Plan A (Hyper-V, XCP-ng, Incus).**
  - *Charge déséquilibrée* : Incus se pilote entièrement en ligne de commande, avec peu de tutoriels. Il nous a paru nettement plus long à monter. Avec 7 journées, une seule personne risquait de porter l'essentiel du retard.
  - *Maturité* : Incus est communautaire et nous n'avons pas trouvé d'offre de support éditeur, ce qui est un point faible face à un CTO qui cherche une alternative à un produit supporté.
  - *Pas de mesure de référence* : vSphere n'y serait comparé que sur la documentation et les prix.
  - Le sujet demande au moins deux solutions, et Proxmox plus Hyper-V les couvrent déjà : Incus n'était pas indispensable.
- **Plan B (Hyper-V, XCP-ng, Proxmox avancé).**
  - Proxmox est déjà évalué par nous trois comme socle : ce plan n'ajoutait **aucune solution nouvelle**.
  - Le travail de référent stockage (ZFS, Ceph, NFS/iSCSI) reste possible dans le plan C.
  - Il ne donnait pas de référence mesurée sur vSphere.

### Solutions écartées

- **Red Hat** : Red Hat Virtualization est en fin de vie, et son successeur (OpenShift Virtualization) est une plateforme Kubernetes trop lourde pour 2 serveurs en nested.
- **KVM « nu »** : doublon avec Proxmox, qui est lui-même du KVM.
- **Incus** : écarté pour le périmètre et le temps (bonus possible si nous en avons).

## 5. Architecture de test

- **Proxmox VE** est installé en bare metal sur les deux Dell. Il sert de plateforme de test et de candidat.
- Les autres hyperviseurs tournent **dans des VM Proxmox** (virtualisation imbriquée), avec 2 à 3 services identiques chacun (DNS, DHCP, NTP).
- **Pourquoi du nested** : 2 serveurs ne suffisent pas à monter un cluster complet par solution. Le nested permet de tester toutes les solutions en parallèle, avec des disques virtuels pour le stockage, des snapshots pour revenir en arrière et une remise à blanc simple.
- **SR-IOV** : activé pour donner un réseau proche du natif aux VM hyperviseurs (stockage notamment). À documenter en annexe.

**Protocole commun** (chrono et captures à chaque fois) : création de VM, migration à chaud, snapshot, réplication, panne simulée et bascule, stockage partagé, VLANs.

**Limite assumée.** Le nested ajoute une couche de virtualisation. Nous comparons donc les **fonctionnalités et la facilité d'exploitation**, pas les performances brutes, qui seraient à valider sur matériel nu avant une mise en production. Un facteur de surcoût CPU sera estimé (VM Proxmox simple contre VM dans l'hyperviseur imbriqué).

## 6. Matériel

| | host1 | host2 |
|---|---|---|
| Adresse de gestion | 10.202.96.5 | 10.202.96.6 |
| Processeur | AMD EPYC 7302P, 16 cœurs / 32 threads, 1 socket | identique |
| Mémoire | 125,4 Gio | 125,4 Gio |
| Disque système (`/`) | 93,93 Gio | 93,93 Gio |
| Système | Proxmox VE 9.2.2, noyau 7.0.2-6-pve, boot EFI | identique |
| Dépôt de paquets | dépôt « non production-ready » activé | dépôt Enterprise activé (sans abonnement valide) |

Au total, environ 250 Gio de RAM et 64 threads pour le nested. Les disques de données restent à relever (`lsblk`).

## 7. Stockage et redondance

Deux niveaux de protection, à ne pas confondre :

- **Au niveau disque (RAID / ZFS).** Un miroir ou un RAIDZ protège d'une panne de disque dans un serveur.
- **Au niveau serveur.** La réplication (ZFS, Hyper-V Replica, Xen Orchestra) ou le stockage réparti (Ceph, 3 copies des données) avec la haute disponibilité protègent d'une panne de serveur.

Le rapport indiquera le niveau de RAID/ZFS retenu et pourquoi. Avec 2 serveurs, le quorum demande un QDevice, et Ceph ne pourra être montré qu'avec 3 VM : une démonstration, pas une vraie haute disponibilité.

*À compléter avec nos configurations réelles.*

## 8. Points ouverts

- [ ] Valider avec l'enseignant l'installation d'ESXi en témoin.
- [ ] Harmoniser le dépôt de paquets des deux hôtes.
- [ ] Décider le partitionnement ZFS **avant** de créer le cluster.
- [ ] Créer le cluster Corosync (les deux hôtes sont encore indépendants) et le QDevice.
- [ ] Plan d'adressage et VLANs.
- [ ] Mini-enquête auprès de professionnels.

## 9. Organisation du dépôt

```
docs/
  rapport.md        rapport final (source du PDF)
  annexes/          une annexe technique par manipulation (voir _TEMPLATE.md)
  images/           captures d'écran
  schemas/          schémas réseau / stockage
  enquete/          mini-enquête auprès des professionnels
configs/            fichiers de configuration réellement utilisés
data/temps.csv      suivi du temps (source des graphiques du rapport)
```

Voir [CONTRIBUTING.md](CONTRIBUTING.md) pour les conventions de commit et de branches.

## 10. Évaluation des choix (notes sur 5)

Les deux choix structurants sont évalués par des diagrammes en araignée (5 critères, notes de 1 à 5) :
- [Choix du scénario](docs/evaluation-scenarios.md)
- [Choix du plan](docs/evaluation-plans.md)

Les diagrammes sont régénérés avec `python3 scripts/radar.py` à partir de `data/scores-*.csv`.

![Choix du scénario](docs/images/radar-scenarios.png)
![Choix du plan](docs/images/radar-plans.png)
