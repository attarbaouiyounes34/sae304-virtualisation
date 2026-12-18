---
title: "Des alternatives à VMware vSphere : étude comparative de Proxmox VE, XCP-ng et Hyper-V"
subtitle: "SAÉ 3.04 - Mettre en place une infrastructure virtualisée - BUT Réseaux & Télécoms"
author: "Younes ATTARBAOUI, Maxime MAURA, Florent YOUSSEF"
date: "Décembre 2026"
lang: fr
documentclass: report
papersize: a4
geometry: margin=2.3cm
fontsize: 11pt
toc: true
toc-depth: 2
numbersections: true
colorlinks: true
linkcolor: RoyalBlue
urlcolor: RoyalBlue
---

<!--
Rendu PDF conseillé (source unique, ce fichier) :
  pandoc rapport-projet.md -o rapport-projet.pdf --toc --number-sections \
    --pdf-engine=xelatex -V mainfont="Liberation Serif"
Les images sont en chemins relatifs (images/...) : lancer la commande depuis docs/.
-->

\newpage

# Introduction

Ce rapport présente l'étude d'alternatives à **VMware vSphere** menée dans le cadre de la SAÉ 3.04. Depuis le rachat de VMware par Broadcom, les licences vSphere sont passées à un modèle par cœur beaucoup plus coûteux, et de nombreuses entreprises cherchent à en sortir. Nous avons comparé en conditions de laboratoire trois hyperviseurs susceptibles de remplacer vSphere : **Proxmox VE**, **XCP-ng** et **Hyper-V**, vSphere servant de référence documentaire.

Le lecteur visé est un décideur technique (N+1 ou CTO) : ce document est un **rapport de projet**, pas un tutoriel. Les commandes, les guides d'installation et les journaux de tests détaillés vivent dans le dépôt GitHub, vers lequel chaque partie renvoie. Le rapport expose le **contexte**, les **choix**, les **résultats** et notre **recul critique**.

**Dépôt GitHub (code, tests, mesures) :** <https://github.com/attarbaouiyounes34/sae304-virtualisation>
**Suivi des tâches (Jira, projet KAN) :** <https://attarbaouiyounes34.atlassian.net/jira/software/projects/KAN>

**Objectifs.**

- Cadrer un contexte d'entreprise réaliste et en déduire des critères de décision pondérés.
- Monter un banc de test commun et exécuter le même protocole sur les trois solutions.
- Noter les solutions de façon croisée, en limitant le biais de préférence, et répondre à la problématique.
- Chiffrer le coût (technique, humain, financier) d'une sortie de vSphere.

**Problématique.** *Dans le contexte d'une PME industrielle dont la baie de stockage arrive en fin de contrat et dont les licences vSphere renchérissent, une autre solution de virtualisation peut-elle remplacer vSphere, et à quel prix technique, humain et financier ?*

**Organisation du rapport.** La partie 2 pose le contexte et les hypothèses. La partie 3 décrit la méthode (critères, barème, protocole). La partie 4 présente le banc de test. Les parties 5 à 8 traitent chaque solution. La partie 9 donne la notation croisée, la partie 10 le volet économique, la partie 11 la sécurité, la partie 12 la mini-enquête. Les parties 13 à 15 portent la valeur ajoutée, les limites et la conclusion.

\newpage

# Synthèse exécutive

## Équipe et organisation

**Dans ce contexte**, nous avons réparti le travail **par solution** : un technicien responsable de chaque hyperviseur, de son installation à ses tests et à son avis, plus un socle et une infrastructure réseau communs. *(Détail : [README du dépôt](https://github.com/attarbaouiyounes34/sae304-virtualisation#lequipe) et [plan de répartition](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/06-plan-repartition.md).)*

| Technicien | Responsabilité principale | GitHub |
|---|---|---|
| **Younes ATTARBAOUI** | XCP-ng ; coordination (dépôt, fusions, Jira), réseau, rédaction | `@attarbaouiyounes34` |
| **Maxime MAURA** | Hyper-V : cluster, S2D, migration, haute disponibilité | `@zombiexcool` |
| **Florent YOUSSEF** | Proxmox VE (socle et nested), stockage, référence vSphere | `@florentyoussef-crypto` |

Le travail représente environ **118 heures** cumulées : à l'IUT (séances des 7 au 18 décembre, pauses déduites, environ 1 h par jour) et hors IUT (soirs et week-end, non facturés mais comptés pour le projet). Le détail des tâches est dans [`data/bilan-temps.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/data/bilan-temps.md) et les relevés individuels.

![Répartition des commits GitHub par membre](images/commits-par-membre.png){ width=58% }
![Répartition du temps de travail par membre](images/temps-par-membre.png){ width=58% }

**Lecture croisée des deux graphiques (recul critique).** La part de commits de Younes (54 %) ne traduit **pas** un déséquilibre d'effort : elle vient du rôle d'administrateur du dépôt (structure, fusions des branches, pousses en lot avant le rendu, suivi Jira). Le temps réellement passé est au contraire **équilibré** (environ 43 h, 40 h et 35,5 h). Nous avons donc choisi de **présenter les deux mesures côte à côte** plutôt qu'un seul camembert de commits, qui aurait donné une image fausse de la contribution de chacun.

## Problématique et contexte VMware

**Dans ce contexte**, nous avons d'abord quantifié l'enjeu financier avant de tester quoi que ce soit. Le rachat de VMware par Broadcom (fin 2023) a supprimé les licences perpétuelles au profit d'un **abonnement par cœur**, avec un **minimum de 16 cœurs par processeur** facturés. Pour notre scénario (3 hôtes, 48 cœurs), vSphere Foundation représente de l'ordre de **30 000 à 45 000 € sur cinq ans**, là où Proxmox VE revient à environ **8 000 €** (abonnement de support optionnel) et XCP-ng à environ **10 000 €** avec Xen Orchestra. Le détail et les sources datées sont dans le [TCO Profil A](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/tco-profil-A.md).

L'enjeu n'est pas que financier : la **baie SAN arrive en fin de contrat**, donc il faut de toute façon rouvrir la question du stockage. C'est le bon moment pour réévaluer l'hyperviseur.

## Étude comparative et choix

**Dans ce contexte**, nous avons noté les quatre solutions sur **23 critères** regroupés en cinq familles (technique, sécurité, exploitation, financier, gouvernance), pondérés selon notre scénario, puis **noté de façon croisée** (chaque note relue par un autre que le titulaire de la solution) pour limiter le biais. *(Barème : [`02-bareme-notation.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/02-bareme-notation.md) ; notes justifiées : [`notation-justification.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/notation-justification.md).)*

| Solution | Note pondérée /5 |
|---|---|
| **Proxmox VE** | **4,0** |
| Hyper-V | 3,6 |
| vSphere (référence, base réduite) | 3,6 |
| XCP-ng | 3,4 |

![Notation croisée par critère, Profil A](images/heatmap-notation.png){ width=92% }

![Radar des solutions par axe](images/radar-solutions.png){ width=70% }

**Sensibilité (à dire honnêtement).** L'avance de **Proxmox est robuste**. En revanche XCP-ng, Hyper-V et vSphere sont **très proches** (3,4 à 3,6) et leur ordre dépend d'hypothèses (coût de migration F2, coût de compétence F3). La note de vSphere porte sur une **base réduite** (critères mesurés en ND car non testé) et **n'est pas directement comparable**.

## Bilan technique synthétique

**Dans ce contexte**, nous avons monté les trois hyperviseurs en **virtualisation imbriquée (nested)** sur un **socle Proxmox commun**, relié à un réseau physique (switches Cisco et HPE, VLAN, agrégats LACP, routeur et DNS sur Proxmox, supervision Prometheus / Uptime Kuma). L'architecture complète est cartographiée en couches. *(Compte rendu : [`infra-reseau-cr.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/infra-reseau-cr.md).)*

Les **neuf tests indispensables** (installation, VM et tâches courantes, réseau/VLAN, cluster, stockage partagé et répliqué, migration à chaud, sauvegarde/restauration, panne + HA, import depuis vSphere) ont été exécutés sur les trois solutions. Résultat : **les trois assurent les fonctions attendues**, avec des écarts d'exploitation. La sécurité (mots de passe longs, secrets hors dépôt, cloisonnement VLAN) a été appliquée sur le banc. L'automatisation (Ansible, Packer) et SR-IOV sont documentés mais **non réalisés** (non testables en nested ou hors du temps imparti) et clairement signalés comme tels.

## Réponse finale et conclusion

**Oui, les trois solutions peuvent remplacer vSphere** pour échapper aux licences Broadcom, mais pas de la même façon.

- **Proxmox VE : le choix recommandé** pour ce profil. Meilleure note, simple et complet, fonctionne dès 2 à 3 nœuds, coût le plus bas sur cinq ans, éditeur européen.
- **XCP-ng :** l'expérience la plus proche de vSphere grâce à **Xen Orchestra** (console centrale de type vCenter), si ce critère est fort.
- **Hyper-V :** pertinent **surtout si l'entreprise est déjà sous Windows Server**, sinon on change surtout de verrou.

La bascule est **longue** (Gartner : 2 à 4 ans selon la taille), elle se fait **charge de travail par charge de travail**, et **le vrai coût est humain** (compétences), pas seulement les licences.

\newpage

# Contexte et hypothèses

## Le scénario retenu (Profil A)

**Dans ce contexte**, nous avons choisi un scénario d'entreprise unique et réaliste pour donner du sens aux critères, plutôt que de noter « dans l'absolu ». Le **Profil A** est une **PME industrielle** :

| Hypothèse | Valeur retenue |
|---|---|
| Hôtes | 3 serveurs, 1 socket de 16 cœurs chacun (48 cœurs) |
| Charge | environ 40 VM (ERP + base SQL, 2 Active Directory, fichiers, bureau d'études, supervision, VM Linux) |
| Exigence de reprise | RTO 4 h, RPO 15 min |
| Budget IT | environ 350 k€/an, dont ~60 k€ d'infrastructure |
| Règle d'or | « arrêt informatique = arrêt de l'usine » |
| Déclencheur | baie SAN en fin de contrat + renchérissement des licences vSphere |

La règle « arrêt = arrêt de l'usine » explique le **poids fort** mis sur la haute disponibilité, la réplication et la sauvegarde. Le déclencheur (SAN en fin de vie) explique pourquoi la question du stockage pèse autant.

## L'enjeu VMware / Broadcom

Le modèle de licence vSphere est passé d'un achat perpétuel à un **abonnement par cœur**, avec un plancher de cœurs facturés par processeur. Pour un parc modeste, le coût annuel augmente nettement et devient difficile à prévoir à long terme. Ce point, combiné à la fin de contrat de la baie SAN, justifie l'étude. Les chiffres détaillés sont au chapitre 10 (volet économique).

## Pourquoi ces trois solutions

**Dans ce contexte**, nous avons retenu Proxmox VE, XCP-ng et Hyper-V, et écarté d'autres pistes (oVirt/OLVM, Nutanix, cloud public), pour des raisons de maturité, de coût et de pertinence pour une PME. *(Justification complète : [`pourquoi-plan-C.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/pourquoi-plan-C.md).)*

- **Proxmox VE** : open source, très répandu dans les PME, hyperconvergence (ZFS, Ceph), éditeur européen.
- **XCP-ng** : open source, éditeur français (Vates), console Xen Orchestra proche de vCenter.
- **Hyper-V** : inclus dans Windows Server, pertinent pour un parc déjà Microsoft.

vSphere n'est pas réinstallé : il sert de **référence documentaire** (pas de licence au département), vCenter étant observé indirectement par les tests de cluster et de gestion.

\newpage

# Méthodologie

## Critères et barème

**Dans ce contexte**, nous avons bâti une **grille de 23 critères** pondérés (de 2 à 9) selon le Profil A, notés de 1 à 5, avec un barème écrit pour chaque note afin que deux évaluateurs aboutissent au même chiffre. Un critère non mesuré est noté **ND** (jamais 0), et sa note repose alors sur la documentation officielle (preuve **DOC**). *(Grille : [`01-grille-criteres.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/01-grille-criteres.md) ; barème : [`02-bareme-notation.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/02-bareme-notation.md).)*

Les familles de critères : **T** technique (HA, migration, stockage, réplication, sauvegarde, réseau, import), **S** sécurité (chiffrement, comptes/2FA/journaux, isolation, souveraineté), **E** exploitation (installation, prise en main, supervision, API, mises à jour), **F** financier (coût récurrent, coûts ponctuels, coût de compétence), **G** gouvernance (ouverture, pérennité, écosystème, prévisibilité tarifaire).

## Notation croisée

Pour limiter le **biais de préférence** (chacun a tendance à sur-noter « sa » solution), chaque note est **relue par un autre technicien** que le titulaire. La note pondérée est la moyenne des notes par leur poids, **hors critères ND**. C'est pourquoi la note de vSphere (plusieurs ND) n'est pas comparable terme à terme.

## Protocole de test commun

**Dans ce contexte**, nous avons défini un **protocole identique** pour les trois solutions, en faisant correspondre chaque brique VMware à son équivalent, afin que la comparaison soit honnête. Face au retard sur le planning, nous avons réduit le protocole à un **noyau de 9 tests indispensables (M)** et basculé les autres en preuve documentaire. *(Protocole complet : [`03-protocole-test.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/03-protocole-test.md).)*

| VMware | Proxmox VE | XCP-ng | Hyper-V | Test |
|---|---|---|---|---|
| vCenter (gestion centrale) | Interface web par nœud | Xen Orchestra | Cluster + Windows Admin Center | P02, P04 |
| vMotion | Migration en ligne | Migration à chaud | Live Migration | P06 |
| vSphere HA | Gestionnaire HA | HA du pool | Rôle clusterisé | P10 |
| vSAN | Ceph / ZFS répliqué | XOSTOR | Storage Spaces Direct | P05 |
| Veeam + VADP | Proxmox Backup Server | Sauvegarde Xen Orchestra | Windows Server Backup | P08 |

Les **9 tests retenus** : P01 installation, P02 VM + 5 tâches courantes, P03 réseau/VLAN, P04 cluster, P05 stockage partagé et répliqué, P06 migration à chaud, P08 sauvegarde/restauration, P10 panne + HA, P12 import depuis vSphere. Conditions communes : mêmes VM de test (`VM-L` Debian, `VM-W` Windows Server), au moins 2 hôtes nested par solution, observateur `ping` horodaté, chronométrage actif/attente séparé, **3 essais** quand c'est possible (médiane + min/max).

## Validité en virtualisation imbriquée

Le choix du **nested** (chaque hyperviseur dans une VM du socle Proxmox) permet de tout monter sur le matériel disponible, mais il **interdit de comparer les performances brutes** : les durées de migration et les débits sont gonflés, et la panne matérielle n'est que simulée (pas de watchdog ni de fencing réel). Nous comparons donc des **fonctionnalités et de la facilité d'exploitation**, pas de la vitesse. Ce choix et ses limites sont tracés dans [`07-limites-biais.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/07-limites-biais.md).

\newpage

# Architecture du banc de test

**Dans ce contexte**, nous avons construit un **socle Proxmox commun** sur trois serveurs Dell, relié à un réseau physique représentatif, et fait tourner les trois hyperviseurs testés **à l'intérieur** de ce socle (nested). *(Compte rendu détaillé, captures et configurations : [`infra-reseau-cr.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/infra-reseau-cr.md).)*

![Cartographie de l'infrastructure en couches (physique, commutation, adressage)](images/infra/carte-iso2mesh/carte-5-toutes-couches-avec-etiquettes.png){ width=92% }

Les éléments du banc :

- **Socle Proxmox** : cluster de 3 nœuds, QDevice pour le quorum, réplication ZFS, agrégats **LACP** vers les switches.
- **Commutation** : switches **Cisco** et **HPE**, EtherChannel/trunk, STP par VLAN, agrégats.
- **Adressage et services** : **VLAN** séparés (gestion, VM, stockage), routeur et **DNS hébergés sur Proxmox**, NAT.
- **Supervision** : **Prometheus** (cibles UP, règles d'alerte) et **Uptime Kuma** (sondes).
- **Cartographie** : la carte en couches (physique, commutation, adressage) a été produite comme vue d'ensemble, un support bonus pour visualiser l'infrastructure.

Chaque technicien installe ensuite **deux hôtes nested** de sa solution dans ce socle, sur son VLAN, pour exécuter le protocole (cluster, migration, HA). Le socle sert aussi de **point de comparaison** pour estimer l'effet du nested.

\newpage

# Proxmox VE

**Dans ce contexte**, nous avons testé Proxmox VE comme candidat généraliste open source : installation, cluster Corosync avec QDevice, réplication ZFS, sauvegarde Proxmox Backup Server, stockage Ceph en option. *(Journal de tests et mesures : [`proxmox-nested-journal-tests.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/proxmox-nested-journal-tests.md) - responsable : Florent.)*

**Ce que Proxmox apporte.** Installation rapide (critère E1 noté 4/5), interface web claire, cluster à deux nœuds avec QDevice pour le quorum, **réplication ZFS dès 2 nœuds**, sauvegarde intégrée (PBS) avec déduplication, Ceph disponible pour l'hyperconvergence. **Toutes les fonctions du protocole ont été réalisées.**

**Résultats de tests (extraits).** Cluster monté et quorum compris (P04) ; migration à chaud fonctionnelle (P06) ; sauvegarde puis restauration complète avec empreinte `sha256` vérifiée (P08) ; bascule HA après coupure brutale d'un hôte (P10). Un **incident réel** a été rencontré et documenté : le **PBS s'est retrouvé plein** faute d'une politique de rétention adaptée - un bon rappel que la sauvegarde se pilote, elle ne se « configure et s'oublie » pas.

**Défauts et limites.** Ceph (équivalent vSAN) demande plutôt **3 à 5 nœuds** en production ; la gestion fine des comptes et la console Windows sont moins confortables que chez VMware.

**Avis du technicien (Florent).** « Proxmox est une solution complète et crédible pour une PME. Il couvre tous nos tests sans coût de licence, à condition d'avoir trois nœuds (ou un QDevice) et d'être à l'aise avec la ligne de commande et Linux. Ses défauts touchent surtout le confort, pas les fonctions de fond. »

\newpage

# XCP-ng

**Dans ce contexte**, nous avons testé XCP-ng pour sa proximité avec l'expérience VMware (Xen Orchestra, proche de vCenter) et son éditeur français (Vates). *(Journal de tests : [`xcpng-journal-tests.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/xcpng-journal-tests.md) ; import depuis vSphere : [`xcpng-p12-import-vsphere.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/xcpng-p12-import-vsphere.md) - responsable : Younes.)*

**Ce que XCP-ng apporte.** Toutes les fonctions du protocole réalisées en nested ; la **CLI `xe` couvre tout** ; **Xen Orchestra** joue le rôle d'une console centrale (gestion multi-hôtes, sauvegardes planifiées, V2V). L'import d'une VM au format VMware (OVA) a été réalisé via Xen Orchestra (P12).

**Défauts et limites.** Le confort (import, V2V, sauvegardes planifiées) passe par **Xen Orchestra**, qui est un poste de coût (support Vates) ou demande une compilation depuis les sources ; **XOSTOR** (équivalent vSAN) exige **3 hôtes** ; les outils invités Windows se sont montrés capricieux.

**Retour d'expérience CLI (Younes).** La ligne de commande `xe` s'est révélée **plus agréable et plus rapide que l'interface** pour les tâches répétitives, une fois la logique Xen comprise. En revanche, **venant du monde KVM/Proxmox, XCP-ng déroute** : bien que ce soit du Linux, l'écosystème Xen (pools, SR, `xe`) est assez différent et la prise en main n'est pas immédiate. *(Détail : section « Administration CLI xe vs Xen Orchestra » du journal XCP-ng.)*

**Avis du technicien (Younes).** Bonne solution, la plus proche de VMware grâce à Xen Orchestra, mais il faut **accepter d'apprendre l'écosystème Xen**. C'est le principal frein humain pour une équipe habituée à KVM.

\newpage

# Hyper-V

**Dans ce contexte**, nous avons testé Hyper-V pour le cas d'un parc déjà Windows : cluster de basculement, Storage Spaces Direct, Live Migration, intégration Active Directory. *(Journal de tests : [`hyperv-journal-tests.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/hyperv-journal-tests.md) ; incident stockage : [`hyperv-incident-vm-w-stockage.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/hyperv-incident-vm-w-stockage.md) - responsable : Maxime.)*

**Ce que Hyper-V apporte.** **Inclus dans Windows Server** (pas de licence d'hyperviseur séparée) ; cluster de basculement, Live Migration, **Storage Spaces Direct** (édition Datacenter), intégration native avec **Active Directory** et la suite Microsoft, gestion par Windows Admin Center.

**Défauts et limites.** Le **nested est fragile** (écran bleu `HYPERVISOR_ERROR` rencontré et documenté) ; **pas d'agent invité par défaut** ; SDN moins mature que NSX ; et surtout **difficile de sortir du socle Windows** (effet de verrou Microsoft). La **VM Windows de test n'a pas pu être créée** chez nous faute de place disque (incident de stockage tracé).

**Avis du technicien (Maxime).** Pas open source, **licences à payer**, interface **peu intuitive et assez verrouillée**. En revanche, **très bon pour Active Directory et la suite Windows** : dans un parc déjà Microsoft, Hyper-V est le chemin le plus court. Hors de ce cas, on remplace un verrou (VMware) par un autre (Microsoft).

\newpage

# Référence vSphere

**Dans ce contexte**, nous avons gardé vSphere comme **référence documentaire** et non comme solution testée, faute de licence vCenter au département. *(Dossier : [`vsphere-reference/`](https://github.com/attarbaouiyounes34/sae304-virtualisation/tree/main/docs/vsphere-reference).)*

vCenter, vMotion, vSphere HA, vSAN et l'intégration Veeam sont **documentés sur sources officielles** et observés indirectement via les tests de cluster (P04) et de gestion (P02). Conséquence sur la notation : les critères techniques de vSphere mesurés chez nous sont **ND**, et sa note pondérée (3,6) porte sur une **base réduite** qui **n'est pas comparable** aux trois solutions réellement testées. Nous l'affichons quand même comme point de repère, en le disant clairement.

\newpage

# Étude comparative et notation croisée

**Dans ce contexte**, nous avons agrégé les tests, la documentation et la veille en une **notation croisée** sur les 23 critères, puis produit un radar par axe et une carte de chaleur pour rendre le résultat lisible d'un coup d'oeil. *(Données : [`scores-solutions-detail.csv`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/data/scores-solutions-detail.csv) ; justifications : [`notation-justification.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/notation-justification.md).)*

| Solution | Note pondérée /5 | Lecture |
|---|---|---|
| **Proxmox VE** | **4,0** | Meilleur compromis fonctions / coût / ouverture |
| Hyper-V | 3,6 | Fort si parc Windows, faible en ouverture |
| vSphere (réf.) | 3,6 | Base réduite (5 ND), non comparable |
| XCP-ng | 3,4 | Proche de vCenter via Xen Orchestra, prise en main |

![Notation croisée par critère, Profil A](images/heatmap-notation.png){ width=92% }

![Radar des solutions par axe](images/radar-solutions.png){ width=70% }

**Analyse.** Proxmox domine sur le **coût récurrent (F1)**, l'**ouverture (G1)** et le **stockage (T3)**. Hyper-V remonte sur la **sécurité des comptes (S2)**, la **supervision (E3)** et le **coût de compétence (F3)** si l'équipe est déjà Windows. XCP-ng est solide mais pénalisé par la **prise en main (E2)** et le fait que le confort passe par Xen Orchestra. L'avance de Proxmox est **robuste** ; l'ordre entre les trois autres dépend des postes **F2** (coût de migration, chiffré au chapitre 10) et **F3** (compétences, encore une hypothèse).

\newpage

# Volet économique

**Dans ce contexte**, nous avons chiffré le coût **sur cinq ans** (TCO) à partir de prix publics datés, puis construit un **modèle d'heures de migration** avec des hypothèses explicites, pour que le poste « coûts ponctuels » (F2) repose sur des chiffres et non sur une impression. *(Détail et sources : [`tco-profil-A.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/tco-profil-A.md).)*

## Coût récurrent (TCO 5 ans, Profil A)

| Solution | Ordre de grandeur sur 5 ans | Nature |
|---|---|---|
| **Proxmox VE** | ~8 000 € | Abonnement de support optionnel |
| XCP-ng | ~10 000 € | Forfait Vates (support + Xen Orchestra) |
| Hyper-V | ~18 800 € | Licences Windows Server Datacenter (perpétuel) |
| vSphere Foundation | ~30 000 à 45 000 € | Abonnement par cœur (minimum 16 cœurs/socket) |

Sources officielles : tarifs Proxmox (par socket), Vates (par hôte), VMware vSphere Foundation (par cœur, via analystes), Microsoft Windows Server (par 16 cœurs).

## Coût humain : taux horaire chargé

Un administrateur système et réseau confirmé est payé **35 à 48 k€ brut/an** (médian ~41,5 k€). En ajoutant les **charges patronales (~40 à 45 %)**, une heure de travail revient à près du **double du brut horaire**, soit de l'ordre de **40 €/h** « coût employeur ». Ce taux sert à chiffrer les heures de migration.

## Modèle d'heures de migration (poste F2)

**Hypothèses explicites** (extrapolées du test P12 d'import) : environ **40 VM**, un temps moyen d'import et de requalification par VM, plus un forfait de mise en place (stockage, réseau, sauvegarde) et de formation. On obtient un ordre de grandeur de coût ponctuel par solution :

| Solution | Coût ponctuel estimé (migration) |
|---|---|
| Hyper-V | ~8 700 € |
| Proxmox VE | ~10 400 € |
| XCP-ng | ~10 800 € |
| vSphere (rester) | 0 € (pas de migration) |

C'est ce chiffrage qui fixe la note **F2** de la notation croisée (rester sur vSphere = pas de migration, d'où le 5 sur ce seul critère). Le poste **F3** (coût de compétence : formation, rareté des profils) reste une **hypothèse à confirmer**, favorable à Hyper-V si l'équipe est déjà Windows.

**Lecture d'ensemble.** Même en intégrant le coût ponctuel de migration, **Proxmox reste le moins cher sur cinq ans**. L'écart avec vSphere est tel qu'une migration se rembourse vite ; le point de vigilance n'est pas le prix, c'est le **temps humain** et la **continuité de service** pendant la bascule.

\newpage

# Sécurité et bonnes pratiques

**Dans ce contexte**, nous avons appliqué sur le banc de test des **bonnes pratiques de cybersécurité** et documenté celles qui comptent pour une migration. *(Annexe : [`securite-bonnes-pratiques.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/securite-bonnes-pratiques.md).)*

- **Mots de passe longs** (au moins 13 caractères), conformément à la logique ANSSI qui privilégie désormais la longueur sur la complexité et abandonne la rotation périodique obligatoire.
- **Secrets hors dépôt** : les mots de passe et clés ne sont jamais commités ; ils vivent dans un fichier protégé (droits 600) sur l'hôte, hors Git.
- **Clé SSH dédiée** et accès distant restreint.
- **`sysprep`** sur les modèles Windows (SID et mot de passe administrateur régénérés), nettoyage vérifié.
- **Cloisonnement VLAN** entre gestion, VM et stockage.
- Activation de la **MFA** recommandée dès qu'un accès externe existe.

Côté hyperviseurs, la notation intègre le **chiffrement (S1)**, la **gestion des comptes / 2FA / journaux (S2)**, l'**isolation (S3)** et la **souveraineté (S4)** : c'est là que Proxmox (Autriche) et XCP-ng (France) marquent des points face à des éditeurs hors UE.

\newpage

# Mini-enquête et veille

**Dans ce contexte**, nous avons complété nos tests par une **enquête de terrain** et une **veille web** pour confronter nos conclusions au réel. *(Dossier : [`enquete/`](https://github.com/attarbaouiyounes34/sae304-virtualisation/tree/main/docs/enquete).)*

Un **témoignage direct** d'un ingénieur DSI d'un grand groupe public sous vSphere ressort trois points : un **support jugé difficile**, des **mises à jour fréquentes**, et l'**expertise VMware** comme critère décisif de recrutement. La **veille web (19 sources)** confirme trois enseignements :

1. le **coût** est la première raison de partir de VMware ;
2. la migration est **longue** et se fait **par étapes**, plateformes en parallèle ;
3. le frein principal est **humain** (compétences), pas technique.

Deux points techniques reviennent systématiquement : sur les **VM Windows, les pilotes VirtIO** doivent être installés **avant** la bascule, et la **solution de sauvegarde doit être requalifiée** pour le nouvel hyperviseur, la fenêtre de fonctionnement en parallèle étant la phase la plus risquée. *(Sources : Gartner via un article de synthèse ; guide de migration Veeam ; détail dans [`veille-web-sources.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/enquete/veille-web-sources.md).)*

\newpage

# Valeur ajoutée et bonus

**Dans ce contexte**, nous avons traité plusieurs sujets au-delà du protocole de base, en distinguant clairement ce qui a été **réalisé** de ce qui est **documenté**.

- **Import depuis vSphere (P12)** réalisé sur XCP-ng (OVA via Xen Orchestra) et étudié sur Proxmox : c'est la brique qui alimente le chiffrage de la migration. *([`xcpng-p12-import-vsphere.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/xcpng-p12-import-vsphere.md).)*
- **Identifiants de VM en double** (UUID, MAC, machine-id) : risques après clone/import et corrections, recherche documentaire menée après un cas réel sur le banc. *([`identifiants-vm-doublons.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/identifiants-vm-doublons.md).)*
- **SR-IOV (critère réseau T6)** : documenté (ce que c'est, pourquoi **non testable en nested**, déploiement par solution). Preuve **DOC**, signalée comme non mesurée. *([`sr-iov-documentation.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/sr-iov-documentation.md).)*
- **Automatisation Ansible / Packer** : **concept et intérêt** pour industrialiser une migration (provisionnement et modèles de VM reproductibles). **Bonus non réalisé** faute de temps, critère E4 en DOC. *([`automatisation-ansible-packer.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/automatisation-ansible-packer.md).)*
- **Cartographie en couches de l'infrastructure** (physique, commutation, adressage) comme support de compréhension.
- **Utilisation de l'IA** : déclarée de façon transparente comme aide à la **compréhension, la recherche et la rédaction** ; **aucun test ni aucune mesure** n'a été produit par l'IA. *([`utilisation-ia.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/annexes/utilisation-ia.md).)*

\newpage

# Limites et recul critique

**Dans ce contexte**, nous tenons à énoncer clairement ce que notre étude **ne permet pas** d'affirmer, pour que les conclusions soient utilisées à bon escient. *([`07-limites-biais.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/methodologie/07-limites-biais.md).)*

- **Pas de classement de performance** : tout est mesuré en nested, les durées et débits sont gonflés.
- **vSphere non testé** : évalué en documentaire, sa note porte sur une base réduite et n'est pas comparable.
- **F2 et F3 restent des estimations** : le coût de migration est chiffré à partir de sources publiques et du test P12, mais extrapolé à 40 VM ; le coût de compétence est une hypothèse.
- **Notation à valider** : les notes sont une proposition relue en croisé, à confirmer par l'équipe et l'enseignant.
- **Panne HA simulée** : arrêt forcé de la VM-hôte, pas de vraie panne matérielle ni de fencing.

Ce recul est, à nos yeux, la partie la plus importante du rapport : il vaut mieux une conclusion **honnête et bornée** qu'un classement faussement précis.

\newpage

# Conclusion

**La réponse à la problématique est oui** : dans le contexte du Profil A, **les trois solutions peuvent remplacer vSphere** pour échapper aux licences Broadcom, mais pas de la même manière.

- **Proxmox VE** est **le choix recommandé** : meilleure note pondérée (4,0/5), simple et complet, bon dès 2 à 3 nœuds, coût le plus bas sur cinq ans, éditeur européen.
- **XCP-ng** est le plus proche de l'expérience VMware grâce à **Xen Orchestra**, au prix d'une prise en main de l'écosystème Xen.
- **Hyper-V** n'a vraiment d'intérêt que pour un **parc déjà Windows Server**, sinon on change surtout de verrou.

Et honnêtement, **rester sur vSphere reste défendable** sur certains critères : la migration est **longue** (Gartner : 2 à 4 ans), elle se fait **charge de travail par charge de travail**, et **le vrai coût est humain** - les compétences - bien plus que les licences. Notre recommandation pour une PME dans la situation du Profil A : **démarrer la sortie par Proxmox VE**, en parallèle de l'existant, en requalifiant d'abord la sauvegarde et en formant l'équipe, plutôt qu'une bascule d'un bloc.

## Et après

- **Valider la notation** en relecture croisée complète (chaque note relue par un autre que le titulaire).
- **Sortir du nested** pour mesurer de vraies performances (P18) et faire une **vraie migration V2V** depuis vSphere.
- **Industrialiser** avec Ansible et Packer, durcir (CIS, MFA), et élargir l'enquête de terrain. *([`pistes-amelioration.md`](https://github.com/attarbaouiyounes34/sae304-virtualisation/blob/main/docs/pistes-amelioration.md).)*

\newpage

# Sources

**Dépôt du projet.** <https://github.com/attarbaouiyounes34/sae304-virtualisation> - **Jira (KAN).** <https://attarbaouiyounes34.atlassian.net/jira/software/projects/KAN>

**Prix et licences.**

- Proxmox VE, tarifs officiels par socket - proxmox.com/en/proxmox-virtual-environment/pricing
- Vates VMS (XCP-ng + Xen Orchestra), tarifs par hôte - vates.tech/en/pricing-and-support
- VMware vSphere Foundation, tarif par cœur (analystes) - atonementlicensing.com, redresscompliance.com
- Windows Server 2025 (Datacenter, par 16 cœurs) - microsoft.com/windows-server/pricing

**Coût humain (salaires et charges).**

- Baromètres salariaux administrateur système et réseau - travail-industrie.com, journaldunet.com, salerya.fr
- Charges patronales (~40 à 45 %) et coût de revient horaire - deel.com, payfit.com, legisocial.fr

**Migration et veille.**

- Estimation de durée de migration (2 à 4 ans) - synthèse Gartner
- Pilotes VirtIO et requalification de la sauvegarde - guide de migration Veeam
- Veille complète (19 sources) - `docs/enquete/veille-web-sources.md`

**Sécurité.**

- Recommandations mots de passe et authentification - ANSSI ; données personnelles - CNIL

*Toutes les fiches de test, guides d'installation, configurations et captures sont dans le dépôt GitHub, dossier `docs/annexes/` et `docs/images/`.*

\newpage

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
