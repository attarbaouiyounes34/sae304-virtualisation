# Annexe : socle Proxmox bare metal (modèle à compléter)

> **Réalisé par :** Florent

| Champ | Valeur |
|---|---|
| Technicien | Maxime (zombiexcool) |
| Date / temps passé | AAAA-MM-JJ ; à compléter (détail dans `data/temps.csv`, y compris le temps déjà passé) |
| Tâche Jira | KAN-12, KAN-13, KAN-14, KAN-15 (épique KAN-3) |
| Solution et version | Proxmox VE (version relevée sur `g8cluster` : à confirmer par capture) |
| Environnement | 2 serveurs Dell, cluster Corosync à 2 nœuds |
| Branche | `maxime/hyperv` |

> Le dépôt contient déjà des notes brutes (`docs/Proxmox.md`) et le Jira marque KAN-12 à KAN-15 « Terminé » : cette annexe doit **transformer ce travail en preuves signées** (captures, sorties de commande, date, temps réel). Reformuler avec ses mots : chacun doit pouvoir expliquer et refaire ces commandes.

## À documenter (liste de contrôle, à confirmer par vos preuves)
- [ ] Constitution du cluster et état réel du quorum ; **QDevice : installé ou non ?** (KAN-13 est marqué Terminé ; le relevé du 8-9 décembre indiquait « non installé »)
- [ ] Nested : réglage du module KVM et exposition du CPU aux VM
- [ ] Réseau : bridge VLAN-aware, VLAN d'administration et de projets
- [ ] Routeur NAT (conteneur) et ses limites (point unique de défaillance)
- [ ] Stockage : pool ZFS au même nom sur les deux hôtes, réplication, stockage partagé NFS/iSCSI, conséquence du RAID matériel
- [ ] HA et migration à chaud (KAN-15) : méthode, mesures
- [ ] SR-IOV : état par hôte, limites
- [ ] Supervision : outils en place, absence de notification d'alerte
- [ ] Points de vigilance de sécurité à signaler dans « Limites » (sans toucher aux équipements réseau de la salle)

## Sections
Reprendre les sections de `docs/annexes/_TEMPLATE.md` : Objectif, Architecture / schéma, Prérequis, Manipulations (commande **et** pourquoi), Vérifications, Résultat et preuves, Problèmes rencontrés et solutions, Durée réelle, Ce qu'on referait, Jugement, Signature.
