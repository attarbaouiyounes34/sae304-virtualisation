# Rôle de Florent : vSphere en référence documentaire (non testé)

> **Réalisé par :** Florent

**Branche** : `florent/esxi-stockage`
**Tickets Jira** : KAN-47 (validation enseignant), KAN-51 (comparatif stockage), KAN-22 à KAN-25 (comparatif)

## Ce qui change par rapport au plan initial

Nous n'avons pas de licence VMware pour la SAÉ. La version gratuite d'ESXi, si elle est disponible, n'a pas vCenter : ni migration à chaud, ni HA, ni cluster. Elle ne permet donc pas de passer notre protocole de test commun.

**Florent ne teste donc pas vSphere.** Il en fait la **colonne de référence** du tableau comparatif, remplie à partir de sources écrites : documentation officielle, tarifs publics, retours de la mini-enquête.

## Règle absolue

Chaque cellule de la colonne vSphere porte l'une de ces trois mentions :
- `source : <URL>, consultée le <date>`
- `retour enquête : <contact, date>`
- `non vérifié` (à éviter, à compléter avant le rendu)

On écrit explicitement dans le rapport : **« vSphere n'a pas été testé, faute de licence »**. C'est ce qui rend la comparaison honnête face au CTO.

## À faire

1. **KAN-47** : demander au prof (a) si l'IUT dispose de licences ou d'une évaluation vSphere, (b) si un ESXi témoin limité (installation, VM, stockage, sans cluster) est utile. S'il dit non, on ne fait rien de plus ici.
2. Remplir `grille-comparaison.md` (coûts, support, fonctionnalités, pérennité). Aucun chiffre de mémoire.
3. Remplir `../stockage/comparatif-stockage.md` (KAN-51).
4. Tenir `ressources-esxi.md` : chaque lien avec la date de consultation et ce que tu en as retenu.
5. Fin de session : push, PR vers `main`, ligne dans `data/temps.csv`.

## Commits (exemples)

```
docs(vsphere): grille de référence vSphere [KAN-47]
docs(stockage): comparatif ZFS / Ceph / NFS-iSCSI [KAN-51]
```

Vérifie la clé exacte du ticket sur Jira avant chaque commit.

## Documentation officielle (éditeur)

Pour vérification :

- VMware vSphere, documentation officielle : https://docs.vmware.com/en/VMware-vSphere
- VMware vSphere, migration à chaud vMotion : https://docs.vmware.com/en/VMware-vSphere/8.0/vsphere-vm-administration/GUID-FE2B516E-7366-4978-B75C-64BF0AC676EB.html
- VMware vSphere, SR-IOV (réseau, limites vMotion) : https://docs.vmware.com/en/VMware-vSphere/8.0/vsphere-networking/GUID-E8E8D7B2-FE67-4B4F-921F-C3D6D7223869.html
