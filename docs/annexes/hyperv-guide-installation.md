# Annexe : installation de Hyper-V (modèle à compléter)

| Champ | Valeur |
|---|---|
| Technicien | Maxime (zombiexcool) |
| Date | AAAA-MM-JJ (une date par séance) |
| Temps passé | à compléter (détail dans `data/temps.csv`) |
| Tâche Jira | KAN-17, KAN-18, KAN-19, KAN-20, KAN-21, KAN-37, KAN-38 (épique KAN-4) |
| Solution et version | Hyper-V sur Windows Server (édition et version à relever) : version exacte à relever |
| Environnement | VM nested dans Proxmox, plage d'ID 300-399 ; **Windows Server** (pas Windows 11) ; CPU `host` (à confirmer par vos relevés réels) |
| Aide IA | à compléter : oui/non, pour quoi |
| Branche | `maxime/hyperv` |

> Modèle : `docs/annexes/_TEMPLATE.md`. Tout ce qui est écrit ici doit venir de vos manipulations réelles, avec preuve. Ne rien inventer.

## Objectif
*À écrire avec vos mots, en deux phrases.*

## Architecture / schéma
*Schéma dans `docs/schemas/`, lien ici.*
| Nom | Rôle | vCPU | RAM | Disque | VLAN | ID |
|---|---|---|---|---|---|---|
| | | | | | | |

## Prérequis
- Windows Server : noter l'édition et la version (évaluation ou licence fournie par le responsable d'après l'énoncé de la SAÉ).
- Rôles : Hyper-V et Clustering de basculement (à vérifier : DNS, domaine Active Directory ou groupe de travail, témoin de quorum).
- Outil de gestion : Windows Admin Center ou autre ; noter ce qu'il faut pour atteindre l'équivalent d'un vCenter.
- Virtualisation imbriquée : vérifier que la VM Proxmox expose les extensions de virtualisation (CPU `host`) et noter les réglages nécessaires.
- Outil de migration depuis VMware : extension de conversion de Windows Admin Center (en préversion à la date de consultation 2026-12-09) ou conversion manuelle de disque.
- Licences : tenir la liste de ce qui est réellement requis (édition de l'hôte, CAL pour les accès aux invités) : elle alimente le TCO.

## Manipulations
### 1. *Titre de l'étape*
- **Commande / action :**
  ```
  à compléter
  ```
- **Pourquoi :** *une phrase*
- **Résultat attendu / obtenu :**
- **Preuve :** `docs/images/hyperv/01-description.png`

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
Maxime, date, temps passé en heures.
