# Proxmox VE : licences, écosystème et migration depuis vSphere

> Documentation de preuve **DOC** pour Proxmox VE. Brouillon v0.1 du 2026-12-13. Lu sur les pages officielles citées en bas (dates de lecture par source).
> **Aide IA** : première rédaction assistée par IA à partir de ces pages. Le titulaire relit chaque point sur la page officielle, corrige et **reformule avec ses mots** avant de s'en servir dans le rapport. Rien ici n'est un résultat de test : ce qui n'a pas été trouvé dans la documentation est écrit « non trouvé » ou « à vérifier », jamais deviné.

| Champ | Valeur |
|---|---|
| Titulaire de la solution | Florent |
| Notation croisée (qui note ce document) | Younes |
| Date / temps passé / technicien | 2026-12-13 / à compléter / Florent |
| Critères alimentés | F1, F2, G1, G2, G3, G4, T7 |
| Tests du protocole liés | P12 ; coût de migration (F2) |

## 1. Abonnements (F1)
Prix lus sur la page officielle, **par socket CPU occupé et par an, hors TVA, en euros** [S1] :

| Niveau | Prix | Support |
|---|---|---|
| Community | 120 € | pas de tickets (forum), dépôt Enterprise stable |
| Basic | 370 € | 3 tickets par an, première réponse sous 1 jour ouvré |
| Standard | 550 € | 10 tickets par an, réponse en 4 h, support 24/7 annoncé pour fin 2026 |
| Premium | 1 100 € | tickets illimités, réponse en 2 h, support 24/7 à partir du 2026-10-19 |

- Le délai garanti ne concerne que les demandes **critiques (Severity 1)**. Proxmox Datacenter Manager est cité comme inclus dans tous les niveaux sauf Community (non mentionné) [S1].
- **Calcul brut pour 3 hôtes à 1 socket :** Basic 3 × 370 = 1 110 €/an ; Standard 3 × 550 = 1 650 €/an ; Premium 3 × 1 100 = 3 300 €/an. Ce n'est **pas** le TCO : il manque formation, migration, sauvegarde, temps d'administration (voir `05-cadre-financier.md`).
- La page ne donne pas de date de publication. Prix à relire le jour du rendu.

## 2. Importer depuis vSphere (T7, F2)
Méthodes de la page « Migrate to Proxmox VE » [S2] :
1. **Assistant d'import ESXi** (PVE 8 et plus) : on ajoute un stockage de type ESXi avec les identifiants d'un compte admin, puis on importe. L'option « live-import » démarre la VM pendant l'import, mais la VM source reste éteinte : il y a donc **toujours une interruption**.
2. **OVF :** export avec `ovftool` puis `qm importovf`.
3. **Disque VMDK :** `qm disk import`, puis rattacher le disque.
4. « Attach & Move Disk » : démarrer la VM depuis un vmdk partagé puis déplacer le disque à chaud (arrêt réduit, ne jamais démarrer la VM des deux côtés).

**Limites citées :** ESXi 6.5 à 8.0 testées ; disques sur **vSAN** non importables ; disques chiffrés par politique de stockage non importables ; **vTPM** non migrable ; import via vCenter nettement plus lent que via l'ESXi ; VM avec snapshots plus lentes ; environ 4 disques simultanés au maximum ; pour Windows, pilotes **VirtIO** à installer avant de basculer le disque système. En live-import, un échec perd les données écrites depuis le début [S2].
→ Ces points servent le test **P12** et le coût F2 (nombre d'étapes manuelles à extrapoler à ~40 VM).

## 3. Ouverture et réversibilité (G1)
Formats de disque (qcow2, raw, vmdk) et export vers d'autres hyperviseurs : **non lus** dans ces pages. L'import accepte VMDK et OVF (cf. §2). **À vérifier** : commandes d'export de VM vers un format ouvert. Licence du code source : **non vérifié** ici.

## 4. Pérennité, écosystème, prévisibilité (G2, G3, G4)
- **Cycle de versions :** PVE 8 dépassée mais accessible, PVE 7 obsolète [S3] ; la page Roadmap montre une version 9.3 récente [S4]. Politique de support officielle des versions (durée) : **non trouvée** dans ces pages.
- **Écosystème :** Proxmox Backup Server et Datacenter Manager sont des produits de la même gamme [S1, S3]. Compatibilité avec des sauvegardes tierces (Veeam, etc.), intégrateurs en France, support en français : **non vérifiés** ici. À compléter avec la mini-enquête (KAN-25).
- **Prévisibilité tarifaire (G4) :** historique des changements de prix **non lu**. À sourcer avant de noter.
- **Santé de l'éditeur (G2) :** **non vérifié** dans ces pages ; ne rien affirmer sans source.

## 5. Ce que cette doc ne tranche pas
Coût réel d'un abonnement adapté à la production (niveau minimal conseillé), historique de prix, durée de support des versions, intégrateurs en France : **à sourcer** (ou ND).

## Sources
| # | Page officielle | Lue le |
|---|---|---|
| S1 | https://www.proxmox.com/en/products/proxmox-virtual-environment/pricing | 2026-12-13 |
| S2 | https://pve.proxmox.com/wiki/Migrate_to_Proxmox_VE | 2026-12-13 (copie du 2026-12-13) |
| S3 | https://pve.proxmox.com/wiki/Package_Repositories | 2026-12-13 (copie du 2026-10-27) |
| S4 | https://pve.proxmox.com/wiki/Roadmap | 2026-12-13 (copie du 2026-12-12) |

Les prix et les versions changent : à relire sur la page avant de les mettre dans le rapport. Les pages sont parfois lues dans une copie en cache ; la date indiquée est celle de la copie.
