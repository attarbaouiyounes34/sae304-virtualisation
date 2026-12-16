# Captures Hyper-V

> **Réalisé par :** Maxime

Relevées le 15/12/2026 sur le banc Hyper-V (VM imbriquées sur le socle Proxmox). **Aucun mot de passe ni secret n'apparaît sur ces images** (les comptes et secrets sont gérés hors dépôt).

| Image | Ce qu'elle montre |
|---|---|
| `30-hyperv-cluster-HVCLU.png` | Le cluster de basculement `HVCLU` à 2 nœuds |
| `31-kuma-sondes.png` | Les sondes de supervision (Uptime-Kuma) |
| `hyperv-1-ecran-bleu-HYPERVISOR_ERROR.png` | Incident : écran bleu `HYPERVISOR_ERROR` (virtualisation imbriquée) |
| `hyperv-1-apres-redemarrage.png` | État de la VM après redémarrage |
| `hyperv-3-script-acces-execute.png` | Confirmation de l'accès par clé (SSH) pour piloter les VM Windows |
| `hyperv-2-session-verrouillee.png`, `hyperv-dc-session-verrouillee.png` | Sessions Windows verrouillées (preuve d'état) |

Détails et mesures : [`../../annexes/hyperv-journal-tests.md`](../../annexes/hyperv-journal-tests.md).

## Aperçu

Supervision des nœuds Hyper-V (Uptime-Kuma, 20 sondes dont 5 pour Hyper-V) :
![Sondes Uptime-Kuma](31-kuma-sondes.png)

Sessions Windows verrouillées (preuve d'état des nœuds et du contrôleur de domaine) :
![Session verrouillée (nœud)](hyperv-2-session-verrouillee.png)
![Session verrouillée (contrôleur de domaine)](hyperv-dc-session-verrouillee.png)
