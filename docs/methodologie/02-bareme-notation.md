# 02. Barème de notation /5

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

> Brouillon v0.2, 2026-12-09. Les **seuils chiffrés sont des conventions** que nous fixons à trois pour noter pareil ; ils ne sont pas des normes. À discuter avant les tests, puis à ne plus changer (sinon on ajuste le barème aux résultats).

## Règles générales
- **1 / 3 / 5** sont définis ci-dessous. **2 et 4** = intermédiaires : mieux que l'ancre basse mais pas tout à fait l'ancre haute. Ne pas inventer de demi-points.
- Toute note est accompagnée d'une **justification d'une ligne** et d'un **lien vers la preuve** (capture, sortie de commande, URL datée) dans le guide de la solution.
- **ND** (non déterminé) si le critère n'a pas pu être testé ni documenté : ne jamais mettre 0 (voir `01-grille-criteres.md`).
- La note est attribuée par **un autre technicien que le titulaire** à partir des mesures (relecture croisée). Le titulaire peut contester avec une preuve.
- **Nested :** les durées mesurées sont gonflées par l'imbrication. On note donc **relativement au RTO/RPO cibles** et on compare les solutions entre elles dans les mêmes conditions, jamais à des valeurs « hors nested ».
- Référence : RTO cible 4 h (240 min), RPO cible 15 min.

## Famille Technique

| ID | 1 | 3 | 5 |
|---|---|---|---|
| **T1** HA | Pas de redémarrage automatique, ou RTO mesuré > 240 min | Redémarrage automatique mais avec intervention manuelle ou configuration lourde ; RTO mesuré ≤ 120 min | Bascule automatique sans intervention ; RTO mesuré ≤ 24 min (≤ 10 % du RTO) ; comportement après retour de l'hôte documenté |
| **T2** Migration à chaud | Pas de migration à chaud ou coupure > 5 s | Migration à chaud OK avec stockage partagé seulement ; ≤ 25 paquets perdus (ping à 0,2 s) | OK avec **et** sans stockage partagé ; ≤ 2 paquets perdus ; durée relevée |
| **T3** Stockage | Seulement stockage externe sans réplication ni résilience native | Une option partagée/répliquée fonctionnelle mais prérequis lourd (licence supérieure, outil tiers, config manuelle) ou résilience non testée | ≥ 2 options natives (dont répliquée ou hyperconvergée), mises en place sans outil tiers, panne d'un nœud testée sans perte de données |
| **T4** Réplication / PRA | Pas de réplication native ou RPO tenable > 15 min | RPO ≤ 15 min tenable mais avec outil/licence supplémentaire ; reprise testée | Réplication native à intervalle réglable ; RPO mesuré ≤ 15 min ; bascule sur réplica testée et chronométrée dans le RTO |
| **T5** Snapshots / sauvegarde | Snapshots seulement, pas de sauvegarde exploitable | Un des deux est limité (sauvegarde par script ou outil tiers, snapshots sans cohérence) ; restauration testée | Snapshots à chaud + sauvegarde native planifiable ; restauration complète testée, intégrité vérifiée (empreinte), durée relevée |
| **T6** Réseau | VLAN impossible ou fragile | VLAN OK mais configuration manuelle/CLI obligatoire ; isolation vérifiée | VLAN + trunk + isolation vérifiés depuis l'interface, en < 15 min ; SDN/outils documentés |
| **T7** Migration vSphere | Conversion entièrement manuelle (disque seul, VM recréée) | Outil existant mais en préversion/limité, ou ≥ 2 interventions manuelles (pilotes, réseau) ; VM démarre | Outil officiel intégré ; VM démarre avec ≤ 1 intervention manuelle ; pilotes invités traités ; retour arrière documenté |

## Famille Sécurité

| ID | 1 | 3 | 5 |
|---|---|---|---|
| **S1** Chiffrement | Aucun chiffrement natif (disques, sauvegardes, flux) | Un ou deux des trois, ou nécessite un composant tiers | Disques/VM + sauvegardes + TLS d'administration natifs, activation testée |
| **S2** Comptes / 2FA / journaux | Compte admin quasi unique, peu de traçabilité | Deux des quatre éléments (RBAC fin, 2FA, annuaire AD/LDAP, audit exportable) | Les quatre éléments en place et testés |
| **S3** Isolation / durcissement | Gestion exposée sur le même réseau que les VM, services superflus par défaut, correctifs peu documentés | Séparation faisable mais manuelle ; surface par défaut acceptable ; correctifs documentés | Séparation gestion/stockage/VM native, pare-feu hyperviseur intégré, ports exposés listés et justifiés, correctifs de sécurité publiés avec dates |
| **S4** Souveraineté | Éditeur et support hors UE **et** activation/licence en ligne obligatoire | Situation mixte (éditeur hors UE mais fonctionnement hors ligne, ou l'inverse) | Éditeur et support dans l'UE **et** fonctionnement sans activation en ligne |

*Note S4 :* l'échelle découle de la fiche du Profil A (souveraineté : éditeurs européens vs américains). C'est un choix de scénario, pas un jugement de qualité.

## Famille Exploitation

| ID | 1 | 3 | 5 |
|---|---|---|---|
| **E1** Installation | > 2 h de manipulation, ou blocage nécessitant un contournement non documenté | 30 min à 2 h, ou 1 à 2 incidents résolus avec la doc | ≤ 30 min de manipulation, aucun blocage, doc suffisante (hors téléchargement et attente) |
| **E2** Prise en main | Les 5 tâches courantes demandent de l'aide ou > 5 min chacune | Réalisables avec la doc, médiane ≤ 5 min | Réalisables sans doc, médiane ≤ 2 min, confirmées par un second technicien |
| **E3** Supervision | Pas de métriques exploitables | Métriques natives sans alerte, ou export via composant ajouté | Métriques + alertes natives et export (SNMP/Prometheus/API) testé |
| **E4** API / automatisation | Interface graphique seulement | API/CLI présente mais incomplète, ou outillage communautaire seulement | API/CLI complète + provider Terraform/Ansible maintenu ; VM créée par un script court |
| **E5** Mises à jour | Arrêt des VM nécessaire | Faisable sans arrêt mais manuel | Vidage d'hôte + mise à jour + retour sans arrêt des VM, guidé ou automatisé ; durée de support des versions documentée |

**Protocole E2 :** le titulaire réalise les 5 tâches de P02 en chronométrant ; **un second technicien** les refait sans aide (15 min) sur la même solution. On garde les deux séries : l'écart mesure l'effet de l'expertise.

## Famille Financier (calcul, pas d'appréciation)

| ID | Formule du score | Remarque |
|---|---|---|
| **F1** | `score = 1 + 4 × (1 - coût5ans_X / coût5ans_vSphere)`, borné à [1 ; 5] | 5 = coût nul, 1 = aussi cher que vSphere (ou plus). Coûts sur 5 ans, devise unique, taux de change daté. |
| **F2** | `score = 5 - 4 × (coût_X / coût_max)` | `coût_max` = le plus élevé des coûts ponctuels parmi les solutions. |
| **F3** | `score = 5 - 4 × (surcoût_X / surcoût_max)` sur le **scénario central** | **Hypothèse** : donner aussi les scénarios « écart nul », « +10 % », « -10 % » (voir `05-cadre-financier.md`). |

## Famille Stratégique

| ID | 1 | 3 | 5 |
|---|---|---|---|
| **G1** Ouverture / réversibilité | Export impossible ou verrouillé | Export possible mais format propriétaire / conversion nécessaire ; import dans Y OK avec une étape manuelle | Formats ouverts (qcow2, raw, VHD/VHDX, OVF) ; export de X **et** import dans Y testés sans étape manuelle ; code source ouvert |
| **G2** Pérennité | Risque documenté (abandon de produit, rachat récent aux conséquences tarifaires, feuille de route absente) | Situation mixte : bonne santé mais dépendance à un acteur, ou communauté réduite | Éditeur stable, gouvernance claire, feuille de route publique, support long documenté (sources datées) |
| **G3** Écosystème / support | Peu d'outils de sauvegarde compatibles, pas d'intégrateurs ni de support en français | Partiel (un outil tiers majeur compatible, ou support FR seulement via partenaire) | Plusieurs outils de sauvegarde majeurs compatibles (liste officielle citée), intégrateurs en France, support en français, communauté active |
| **G4** Prévisibilité tarifaire | Changement(s) de modèle de licence majeur(s) récent(s) avec forte hausse ou règles instables, documentés | Modèle stable mais engagement court ou hausses annuelles documentées | Modèle stable, sans multiplicateurs (cœurs/mémoire), engagement long possible ; aucun changement brutal documenté |

*Neutralité :* vSphere est noté avec **le même barème**, uniquement sur des **faits documentés**. Il n'est **pas testé** (pas de licence ; voir `docs/vsphere-reference/README.md`). Règle du dépôt, reprise ici : chaque note vSphere renvoie à une source datée, à un retour d'enquête, ou est marquée « non vérifié » (à compléter avant le rendu). Les critères MESURÉ de vSphere sont **ND**, jamais estimés. Le rapport écrit : « vSphere n'a pas été testé, faute de licence ».
