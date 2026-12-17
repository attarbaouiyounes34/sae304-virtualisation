# Annexe : installation de Proxmox VE (nested)

> **Réalisé par :** Florent

| Champ | Valeur |
|---|---|
| Technicien | Florent (florentyoussef-crypto) |
| Date | 2026-12-09 |
| Temps passé | voir `data/temps.csv` |
| Tâche Jira | KAN-48 (P01 installation nested), épique KAN-32 |
| Solution et version | Proxmox VE **9.3** (hôtes imbriqués) sur socle Proxmox VE 9.2.2 |
| Environnement | VM nested `pve1` (ID 201) et `pve2` (ID 202) sur `host2`, cluster imbriqué `sae-nested` |
| Branche | `florent/esxi-stockage` |

> Modèle : `docs/annexes/_TEMPLATE.md`. Tout vient de manipulations réelles, avec preuve. Mesures détaillées dans `proxmox-nested-journal-tests.md`.

## Objectif

Installer deux hyperviseurs Proxmox VE à l'intérieur de VM du socle Proxmox (`host2`), pour comparer les fonctions de cluster, de stockage partagé et de migration sans mobiliser de serveur physique supplémentaire.

## Architecture / schéma

| Nom | Rôle | vCPU | RAM | Disque | VLAN | ID |
|---|---|---|---|---|---|---|
| pve1 | hôte Proxmox imbriqué (nœud 1) | host | - | ZFS local | 30 / 100 / 200 | 201 |
| pve2 | hôte Proxmox imbriqué (nœud 2) | host | - | ZFS local | 30 / 100 / 200 | 202 |
| nas-obs | NFS commun + arbitre QDevice | - | - | - | 30 | 400 |

## Prérequis

- Virtualisation imbriquée active sur le socle (`cat /sys/module/kvm_amd/parameters/nested` = `1`).
- Type de processeur de la VM réglé sur `host`.
- ISO Proxmox VE 9.3 téléversée sur le socle, **empreinte vérifiée** avant installation.
- Trois réseaux prévus : VLAN 30 gestion, VLAN 100 cluster/migration, VLAN 200 stockage.

Vérification du socle (virtualisation imbriquée active, adresses libres) :
![](../images/proxmox-nested/P01-04-verif-host2.png)
![](../images/proxmox-nested/P01-05-nested-actif-ip-libres.png)

## Manipulations

### 1. Vérifier l'empreinte de l'ISO
- **Commande :**
  ```bash
  sha256sum proxmox-ve_9.3.iso   # comparer à l'empreinte officielle
  ```
- **Pourquoi :** s'assurer que le média n'est pas corrompu avant d'installer.
- **Preuve :**
![](../images/proxmox-nested/P01-01-somme-controle.png)
![](../images/proxmox-nested/P01-06-iso-telechargee.png)

### 2. Créer la VM hôte et installer Proxmox
- **Action :** créer la VM (CPU `host`, disque ZFS, carte sur le pont VLAN-aware), démarrer sur l'ISO, installer Proxmox VE 9.3.
- **Résultat obtenu :** `pveversion` confirme la version 9.3.
- **Preuves (création, carte réseau, installeur, écran final, version) :**
![](../images/proxmox-nested/P01-07-creation-vm-nested.png)
![](../images/proxmox-nested/P01-08-carte-reseau-vlan30.png)
![](../images/proxmox-nested/P01-09-installeur-reseau.png)
![](../images/proxmox-nested/P01-10-installeur-resume.png)
![](../images/proxmox-nested/P01-11-installation-reussie.png)
![](../images/proxmox-nested/P01-02-ecran-final.png)
![](../images/proxmox-nested/P01-03-version.png)

### 3. Corriger l'ordre de démarrage
- **Commande :**
  ```bash
  qm set <id> --boot order='scsi0;ide2'
  ```
- **Pourquoi :** la case « Automatically reboot » laissée cochée faisait redémarrer la VM **sur l'ISO** ; on force le disque en premier.
- **Preuve :**
![](../images/proxmox-nested/P01-12-ordre-demarrage.png)

### 4. Première connexion et test réseau
- **Action :** se connecter au nœud, vérifier l'accès réseau (ping de la passerelle).
- **Preuve :**
![](../images/proxmox-nested/P01-13-connexion-ping-passerelle.png)

## Configuration du banc

Mise en place des réseaux (VLAN 30 gestion, réseaux internes des nœuds, passerelle `.253`) et des points de retour (snapshots) :

![](../images/proxmox-nested/CFG-01-host2-vlan30-echec.png)
![](../images/proxmox-nested/CFG-02-host2-vlan30-ok.png)
![](../images/proxmox-nested/CFG-03-pve1-reseaux-internes.png)
![](../images/proxmox-nested/CFG-04-pve2-ping-vlan100-200.png)
![](../images/proxmox-nested/CFG-06-passerelle-253.png)
![](../images/proxmox-nested/CFG-05-snapshots.png)

## Vérifications

| # | Test | Attendu | Résultat |
|---|---|---|---|
| V1 | `pveversion` | 9.3 | OK |
| V2 | accès à l'interface web des deux nœuds | ouverte sur le VLAN 30 | OK |
| V3 | les deux nœuds forment le cluster `sae-nested` | 2 nœuds `online` | OK (voir P04) |

## Résultat et preuves

Deux hôtes Proxmox imbriqués opérationnels, réunis dans le cluster `sae-nested`, prêts pour les tests de stockage et de migration. Preuves détaillées par test dans `proxmox-nested-journal-tests.md`.

## Problèmes rencontrés et solutions

| # | Symptôme | Cause trouvée | Résolution | Temps perdu |
|---|---|---|---|---|
| 1 | Mot de passe root refusé après installation | Touche morte `^` mal interprétée dans la console noVNC | Réinstallation, puis travail en SSH depuis host2 | ~20 min |
| 2 | La VM redémarre sur l'ISO | Case « Automatically reboot » laissée cochée | `qm set <id> --boot order='scsi0;ide2'` | ~10 min |

![](../images/proxmox-nested/INC-01-console-login-refuse.png)

## Durée réelle

| Phase | Durée active | Durée d'attente |
|---|---|---|
| Installation des deux nœuds | voir `data/temps.csv` | téléchargements |

## Ce qu'on referait différemment

Travailler en SSH dès le départ (la console noVNC a faussé le mot de passe root) et décocher « Automatically reboot » avant la première installation.

## Jugement

Facilité d'installation (critère E1) : **4/5** - installation rapide et classique, deux pièges mineurs (console noVNC, ordre de démarrage). Note validée par (relecteur, date) :

## Signature

Florent, 2026-12-09, temps dans `data/temps.csv`.

## Documentation officielle (éditeur)

Pour vérification :

- Proxmox VE, guide d'administration : https://pve.proxmox.com/pve-docs/pve-admin-guide.html
- Proxmox VE, gestionnaire de cluster (pvecm, quorum) : https://pve.proxmox.com/wiki/Cluster_Manager
- Proxmox VE, PCI(e) passthrough et SR-IOV : https://pve.proxmox.com/wiki/PCI(e)_Passthrough
