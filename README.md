# SAÉ 3.04 - Des alternatives à VMware vSphere

![SAÉ](https://img.shields.io/badge/SA%C3%89-3.04-1f6feb)
![BUT R&T](https://img.shields.io/badge/BUT-R%26T%20·%20IUT%20B%C3%A9ziers-555)
![Hyperviseurs](https://img.shields.io/badge/compar%C3%A9s-Proxmox%20·%20XCP--ng%20·%20Hyper--V-2e7d32)
![Recommandation](https://img.shields.io/badge/recommandation-Proxmox%20VE%204%2C0%2F5-2e7d32)

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

Depuis le rachat de VMware par Broadcom, les licences vSphere coûtent beaucoup plus cher. Ce projet teste en conditions réelles trois autres solutions de virtualisation - **Proxmox VE**, **XCP-ng** et **Hyper-V** - pour déterminer laquelle pourrait remplacer vSphere dans une salle comme la nôtre, et à quel coût.

Trois techniciens, trois serveurs Dell, le tout monté en virtualisation imbriquée (chaque hyperviseur tourne dans une VM) sur un socle Proxmox commun. vSphere sert de référence : vCenter est documenté (pas de licence au département) et un ESXi « témoin » limité sert de point de comparaison.

![Virtualisation imbriquée du banc de test](docs/images/schemas/schema-nested.png)

Schémas réseau détaillés (topologie physique, plan VLAN) : [compte rendu réseau](docs/infra-reseau-cr.md#schémas-densemble).

BUT Réseaux & Télécoms - IUT de Béziers.

## Contexte choisi (Profil A)

Le scénario retenu est une **PME / usine** : 3 hôtes (1 socket de 16 cœurs chacun, soit 48 cœurs), environ **40 VM** (ERP et base SQL, deux Active Directory, fichiers, bureau d'études, supervision, VM Linux), **RTO 4 h / RPO 15 min**, budget informatique d'environ 350 k€/an dont ~60 k€ d'infrastructure. La règle du scénario est **« arrêt informatique = arrêt de l'usine »** (d'où le poids fort sur la haute disponibilité, la réplication et la sauvegarde). Le déclencheur est la **baie SAN en fin de contrat** : il faut de toute façon décider du stockage, et le rachat de VMware par Broadcom renchérit par-dessus les licences vSphere.

## Conclusion

Les trois solutions peuvent remplacer vSphere pour échapper aux licences Broadcom, mais pas de la même façon. **Proxmox VE est le choix recommandé** pour ce profil : meilleure note pondérée (**4,0/5**), simple et complet, fonctionne dès 2 à 3 nœuds, coût le plus bas sur 5 ans (environ 8 k€ contre 30 à 45 k€ pour vSphere) et éditeur européen. **XCP-ng** convient si l'on veut une console centrale proche de vCenter (Xen Orchestra) ; **Hyper-V** n'a d'intérêt que si l'entreprise est déjà sous Windows Server, sinon on change surtout de verrou. Hyper-V, XCP-ng et vSphere restent toutefois proches (environ 3,4 à 3,6) et leur ordre dépend du coût de migration (F2, désormais chiffré) et de la disponibilité des compétences (F3).

À nuancer honnêtement : tout est mesuré en **virtualisation imbriquée** (on compare des fonctions, pas des performances brutes), vSphere n'est évalué qu'en **documentaire** (pas de licence), la migration est **longue** (Gartner : 2 à 4 ans selon la taille) et **le vrai coût est humain** (les compétences), pas seulement les licences.

Pour le détail :

- **Rapport de projet complet (Markdown → PDF)** : [docs/rapport-projet.md](docs/rapport-projet.md) - page de garde, synthèse exécutive et corps structuré, prêt à convertir en PDF
- Synthèse courte pour le CTO : [docs/rapport.md](docs/rapport.md)
- Comparatif, avis par solution et réponse à la problématique : [docs/conclusion.md](docs/conclusion.md)
- Notation croisée : [data/scores-solutions-detail.csv](data/scores-solutions-detail.csv) · justifications [docs/notation-justification.md](docs/notation-justification.md)
- Coûts (TCO Profil A, sources datées) : [docs/methodologie/tco-profil-A.md](docs/methodologie/tco-profil-A.md)
- Bilan du temps de travail : [data/bilan-temps.md](data/bilan-temps.md)

### Notation croisée et radar (vue d'ensemble)

Note pondérée /5 : **Proxmox 4,0 · vSphere 3,6 (base réduite, non testé) · Hyper-V 3,6 · XCP-ng 3,4**.

![Notation croisée par critère, Profil A](docs/images/heatmap-notation.png)

![Radar des solutions par axe](docs/images/radar-solutions.png)

Fichiers sources : notes et justifications dans [docs/notation-justification.md](docs/notation-justification.md) et [data/scores-solutions-detail.csv](data/scores-solutions-detail.csv) ; images vectorielles dans `docs/images/` (`.svg`).

## Organisation du dépôt et du travail

Ce dépôt est **administré par Younes** (mise en place, structure du dépôt, fusions des branches). Chaque membre travaille sur sa branche (`younes/...`, `maxime/...`, `florent/...`) et ses commits sont à son nom ; les captures et les mesures de chacun proviennent de ses propres manipulations sur le banc de test.

Pour simplifier la coordination, les contributions sont parfois **regroupées et poussées en lot par Younes** lors des phases de consolidation, en particulier avant le rendu - d'où des commits parfois rapprochés dans le temps. Le détail du travail de chacun se lit dans les journaux de test (`docs/annexes/`) et dans les branches correspondantes.

## L'équipe

| Technicien | GitHub | Partie |
|---|---|---|
| Younes | [@attarbaouiyounes34](https://github.com/attarbaouiyounes34) | XCP-ng et coordination (README, GitHub, Jira) |
| Maxime | [@zombiexcool](https://github.com/zombiexcool) | Hyper-V : cluster, stockage S2D, migration, haute disponibilité |
| Florent | [@florentyoussef-crypto](https://github.com/florentyoussef-crypto) | Proxmox nested, stockage, réseau (Cisco/HPE), référence vSphere |

## Documents à lire

Parcours conseillé, du cadrage aux résultats :

| # | Document | Ce que vous y trouverez |
|---|---|---|
| 1 | [Choix du projet](docs/plan-C.md) · [pistes écartées](docs/pourquoi-plan-C.md) | Pourquoi comparer ces trois solutions, et comment |
| 2 | [Méthodologie](docs/methodologie/) | Grille de critères, barème et protocole des tests |
| 3 | [Journal Proxmox VE](docs/annexes/proxmox-nested-journal-tests.md) | Tests et mesures Proxmox - Florent ([guide d'installation](docs/annexes/proxmox-nested-guide-installation.md)) |
| 4 | [Journal Hyper-V](docs/annexes/hyperv-journal-tests.md) | Tests et mesures Hyper-V - Maxime ([guide d'installation](docs/annexes/hyperv-guide-installation.md)) |
| 5 | [Journal XCP-ng](docs/annexes/xcpng-journal-tests.md) | Tests et mesures XCP-ng - Younes ([guide d'installation](docs/annexes/xcpng-guide-installation.md)) |
| 6 | [Compte rendu réseau](docs/infra-reseau-cr.md) | Câblage, VLAN, agrégats LACP, routeur/NAT, DNS, sauvegardes PBS, carte 3D |
| 7 | [Évaluation des plans](docs/evaluation-plans.md) · [des scénarios](docs/evaluation-scenarios.md) | Comparaisons notées (diagrammes en araignée) |
| 8 | [Comparatif stockage](docs/stockage/comparatif-stockage.md) | Les options de stockage face à face |
| 9 | [Mini-enquête et veille](docs/enquete/) | Avis de professionnels et veille technique |
| 10 | [Rapport de projet complet](docs/rapport-projet.md) · [synthèse CTO](docs/rapport.md) · [conclusion](docs/conclusion.md) | Rapport Markdown → PDF (page de garde, synthèse, corps), recommandation, notation croisée et radar |

Index complet et détaillé de la documentation : [docs/README.md](docs/README.md).

### Annexes thématiques (transverses)

| Annexe | Sujet | Par |
|---|---|---|
| [Import depuis vSphere - P12 XCP-ng](docs/annexes/xcpng-p12-import-vsphere.md) | Import d'une VM au format VMware (OVA) dans XCP-ng | Younes |
| [Identifiants de VM en double](docs/annexes/identifiants-vm-doublons.md) | UUID, MAC et machine-id : risques après clone/import et corrections (recherche documentaire) | Younes |
| [SR-IOV - critère réseau T6](docs/annexes/sr-iov-documentation.md) | Ce qu'est SR-IOV, pourquoi non testable en nested, déploiement par solution (DOC) | Équipe |
| [Utilisation de l'IA](docs/annexes/utilisation-ia.md) | Déclaration de l'usage de l'IA (aide à la compréhension, la recherche et la rédaction ; aucun test ni mesure) | Équipe |
| [Automatisation Ansible / Packer](docs/annexes/automatisation-ansible-packer.md) | Concept et intérêt pour une migration (bonus non réalisé, critère E4 en DOC) | Équipe |
| [Sécurité et bonnes pratiques](docs/annexes/securite-bonnes-pratiques.md) | Mots de passe, gestion des secrets, cloisonnement réseau (ANSSI / CNIL) | Équipe |
| [Pistes d'amélioration](docs/pistes-amelioration.md) | Ce qu'on améliorerait avec plus de temps ou de matériel | Équipe |

Les guides, journaux et fiches de test des annexes renvoient désormais vers la **documentation officielle** de chaque éditeur (XCP-ng, Proxmox, Microsoft, VMware) pour vérification.

## Organisation du dépôt

```
docs/
  plan-C.md, pourquoi-plan-C.md    choix du projet
  methodologie/                    critères, barème, protocole
  annexes/                         guides d'installation et journaux de tests
  infra-reseau-cr.md               compte rendu réseau (Cisco / HPE / Proxmox)
  evaluation-*.md                  comparaisons notées
  stockage/                        comparatif stockage
  enquete/                         mini-enquête et veille
  vsphere-reference/               référence vSphere
  images/                          captures (infra, Hyper-V) et radars
  rapport.md                       rapport final (synthèse CTO)
  conclusion.md                    réponse à la problématique et avis par technicien
data/                              mesures, temps, scores, bilan (CSV + bilan-temps.md)
```

## Contribuer

Une branche par personne (`younes/...`, `maxime/...`, `florent/...`), commits au format `type(zone): message [KAN-xx]`, fusion dans `main` par pull request. Le suivi des tâches est sur Jira (projet **KAN**).
