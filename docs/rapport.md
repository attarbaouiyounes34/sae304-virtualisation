---
title: "Étude d'alternatives à VMware vSphere"
subtitle: "SAÉ 3.04 - BUT Réseaux & Télécoms"
author: ["Younes", "Maxime", "Florent"]
date: "2026"
---

# Synthèse pour le CTO

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

**Question.** Depuis le rachat de VMware par Broadcom, les licences vSphere coûtent beaucoup plus cher. Une autre solution peut-elle remplacer vSphere dans une salle comme la nôtre (petit parc, environ 40 VM), et à quel prix ?

**Réponse courte.** Oui. Pour notre contexte, **Proxmox VE est l'alternative recommandée** : meilleure note pondérée, simple, complète, fonctionne à petite échelle et éditeur européen. **XCP-ng** est le bon choix si l'on veut une console centrale proche de vCenter (Xen Orchestra). **Hyper-V** n'a d'intérêt que si l'entreprise est déjà sous Windows Server.

| Critère (pour décider) | vSphere (réf., non testé) | Proxmox VE | XCP-ng | Hyper-V |
|---|---|---|---|---|
| Licence hyperviseur | élevée (Broadcom) | aucune obligatoire | aucune | incluse si Windows Server |
| Support | large mais jugé difficile | optionnel, intégrateurs FR | éditeur Vates (FR) | Microsoft |
| HA / migration à chaud | réf. (non mesuré) | oui (testé) | oui (testé, 127 s) | oui (testé) |
| Stockage réparti | vSAN (réf.) | ZFS répliqué dès 2 nœuds + Ceph | XOSTOR (3 hôtes mini) | S2D (édition Datacenter) |
| Migration depuis vSphere | - | import OVF (essai synthétique) | import OVA + V2V (XO) | chaîne tierce, faible |
| Souveraineté (UE) | non | oui (Autriche) | oui (France) | non |
| Pérennité | mature, mais rachat Broadcom | stable, communauté large | éditeur plus petit | Microsoft |
| **Note pondérée /5** | 3,6 (base réduite) | **4,0** | 3,4 | 3,6 |

![Notation croisée par critère, Profil A](images/heatmap-notation.png)

![Radar des solutions par axe](images/radar-solutions.png)

*Détail des notes et justifications : `docs/notation-justification.md` et `data/scores-solutions-detail.csv`. **Sensibilité :** l'avance de Proxmox est robuste ; XCP-ng, Hyper-V et vSphere sont très proches et leur ordre dépend d'hypothèses non sourcées (coût de migration F2, de compétence F3). La note de vSphere porte sur une base réduite (non testé) et n'est pas comparable.*

**Recommandation.** Démarrer la sortie de vSphere par **Proxmox VE**, charge de travail par charge de travail (comme le font les entreprises observées en veille). Garder **XCP-ng** comme option si une console unique de type vCenter est un critère fort. Réserver **Hyper-V** aux parcs déjà Windows Server. La bascule est longue (Gartner : 2 à 4 ans selon la taille) et le vrai coût est **humain** (compétences), pas seulement les licences.

**À lire pour le détail :** comparatif et avis par solution dans `docs/conclusion.md` ; notes et justifications dans `docs/notation-justification.md` et `data/scores-solutions-detail.csv` ; radar et heatmap dans `docs/images/` ; coûts dans `docs/methodologie/tco-profil-A.md`.

> **Précautions (honnêteté).** Tout est mesuré en **nested** (durées et débits gonflés, pas de vraie panne matérielle). **vSphere n'a pas été testé** (pas de licence) : ses critères mesurés sont ND, sa note pondérée porte sur une base réduite et **n'est pas comparable** aux trois autres. Les notes sont une **proposition à valider en relecture croisée**. Le coût de migration (F2) est chiffré à partir de sources publiques (voir le TCO) ; le coût de compétence (F3) reste une **hypothèse à confirmer**.

# Démarche

Trois hyperviseurs (Proxmox VE, XCP-ng, Hyper-V) montés en **virtualisation imbriquée** sur un socle Proxmox commun, un technicien par solution, vSphere en **référence documentaire** (pas de licence). Protocole de tests commun (P01 à P12, chrono + captures), barème /5 et **notation croisée** pour limiter le biais de propriétaire. Détail : `docs/methodologie/`.

# Bilan du temps passé

Environ **118 h** au total : Younes ~43 h, Florent ~40 h, Maxime ~35,5 h (IUT, pauses déduites, + hors IUT). Détail : `data/bilan-temps.md` et `data/temps*.csv`.

# Mini-enquête

Un témoignage direct (ingénieur DSI d'un grand groupe public sous vSphere : support difficile, mises à jour fréquentes, expertise VMware comme critère décisif) et une veille web de 19 sources (`docs/enquete/`). Enseignements : le coût est la première raison de partir, mais la migration est **longue** et **par étapes**, et le frein principal est **humain**.

# Annexes

Guides d'installation, journaux de tests, fiches thématiques (SR-IOV, identifiants de VM, import P12, utilisation de l'IA) : voir `docs/annexes/`.
