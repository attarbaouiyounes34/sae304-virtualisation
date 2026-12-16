# 05. Cadre financier : méthode de TCO pour le Profil A

> **Réalisé par :** Younes et Florent

> Brouillon v0.2, 2026-12-09. **Ce document fixe la méthode et les hypothèses à écrire. Les chiffres de la section 6 sont une illustration partielle (licences seulement) construite sur des sources à vérifier ; ils ne sont pas un résultat.** Les prix changent : chaque valeur citée dans le rapport doit avoir sa source et sa date de consultation.

> Ticket Jira concerné : KAN-23 (analyse financière). Le ticket prévoit 3 ans ; ce cadre calcule **3 et 5 ans**.

## 1. Périmètre du Profil A (hypothèses de la fiche, à justifier dans le rapport)
3 hôtes, 1 socket, 16 cœurs, 128 Go chacun ; ~40 VM (~85 vCPU, ~190 Gio RAM, ~10 Tio utiles) ; ERP + base SQL, Active Directory x2, fichiers, bureau d'études, supervision, VM Linux ; RTO 4 h / RPO 15 min ; budget IT ~350 k€/an dont ~60 k€ d'infrastructure ; baie SAN en fin de contrat. Toutes ces valeurs sont **des hypothèses de travail**.

## 2. Durées et référence de comparaison
- **Horizons : 3 ans et 5 ans.** Pas d'actualisation (taux nul), pour rester lisible ; écrire que c'est un choix.
- **Référence (scénario 0)** : rester sur vSphere en abonnement. Les alternatives se comparent à ce scénario.
- **Prix constants** par défaut ; un scénario de sensibilité « hausse annuelle de x % » pour les modèles dont l'historique tarifaire est instable (critère G4).
- **Une seule devise** dans les totaux. Les sources sont en USD ou EUR : convertir avec un taux daté et cité (ne pas additionner des devises).

## 3. Les lignes du modèle (identiques pour chaque solution)

| Ligne | Contenu | Critère | Type de preuve |
|---|---|---|---|
| L1 Licences/souscriptions | Abonnement logiciel (hyperviseur, gestion, sauvegarde intégrée) | F1 | DOC (prix datés) |
| L2 Support | Niveau de support retenu (**même exigence pour tous** : voir hypothèse H3) | F1 | DOC |
| L3 Licences invités et outils associés | Windows Server pour les VM Windows : **commun à toutes les solutions, ce n'est pas un différentiel**, sauf édition de l'hôte Hyper-V (voir 5) | F1 | DOC |
| L4 Matériel économisé/ajouté | Remplacement du SAN vs stockage local répliqué (disques, réseau) ; serveur de sauvegarde | F2 | ESTIMÉ |
| L5 Migration depuis vSphere | Heures (mesurées en P12, extrapolées à ~40 VM) × taux horaire | F2 | MESURÉ + ESTIMÉ |
| L6 Formation | Jours de formation × coût (offres officielles datées) | F2 | DOC + ESTIMÉ |
| L7 Compétence / main-d'œuvre | Écart de coût d'un profil admin (voir 4) | F3 | ESTIMÉ (**HYPOTHÈSE**) |
| L8 Coût de sortie / réversibilité | Heures d'export (mesurées en P13) × nb de VM × taux | F2 / G1 | MESURÉ + ESTIMÉ |

`TCO_n(X) = Σ_{années 1..n} (L1 + L2 + L3) + L4 + L5 + L6 + L8 + Σ_{années 1..n} L7`

Le TCO est présenté en euros en page 1 et **décomposé par ligne** pour que le lecteur voie d'où vient l'écart.

## 4. Coût de main-d'œuvre : hypothèse à vérifier, pas un fait
**Hypothèse de départ (non prouvée) :** « Hyper-V est plus simple, donc l'admin coûte moins cher. » On la traite comme une hypothèse à tester.
**Contre-arguments à instruire (ne pas trancher à l'avance) :**
- Le vivier d'admins Windows est plus large.
- Mais Hyper-V demande Windows Server (+ CAL pour les accès aux invités) et des outils de gestion équivalents à vCenter à identifier et chiffrer.
- Proxmox et XCP-ng peuvent baisser la licence mais augmenter le coût de compétence ou de support.

**Modèle :** `surcoût_X = S × f × écart_X` avec `S` = coût annuel complet d'un admin (valeur sourcée), `f` = fraction de temps dédiée à la virtualisation (hypothèse, à écrire), `écart_X` = écart de coût du profil requis par rapport à la référence (scénarios : **0 %**, **+10 %**, **-10 %**). Le rapport donne le résultat sous les trois scénarios, pas une valeur unique.

**Comment vérifier :**
1. Offres d'emploi (mots-clés VMware, Hyper-V, Proxmox, XCP-ng) : compter les offres et relever les fourchettes salariales quand elles existent (elles sont souvent absentes ; les offres Proxmox/XCP-ng seront peu nombreuses : **pas de statistique**).
2. Grilles ou baromètres salariaux publiés (cabinets de recrutement, APEC) : source et date.
3. Deux questions dans la mini-enquête : profil qui administre l'hyperviseur, difficulté de recrutement (`../enquete/methode-mini-enquete.md`).

## 5. Points d'attention par solution
- **vSphere (référence).** Abonnement par cœur, minimum 16 cœurs par CPU. Pour le Profil A : 3 × 1 × 16 = **48 cœurs**. **Un minimum de 72 cœurs par commande a été annoncé en avril 2025 ; les sources se contredisent** sur son maintien (voir sources S3 à S5) : il faut un **devis revendeur** ou une source Broadcom datée avant de conclure. Si le plancher de 72 s'applique, on facture 72 cœurs au lieu de 48 (+50 %). Broadcom ne publie pas de grille tarifaire : les prix par cœur ci-dessous viennent de tiers.
- **Proxmox VE.** Abonnement par socket et par an ; toutes les fonctions sont incluses dans toutes les formules (HA, migration à chaud, clustering). Les niveaux diffèrent par le support (tickets, délai de réponse). Support assuré aux jours ouvrés autrichiens (fuseau CET/CEST) d'après le site : à comparer au besoin d'une usine.
- **XCP-ng / Vates VMS.** Le logiciel est libre ; le coût est le support. Formule Essential à tarif fixe jusqu'à 3 hôtes (couvre exactement le Profil A) ; formules supérieures facturées par hôte. Les calculateurs « Vates vs VMware » de l'éditeur sont des documents commerciaux : à citer comme tels, pas comme neutres.
- **Hyper-V.** L'hyperviseur est une fonction de Windows Server : le coût est la **licence de l'hôte** (édition Standard ou Datacenter, par tranche de 16 cœurs) et la gestion (outils à identifier). **Piège de comptage :** les licences des VM Windows invitées (AD, SQL, fichiers...) sont dues **quelle que soit la solution** : ne pas les imputer à Hyper-V. Les différentiels à examiner sont l'édition de l'hôte, ce que Standard vs Datacenter change (nombre de VM couvertes, stockage hyperconvergé), les CAL réellement supplémentaires et les outils de gestion. **À vérifier avec la documentation de licences Microsoft et le responsable (qui fournit les licences pour la SAÉ).**

## 6. Illustration partielle (licences et support seulement, à refaire avec sources vérifiées)

| Solution | Hypothèse de calcul | An 1 | 3 ans | 5 ans | Fiabilité |
|---|---|---|---|---|---|
| Proxmox Basic | 3 sockets × 370 € | 1 110 € | 3 330 € | 5 550 € | prix de la page officielle (S1) |
| Proxmox Standard | 3 sockets × 550 € | 1 650 € | 4 950 € | 8 250 € | **550 € non revérifié** sur la page (valeur reprise du récap) |
| Proxmox Premium | 3 sockets × 1 100 € | 3 300 € | 9 900 € | 16 500 € | page officielle (S1) |
| XCP-ng / Vates Essential | formule fixe ≤ 3 hôtes, 2 000 /an | 2 000 | 6 000 | 10 000 | **devise à confirmer** (le blog de lancement de 2023 indique des euros ; page actuelle non lue avec devise) |
| vSphere (VVF), 48 cœurs | 48 × 135 à 190 $ | 6 480 à 9 120 $ | 19 440 à 27 360 $ | 32 400 à 45 600 $ | **estimation d'un conseiller tiers**, pas un prix Broadcom |
| vSphere (VVF), plancher 72 cœurs | 72 × 135 à 190 $ | 9 720 à 13 680 $ | 29 160 à 41 040 $ | 48 600 à 68 400 $ | idem, **et le plancher est contesté** |
| Windows Server 2025 Standard (hôtes) | 3 licences 16 cœurs × 1 176 $ | 3 528 $ (achat) | idem | idem | prix indicatif Microsoft, USD, **hors CAL, hors invités** |
| Windows Server 2025 Datacenter (hôtes) | 3 licences 16 cœurs × 6 771 $ | 20 313 $ (achat) | idem | idem | idem |

Calculs : somme de lignes constantes, sans hausse, sans remise, sans conversion de devise. **Ne pas lire ce tableau comme un classement.**

## 7. Hypothèses à écrire dans le rapport (liste de départ)
- H1 : parc, RTO/RPO et budget du Profil A (fiche).
- H2 : horizon 3 et 5 ans, prix constants, pas d'actualisation.
- H3 : **même niveau de support exigé pour toutes les solutions** (par exemple un support avec réponse sous 1 jour ouvré au minimum) ; sinon on compare des services différents.
- H4 : 40 VM migrées, taux horaire complet (valeur sourcée), extrapolation des durées de P12 avec une marge d'incertitude.
- H5 : stockage : scénario A (SAN remplacé, mêmes coûts pour toutes) et scénario B (stockage local répliqué : disques et réseau supplémentaires) ; coûts matériels à sourcer.
- H6 : sauvegarde : outil natif suffisant ? sinon ajouter la licence d'un outil tiers pour **toutes** les solutions.
- H7 : coût de compétence : scénarios 0 % / +10 % / -10 % (section 4).

## 8. Sources (à compléter ; chaque ligne : titre, URL, date de consultation, nature)

| # | Source | Nature | Consultée le | Sert à |
|---|---|---|---|---|
| S1 | Proxmox, « Production support subscriptions » : https://www.proxmox.com/en/proxmox-virtual-environment/pricing | Officielle | 2026-12-09 | Prix par socket, niveaux de support |
| S2 | Proxmox, page tarifs en allemand (Community 120 €, support aux jours ouvrés autrichiens) : https://proxmox.com/de/proxmox-virtual-environment/preise | Officielle | 2026-12-09 | Niveau Community, horaires de support |
| S3 | Otava, « Simplifying VMware Licensing » : https://www.otava.com/blog/simplifying-vmware-licensing/ | Revendeur/MSP | 2026-12-09 | Règles 16 cœurs/CPU et 72 cœurs/commande (avril 2025) |
| S4 | Redress Compliance, « VCF benchmark adjust for core minimum inflation » (2026-09-10) : https://redresscompliance.com/vcf-benchmark-adjust-for-core-minimum-inflation | Conseil indépendant | 2026-12-09 | Indique que la règle des 72 cœurs aurait été retirée, mais que des revendeurs la quotent encore |
| S5 | Atonement Licensing, « vSphere Foundation Pricing 2026 » : https://atonementlicensing.com/blog/vmware-vsphere-foundation-pricing/ | Conseil tiers | 2026-12-09 | Fourchette de prix VVF par cœur (estimation) |
| S6 | Microsoft, « Windows Server pricing and licensing » : https://www.microsoft.com/en-us/windows-server/pricing | Officielle | 2026-12-09 | Prix indicatifs Standard/Datacenter par licence de 16 cœurs ; CAL requises |
| S7 | Vates, « Pricing & Support » : https://vates.tech/en/pricing-and-support | Officielle | 2026-12-09 | Formule Essential (≤ 3 hôtes) |
| S8 | Vates, « Bundled support » : https://vates.tech/de/beratung-und-services/bundled-support | Officielle | 2026-12-09 | Contenu des formules (réponse sous 24 h sur incident critique) |
| S9 | Proxmox, assistant d'import VMware : https://proxmox.com/en/services/training-courses/videos/proxmox-virtual-environment/proxmox-ve-import-wizard-for-vmware | Officielle | 2026-12-09 | Chemin de migration vSphere → Proxmox |
| S10 | Microsoft Learn, « Migrate VMware virtual machines to Hyper-V in Windows Admin Center (Preview) » : https://learn.microsoft.com/en-us/windows-server/manage/windows-admin-center/use/migrate-vmware-to-hyper-v | Officielle | 2026-12-09 | Chemin de migration vSphere → Hyper-V (extension **en préversion**) |

**Sources à ajouter par vous :** page actuelle de Vates (devise de la formule Essential), grille de licences Microsoft (CAL, virtualisation, Software Assurance), devis ou grille d'un revendeur vSphere en France (prix par cœur, plancher), documentation Xen Orchestra sur l'outil de migration depuis VMware, offres de formation officielles de chaque éditeur, offres d'emploi et baromètres salariaux.

## 9. Ce qui n'est pas dans le TCO (à dire)
Coûts de l'énergie et du refroidissement, du réseau, du site de repli (inexistant dans le scénario), de l'assurance cyber, de l'indisponibilité effective. Valeur résiduelle du matériel. Remises négociées.
