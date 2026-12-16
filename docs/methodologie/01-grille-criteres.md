# 01. Grille de critères et pondération (Profil A)

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

> Brouillon v0.3, 2026-12-13 (preuves ajustées à la sélection de 9 tests, poids inchangés). Brouillon v0.2, 2026-12-09. À valider à trois. Les poids sont une **proposition** justifiée, pas une vérité : voir la section « Sensibilité ».

**Preuves :** MESURÉ = mesuré en test chez nous (preuve gardée) · DOC = source officielle citée avec sa date · ESTIMÉ = calcul avec hypothèses écrites.
**Qui :** « Chacun » = chaque technicien mesure sa solution. « Croisé » = documenté par quelqu'un d'autre que le titulaire de la solution. À rééquilibrer dans `06-plan-repartition.md`.

## Famille 1 : Technique (38)

| ID | Critère : définition | Preuve | Qui | Poids |
|---|---|---|---|---|
| T1 | **HA / bascule automatique** : après la panne d'un hôte, une VM redémarre seule ailleurs ; indisponibilité réelle comparée au RTO de 4 h. | MESURÉ | Chacun | 8 |
| T2 | **Migration à chaud** : déplacer une VM allumée entre deux hôtes sans coupure perceptible, avec et sans stockage partagé. | MESURÉ | Chacun | 4 |
| T3 | **Stockage partagé / répliqué** : capacité à remplacer le SAN en fin de contrat (NFS/iSCSI, ZFS, Ceph, S2D, SR) ; mise en place, résilience, limites. | MESURÉ + DOC | Florent (référent) | 8 |
| T4 | **Réplication et PRA** : réplication asynchrone avec un RPO ≤ 15 min tenable, et reprise sur le réplica dans le RTO. | MESURÉ → DOC (+ RTO via P08 et P10) | Chacun | 5 |
| T5 | **Snapshots et sauvegarde/restauration** : snapshots cohérents, sauvegarde native ou outil officiel, restauration testée et chronométrée. | MESURÉ (sauvegarde/restauration, P08) + DOC (snapshots) | Chacun | 6 |
| T6 | **Réseau** : VLAN, bridge/vSwitch, SDN. SR-IOV traité en DOC (non testable en nested ; host2 seulement). | MESURÉ (VLAN) + DOC | Chacun | 2 |
| T7 | **Migration depuis vSphere** : import d'une VM (OVF/VMDK) ou outil officiel ; durée, étapes manuelles, pilotes invités, retour arrière. | MESURÉ + DOC | Chacun | 5 |

*Pourquoi ces poids :* le Profil A dit « arrêt informatique = arrêt de l'usine » (T1, T4, T5 = 19 points sur 38). Le déclencheur du scénario est la baie SAN en fin de contrat (T3 = 8). Le réseau (T6 = 2) a un faible pouvoir discriminant : les trois solutions font des VLAN.

## Famille 2 : Sécurité et souveraineté (12)

| ID | Critère : définition | Preuve | Qui | Poids |
|---|---|---|---|---|
| S1 | **Chiffrement** : disques/VM, sauvegardes, flux d'administration (natif, ou avec quel prérequis). | DOC | Chacun | 3 |
| S2 | **Comptes, droits, 2FA, journaux** : RBAC fin, 2FA admin, intégration AD/LDAP, journal d'audit exploitable. | DOC | Chacun | 4 |
| S3 | **Isolation et durcissement** : séparation gestion/stockage/VM, pare-feu hyperviseur, services exposés par défaut, rythme des correctifs de sécurité. | DOC | Chacun | 3 |
| S4 | **Souveraineté** : juridiction de l'éditeur, lieu du support, fonctionnement sans activation en ligne. | DOC | Croisé | 2 |

*Pourquoi :* le secret industriel est surtout protégé par S1 à S3. La juridiction de l'éditeur est un risque indirect (S4 = 2). Pour S3, on cite des dates de correctifs, **pas** des nombres de CVE bruts (non comparables entre éditeurs).

## Famille 3 : Exploitation (18)

| ID | Critère : définition | Preuve | Qui | Poids |
|---|---|---|---|---|
| E1 | **Installation** : temps de manipulation, étapes manuelles, incidents, exigences matérielles. | MESURÉ | Chacun | 3 |
| E2 | **Facilité d'utilisation et prise en main** : chrono sur 5 tâches courantes identiques, temps avant le premier succès, qualité de la doc. | MESURÉ (en partie subjectif) | Chacun + relecteur | 6 |
| E3 | **Supervision et alertes** : métriques/alertes natives, intégration SNMP/Prometheus/Zabbix. | DOC | Chacun | 3 |
| E4 | **API / automatisation** : API REST/CLI, providers Terraform/Ansible ; test = créer une VM par script. | DOC | Chacun | 3 |
| E5 | **Maintenance et mises à jour** : mise à jour des hôtes sans arrêt des VM, durée de support des versions. | DOC | Chacun | 3 |

*Pourquoi :* une petite équipe IT pour 250 personnes fait des erreurs d'exploitation (E2 = 6). E2 est aussi le critère le plus exposé à l'expertise inégale entre nous : un second technicien refait les 5 tâches (voir barème). E5 se teste sans toucher aux Dell : on met à jour une VM-hôte nested.

## Famille 4 : Financier (18)

| ID | Critère : définition | Preuve | Qui | Poids |
|---|---|---|---|---|
| F1 | **Coût récurrent** : licences/souscriptions + support sur 3 et 5 ans pour 3 hôtes (1 socket, 16 cœurs). | DOC (prix datés) + ESTIMÉ | Équipe, méthode commune | 9 |
| F2 | **Coûts ponctuels** : migration depuis vSphere (heures mesurées en P12 × taux), formation, matériel ajouté/économisé (SAN), sauvegarde. | ESTIMÉ | Équipe | 5 |
| F3 | **Coût de compétence / main-d'œuvre** : écart de coût d'un admin selon le profil requis. **HYPOTHÈSE.** | ESTIMÉ | Younes (proposé) | 4 |

**Le TCO 3 et 5 ans n'est pas un critère noté à part** : c'est le résultat de F1 + F2 + F3 (le noter en plus compterait le même coût deux fois). Il apparaît en euros en page 1 ; son score /5 vient de F1 à F3.

*Pourquoi :* F1 est le déclencheur du projet (échapper au modèle de licence de vSphere). F3 est volontairement bas : c'est la preuve la plus fragile. Voir `05-cadre-financier.md`.

## Famille 5 : Stratégique (14)

| ID | Critère : définition | Preuve | Qui | Poids |
|---|---|---|---|---|
| G1 | **Ouverture et réversibilité** : formats de disque ouverts, code source, coût de sortie. Test : exporter une VM de X, l'importer dans Y (c'est notre « migration entre elles »). | DOC (+ coût de sortie estimé d'après P12) | Chacun | 5 |
| G2 | **Pérennité de l'éditeur** : santé financière, gouvernance, communauté, feuille de route, durée de support. | DOC | Croisé | 4 |
| G3 | **Écosystème et support** : sauvegarde tierce compatible, intégrateurs en France, support en français, niveaux de service. | DOC + enquête | Croisé | 3 |
| G4 | **Prévisibilité tarifaire** : historique de changements de modèle de licence, engagements de durée, risque d'augmentation. | DOC | Croisé | 2 |

*Pourquoi :* le vendor lock-in est la raison d'être de la SAÉ (G1 = 5). G4 est distinct de F1 : F1 = le prix d'aujourd'hui, G4 = le risque qu'il change.

**Total : 38 + 12 + 18 + 18 + 14 = 100.**

## Ce qui a été fusionné, ajouté, exclu
- **Fusionnés :** « prix » + « coût de maintenance » → F1 ; « open source » + « vendor lock-in » → G1 ; « PRA » réparti entre T4 et T5 ; SR-IOV intégré à T6 (DOC).
- **Ajoutés :** famille Sécurité (secret industriel), E5 (mises à jour), G4 (prévisibilité tarifaire), S4 (souveraineté).
- **Exclus volontairement :** performance brute (nested : chiffres non représentatifs), GPU passthrough, conteneurs (Incus).
- **Devenu résultat :** le TCO.

**Colonne vSphere.** Elle est remplie dans `docs/vsphere-reference/grille-comparaison.md` (Florent), à partir de sources datées, selon la règle de `docs/vsphere-reference/README.md`. Les critères MESURÉ y sont **ND**.

## Règles anti-biais
1. **Notation croisée.** Pour tout critère DOC, la personne qui note la solution X n'en est pas le titulaire. Pour les critères MESURÉ, le titulaire mesure et garde les preuves ; un autre applique le barème pour attribuer le /5.
2. **Poids à l'aveugle.** Chacun propose ses poids de son côté sans voir ceux des autres ; on compare ; les écarts indiquent où discuter.
3. **Sensibilité.** Le rapport présente le classement avec 3 jeux de poids : Profil A, poids égaux, « budget d'abord ». Si le classement change, on le dit.
4. **Critère non testé = « ND », jamais 0.** Son poids est redistribué au prorata dans sa famille et on l'écrit sous le tableau.

## Axes du radar (8 axes agrégés par moyenne pondérée)
HA et PRA (T1, T4, T5) · Stockage (T3) · Mobilité, réseau et migration (T2, T6, T7) · Exploitation (E1 à E5) · Sécurité (S1 à S4) · Coût (F1 à F3) · Ouverture (G1, G4) · Pérennité et écosystème (G2, G3). Voir `data/mapping-axes.csv`. La note globale pondérée sert au tableau de la page 1 ; l'araignée sert à lire les profils.

## Effet de la sélection de tests (v0.3, 2026-12-13)
Seuls 9 tests sont conservés (P01, P02, P03, P04, P05, P06, P08, P10, P12). Les poids **ne changent pas** ; ce qui change, c'est la preuve :

| Critère | Avant | Maintenant | Conséquence |
|---|---|---|---|
| T4 Réplication et PRA | MESURÉ (P09, P11) | DOC ; RTO de restauration issu de P08 et P10 | Le RPO de 15 min n'est pas mesuré : le dire dans « Limites » |
| T5 Snapshots et sauvegarde | MESURÉ (P07, P08) | P08 mesuré ; snapshots en DOC | |
| S1 à S3 | MESURÉ + DOC (P14) | DOC, notation croisée | Fonctions déclarées par l'éditeur, pas vérifiées chez nous |
| E3, E4, E5 | MESURÉ + DOC (P15 à P17) | DOC | |
| G1 Ouverture | MESURÉ + DOC (P13) | DOC ; coût de sortie estimé d'après P12 | |

Si le temps se libère, on réintroduit les tests dans l'ordre indiqué dans `03-protocole-test.md`, critère par critère, et on repasse la preuve en MESURÉ pour **toutes** les solutions testées (jamais pour une seule).
