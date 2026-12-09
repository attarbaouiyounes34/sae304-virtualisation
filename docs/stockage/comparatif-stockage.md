# Comparatif stockage : ZFS, Ceph, NFS/iSCSI (KAN-51)

> Technicien : Florent YOUSSEF. Date : AAAA-MM-JJ. Temps passé : X h.
> Contexte : cluster Proxmox de 2 nœuds Dell + QDevice. Ceph demande au moins 3 nœuds.

## Question de fond

Quel stockage permet la migration à chaud et le PRA avec nos 2 nœuds, et à quel prix en complexité ?

## Grille

| Critère | ZFS + réplication | Ceph | NFS / iSCSI |
|---|---|---|---|
| Nombre minimum de nœuds | | | |
| Migration à chaud | | | |
| Perte de données en cas de panne (RPO) | | | |
| Complexité d'installation | | | |
| Consommation en disques / RAM | | | |
| Support par Proxmox | | | |
| Support par XCP-ng | | | |
| Équivalent côté vSphere | | | |
| Source | | | |

## Ce qui est testé réellement (par Younes et Maxime) et ce qui est théorique

À remplir au fur et à mesure : chaque ligne renvoie vers l'annexe du technicien qui l'a mesuré.

## Recommandation (à rédiger à la fin, avec nos mesures)

...
