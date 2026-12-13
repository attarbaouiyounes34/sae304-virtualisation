# XCP-ng : licences, écosystème et migration depuis vSphere

> Documentation de preuve **DOC** pour XCP-ng. Brouillon v0.1 du 2026-12-13. Lu sur les pages officielles citées en bas (dates de lecture par source).
> **Aide IA** : première rédaction assistée par IA à partir de ces pages. Le titulaire relit chaque point sur la page officielle, corrige et **reformule avec ses mots** avant de s'en servir dans le rapport. Rien ici n'est un résultat de test : ce qui n'a pas été trouvé dans la documentation est écrit « non trouvé » ou « à vérifier », jamais deviné.

| Champ | Valeur |
|---|---|
| Titulaire de la solution | Younes |
| Notation croisée (qui note ce document) | Maxime |
| Date / temps passé / technicien | 2026-12-13 / à compléter / Younes |
| Critères alimentés | F1, F2, G1, G2, G3, G4, T7 |
| Tests du protocole liés | P12 ; coût de migration (F2) |

## 1. Offres commerciales Vates (F1)
Prix lus sur la page officielle de Vates [S1]. **Attention : la devise est ambiguë sur la page** (elle mélange « $ » et « € ») : **à confirmer avec Vates ou un revendeur** avant tout calcul. Les montants sont **par an** :

| Offre | Prix | Hôtes | Support |
|---|---|---|---|
| ESSENTIAL | 2 000 | 3 maximum | 6 tickets/an, jours ouvrés, réponse 24 h (Sev. 1) |
| ESSENTIAL+ | 4 000 | 3 maximum | tickets illimités, toutes fonctionnalités |
| PRO | 1 000 par hôte | 3 minimum (64 par pool) | tickets illimités, jours ouvrés |
| ENTERPRISE | 1 800 par hôte | 4 minimum | 24/7, réponse 1 h, aide à l'installation |

- **Stockage XOSTOR (module à part)** : ESSENTIAL 2 400 ; PRO 800 par hôte ; ENTERPRISE 1 200 par hôte ; minimum 3 hôtes [S1].
- **Remises** : 3 ans jusqu'à -10 %, 5 ans jusqu'à -15 % [S1]. Cela intéresse directement notre TCO sur 3 et 5 ans.
- Le tableau de comparaison des fonctions (sauvegarde, XO Proxy) n'était pas lisible : **non trouvé**, à vérifier. La page ne donne pas de date.
- **Calcul brut pour 3 hôtes :** ESSENTIAL 2 000 ; PRO 3 × 1 000 = 3 000 ; ENTERPRISE impossible (4 hôtes minimum). Sans XOSTOR. Ce n'est **pas** le TCO.
- La doc indique que Xen Orchestra peut aussi être **compilé soi-même depuis GitHub** au lieu d'acheter l'appliance XOA [S4] ; elle ne précise pas quelles fonctions exigent XOA ou une souscription. **Licence du code et statut open source : non vérifiés ici.**

## 2. Importer depuis vSphere (T7, F2)
Méthodes de la doc XCP-ng [S2] :
1. **XO V2V (recommandée, « warm »)** : menu Import > From VMware dans XO avec les identifiants vCenter/ESXi. Un snapshot initial est transféré VM en marche, puis la VM est arrêtée et seuls les blocs modifiés sont envoyés : **interruption courte**.
2. **OVA/OVF** : VM éteinte, stockage intermédiaire nécessaire, adapté à peu de VM.
3. **Export VMDK** puis import de disque (ou conversion `qemu-img` en VHD) ; lent avec des snapshots.
4. CloneZilla (arrêt nécessaire).

**Prérequis :** désinstaller les VMware Tools, retirer les ISO montées, avoir au moins un snapshot pour la migration « warm ». **Windows :** noter les adresses MAC et les réutiliser pour éviter la réactivation, installer les Xen guest tools après le premier démarrage.
**Limites :** disques bruts (raw) non supportés ; ESXi 6.x non supporté par les versions récentes de XO ; disques de plus de 2040 GiB : QCOW2 requis ; BIOS/UEFI non détecté avec l'import OVA ; tâches XAPI limitées à 24 h par défaut [S2].
→ Alimente **P12** et le coût F2.

## 3. Ouverture et réversibilité (G1)
Formats : VHD et QCOW2 (cf. fiche 01), import VMDK/OVA possible. **Export** vers d'autres hyperviseurs : **non lu** ici. Pas de verrou apparent sur les formats d'après les pages lues, mais **à vérifier** avant de noter G1.

## 4. Pérennité, écosystème, prévisibilité (G2, G3, G4)
- **Cycle de versions (G2) :** 8.3 LTS jusqu'au 2028-11-30, 9.0 annoncée [S3]. Santé de l'éditeur Vates, gouvernance : **non vérifié** dans ces pages.
- **Écosystème (G3) :** Xen Orchestra, XOSTOR, XO Proxy ; sauvegardes tierces (Veeam, etc.) et intégrateurs en France : **non vérifiés**. À compléter avec la mini-enquête (KAN-25).
- **Prévisibilité tarifaire (G4) :** historique des offres **non lu**. À sourcer.

## 5. Ce que cette doc ne tranche pas
Devise des prix Vates, fonctions incluses par offre, licence du code, historique de prix, intégrateurs : **à confirmer ou ND**.

## Sources
| # | Page officielle | Lue le |
|---|---|---|
| S1 | https://vates.tech/en/pricing-and-support/ | 2026-12-13 (copie du 2026-12-13) |
| S2 | https://docs.xcp-ng.org/installation/migrate-to-xcp-ng/ | 2026-12-13 |
| S3 | https://docs.xcp-ng.org/releases/ | 2026-12-13 |
| S4 | https://docs.xcp-ng.org/management/backup/ | 2026-12-13 (XOA ou sources) |

Les prix et les versions changent : à relire sur la page avant de les mettre dans le rapport. Les pages sont parfois lues dans une copie en cache ; la date indiquée est celle de la copie.
