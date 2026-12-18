# Conclusion : réponse à la problématique

> **Réalisé par :** Younes, Maxime et Florent (synthèse d'équipe)
> Appuyée sur nos tests (`docs/annexes/`), la documentation des éditeurs (`docs/documentation/`), la veille (`docs/enquete/`), le barème (`docs/methodologie/02-bareme-notation.md`), la notation (`data/scores-solutions-detail.csv`, `docs/notation-justification.md`) et le TCO (`docs/methodologie/tco-profil-A.md`).

## Le contexte (Profil A)

Le scénario de départ (fiche Profil A) est une **PME / usine** : **3 hôtes** (1 socket de 16 cœurs chacun, soit 48 cœurs), **environ 40 VM** (ERP et base SQL, deux Active Directory, fichiers, bureau d'études, supervision, VM Linux), **RTO 4 h / RPO 15 min**, budget IT d'environ 350 k€/an dont ~60 k€ d'infrastructure. La règle du scénario : **« arrêt informatique = arrêt de l'usine »** (d'où le poids fort sur la haute disponibilité, la réplication et la sauvegarde). Le **déclencheur** est la **baie SAN en fin de contrat** : il faut de toute façon décider du stockage, et le rachat de VMware par Broadcom renchérit les licences vSphere.

**La question :** une autre solution peut-elle remplacer vSphere dans ce contexte, et à quel prix (technique, humain, financier) ?

On a comparé **Proxmox VE, XCP-ng et Hyper-V**, tous montés en imbriqué (nested) sur un socle Proxmox commun, vSphere servant de référence documentaire.

## Ce que chaque solution apporte, ses défauts, son utilité, ses limites

### Proxmox VE (testé par Florent)
- **Apporte :** installation rapide (E1 : 4/5), interface web claire, cluster Corosync avec QDevice, **réplication ZFS dès 2 nœuds**, sauvegarde intégrée (PBS), Ceph en option. Toutes les fonctions du protocole faites.
- **Défauts / limites :** Ceph (équivalent vSAN) demande plutôt 3 à 5 nœuds pour la production ; le PBS s'est retrouvé **plein** faute de rétention adaptée (incident réel).
- **Utilité :** meilleur candidat généraliste open source pour le Profil A.

### XCP-ng (testé par Younes)
- **Apporte :** toutes les fonctions du protocole en nested ; la CLI `xe` couvre tout ; Xen Orchestra joue un rôle proche de vCenter.
- **Défauts / limites :** le confort (import, V2V, sauvegardes planifiées) passe par **Xen Orchestra** (poste de TCO) ; **XOSTOR** exige **3 hôtes** ; outils invités Windows capricieux.
- **Utilité :** l'expérience la plus « proche de VMware » via Xen Orchestra.

### Hyper-V (testé par Maxime)
- **Apporte :** inclus dans Windows Server (pas de licence d'hyperviseur séparée) ; cluster de basculement, live migration, S2D, intégration native avec Active Directory et la suite Microsoft.
- **Défauts / limites :** nested **fragile** (écran bleu), **pas d'agent invité par défaut**, SDN moins mature que NSX, et surtout **difficile de sortir du socle Windows** (verrouillage Microsoft). VM Windows non créée chez nous faute de place (incident de stockage).
- **Utilité :** pertinent **surtout si l'entreprise est déjà sous Windows Server**.

## La notation croisée (résultat)

Notes /5 pondérées par les critères du Profil A (détail et justification dans `docs/notation-justification.md`) :

| Solution | Note pondérée /5 |
|---|---|
| **Proxmox VE** | **4,0** |
| Hyper-V | 3,6 |
| vSphere (réf., 5 ND) | 3,6 |
| XCP-ng | 3,4 |

![Notation croisée par critère, Profil A](images/heatmap-notation.png)

![Radar des solutions par axe](images/radar-solutions.png)

> **Sensibilité (à dire dans le rapport).** L'**avance de Proxmox est robuste**. En revanche XCP-ng, Hyper-V et vSphere sont **très proches** (3,4 à 3,6) et leur ordre dépend du poste **F2** (coût de migration, désormais chiffré dans le TCO) et du poste **F3** (disponibilité des compétences, encore une hypothèse) : Hyper-V passe devant XCP-ng surtout parce qu'on suppose les profils Windows plus répandus. La note de vSphere porte sur une **base réduite** (critères mesurés en ND, car non testé) : elle **n'est pas comparable** aux autres.

## La conclusion de chaque technicien

- **Florent (Proxmox) :** « Proxmox est une solution complète et crédible pour une PME. Il couvre tous nos tests sans coût de licence, à condition d'avoir trois nœuds (ou un QDevice) et d'être à l'aise avec la ligne de commande et Linux. Ses défauts touchent surtout le confort (console, Windows) et la gestion des comptes, pas les fonctions de fond. »
- **Maxime (Hyper-V) :** pas open source, licences à payer, interface **peu intuitive et assez verrouillée** ; en revanche **bien pour Active Directory et la suite Windows**.
- **Younes (XCP-ng) :** bonne solution, mais ressentie comme **assez différente de KVM et de Proxmox** alors que c'est du Linux ; il faut apprendre les commandes `xe` et l'écosystème Xen. La prise en main n'est pas immédiate quand on vient du monde KVM.

## Réponse à la problématique

Oui, **les trois peuvent remplacer vSphere** pour échapper aux licences Broadcom, mais pas de la même manière, et dans le contexte du Profil A :
- **Proxmox** : le choix recommandé (meilleure note, simple, complet, bon à petite échelle, coût le plus bas sur 5 ans, éditeur européen).
- **XCP-ng** : le plus proche de l'expérience VMware grâce à Xen Orchestra, si une console centrale de type vCenter est un critère fort.
- **Hyper-V** : pertinent seulement si l'entreprise est déjà Windows Server, sinon on change surtout de verrou.

Et honnêtement : **rester sur vSphere peut rester défendable** sur certains critères, la migration est **longue** et **le vrai coût est humain** (compétences), pas seulement les licences. D'après Gartner, remplacer VMware prend **2 à 4 ans** (au moins 2 ans pour une entreprise moyenne, 18 à 48 mois pour une grande), car on démêle des années de dépendances (stockage, réseau, PRA, sauvegarde, automatisation), pas seulement des VM. Les entreprises sortent donc **charge de travail par charge de travail**, plateformes en parallèle, pas d'un bloc.

Deux points techniques reviennent systématiquement dans les retours de migration : sur les VM Windows, les **pilotes VirtIO** doivent être installés **avant** la bascule, et la **solution de sauvegarde doit être requalifiée** pour le nouvel hyperviseur, la fenêtre de fonctionnement en parallèle (où la couverture de sauvegarde est la plus faible) étant la phase la plus risquée. *(Sources : Gartner via un article Medium ; guide de migration Veeam ; voir `docs/enquete/veille-web-sources.md`.)*

## Ce que nos tests ne permettent pas d'affirmer
- Qu'une solution est « plus rapide » : tout est mesuré en **nested**.
- Un classement de performance : vSphere n'est testé qu'en **documentaire** (pas de licence vCenter).
- Les notes F2 (coûts ponctuels) et F3 (coût de compétence) sont des **hypothèses** à chiffrer (migration, formation, salaires).

## Et après
- **Valider la notation** en relecture croisée (chaque note relue par un autre que le titulaire).
- Chiffrer **F2, F3 et le TCO complet** (devis revendeur, baromètres salariaux, heures de migration extrapolées de P12).
