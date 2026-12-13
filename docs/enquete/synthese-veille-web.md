# Mini-enquête : synthèse de la veille web (KAN-25)

> Technicien : Florent YOUSSEF. Date : 2026-12-13. Temps passé : X h.
> Sources : `veille-web-sources.md` (références W01 à W17).
> **Rappel : ceci est une veille documentaire, pas des réponses de contacts.** Aucun comptage n'est un pourcentage de notre propre échantillon.
> Résumé préparé avec une IA : à relire et reformuler avec nos mots.

## Ce que nous avons fait et ce que nous n'avons pas fait

- Nous avons lu 17 sources publiques : 6 enquêtes ou analyses, 7 forums et communautés, 4 retours d'expérience publiés.
- Nous n'avons interrogé **aucun contact** à ce jour. Le ticket KAN-25 reste ouvert tant que ce n'est pas fait (voir `methode-mini-enquete.md`).
- Les chiffres d'enquêtes viennent de tiers, avec leur propre échantillon et leur sponsor (nommés dans les sources). Nous ne les recalculons pas.

## Réponses aux quatre questions de l'enquête

### 1. Quelle solution de virtualisation utilise-t-on ?

Dans les sources, on cite comme destination :
- **Proxmox VE** : forum (W07, W08, W09, W10) et un cas dans une banque (W13).
- **Hyper-V** : un industriel (W14) et des commentaires de ceux qui possèdent déjà les licences Windows (W11). Dans l'enquête CloudBolt, 43 % de ceux qui migrent vont vers Hyper-V ou Azure Stack, mais 72 % vers le cloud public (W02).
- **XCP-ng** : cas publiés par l'éditeur (W15, W16) et un test de labo (W17).

**Limite importante** : nous avons cherché surtout sur le forum Proxmox. Les témoignages Proxmox y sont donc sur-représentés : on ne peut pas en conclure que Proxmox domine.

### 2. Pourquoi ce choix ? Impact du rachat de VMware ?

- **Le coût** est la raison citée en premier : 9 répondants sur 10 de l'enquête Unisphere (W01) et un coût multiplié par 4 chez un industriel (W05). Dans l'enquête CloudBolt, la majorité des hausses reste sous le doublement (W02) : le pire n'est pas la règle.
- **La pression sur la durée des contrats** (3 ans) et **le support** : un industriel a été renvoyé vers un distributeur, avec des délais d'une semaine ou plus (W05, W12).
- **Pas d'exode massif** : 4 % ont tout remplacé, 86 % réduisent leur usage (W02), la moitié prévoit de réduire d'ici 2028 (W03). Les entreprises sortent **charge de travail par charge de travail**.
- Pour Hyper-V, la raison la plus claire est **une licence Windows déjà payée** (W11, W14).

### 3. Quel stockage partagé ?

- **Ceph** est cité comme équivalent de vSAN sur Proxmox (W07, W08), avec des conditions : matériel identique, contrôleurs en mode HBA, réseau rapide, et **5 nœuds ou plus pour la production** selon un répondant (W08). Un test Ceph à 4 OSD sur du vieux matériel est très en dessous de vSAN (W08).
- **ZFS** pour les serveurs isolés, justifié par les snapshots natifs (W07).
- **SAN en iSCSI** : fonctionne, avec des snapshots encore limités selon les messages de 2025 (W07, W08).
- **XOSTOR** est cité comme l'alternative côté XCP-ng (W08). Côté Hyper-V, un cas utilise un NAS et la réplication Veeam (W14).

### 4. Envisage-t-on une migration, et comment ?

- **Longue** : 2 ans au moins pour une entreprise moyenne, jusqu'à 4 ans pour une grande (W05, W06).
- **Par étapes** : lots de VM sur plusieurs mois, hôte par hôte, plateformes en parallèle (W15).
- **Outils** : sauvegarde et restauration Veeam, ou outils d'import. Un message indique que l'import intégré de Proxmox est hors ligne seulement (W10, à vérifier) ; un test de labo XCP-ng obtient une coupure de 13 secondes (W17).
- **Le vrai frein est humain** : manque de ressources internes (W05) et compétences (37 % des répondants de W01).

## Confrontation avec nos hypothèses

| Hypothèse du projet | Ce que dit la veille | Conséquence |
|---|---|---|
| F3 : le coût de compétence pèse | Compétences et ressources internes citées comme frein (W01, W05). | Conforte F3. À chiffrer avec de vrais contacts. |
| G3 : le support compte | Support difficile à joindre chez VMware (W05) ; support éditeur mis en avant par Vates (W15, source éditeur). | Conforte G3. Pas de donnée sur le support Proxmox ou Hyper-V. |
| Ceph possible avec 3 hôtes (Profil A, `comparatif-stockage.md`) | Un répondant juge 3 nœuds insuffisants pour la production (W08), alors que la doc Proxmox l'accepte. | **À nuancer** dans le comparatif : 3 nœuds est le minimum technique, pas une recommandation de production. |
| Hyper-V est défendable face à Proxmox | Choisi surtout quand la licence Windows est déjà payée (W11, W14). | Argument pour Maxime, **à condition que l'entreprise soit déjà sous Windows Server**. |

## Limites (à garder dans le rapport)

- Pas de contact interrogé : la méthode d'origine n'est pas appliquée.
- Témoignages pseudonymes et non vérifiables, avec des sources parfois liées à un éditeur ou un prestataire (W01, W02, W14, W15, W16).
- Enquêtes surtout nord-américaines et de grandes entreprises : notre Profil A (250 personnes, ≈ 40 VM) n'est pas dans leur cible.
- Onze sources lues seulement par extrait (W01, W03, W04, W06, W09 à W13, W16, W17) : à rouvrir avant de citer.
- Sources de 2025 à 2026 : les règles de VMware ont encore changé en novembre 2026.

## À faire pour finir KAN-25

1. Envoyer le message d'invitation de `methode-mini-enquete.md` à 5 à 10 vrais contacts.
2. Reporter leurs réponses dans `data/enquete.csv` (codes `E01`, `E02`…).
3. Mettre en regard avec ce document et mettre à jour la page « Mini-enquête » du rapport.
