# Évaluation du choix du scénario

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

Trois entreprises fictives étaient possibles pour appuyer l'étude (profil A : usine, B : clinique, C : éditeur de logiciels). Nous les comparons sur **5 critères de même poids**, notés de **1 (défavorable) à 5 (très favorable)**.

![Diagramme en araignée du choix du scénario](images/radar-scenarios.png)

| Critère | A : usine | B : clinique | C : éditeur de logiciels |
|---|:-:|:-:|:-:|
| Équité entre les 3 solutions | 5 | 4 | 2 |
| Couverture des tests du sujet | 5 | 5 | 4 |
| Clarté du problème de stockage | 5 | 4 | 3 |
| Facilité de chiffrage (TCO) | 4 | 3 | 3 |
| Faisabilité sur 2 serveurs | 4 | 2 | 2 |
| **Total (sur 25)** | **23** | **18** | **14** |

## Pourquoi ces notes

- **Équité entre les 3 solutions.** A : un parc classique (Windows, ERP, base de données) est réaliste pour Proxmox, Hyper-V et XCP-ng. C : des développeurs qui créent et détruisent des VM toute la journée avantagent Proxmox dès le départ, et Hyper-V y serait peu crédible.
- **Couverture des tests du sujet** (migration à chaud, haute disponibilité, reprise après panne, stockage partagé). A et B couvrent tout. C met moins la HA et la reprise au centre de son usage.
- **Clarté du problème de stockage.** A : remplacer la baie SAN en fin de contrat par un stockage réparti se résume en une phrase et correspond à un axe imposé par le sujet.
- **Facilité de chiffrage.** A : le budget est simple à poser pour le TCO. B : la conformité santé ajoute des coûts difficiles à isoler.
- **Faisabilité sur 2 serveurs.** B : les données de santé imposent une réglementation, nous passerions du temps sur la conformité plutôt que sur la virtualisation. B et C laissent peu de marge de capacité sur 2 serveurs (hypothèse de travail).

## Décision

**Profil A (usine de 250 personnes, secret industriel)**, avec un angle sécurité et souveraineté en plus, sans élargir le périmètre.

## Limites

Ces notes sont des appréciations d'équipe, pas des mesures : le total aide à comparer, il ne remplace pas l'argumentation ci-dessus. Les notes sont dans `data/scores-scenarios.csv` ; après modification, régénérer les diagrammes avec `python3 scripts/radar.py`.

- [ ] Notes relues et validées par Younes
- [ ] Notes relues et validées par Maxime
- [ ] Notes relues et validées par Florent
