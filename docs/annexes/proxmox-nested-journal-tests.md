# Journal de tests : Proxmox VE (nested)

> Un bloc par test (`docs/methodologie/03-protocole-test.md`). Technicien : **Florent** (florentyoussef-crypto). Branche : `florent/esxi-stockage`. Ticket parapluie : KAN-50 (à re-scoper en Proxmox nested).
> **Sélection v0.3 (2026-12-13)** : seuls les 9 tests M sont à faire (P01, P02, P03, P04, P05, P06, P08, P10, P12). Les autres fiches sont optionnelles : ne les remplir que si le temps le permet, sinon laisser « retiré » (le critère passe en preuve DOC).
> Mesures chiffrées aussi dans `data/resultats-tests.csv`. **Pas de secret** dans les sorties collées. Test non fait = « non réalisé » (le critère passe en ND), jamais une valeur inventée.

## Suivi

| Test | Intitulé | Critère | Prio | Nested | Jira | Statut | Date | Durée (h) |
|---|---|---|---|---|---|---|---|---|
| P01 | Installation de l'hyperviseur | E1 | M | ✓ | à créer | à faire | | |
| P02 | Création de VM-L et VM-W + 5 tâches courantes chronométrées | E2 | M | ✓ | à créer | à faire | | |
| P03 | Réseau : VLAN, trunk, isolation | T6 | M | ⚠ | à créer | à faire | | |
| P04 | Cluster/pool de 2 hôtes | T3, T1 | M | ✓ | à créer | à faire | | |
| P05 | Stockage partagé + option répliquée/hyperconvergée | T3 | M | ✓ fonctions / ✗ performances | KAN-51 | à faire | | |
| P06 | Migration à chaud (avec et sans stockage partagé) | T2 | M | ⚠ | à créer | à faire | | |
| P07 | Snapshots | T5 | S | ✓ | à créer | retiré (optionnel) | | |
| P08 | Sauvegarde et restauration complète | T5 | M | ✓ fonctions / ✗ débits | à créer | à faire | | |
| P09 | Réplication asynchrone et RPO réel | T4 | S | ✓ | à créer | retiré (optionnel) | | |
| P10 | Panne simulée d'un hôte + HA | T1 | M | ⚠ | à créer | à faire | | |
| P11 | PRA : reprise sur « site de repli » simulé | T4 | S | ⚠ | à créer | retiré (optionnel) | | |
| P12 | Import d'une VM depuis vSphere/OVF | T7, F2 | M | ✓ | à créer | à faire | | |
| P13 | Export et import croisé vers une autre solution | G1 | S | ✓ | à créer | retiré (optionnel) | | |
| P14 | Sécurité : 2FA, RBAC, audit, chiffrement, ports exposés | S1 à S3 | S | ✓ | à créer | retiré (optionnel) | | |
| P15 | Supervision et alertes | E3 | C | ✓ | à créer | retiré (optionnel) | | |
| P16 | API / automatisation | E4 | C | ✓ | à créer | retiré (optionnel) | | |
| P17 | Mise à jour d'un hôte sans arrêt des VM | E5 | S | ✓ | à créer | retiré (optionnel) | | |
| P18 | Indicateurs de performance (non classant) | aucun | C | ✗ en valeur absolue | à créer | retiré (optionnel) | | |

---

### P01 : Installation de l'hyperviseur
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | E1 |
| Version / environnement | à compléter |
| Priorité | M ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P01-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P02 : Création de VM-L et VM-W + 5 tâches courantes chronométrées
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | E2 |
| Version / environnement | à compléter |
| Priorité | M ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P02-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P03 : Réseau : VLAN, trunk, isolation
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | T6 |
| Version / environnement | à compléter |
| Priorité | M ; Nested : ⚠ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P03-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P04 : Cluster/pool de 2 hôtes
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | T3, T1 |
| Version / environnement | à compléter |
| Priorité | M ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P04-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P05 : Stockage partagé + option répliquée/hyperconvergée
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | KAN-51 |
| Critère alimenté | T3 |
| Version / environnement | à compléter |
| Priorité | M ; Nested : ✓ fonctions / ✗ performances |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P05-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P06 : Migration à chaud (avec et sans stockage partagé)
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | T2 |
| Version / environnement | à compléter |
| Priorité | M ; Nested : ⚠ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P06-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P07 : Snapshots
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | T5 |
| Version / environnement | à compléter |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P07-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P08 : Sauvegarde et restauration complète
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | T5 |
| Version / environnement | à compléter |
| Priorité | M ; Nested : ✓ fonctions / ✗ débits |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P08-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P09 : Réplication asynchrone et RPO réel
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | T4 |
| Version / environnement | à compléter |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P09-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P10 : Panne simulée d'un hôte + HA
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | T1 |
| Version / environnement | à compléter |
| Priorité | M ; Nested : ⚠ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P10-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P11 : PRA : reprise sur « site de repli » simulé
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | T4 |
| Version / environnement | à compléter |
| Priorité | S ; Nested : ⚠ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P11-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P12 : Import d'une VM depuis vSphere/OVF
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | T7, F2 |
| Version / environnement | à compléter |
| Priorité | M ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P12-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P13 : Export et import croisé vers une autre solution
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | G1 |
| Version / environnement | à compléter |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P13-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P14 : Sécurité : 2FA, RBAC, audit, chiffrement, ports exposés
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | S1 à S3 |
| Version / environnement | à compléter |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P14-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P15 : Supervision et alertes
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | E3 |
| Version / environnement | à compléter |
| Priorité | C ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P15-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P16 : API / automatisation
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | E4 |
| Version / environnement | à compléter |
| Priorité | C ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P16-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P17 : Mise à jour d'un hôte sans arrêt des VM
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | E5 |
| Version / environnement | à compléter |
| Priorité | S ; Nested : ✓ |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P17-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom

### P18 : Indicateurs de performance (non classant)
| Champ | Valeur |
|---|---|
| Technicien / date / durée | Florent / AAAA-MM-JJ / à compléter |
| Tâche Jira | à créer |
| Critère alimenté | aucun |
| Version / environnement | à compléter |
| Priorité | C ; Nested : ✗ en valeur absolue |

**Préparation :**
**Action / commande (avec le pourquoi) :**
```
à compléter
```
**Résultat attendu :** voir le protocole.
**Résultat obtenu :**
**Mesures :** essai 1 / essai 2 / essai 3 ; médiane
**Preuves :** `docs/images/proxmox-nested/P18-01-description.png`
**Écart avec le protocole / réserves (nested) :**
**Problèmes et résolution :**
**Note proposée (critère) :** à compléter (ou ND) ; **relecteur :** nom
