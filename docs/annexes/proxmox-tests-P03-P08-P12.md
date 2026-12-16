# Tests P03, P08 et P12 (Proxmox)

> **Réalisé par :** Florent

> Relevé du 16/12/2026, 08:20 à 09:45. Tous les chiffres viennent de commandes lancées sur le cluster (durées mesurées côté serveur). Machines de test : conteneurs et VM numérotés 390 à 395 (plage 300-399), **tous supprimés à la fin**.
> **P02 n'est pas fait** : les 5 tâches chronométrées ne sont pas définies dans ce que j'ai (voir « Reste à faire »).

## Synthèse

| Fiche | Résultat | Chiffre clé |
|---|---|---|
| **P03** VLAN, trunk, isolation | **Réussi, avec une réserve** | trunk prouvé par capture des trames 802.1Q ; VLAN 20/30/10 isolés entre eux ; **mais le VLAN 20 atteint le réseau de la salle (Proxmox, PBS)** |
| **P08** sauvegarde et restauration complète | **Réussi vers PBS et vers le stockage local** (après avoir libéré PBS, qui était plein) | CT : perte totale à service rétabli en **52 s** depuis PBS (19 s depuis le local) ; VM : 47 s depuis PBS ; empreintes SHA-256 identiques |
| **P12** import OVF | **Réussi avec un OVF synthétique** | `qm importovf` : 2,0 s pour un disque de 1 Gio ; la carte réseau n'est pas importée |

---

## P03 : VLAN, trunk, isolation

**Montage.** CT 390 (VLAN 20, `192.168.20.50`, host1), CT 391 (VLAN 20, `192.168.20.51`, host2), CT 392 (VLAN 30, `192.168.30.50`, host1). Debian 13, 256 Mo, sur `vmbr1`. Création : 4,4 à 4,5 s chacun ; démarrage : 2,5 s.

**1. Étiquetage sur les ponts** (`bridge vlan show`) : `veth390i0` en VLAN 20, `veth392i0` en VLAN 30, `veth391i0` (host2) en VLAN 20.

**2. Trunk entre les deux hôtes** (CT 390 sur host1 vers CT 391 sur host2, donc host1 → Cisco → host2). Capture sur `bond0` de host1 pendant le ping :

```
08:21:08.190454 bc:24:11:b1:c3:a4 > bc:24:11:ca:b4:b1, ethertype 802.1Q (0x8100), length 102: vlan 20, p 0, ethertype IPv4, 192.168.20.50 > 1...
08:21:08.190649 bc:24:11:ca:b4:b1 > bc:24:11:b1:c3:a4, ethertype 802.1Q (0x8100), length 102: vlan 20, p 0, ethertype IPv4, 192.168.20.51 > 1...
4 packets transmitted, 4 received, 0% packet loss    rtt min/avg/max = 0.225/0.292/0.467 ms
```

Les trames portent bien l'étiquette 802.1Q VLAN 20 sur l'agrégat : le trunk laisse passer le VLAN 20 de bout en bout. Pour comparaison : deux machines du même hôte, 0,055 ms ; passerelle atteinte à travers le trunk, 0,34 ms.

**3. Passerelle, Internet, DNS depuis le VLAN 20**

| Test | Résultat |
|---|---|
| ping `192.168.20.253` (routeur) | 0 % de perte |
| ping `8.8.8.8` (via NAT) | 0 % de perte, 14,6 ms |
| `getent hosts proxmox1.cloud.fr` (DNS `10.202.96.3`) | `10.202.96.4` |

**4. Isolation (ce qui doit être bloqué)**

| Test | Attendu | Résultat |
|---|---|---|
| VLAN 20 → VLAN 30 (`192.168.30.50`) | bloqué | 100 % de perte |
| VLAN 20 → VLAN 10 (`192.168.10.10`, Kuma) | bloqué | 100 % de perte |
| VLAN 30 → VLAN 20 | bloqué | 100 % de perte |
| **Isolation de niveau 2** : une adresse du VLAN 20 donnée à un CT du VLAN 30, ping vers `192.168.20.50` | bloqué | 100 % de perte (les deux CT ne partagent aucun segment) |
| VLAN 10 (admin) → VLAN 20 et VLAN 30 | autorisé | 0 % de perte |

**5. Migration à froid du CT 390 vers host2** (`pct migrate 390 host2 --restart`) : 9,2 s (8 s selon le journal Proxmox). Après migration : CT 391 joignable (même hôte), passerelle joignable à travers le trunk, VLAN 30 toujours bloqué.

**(!) Réserve constatée : l'isolation ne protège pas le réseau de la salle.** Depuis le CT du VLAN 20 :

```
connexion TCP vers 10.202.96.5:8006  → OUVERT   (interface web Proxmox de host1)
connexion TCP vers 10.202.96.5:22    → OUVERT   (SSH de host1)
connexion TCP vers 10.202.96.9:8007  → OUVERT   (interface PBS)
```

Cause : dans le routeur, la règle `iifname { "lan", "lan20", "lan30", "lan40", "lan50" } oifname "wan" accept` autorise **toute destination** côté `wan`, y compris `10.202.0.0/16`. Les VLAN 20 à 50 sont isolés entre eux et du VLAN 10, mais ne sont pas limités à Internet. **Aucune modification faite** ; correctif possible : ajouter avant cette règle un blocage de `10.202.0.0/16` pour les VLAN 20 à 50, avec une exception pour le DNS `10.202.96.3` (à décider).

---

