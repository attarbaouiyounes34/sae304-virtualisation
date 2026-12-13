# 07. Limites et biais possibles de l'étude

> Brouillon v0.2, 2026-12-09. À reprendre et compléter avec nos constats réels dans la section « Limites et points de vigilance » du rapport. On n'écrit pas « biais possible » : on écrit **ce qu'on a vu** (mesure, incident) quand on l'a vu.

| # | Biais | Effet attendu sur l'étude | Parade prévue | Où le dire |
|---|---|---|---|---|
| B1 | **Nested** : l'hyperviseur testé tourne dans une VM | Durées et débits gonflés ; pas de vraie panne matérielle, watchdog et fencing virtuels ; SR-IOV non testable | Comparer les solutions entre elles dans les mêmes conditions ; Proxmox testé en nested **et** en bare metal (P18) pour estimer l'écart ; deux colonnes « mesuré (nested) » / « estimé sans nesting » avec incertitude | Limites, protocole |
| B2 | **Labo** : réseau de salle partagé, passerelle NAT unique, 2 nœuds sans QDevice au départ | Quorum fragile, pas de redondance réseau ni d'alimentation, interférences possibles entre groupes | Dire ce qui n'est pas représentatif ; tests de redémarrage seulement en nested | Limites |
| B3 | **Taille réduite** : 2 à 3 hôtes nested, quelques VM contre ~40 en production | Comportement à l'échelle non vérifié (ordonnanceurs, stockage, durée de migration en masse) | Extrapolation prudente avec marge d'incertitude ; dire que c'est une extrapolation | Limites, TCO |
| B4 | **Durée courte** : quelques séances | Stabilité sur plusieurs mois, cycle de mises à jour, incidents rares non observés | Citer la durée de support documentée (DOC) plutôt qu'une impression | Limites |
| B5 | **Expertise inégale** entre nous | La solution connue d'avance paraît plus simple (E1, E2) | Relecteur qui refait les 5 tâches (barème E2) ; noter dans chaque guide le niveau initial ; notation croisée | Limites |
| B6 | **Effet d'ordre** : celui qui installe en dernier profite de ce que les autres ont appris | Sous-estimation des durées et des difficultés pour les dernières solutions | Noter les dates ; indiquer ce qui a été réutilisé | Limites |
| B7 | **Biais de propriétaire** : chacun défend « sa » solution | Notes gonflées pour la solution testée | Notation croisée ; justification et preuve pour chaque note | Démarche |
| B8 | **Aide d'une IA** | Temps mesurés non représentatifs d'un admin sans aide ; risque de commandes non comprises | Déclarer l'aide dans l'en-tête de chaque guide ; chacun refait et explique ses commandes | Démarche |
| B9 | **Asymétrie vSphere** : référence documentaire, **pas testée faute de licence** (voir `docs/vsphere-reference/`) | vSphere noté sur la doc, les autres sur mesure ; critères MESURÉ en ND | Même barème ; ND plutôt qu'estimation ; chaque cellule vSphere porte source datée ou « non vérifié » ; ESXi témoin seulement si l'enseignant le valide (KAN-47) | Limites, tableau page 1 |
| B10 | **Sources de prix** : revendeurs tiers, conseillers, pages commerciales d'éditeurs, devises mélangées | Prix réels différents (remises, plancher de cœurs contesté), calculateurs partisans | Citer la nature de chaque source ; devis revendeur à demander ; une seule devise datée | Cadre financier |
| B11 | **Scénario fictif** (Profil A) et hypothèses de coût | Les conclusions valent pour ce profil, pas pour toute entreprise | Écrire le périmètre ; scénarios de sensibilité sur les poids et les coûts | Page 1, Limites |
| B12 | **Versions** : celles de décembre 2026 | Fonctions, prix et chemins de migration évoluent (ex. outil de conversion Hyper-V en préversion) | Noter version et date pour chaque mesure ou source | Guides, sources |
| B13 | **Barème et grille conçus avec une IA** puis validés par nous | Critères ou seuils qui favorisent une solution sans qu'on l'ait vu | Validation à trois avant les tests ; poids proposés à l'aveugle ; test de sensibilité | Démarche |
| B14 | **Présupposé de départ** : « échapper au vendor lock-in » | Tentation de conclure à l'avantage des alternatives | Écrire noir sur blanc la possibilité qu'aucune solution ne soit parfaite et que rester sur vSphere soit défendable pour certains critères | Page 1 |
| B15 | **Chronométrage manuel** et peu d'essais | Bruit de mesure | 3 essais, médiane et min/max | Protocole |
| B16 | **Mini-enquête** : petit échantillon, réseau d'anciens étudiants | Biais de sélection, aucune généralisation | Présenter comme témoignages, jamais comme statistiques ; indiquer le nombre de réponses | Mini-enquête |
| B17 | **Sélection réduite à 9 tests** (retard sur le planning) | Réplication/RPO, sécurité, supervision, API, mises à jour, export croisé non mesurés ; ces critères reposent sur la documentation des éditeurs | Preuve DOC avec notation croisée, dates des sources, ND quand la doc ne tranche pas ; le dire en page « Limites » ; ne jamais présenter un critère DOC comme mesuré | Limites, tableau page 1 |

## Ce que nous ne pouvons pas affirmer (à garder en tête en rédigeant)
- Qu'une solution est « plus rapide » (nested).
- Qu'une solution est « moins chère » sans préciser support, devise, date et plancher de licences.
- Qu'un profil d'admin est « moins cher » sans source salariale.
- Qu'un résultat nested se transpose tel quel à du matériel physique.
