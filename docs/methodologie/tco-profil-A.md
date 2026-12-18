# TCO indicatif par solution (Profil A)

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)
> **Hypothèses de travail**, pas un devis. Profil A : 3 hôtes, 1 socket de 16 cœurs chacun (**48 cœurs**), environ 40 VM. Prix de liste ou tiers, **devises mélangées** (EUR et USD, ~1 EUR = 1,08 USD), hors taxes. Chaque chiffre renvoie à une source datée. À remplacer par des **devis revendeur** avant toute décision.

## Coût de licence / support sur 5 ans

| Solution | Modèle | Coût annuel | Sur 5 ans | Remarques |
|---|---|---|---|---|
| **vSphere (VVF)** | par cœur/an, 16 cœurs/CPU mini | 48 cœurs x ~135 USD ≈ **6 000 EUR/an** | **~30 000 EUR** | vSAN en sus ; plancher de **72 cœurs** contesté (si appliqué : ~9 000 EUR/an, soit ~45 000 EUR) |
| **Proxmox VE** | par socket/an (Standard) | 3 x 550 EUR = **1 650 EUR/an** (+ PBS dès 560 EUR) | **~8 250 EUR** (+ PBS) | utilisable **gratuitement** sans support |
| **XCP-ng (Vates VMS)** | forfait Essential (<= 3 hôtes) | **2 000 EUR/an** | **~10 000 EUR** | gratuit sans support ; XOSTOR +2 400 EUR/an |
| **Hyper-V (WS 2025 Datacenter)** | perpétuel, par 16 cœurs | 3 x ~6 771 USD ≈ **18 800 EUR (une fois)** + CAL | **~18 800 EUR** + CAL | licence Windows réutilisable ; Software Assurance et CAL en sus |

**Classement coût (5 ans, licence/support) :** Proxmox (~8 k) < XCP-ng (~10 k) < Hyper-V (~19 k, perpétuel) < vSphere (~30 à 45 k).

## Coûts ponctuels (F2) et compétence (F3)
Non chiffrés faute de données : **migration** (~40 VM x heures x taux horaire, extrapolé de P12), **formation**, et **écart de salaire** d'un profil admin. Les notes F2/F3 de `scores-solutions-detail.csv` sont des **hypothèses directionnelles** (voir `notation-justification.md`), à confirmer avec des offres d'emploi, des baromètres salariaux (APEC) et un relevé d'heures de migration.

## Sources (consultées le 2026-12-18)
- Proxmox VE, prix officiels par socket : https://proxmox.com/en/proxmox-virtual-environment/pricing
- Vates VMS (XCP-ng + Xen Orchestra), prix par hôte / forfait Essential : https://vates.tech/en/pricing-and-support
- VMware vSphere Foundation, tarif par cœur et minimum de cœurs (analystes) : https://atonementlicensing.com/blog/vmware-subscription-pricing-2026/ et https://redresscompliance.com/vvf-licensing-guide-2026
- Windows Server 2025 (MSRP Datacenter, par 16 cœurs) : https://www.microsoft.com/en-us/windows-server/pricing

> Rappel (méthode) : les calculateurs « éditeur vs VMware » (Vates, etc.) sont des documents **commerciaux**, cités comme tels. Broadcom ne publie pas de grille : les prix par cœur viennent de tiers. Le plancher de 72 cœurs était contesté fin 2026 (sources divergentes).

## Coûts ponctuels (F2) : modèle d'heures de migration

> Hypothèses explicites, à ajuster. Prix de liste et sources publiques, pas un devis.

**Taux horaire chargé.** Un administrateur système / virtualisation confirmé (3-7 ans) en France gagne environ **40 à 45 k€ brut/an** (médian ~41,5 k€) [sal1][sal2][sal3]. Le coût employeur (super-brut) ajoute les charges patronales (~42 %) [ch1][ch2], soit ~58 à 64 k€/an. Rapporté à ~1 600 h travaillées par an, et sachant qu'**une heure facturée coûte presque le double du brut horaire** une fois congés, charges et temps non productif inclus [ch3], on retient un taux de **≈ 40 €/h chargé**.

**Modèle d'heures (~40 VM).** Hypothèses : migration par VM (export, conversion, pilotes VirtIO, test, bascule) ~3 h × 40 = **120 h** ; construction de la plateforme cible (cluster, stockage, réseau) **40 h** ; requalification et test des sauvegardes **30 h** ; formation : Proxmox/XCP-ng ~5 j × 2 pers = **70 h**, Hyper-V ~2 j (équipe déjà Windows) = **28 h**.

| Solution | Heures | Coût ponctuel (≈ 40 €/h) | Note F2 |
|---|---|---|---|
| Proxmox | ~260 h | **~10 400 €** | 1 |
| XCP-ng | ~270 h | **~10 800 €** | 1 |
| Hyper-V | ~218 h | **~8 700 €** | 2 |
| vSphere (rester) | ~0 | **~0 €** | 5 |

Formule du barème : F2 = 5 − 4 × (coût / coût_max). La **fenêtre de fonctionnement en parallèle**, où la couverture de sauvegarde est la plus faible, ajoute un surcoût de licences temporaire non chiffré ici.

**Coût de compétence (F3).** Les salaires sont **comparables** entre les quatre solutions : le différenciateur n'est pas le salaire mais la **disponibilité des profils** (VMware et Windows très répandus, Proxmox en hausse, XCP-ng rare). D'où F3 élevé pour vSphere et Hyper-V, plus bas pour Proxmox et XCP-ng. À confirmer avec le volume d'offres d'emploi.

## Sources financières (consultées le 2026-12-18)
- [sal1] Salaire administrateur système par expérience (INSEE, DARES) : https://salerya.fr/metiers/tech/administrateur-systeme/
- [sal2] Administrateur système et réseau confirmé 35 à 48 k€ (médian 41,5 k€) : https://travail-industrie.com/simulateur-salaire/it-digital/administrateur-systeme-reseau/confirme
- [sal3] Revenu médian ~44 k€ brut/an : https://www.journaldunet.com/business/salaire/administrateur-systemes-et-reseaux/salaire-00032
- [ch1] Charges patronales ~40 à 45 % (60 k€ brut ≈ 72 k€ coût employeur) : https://www.deel.com/fr/blog/charges-sociales-salarie-france/
- [ch2] Super-brut = brut + charges patronales (~42 %) : https://payfit.com/fr/fiches-pratiques/comment-calculer-le-cout-dun-salarie/
- [ch3] Coût de revient horaire proche du double du brut horaire : https://www.legisocial.fr/simulateurs/cout-revient-salarie.html
