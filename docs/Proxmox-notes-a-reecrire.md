# Cluster Proxmox g8cluster : notes de mise en place (à réécrire avec vos mots)

> Ce fichier est un **plan à remplir**, pas un texte fini. Il remplace `docs/Proxmox.md`, qui contenait du texte collé d'un assistant (« Édite le fichier », « Colle cette ligne », « MonCluster »). Remplissez chaque encadré avec ce que vous avez **réellement tapé et vu**. Si une étape n'a pas été faite, écrivez « non fait ». Si l'IA a aidé, dites pour quoi.

- Date(s) :
- Technicien(s) :
- Temps passé :
- Aide IA : oui / non. Pour quoi :

## 1. Départ
Deux serveurs Dell, `host1` (10.202.96.5) et `host2` (10.202.96.6), Proxmox VE installé en bare metal. Version installée (`pveversion`) :

## 2. Création du cluster
Commandes réellement lancées sur chaque nœud (`pvecm create`, `pvecm add`...) et pourquoi :

Capture de `pvecm status` : `docs/images/proxmox/...`

## 3. Le quorum à 2 nœuds
Pourquoi deux nœuds seuls ne suffisent pas (si l'un tombe, l'autre perd la majorité) :

Ce qu'on a constaté (le relevé du 8-9 décembre parlait d'un `host3` ajouté à la main dans `corosync.conf`, corrigé) :

## 4. QDevice
Machine qui héberge l'arbitre (le Raspberry Pi ? à confirmer) et son adresse :

Installé : oui / non. Résultat de `pvecm status` (ligne `Qdevice`) :

> **Sécurité.** Si vous avez mis `PermitRootLogin yes` sur cette machine pour faire fonctionner `pvecm qdevice setup`, écrivez-le ici avec la raison, puis remettez `prohibit-password` une fois l'installation finie. À reporter dans la section « Limites » du rapport.

## 5. Stockage ZFS et réplication
Pool `tank` sur les deux hôtes. Réplication configurée : oui / non. Si oui : job, fréquence, résultat. (Ce n'est **pas** un « load balancer », ne pas les confondre.)

## 6. Ce qui n'a pas marché
Erreurs rencontrées, sortie du log, correction :

## 7. Ce que je sais expliquer sans notes
Trois phrases sur Corosync, le quorum et la réplication ZFS, écrites seul :
