# Captures Proxmox VE nested

> **Réalisé par :** Florent

Relevées du 09/12 au 15/12/2026 par Florent. Captures d'écran et sorties de commandes mises en image. **Aucun mot de passe ni secret n'apparaît.** (P10-01 et P12 : pas de capture.)

| Groupe | Contenu |
|---|---|
| `CFG-*` | Configuration du banc (VLAN 30, réseaux internes, snapshots, passerelle) |
| `INC-*` | Incidents (console login refusé, DNS bloqué/rétabli, dimensionnement VM 201) |
| `P01-*` | Installation (somme de contrôle, installeur, version, ordre de démarrage, ping) |
| `P02-*` | VM-L, VM-W et 5 tâches chronométrées |
| `P03-*` | Réseau / VLAN (config, ping OK/isolé, trunk) |
| `P04-*` | Cluster + QDevice (état, quorum, création) |
| `P05-*` | Stockage partagé + réplication ZFS |
| `P06-*` | Migration à chaud (avec/sans stockage partagé, essais) |
| `P08-*` | Sauvegarde / restauration (empreintes avant/après) |
| `P10-*` | Panne d'un nœud + HA (ping coupure, journal HA, VM redémarrée) |

Preuves référencées dans [`../../annexes/proxmox-nested-journal-tests.md`](../../annexes/proxmox-nested-journal-tests.md) et [`../../../data/resultats-tests.csv`](../../../data/resultats-tests.csv).
