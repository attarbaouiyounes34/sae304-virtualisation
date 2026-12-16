# Évaluation du choix du plan

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

Trois répartitions des solutions entre nous étaient possibles. Nous les comparons sur **5 critères de même poids**, notés de **1 (défavorable) à 5 (très favorable)**. Le détail de chaque plan est dans [plan-C.md](plan-C.md) et [pourquoi-plan-C.md](pourquoi-plan-C.md).

- **Plan A** : Hyper-V, XCP-ng, Incus
- **Plan B** : Hyper-V, XCP-ng, Proxmox avancé (référent stockage)
- **Plan C** : Hyper-V, XCP-ng, ESXi standalone en témoin (éval 60 j, sans vCenter) + référent stockage

Proxmox est le socle commun des trois plans.

![Diagramme en araignée du choix du plan](images/radar-plans.png)

| Critère | Plan A (Incus) | Plan B (Proxmox avancé) | Plan C (ESXi témoin) |
|---|:-:|:-:|:-:|
| Équilibre de charge entre nous | 2 | 4 | 4 |
| Solutions réellement différentes | 5 | 2 | 4 |
| Référence de mesure vSphere | 1 | 1 | 5 |
| Couverture du stockage réparti | 3 | 5 | 4 |
| Faisabilité en 7 jours | 2 | 4 | 3 |
| **Total (sur 25)** | **13** | **16** | **20** |

## Pourquoi ces notes

- **Équilibre de charge.** A : Incus se pilote entièrement en ligne de commande, avec peu de tutoriels. Il nous a paru nettement plus long à monter, et une seule personne risquait de porter l'essentiel du retard.
- **Solutions réellement différentes.** A apporte le plus de familles d'hyperviseurs. B n'ajoute aucune solution nouvelle : Proxmox est déjà évalué par nous trois comme socle. C ajoute ESXi.
- **Référence de mesure vSphere.** Seul C fournit un témoin ESXi mesuré sur un hôte unique (éval 60 j) ; les fonctions de cluster (HA, vMotion), qui demandent vCenter, restent documentaires. Avec A et B, vSphere n'est comparé que sur la documentation et les prix.
- **Couverture du stockage réparti.** B y consacre un plan entier (ZFS, Ceph, NFS/iSCSI). C garde un référent stockage tout en ajoutant la référence. A couvre le stockage via Incus, plus récent et moins documenté.
- **Faisabilité en 7 jours.** C : ESXi en nested demande l'accord de l'enseignant (il avait été barré au tableau) et l'image 7.0 de l'IUT est ancienne, d'où un 3 et non un 4.

Le sujet exige au moins deux solutions parmi Proxmox, Hyper-V, Incus et XCP-ng : Proxmox plus Hyper-V les couvrent déjà, Incus n'était donc pas indispensable.

## Décision

**Plan C.** Le tableau de synthèse repose sur des essais comparables ; pour vSphere, un témoin ESXi apporte des mesures de base (hôte unique), le cluster restant documentaire. Un référent stockage est conservé.

## Limites

Ces notes sont des appréciations d'équipe, pas des mesures : le total aide à comparer, il ne remplace pas l'argumentation ci-dessus. Les notes sont dans `data/scores-plans.csv` ; après modification, régénérer les diagrammes avec `python3 scripts/radar.py`.

- [ ] Notes relues et validées par Younes
- [ ] Notes relues et validées par Maxime
- [ ] Notes relues et validées par Florent
