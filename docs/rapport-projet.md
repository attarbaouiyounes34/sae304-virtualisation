---
documentclass: article
papersize: a4
geometry: margin=2.3cm
fontsize: 11pt
lang: fr
numbersections: true
colorlinks: true
linkcolor: black
toccolor: black
urlcolor: RoyalBlue
---

<!--
Rendu PDF (source unique, ce fichier), à lancer depuis docs/ :
  pandoc rapport-projet.md -o rapport-projet.pdf --number-sections --pdf-engine=xelatex
Les images sont en chemins relatifs (images/...).
-->

\begin{titlepage}
\centering
\vspace*{2.5cm}
{\Huge\bfseries SAÉ 3.04\par}
\vspace{0.4cm}
{\large Mettre en place une infrastructure virtualisée\par}
\vspace{2.2cm}
{\LARGE\bfseries Des alternatives à VMware vSphere\par}
\vspace{0.4cm}
{\Large Étude comparative de Proxmox VE, XCP-ng et Hyper-V\par}
\vspace{2.5cm}
{\large Younes ATTARBAOUI \quad Maxime MAURA \quad Florent YOUSSEF\par}
\vspace{0.4cm}
{IUT de Béziers - BUT Réseaux \& Télécoms\par}
\vspace{0.3cm}
{Décembre 2026\par}
\vfill
{\small Dépôt GitHub : \url{https://github.com/attarbaouiyounes34/sae304-virtualisation}\par}
\vspace{0.15cm}
{\small Suivi des tâches (Jira, projet KAN) : \url{https://attarbaouiyounes34.atlassian.net/jira/software/projects/KAN}\par}
\end{titlepage}

\tableofcontents
\newpage

# Introduction

Ce rapport présente l'étude d'alternatives à **VMware vSphere** menée dans la SAÉ 3.04. Depuis le rachat de VMware par Broadcom, les licences vSphere sont passées à un abonnement par cœur beaucoup plus coûteux, et beaucoup d'entreprises cherchent à en sortir. Nous avons comparé en laboratoire trois hyperviseurs capables de remplacer vSphere : **Proxmox VE**, **XCP-ng** et **Hyper-V**, vSphere servant de référence documentaire.

Le lecteur visé est un décideur technique (N+1, CTO). Ce document est un **rapport de projet**, pas un tutoriel : les commandes, les guides d'installation et les journaux de tests détaillés sont dans le dépôt GitHub, vers lequel chaque partie renvoie. Le rapport donne le **contexte**, les **choix**, les **résultats** et les **limites** ; il ne reprend pas tout, c'est au lecteur de creuser dans le dépôt s'il le souhaite.

**Problématique.** *Pour une PME industrielle dont la baie de stockage arrive en fin de contrat et dont les licences vSphere renchérissent, une autre solution de virtualisation peut-elle remplacer vSphere, et à quel prix technique, humain et financier ?*

**Objectifs.** Cadrer un contexte d'entreprise réaliste et en déduire des critères pondérés ; monter un banc de test commun et passer le même protocole sur les trois solutions ; noter de façon croisée pour limiter le biais ; chiffrer le coût d'une sortie de vSphere.

**Plan.** La partie 2 pose le contexte et les hypothèses, la partie 3 la méthode, la partie 4 le banc de test. Les parties 5 à 8 traitent chaque solution, la 9 la notation croisée, la 10 le volet économique, la 11 la sécurité, la 12 l'enquête. Les parties 13 à 16 portent la valeur ajoutée, les limites et la conclusion.

# Synthèse exécutive

*Lecture rapide pour un décideur (2 à 3 pages). Le corps du rapport développe chaque point ; le détail technique et les captures sont en annexe, dans le dépôt GitHub.*

## Équipe et organisation

Le travail a été réparti **par solution** : un technicien responsable de chaque hyperviseur, de l'installation aux tests et à l'avis, plus un socle et un réseau communs. *(Détail : [README](https://github.com/attarbaouiyounes34/sae304-virtualisation#lequipe) et [plan de répartition](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/06-plan-repartition.md).)*

| Technicien | Responsabilité principale |
|---|---|
| **Younes ATTARBAOUI** | XCP-ng ; coordination (dépôt, fusions, Jira), réseau, rédaction |
| **Maxime MAURA** | Hyper-V : cluster, S2D, migration, haute disponibilité |
| **Florent YOUSSEF** | Proxmox VE (socle et nested), stockage, référence vSphere |

Le projet représente environ **118 heures** cumulées, à l'IUT (séances des 7 au 18 décembre) et hors IUT (soirs et week-end), réparties à peu près également : **Younes ~43 h, Florent ~40 h, Maxime ~35,5 h**. *(Détail : [`data/bilan-temps.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/data/bilan-temps.md).)*

![Commits GitHub par membre](images/commits-par-membre.png){ width=47% } ![Temps de travail par membre](images/temps-par-membre.png){ width=47% }

La part de commits de Younes (54 %) ne reflète pas un déséquilibre d'effort : elle vient du rôle d'administrateur du dépôt (structure, fusions des branches, pousses en lot avant le rendu, suivi Jira). Le **temps réel est équilibré** (graphique de droite). Les deux mesures sont présentées ensemble pour éviter une lecture faussée par le seul nombre de commits.

## Combien ça coûte, et pourquoi

Le rachat de VMware par Broadcom a remplacé les licences perpétuelles par un **abonnement par cœur** (minimum 16 cœurs facturés par processeur). Pour notre parc (3 hôtes, 48 cœurs), cela change l'ordre de grandeur de la facture :

![Coût total sur 5 ans par solution, Profil A](images/couts-5ans.png){ width=86% }

| Solution | Coût sur 5 ans | Nature |
|---|---|---|
| **Proxmox VE** | **~8 000 €** | Support optionnel, pas de licence obligatoire |
| XCP-ng | ~10 000 € | Forfait Vates (support + Xen Orchestra) |
| Hyper-V | ~18 800 € | Licences Windows Server Datacenter |
| vSphere Foundation | ~30 000 à 45 000 € | Abonnement par cœur (Broadcom) |

À cela s'ajoute un **coût de migration** (ponctuel, humain) estimé entre **8 700 et 10 800 €** selon la solution, pour environ 40 VM, au taux chargé d'environ 40 €/h. Même en l'incluant, **Proxmox reste le moins cher sur cinq ans**, et l'écart avec vSphere est tel qu'une migration se rembourse vite. Le point de vigilance n'est pas le prix mais le **temps humain** et la **continuité de service** pendant la bascule. *(Détail et sources : [TCO Profil A](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/tco-profil-A.md).)*

## Ce qui en vaut le coût : la notation

Les quatre solutions ont été notées sur **23 critères** pondérés selon le Profil A, chaque note étant relue par un autre technicien que le titulaire de la solution.

| Solution | Note pondérée /5 | En une phrase |
|---|---|---|
| **Proxmox VE** | **4,0** | Meilleur compromis fonctions / coût / ouverture |
| Hyper-V | 3,6 | Fort si parc Windows, faible en ouverture |
| vSphere (réf.) | 3,6 | Base réduite (non testé), non comparable |
| XCP-ng | 3,4 | Proche de vCenter via Xen Orchestra, prise en main |

L'avance de Proxmox est robuste. XCP-ng, Hyper-V et vSphere sont très proches (3,4 à 3,6) et leur ordre dépend du coût de migration et de la disponibilité des compétences. Le détail par critère (carte de chaleur et radar) est en partie 9.

## Réponse et recommandation

Les trois solutions peuvent remplacer vSphere pour échapper aux licences Broadcom, mais pas de la même façon :

- **Proxmox VE** est recommandé pour ce profil : meilleure note, simple, complet, bon dès 2 à 3 nœuds, coût le plus bas, éditeur européen.
- **XCP-ng** est le plus proche de vSphere grâce à Xen Orchestra, si une console centrale de type vCenter est un critère fort.
- **Hyper-V** n'a d'intérêt que pour un parc déjà Windows Server.

La bascule est longue (Gartner : 2 à 4 ans selon la taille), elle se fait charge de travail par charge de travail, et le vrai coût est humain (les compétences) plus que les licences.

---

**Fin de la synthèse exécutive.** Les parties suivantes (3 à 16) développent chaque point ; le détail technique brut, les configurations et les captures sont en annexe, dans le dépôt GitHub.

# Contexte et hypothèses

## Le scénario retenu (Profil A)

Pour donner du sens aux critères, nous avons fixé un scénario d'entreprise unique plutôt que de noter dans l'absolu. Le **Profil A** est une **PME industrielle** :

| Hypothèse | Valeur retenue |
|---|---|
| Hôtes | 3 serveurs, 1 socket de 16 cœurs (48 cœurs) |
| Charge | ~40 VM (ERP + base SQL, 2 AD, fichiers, bureau d'études, supervision, VM Linux) |
| Reprise | RTO 4 h, RPO 15 min |
| Budget IT | ~350 k€/an, dont ~60 k€ d'infrastructure |
| Règle d'or | « arrêt informatique = arrêt de l'usine » |
| Déclencheur | baie SAN en fin de contrat + renchérissement des licences vSphere |

La règle « arrêt = arrêt de l'usine » justifie le **poids fort** sur la haute disponibilité, la réplication et la sauvegarde. Le déclencheur (SAN en fin de vie) explique le poids du stockage.

## L'enjeu VMware / Broadcom

Le passage de la licence perpétuelle à l'abonnement par cœur augmente la facture et la rend difficile à prévoir à long terme. Combiné à la fin de contrat de la baie SAN, c'est le bon moment pour réévaluer l'hyperviseur. Les chiffres sont en partie 10.

## Pourquoi ces trois solutions

Nous avons retenu Proxmox VE, XCP-ng et Hyper-V, et écarté d'autres pistes (oVirt/OLVM, Nutanix, cloud public) pour des raisons de maturité, de coût et de pertinence PME. *(Justification : [`pourquoi-plan-C.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/pourquoi-plan-C.md).)*

- **Proxmox VE** : open source, répandu en PME, hyperconvergence (ZFS, Ceph), éditeur européen.
- **XCP-ng** : open source, éditeur français (Vates), console Xen Orchestra proche de vCenter.
- **Hyper-V** : inclus dans Windows Server, pertinent pour un parc déjà Microsoft.

vSphere n'est pas réinstallé : il sert de **référence documentaire** (pas de licence au département).

# Méthodologie

## Critères et barème

Nous avons bâti une **grille de 23 critères** pondérés (de 2 à 9) selon le Profil A, notés de 1 à 5, avec un barème écrit pour chaque note afin que deux évaluateurs aboutissent au même chiffre. Un critère non mesuré est noté **ND** (jamais 0) et repose alors sur la documentation officielle (preuve **DOC**). *(Grille : [`01-grille-criteres.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/01-grille-criteres.md) ; barème : [`02-bareme-notation.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/02-bareme-notation.md).)*

Les familles : **T** technique, **S** sécurité, **E** exploitation, **F** financier, **G** gouvernance.

## Notation croisée

Pour limiter le biais de préférence, chaque note est **relue par un autre technicien** que le titulaire de la solution. La note pondérée est la moyenne des notes par leur poids, **hors critères ND** : c'est pourquoi la note de vSphere (plusieurs ND) n'est pas comparable terme à terme.

## Protocole de test commun

Nous avons défini un **protocole identique** pour les trois solutions, en faisant correspondre chaque brique VMware à son équivalent. Face au retard sur le planning, le protocole a été réduit à un **noyau de 9 tests indispensables**, les autres passant en preuve documentaire. *(Protocole complet : [`03-protocole-test.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/03-protocole-test.md).)*

| VMware | Proxmox VE | XCP-ng | Hyper-V | Test |
|---|---|---|---|---|
| vCenter | Interface web par nœud | Xen Orchestra | Cluster + Windows Admin Center | P02, P04 |
| vMotion | Migration en ligne | Migration à chaud | Live Migration | P06 |
| vSphere HA | Gestionnaire HA | HA du pool | Rôle clusterisé | P10 |
| vSAN | Ceph / ZFS répliqué | XOSTOR | Storage Spaces Direct | P05 |
| Veeam + VADP | Proxmox Backup Server | Sauvegarde Xen Orchestra | Windows Server Backup | P08 |

Les **9 tests retenus** : P01 installation, P02 VM + 5 tâches courantes, P03 réseau/VLAN, P04 cluster, P05 stockage partagé et répliqué, P06 migration à chaud, P08 sauvegarde/restauration, P10 panne + HA, P12 import depuis vSphere. Conditions communes : mêmes VM de test (`VM-L` Debian, `VM-W` Windows Server), au moins 2 hôtes nested par solution, observateur `ping` horodaté, chronométrage actif/attente séparé, 3 essais quand c'est possible.

## Validité en virtualisation imbriquée

Le choix du **nested** (chaque hyperviseur dans une VM du socle Proxmox) permet de tout monter sur le matériel disponible, mais il **interdit de comparer les performances brutes** : durées de migration et débits sont gonflés, la panne matérielle n'est que simulée. Nous comparons donc des **fonctionnalités et de la facilité d'exploitation**, pas de la vitesse. *(Limites : [`07-limites-biais.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/07-limites-biais.md).)*

# Architecture du banc de test

Les trois hyperviseurs tournent **à l'intérieur** d'un **socle Proxmox commun** (trois serveurs Dell), relié à un réseau physique représentatif. *(Compte rendu, captures et configurations : [`infra-reseau-cr.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/infra-reseau-cr.md).)*

- **Socle Proxmox** : cluster de 3 nœuds, QDevice pour le quorum, réplication ZFS, agrégats **LACP** vers les switches.
- **Commutation** : switches **Cisco** et **HPE**, EtherChannel/trunk, STP par VLAN.
- **Adressage et services** : **VLAN** séparés (gestion, VM, stockage), routeur et **DNS sur Proxmox**, NAT.
- **Supervision** : **Prometheus** (cibles UP, règles d'alerte) et **Uptime Kuma** (sondes).

Chaque technicien installe ensuite **deux hôtes nested** de sa solution sur son VLAN pour exécuter le protocole. Le socle sert aussi de point de comparaison pour estimer l'effet du nested.

![Cartographie de l'infrastructure en couches (physique, commutation, adressage)](images/infra/carte-iso2mesh/carte-5-toutes-couches-avec-etiquettes.png){ width=80% }

Le socle et la commutation ont été montés et vérifiés : cluster Proxmox à 3 nœuds, réplication ZFS, agrégats **LACP** côté serveurs, **EtherChannel** et STP par VLAN côté switches, routeur/NAT et DNS hébergés sur Proxmox. Les captures de chaque brique (bonds, ponts VLAN, trunk, supervision) sont dans le compte rendu réseau.

![Agrégat EtherChannel et trunk VLAN côté switch Cisco](images/infra/switchs-cisco-hpe/20-cisco-etherchannel-trunk.png){ width=66% }

# Proxmox VE

Proxmox a été confié à Florent, comme candidat généraliste open source. *(Journal de tests et mesures : [`proxmox-nested-journal-tests.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/proxmox-nested-journal-tests.md).)*

**Apports.** Installation rapide (critère E1 : 4/5), interface web claire, cluster à deux nœuds avec QDevice, **réplication ZFS dès 2 nœuds**, sauvegarde intégrée (Proxmox Backup Server) avec déduplication, Ceph en option. Toutes les fonctions du protocole ont été réalisées.

**Résultats mesurés (nested, 2 hôtes).** Toutes les fonctions du protocole ont été réalisées. Les durées sont **relatives** (nested) : elles servent à comparer l'exploitation, pas à mesurer des performances brutes.

| Test | Mesure | Valeur |
|---|---|---|
| P02 - 5 tâches (CLI, 0 erreur) | créer / +disque / VLAN / redémarrer / cloner | 2,6 / 1,0 / 0,9 / 0,8 / 4,2 s |
| P03 - réseau | isolation inter-VLAN / latence trunk | 100 % bloqué / 0,34 ms |
| P05 - stockage | disque vers NFS / réplication ZFS | 9,4 s / 3 à 6 s |
| P06 - migration à chaud (NFS) | durée (médiane 3 essais) / coupure max | ~10 s / 0,2 à 1,2 s (~0 perte) |
| P08 - sauvegarde + restauration (PBS) | sauvegarde / restauration / remise en service | 36 / 47 / 52 s (SHA-256 OK) |
| P10 - panne + HA | RTO (3 essais, sans intervention) | 154 / 184 / 193 s |
| P12 - import OVF (synthétique) | durée | 2 s (carte réseau non importée) |

Un **incident réel** a été rencontré et documenté : le Proxmox Backup Server s'est retrouvé plein faute de rétention adaptée. La sauvegarde doit donc être pilotée, pas configurée puis oubliée.

![Cluster à 2 nœuds avec QDevice (P04)](images/proxmox-nested/P04-06-etat-cluster-qdevice.png){ width=49% } ![Migration à chaud, ping observateur (P06)](images/proxmox-nested/P06-01-tache-migration-nfs-essai1.png){ width=49% }

**Défauts et limites.** Ceph (équivalent vSAN) demande plutôt 3 à 5 nœuds en production ; la gestion fine des comptes et la console Windows sont moins confortables que chez VMware.

**Avis de Florent.** « Proxmox est une solution complète et crédible pour une PME. Il couvre tous nos tests sans coût de licence, à condition d'avoir trois nœuds (ou un QDevice) et d'être à l'aise avec la ligne de commande et Linux. Ses défauts touchent surtout le confort, pas les fonctions de fond. »

# XCP-ng

XCP-ng a été confié à Younes, pour sa proximité avec l'expérience VMware (Xen Orchestra, proche de vCenter) et son éditeur français (Vates). *(Journal : [`xcpng-journal-tests.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/xcpng-journal-tests.md) ; import vSphere : [`xcpng-p12-import-vsphere.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/xcpng-p12-import-vsphere.md).)*

**Apports.** Toutes les fonctions du protocole réalisées en nested ; la CLI `xe` couvre tout ; **Xen Orchestra** joue le rôle d'une console centrale (gestion multi-hôtes, sauvegardes planifiées, V2V). L'import d'une VM VMware (OVA) a été réalisé via Xen Orchestra (P12).

**Résultats mesurés (nested, pool de 2 hôtes).**

| Test | Mesure | Valeur |
|---|---|---|
| P02 - 5 tâches | créer / +disque / VLAN / redémarrer / cloner | 2,6 / 1,2 / 1,1 / 3,0 / 6,3 s |
| P04 - pool | jonction / détection de panne (sans HA) | 6,5 s / ~485 s |
| P05 - stockage | SR NFS / déplacement disque 20 Gio | 1,5 s / 92 s (~30 Mo/s) |
| P06 - migration à chaud | avec stockage partagé / sans | 18,8 s / 110 s |
| P08 - sauvegarde + restauration | export / import / VM restaurée | 31 / 23 / 44 s (SHA-256 OK) |
| P10 - panne + HA | activation HA / RTO réel | 34 s / 127 s |
| P12 - import OVA (653 Mio) | durée | ~23 min (OVA de test, pas un export vSphere) |

L'installation de Xen Orchestra depuis les sources a demandé de contourner deux incidents (Node, limite mémoire V8 au build), documentés dans le journal.

![RTO après panne d'un hôte, HA activée (P10)](images/xcpng/P10-04-rto.png){ width=49% } ![Import d'une VM au format OVA (P12)](images/xcpng/P12-03-telechargement-ova.png){ width=49% }

**Défauts et limites.** Le confort (import, V2V, sauvegardes planifiées) passe par **Xen Orchestra**, qui est un poste de coût ou demande une compilation depuis les sources ; **XOSTOR** (équivalent vSAN) exige 3 hôtes ; les outils invités Windows se sont montrés capricieux.

**Retour d'expérience CLI.** La ligne de commande `xe` s'est révélée **plus rapide que l'interface** pour les tâches répétitives, une fois la logique Xen comprise. En revanche, venant du monde KVM/Proxmox, XCP-ng déroute : bien que ce soit du Linux, l'écosystème Xen (pools, SR, `xe`) est assez différent et la prise en main n'est pas immédiate.

**Avis de Younes.** Bonne solution, la plus proche de VMware grâce à Xen Orchestra, mais il faut accepter d'apprendre l'écosystème Xen. C'est le principal frein humain pour une équipe habituée à KVM.

# Hyper-V

Hyper-V a été confié à Maxime, pour le cas d'un parc déjà Windows. *(Journal : [`hyperv-journal-tests.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/hyperv-journal-tests.md) ; incident stockage : [`hyperv-incident-vm-w-stockage.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/hyperv-incident-vm-w-stockage.md).)*

**Apports.** Inclus dans Windows Server (pas de licence d'hyperviseur séparée) ; cluster de basculement, Live Migration, **Storage Spaces Direct** (édition Datacenter), intégration native avec **Active Directory** et la suite Microsoft, gestion par Windows Admin Center.

**Résultats mesurés (nested, cluster de 2 nœuds).**

| Test | Mesure | Valeur |
|---|---|---|
| P04 - cluster | détection de panne d'un nœud | 45 s |
| P05 - S2D | écriture propriétaire / par le réseau (SMB) / coupure | 90 / 64 Mo/s / 38 s |
| P06 - migration | live / rapide / avec le stockage | 4,7 s (indispo. 1,0 s) / 1,9 s / 19,5 s |
| P10 - panne + HA | RTO par défaut / réglé à 30 s / retour auto | 250 s / 41 s / 27 s |

Le réglage **par défaut** du cluster (période de résilience 240 s) donne un RTO de 250 s : c'est un point de configuration à connaître, l'abaisser à 30 s ramène le RTO à 41 s. Les tests P02, P08 et P12 n'ont **pas été menés à terme** : la VM Windows de test n'a pas pu être créée faute de place disque (incident tracé).

![Cluster de basculement Hyper-V (P04)](images/hyperv/30-hyperv-cluster-HVCLU.png){ width=49% } ![Fragilité du nested : écran bleu HYPERVISOR_ERROR](images/hyperv/hyperv-1-ecran-bleu-HYPERVISOR_ERROR.png){ width=49% }

**Défauts et limites.** Le nested est fragile (écran bleu `HYPERVISOR_ERROR` rencontré et documenté) ; pas d'agent invité par défaut ; SDN moins mature que NSX ; et surtout difficile de sortir du socle Windows (effet de verrou Microsoft).

**Avis de Maxime.** Pas open source, licences à payer, interface peu intuitive et assez verrouillée. En revanche très bon pour Active Directory et la suite Windows : dans un parc déjà Microsoft, Hyper-V est le chemin le plus court. Hors de ce cas, on remplace un verrou (VMware) par un autre (Microsoft).

# Référence vSphere

vSphere sert de **référence documentaire**, faute de licence vCenter au département. *(Dossier : [`vsphere-reference/`](https://github.com/attarbaouiyounes34/sae304-virtualisation/tree/main/docs/vsphere-reference).)*

vCenter, vMotion, vSphere HA, vSAN et l'intégration Veeam sont documentés sur sources officielles et observés indirectement via les tests de cluster (P04) et de gestion (P02). Conséquence : les critères techniques de vSphere mesurés chez nous sont **ND**, et sa note pondérée (3,6) porte sur une base réduite qui n'est pas comparable aux trois solutions testées. Elle est affichée comme repère, en le disant clairement.

# Étude comparative et notation croisée

La notation croisée agrège tests, documentation et veille sur les 23 critères. *(Données : [`scores-solutions-detail.csv`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/data/scores-solutions-detail.csv) ; justifications : [`notation-justification.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/notation-justification.md).)*

![Notation croisée par critère, Profil A](images/heatmap-notation.png){ width=92% }

![Radar des solutions par axe](images/radar-solutions.png){ width=68% }

Proxmox domine sur le coût récurrent (F1), l'ouverture (G1) et le stockage (T3). Hyper-V remonte sur la sécurité des comptes (S2), la supervision (E3) et le coût de compétence (F3) si l'équipe est déjà Windows. XCP-ng est solide mais pénalisé par la prise en main (E2) et le fait que le confort passe par Xen Orchestra.

**Sensibilité.** L'avance de Proxmox est robuste. L'ordre entre les trois autres dépend du poste **F2** (coût de migration, chiffré en partie 10) et du poste **F3** (compétences, encore une hypothèse) : Hyper-V passe devant XCP-ng surtout parce qu'on suppose les profils Windows plus répandus. La note de vSphere porte sur une base réduite et n'est pas comparable.

# Volet économique

Le coût est chiffré **sur cinq ans** à partir de prix publics datés, complété par un **modèle d'heures de migration** aux hypothèses explicites. *(Détail et sources : [`tco-profil-A.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/tco-profil-A.md).)*

## Coût récurrent (TCO 5 ans)

| Solution | Coût 5 ans | Nature |
|---|---|---|
| **Proxmox VE** | ~8 000 € | Support optionnel |
| XCP-ng | ~10 000 € | Forfait Vates (support + Xen Orchestra) |
| Hyper-V | ~18 800 € | Licences Windows Server Datacenter |
| vSphere Foundation | ~30 000 à 45 000 € | Abonnement par cœur (min. 16 cœurs/socket) |

## Coût humain et migration

Un administrateur système et réseau confirmé est payé **35 à 48 k€ brut/an** (médian ~41,5 k€) ; avec les charges patronales (~40 à 45 %), une heure revient à près du double du brut horaire, soit **~40 €/h** coût employeur. Appliqué à un modèle de migration d'environ 40 VM (extrapolé du test P12), on obtient un coût ponctuel par solution :

| Solution | Coût ponctuel estimé (migration) |
|---|---|
| Hyper-V | ~8 700 € |
| Proxmox VE | ~10 400 € |
| XCP-ng | ~10 800 € |
| vSphere (rester) | 0 € (pas de migration) |

Ce chiffrage fixe la note **F2**. Le poste **F3** (coût de compétence : formation, rareté des profils) reste une hypothèse, favorable à Hyper-V si l'équipe est déjà Windows. Même en intégrant la migration, Proxmox reste le moins cher sur cinq ans.

# Sécurité et bonnes pratiques

Les bonnes pratiques appliquées sur le banc et retenues pour une migration. *(Annexe : [`securite-bonnes-pratiques.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/securite-bonnes-pratiques.md).)*

- **Mots de passe longs** (au moins 13 caractères), dans la logique ANSSI qui privilégie la longueur sur la complexité et abandonne la rotation périodique obligatoire.
- **Secrets hors dépôt** : mots de passe et clés jamais commités, rangés dans un fichier protégé (droits 600) hors Git.
- **Clé SSH dédiée** et accès distant restreint.
- **`sysprep`** sur les modèles Windows (SID et mot de passe administrateur régénérés), nettoyage vérifié.
- **Cloisonnement VLAN** entre gestion, VM et stockage, et **MFA** recommandée dès qu'un accès externe existe.

Côté hyperviseurs, la notation intègre le chiffrement (S1), les comptes / 2FA / journaux (S2), l'isolation (S3) et la souveraineté (S4) : Proxmox (Autriche) et XCP-ng (France) y marquent des points face à des éditeurs hors UE.

# Mini-enquête et veille

Les tests ont été confrontés au réel par une enquête de terrain et une veille web. *(Dossier : [`enquete/`](https://github.com/attarbaouiyounes34/sae304-virtualisation/tree/main/docs/enquete).)*

Un **témoignage direct** d'un ingénieur DSI d'un grand groupe public sous vSphere ressort trois points : support jugé difficile, mises à jour fréquentes, expertise VMware décisive au recrutement. La **veille web (19 sources)** confirme : le coût est la première raison de partir ; la migration est longue et par étapes, plateformes en parallèle ; le frein principal est humain.

Deux points techniques reviennent partout : sur les VM Windows, les **pilotes VirtIO** doivent être installés **avant** la bascule, et la **solution de sauvegarde doit être requalifiée** pour le nouvel hyperviseur, la fenêtre de fonctionnement en parallèle étant la phase la plus risquée. *(Sources : Gartner, guide de migration Veeam ; détail dans [`veille-web-sources.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/enquete/veille-web-sources.md).)*

# Valeur ajoutée et bonus

Plusieurs sujets ont été traités au-delà du protocole de base, en distinguant ce qui a été **réalisé** de ce qui est **documenté**.

- **Import depuis vSphere (P12)** réalisé sur XCP-ng (OVA via Xen Orchestra) et étudié sur Proxmox : c'est la brique qui alimente le chiffrage de la migration.
- **Identifiants de VM en double** (UUID, MAC, machine-id) : risques après clone/import et corrections, après un cas réel sur le banc. *([`identifiants-vm-doublons.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/identifiants-vm-doublons.md).)*
- **SR-IOV (critère réseau T6)** : documenté (ce que c'est, pourquoi non testable en nested, déploiement par solution). Preuve **DOC**. *([`sr-iov-documentation.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/sr-iov-documentation.md).)*
- **Automatisation Ansible / Packer** : concept et intérêt pour industrialiser une migration. **Bonus non réalisé** faute de temps, critère E4 en DOC. *([`automatisation-ansible-packer.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/automatisation-ansible-packer.md).)*
- **Cartographie en couches** de l'infrastructure, comme support de compréhension.
- **Utilisation de l'IA** déclarée de façon transparente : aide à la compréhension, à la recherche et à la rédaction ; aucun test ni aucune mesure produit par l'IA. *([`utilisation-ia.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/utilisation-ia.md).)*

# Limites et recul critique

Ce que l'étude **ne permet pas** d'affirmer, pour un usage correct des conclusions. *([`07-limites-biais.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/07-limites-biais.md).)*

- **Pas de classement de performance** : tout est mesuré en nested, durées et débits gonflés.
- **vSphere non testé** : évalué en documentaire, note sur base réduite, non comparable.
- **F2 et F3 restent des estimations** : migration extrapolée du test P12 à 40 VM ; coût de compétence hypothétique.
- **Notation à valider** : proposition relue en croisé, à confirmer par l'équipe et l'enseignant.
- **Panne HA simulée** : arrêt forcé de la VM-hôte, pas de vraie panne matérielle ni de fencing.

Ce cadrage fait partie du résultat : une conclusion bornée est plus utile qu'un classement trop précis pour ce qu'il mesure.

# Conclusion

Les trois solutions peuvent remplacer vSphere pour échapper aux licences Broadcom, mais pas de la même manière.

- **Proxmox VE** est **le choix recommandé** : meilleure note (4,0/5), simple et complet, bon dès 2 à 3 nœuds, coût le plus bas sur cinq ans, éditeur européen.
- **XCP-ng** est le plus proche de l'expérience VMware grâce à Xen Orchestra, au prix de l'apprentissage de l'écosystème Xen.
- **Hyper-V** n'a vraiment d'intérêt que pour un parc déjà Windows Server, sinon on change surtout de verrou.

Rester sur vSphere reste défendable sur certains critères : la migration est longue (Gartner : 2 à 4 ans), elle se fait charge de travail par charge de travail, et le vrai coût est humain (les compétences) plus que les licences. Pour une PME dans la situation du Profil A, nous recommandons de **démarrer la sortie par Proxmox VE**, en parallèle de l'existant, en requalifiant d'abord la sauvegarde et en formant l'équipe, plutôt qu'une bascule d'un bloc.

## Et après

- **Valider la notation** en relecture croisée complète.
- **Sortir du nested** pour mesurer de vraies performances (P18) et faire une vraie migration V2V depuis vSphere.
- **Industrialiser** avec Ansible et Packer, durcir (CIS, MFA), élargir l'enquête. *([`pistes-amelioration.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/pistes-amelioration.md).)*

# Sources

**Dépôt du projet.** <https://github.com/attarbaouiyounes34/sae304-virtualisation> - **Jira (KAN).** <https://attarbaouiyounes34.atlassian.net/jira/software/projects/KAN>

- **Prix et licences** : Proxmox (proxmox.com), Vates (vates.tech), VMware vSphere Foundation (analystes), Microsoft Windows Server (microsoft.com).
- **Coût humain** : baromètres salariaux administrateur système et réseau (travail-industrie.com, journaldunet.com) ; charges patronales et coût horaire (deel.com, payfit.com, legisocial.fr).
- **Migration et veille** : estimation de durée (Gartner) ; pilotes VirtIO et requalification de la sauvegarde (guide Veeam) ; veille complète (`docs/enquete/veille-web-sources.md`).
- **Sécurité** : recommandations ANSSI (mots de passe, authentification) et CNIL (données personnelles).

*Toutes les fiches de test, guides d'installation, configurations et captures sont dans le dépôt GitHub, dossiers `docs/annexes/` et `docs/images/`.*

# Annexes (dépôt GitHub)

| Annexe | Contenu |
|---|---|
| [Journal Proxmox VE](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/proxmox-nested-journal-tests.md) | Tests, mesures, incident PBS plein (Florent) |
| [Journal XCP-ng](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/xcpng-journal-tests.md) | Tests, CLI `xe` vs Xen Orchestra (Younes) |
| [Journal Hyper-V](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/hyperv-journal-tests.md) | Tests, incident écran bleu et stockage (Maxime) |
| [Compte rendu réseau](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/infra-reseau-cr.md) | VLAN, LACP, routeur/DNS, supervision, carte |
| [Méthodologie](https://github.com/attarbaouiyounes34/sae304-virtualisation/tree/main/docs/methodologie) | Grille, barème, protocole, cadre financier, limites |
| [Notation croisée](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/data/scores-solutions-detail.csv) | Scores détaillés + justifications |
| [TCO Profil A](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/tco-profil-A.md) | Coûts 5 ans, modèle de migration, sources |
| [Sécurité](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/securite-bonnes-pratiques.md) | Bonnes pratiques appliquées |
| [SR-IOV](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/sr-iov-documentation.md) · [Identifiants VM](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/identifiants-vm-doublons.md) · [Ansible/Packer](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/automatisation-ansible-packer.md) | Annexes thématiques |
| [Utilisation de l'IA](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/utilisation-ia.md) | Déclaration de transparence |
