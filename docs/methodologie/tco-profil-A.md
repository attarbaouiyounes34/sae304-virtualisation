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
