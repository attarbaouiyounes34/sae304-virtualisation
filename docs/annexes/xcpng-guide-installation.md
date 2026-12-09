# Annexe : installation de XCP-ng (modèle à compléter)

| Champ | Valeur |
|---|---|
| Technicien | Younes (attarbaouiyounes34) |
| Date | AAAA-MM-JJ (une date par séance) |
| Temps passé | à compléter (détail dans `data/temps.csv`) |
| Tâche Jira | KAN-39, KAN-40, KAN-41, KAN-42, KAN-43, KAN-44, KAN-45, KAN-46 (épique KAN-31) |
| Solution et version | XCP-ng 8.3 LTS + Xen Orchestra : version exacte à relever |
| Environnement | VM nested dans Proxmox (host2), plage d'ID 200-299 ; VM XCP-ng : VMID 200, CPU `host`, VLAN 20, pare-feu de la carte décoché (à confirmer par vos relevés réels) |
| Aide IA | à compléter : oui/non, pour quoi |
| Branche | `younes/xcpng` |

> Modèle : `docs/annexes/_TEMPLATE.md`. Tout ce qui est écrit ici doit venir de vos manipulations réelles, avec preuve. Ne rien inventer.

## Objectif
*À écrire avec vos mots, en deux phrases.*

## Architecture / schéma
*Schéma dans `docs/schemas/`, lien ici.*
| Nom | Rôle | vCPU | RAM | Disque | VLAN | ID |
|---|---|---|---|---|---|---|
| | | | | | | |

## Prérequis
- ISO XCP-ng 8.3 LTS et somme de contrôle vérifiée (confirmer la version et la date de sortie sur le site officiel).
- Si l'installateur ne détecte pas la carte virtio : essayer le modèle `e1000` (piste du récap, à confirmer).
- Prévoir un second hôte XCP-ng pour pool, migration, réplication, HA ; l'HA exige un stockage partagé pour le heartbeat (à vérifier dans la doc de votre version).
- Xen Orchestra (sources ou appliance) pour gestion, sauvegarde et réplication : noter la variante utilisée et ses limites.
- Outil de migration depuis VMware : voir P12 et la documentation de Xen Orchestra (à citer avec la date).

## Manipulations
### 1. *Titre de l'étape*
- **Commande / action :**
  ```
  à compléter
  ```
- **Pourquoi :** *une phrase*
- **Résultat attendu / obtenu :**
- **Preuve :** `docs/images/xcpng/01-description.png`

## Vérifications

## Résultat et preuves

## Problèmes rencontrés et solutions
| # | Symptôme | Cause trouvée | Résolution | Temps perdu |
|---|---|---|---|---|

## Durée réelle
| Phase | Durée active | Durée d'attente |
|---|---|---|

## Ce qu'on referait différemment

## Jugement
Facilité d'installation (critère E1) : note proposée /5 et justification en une ligne. Note validée par (relecteur, date) :

## Signature
Younes, date, temps passé en heures.
