# Pourquoi nous n'avons pas retenu les plans A et B

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)

![Diagramme en araignée du choix du plan](images/radar-plans.png)

*Les trois plans comparés sur 5 critères (détail chiffré dans [evaluation-plans.md](evaluation-plans.md)).*

## Plan A (Hyper-V, XCP-ng, Incus)
Il couvre bien les familles de l'énoncé, mais nous l'avons écarté pour trois raisons :

- **Charge déséquilibrée.** Incus se pilote entièrement en ligne de commande, avec peu de tutoriels, et il nous a paru nettement plus long à monter que les autres. Avec 7 journées, une seule personne risquait de porter l'essentiel du retard.
- **Maturité.** Incus est communautaire et nous n'avons pas trouvé d'offre de support éditeur. C'est un point faible face à un CTO qui cherche une alternative à un produit supporté.
- **Pas de mesure de référence.** vSphere n'y serait comparé que sur la documentation et les prix, pas sur les mêmes tests.

L'énoncé demande au moins deux solutions, et Proxmox plus Hyper-V les couvrent déjà. Incus n'était donc pas indispensable.

## Plan B (Hyper-V, XCP-ng, Proxmox avancé)
Il est solide sur le stockage, mais :

- Proxmox est déjà évalué par nous trois comme socle. Ce plan n'ajoutait donc aucune solution nouvelle à comparer.
- Le travail de référent stockage (ZFS, Ceph, NFS/iSCSI) reste possible dans le plan C, sans y renoncer.
- Il ne donnait pas non plus de référence mesurée sur vSphere.

## Ce que le plan C apporte en plus
Un ESXi standalone en nested (licence d'évaluation 60 jours) sert de témoin : il permet de mesurer les **opérations de base sur un hôte unique** et de les comparer aux candidats. Les fonctions de cluster de vSphere (HA, vMotion, DRS), qui exigent vCenter, restent **documentaires** : l'IUT ne dispose pas de licence ni d'évaluation vCenter.

## Limite assumée
Le nested ne permet pas de comparer les performances brutes, seulement les fonctionnalités et la facilité d'exploitation. Nous le disons donc explicitement.
