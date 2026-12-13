# Hyper-V sur Windows Server : licences, écosystème et migration depuis vSphere

> Documentation de preuve **DOC** pour Hyper-V (Windows Server). Brouillon v0.1 du 2026-12-13. Lu sur les pages officielles citées en bas (dates de lecture par source).
> **Aide IA** : première rédaction assistée par IA à partir de ces pages. Le titulaire relit chaque point sur la page officielle, corrige et **reformule avec ses mots** avant de s'en servir dans le rapport. Rien ici n'est un résultat de test : ce qui n'a pas été trouvé dans la documentation est écrit « non trouvé » ou « à vérifier », jamais deviné.

| Champ | Valeur |
|---|---|
| Titulaire de la solution | Maxime |
| Notation croisée (qui note ce document) | Florent |
| Date / temps passé / technicien | 2026-12-13 / à compléter / Maxime |
| Critères alimentés | F1, F2, G1, G2, G3, G4, T7 |
| Tests du protocole liés | P12 ; coût de migration (F2) |

## 1. Licences Windows Server 2025 (F1)
Prix « suggérés » lus sur la page officielle de Microsoft [S1] (**en dollars US**, peuvent varier selon le pays ; à demander à un revendeur) :

| Édition | Prix suggéré (licence 16 cœurs) | Droits de virtualisation |
|---|---|---|
| Standard | 1 176 $ | **2 VM** + l'hôte Hyper-V par licence |
| Datacenter | 6 771 $ | VM **illimitées** + l'hôte Hyper-V |

- Licence **au cœur** ; les prix affichés sont pour 16 cœurs ; des **CAL** sont requises pour chaque utilisateur ou appareil qui accède à un serveur [S1].
- Pour une licence « par VM » : nombre de licences de cœur égal au nombre de cœurs virtuels, avec un minimum de **8 par VM** [S2].
- Stockage : *Storage Replica* est limité sur Standard (1 partenariat, 1 groupe de ressources, un volume de 2 To) et illimité sur Datacenter [S1]. S2D est présenté pour Datacenter (cf. fiche 01).
- **Calcul brut pour 3 hôtes de 16 cœurs :** Standard 3 × 1 176 = 3 528 $ ; Datacenter 3 × 6 771 = 20 313 $ (hors CAL, hors Software Assurance). **Pour environ 40 VM, les droits « 2 VM par licence » de Standard imposent d'empiler des licences ou de passer en Datacenter** : c'est le point qui décidera du TCO. Ce n'est **pas** un TCO : il manque CAL, support, SA, administration (voir `05-cadre-financier.md`).
- Le rôle Hyper-V et Hyper-V Replica n'ont **pas de coût de licence supplémentaire** d'après Microsoft [S3]. En revanche **le système Windows Server est payant** : c'est l'inverse de Proxmox et XCP-ng.
- Si Maxime utilise l'édition **gratuite « Hyper-V Server »** ou des licences d'évaluation en labo, le noter : ce n'est pas représentatif d'une production.

## 2. Importer depuis vSphere (T7, F2)
- **Extension « VM Conversion » de Windows Admin Center (en préversion)** : migre des VM de **vCenter vers Hyper-V** en réplication en ligne avec interruption minimale, pour des VM Windows et Linux [S4]. Statut **PREVIEW** : elle relève des conditions de licence des extensions préversion, et Microsoft n'y est pas tenu d'apporter un support [S5].
- D'après des sources secondaires (presse, blog StarWind), l'outil est gratuit, sans agent, et demande **PowerCLI** ; ces points sont à confirmer sur la page Microsoft [S4].
- Méthodes classiques (conversion de disque VMDK vers VHDX, outils tiers) : **non lues** ici.
→ Alimente **P12** et le coût F2. Dans le rapport, dire clairement que l'outil officiel est en **préversion**.

## 3. Ouverture et réversibilité (G1)
Format de disque **VHDX** et export de VM : **non lus**. À vérifier : export vers un format ouvert, conversion VHDX vers qcow2 (l'outil `qemu-img` est cité par la doc XCP-ng pour d'autres conversions). Attention au vTPM, qui complique l'export (cf. fiche 02).

## 4. Pérennité, écosystème, prévisibilité (G2, G3, G4)
- **Éditeur :** Microsoft ; santé financière évidente mais **non sourcée ici** : citer un document de référence si on l'avance. Durée de support de Windows Server 2025 : **non lue**.
- **Écosystème (G3) :** sauvegarde tierce, intégrateurs en France, support en français : **non vérifiés**. À compléter avec la mini-enquête (KAN-25).
- **Prévisibilité tarifaire (G4) :** historique des changements de licence **non lu** ; ne pas affirmer.
- **Dépendance :** l'écosystème est lié à Windows Server, Active Directory et aux CAL : à discuter dans la section « Stratégie » du rapport (autre type de vendor lock-in).

## 5. Ce que cette doc ne tranche pas
Prix en euros, besoin de Software Assurance, durée de support, intégrateurs, méthodes de migration hors préversion : **à confirmer ou ND**.

## Sources
| # | Page officielle | Lue le |
|---|---|---|
| S1 | https://www.microsoft.com/en-us/windows-server/pricing | 2026-12-13 (résultats de recherche) |
| S2 | https://www.microsoft.com/licensing/guidance/Windows-Server-2025 | 2026-12-13 |
| S3 | https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/replication-overview | 2026-12-13 (copie du 2026-10-30) |
| S4 | https://learn.microsoft.com/en-us/windows-server/manage/windows-admin-center/use/vm-conversion-extension-overview | 2026-12-13 |
| S5 | https://learn.microsoft.com/en-us/windows-server/manage/windows-admin-center/use/migrate-vmware-to-hyper-v | 2026-12-13 |

Les prix et les versions changent : à relire sur la page avant de les mettre dans le rapport. Les pages sont parfois lues dans une copie en cache ; la date indiquée est celle de la copie.
