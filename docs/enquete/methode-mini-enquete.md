# Mini-enquête auprès de professionnels : méthode (ticket KAN-25)

> **Réalisé par :** Younes

> Version finale, 2026-12-09. **À faire plus tard** (après les premiers tests). Ce document décrit la méthode pour qu'elle soit prête.

## À quoi sert la mini-enquête
Le sujet demande « un retour sur les solutions de virtualisation utilisées en entreprise » (anciens étudiants, professionnels). Elle sert à **confronter nos hypothèses au terrain** :
- le **coût de compétence** (critère F3) : quel profil administre l'hyperviseur, est-il difficile à recruter, y a-t-il un écart de rémunération ;
- l'**écosystème et le support** (G3) : quel support utilisent-ils, quels outils de sauvegarde ;
- le **contexte de décision** : pourquoi ont-ils gardé vSphere, ou migré, vers quoi, avec quelles difficultés.

Ce n'est **pas** un sondage statistique : avec quelques réponses on ne généralise pas. On présente des **témoignages**, avec le nombre de réponses, et on le dit dans « Limites » (biais B16).

## Qui interroger
Anciens étudiants de la formation en poste, contacts professionnels, administrateurs de PME/ETI, de préférence des environnements de 20 à 200 VM. Viser **5 à 10 réponses** (objectif de travail, pas une règle) ; trois réponses honnêtes valent mieux qu'un faux échantillon.

## Questions (10 au maximum, 5 minutes de réponse)
1. Taille de l'entreprise (tranche d'effectif) et secteur ; nombre approximatif de VM et d'hôtes.
2. Quelle(s) solution(s) de virtualisation utilisez-vous aujourd'hui (vSphere, Hyper-V, Proxmox, XCP-ng, autre) ?
3. Depuis combien de temps ? Avez-vous migré depuis une autre solution ? Laquelle, vers quoi, et pourquoi ?
4. Si vSphere : avez-vous renouvelé, négocié, ou étudié un départ depuis le changement de licences ? Qu'est-ce qui a décidé ?
5. Quel niveau de support avez-vous (éditeur, intégrateur, aucun) et en êtes-vous satisfait ?
6. Quel profil administre l'hyperviseur chez vous (administrateur Windows, Linux, spécialiste virtualisation) ? Est-il facile ou difficile à recruter ?
7. Quel outil utilisez-vous pour la sauvegarde et la reprise d'activité ? Avez-vous déjà testé une restauration complète ?
8. Quels sont vos deux plus gros problèmes d'exploitation avec votre solution actuelle ?
9. Quel critère a pesé le plus dans votre choix (coût, compétences disponibles, fonctions, support, risque, souveraineté) ?
10. Accepteriez-vous d'être cité de façon **anonyme** dans notre rapport ?

## Message d'invitation (à adapter avec vos mots)
> Bonjour, nous sommes trois étudiants de BUT R&T et nous réalisons une étude comparative de solutions de virtualisation (Proxmox, Hyper-V, XCP-ng, par rapport à VMware). Pourrions-vous répondre à 10 questions rapides (5 minutes) sur ce que vous utilisez en entreprise ? Vos réponses seront anonymisées dans notre rapport (pas de nom, pas d'entreprise). Merci d'avance !

## Règles de protection des personnes
- **Pas de nom, d'entreprise, de e-mail ni de téléphone dans le dépôt GitHub.** Identifier chaque réponse par un code (`E01`, `E02`, ...) et ne garder que : tranche d'effectif, secteur général, nombre de VM approximatif.
- Demander l'accord de citation (question 10). Si refus, on ne cite pas, on compte seulement la réponse.
- Ne pas demander d'informations confidentielles de l'entreprise (mots de passe, architecture sensible).

## Recueil des réponses
Dans `data/enquete.csv` (modèle vide fourni) :
`id,date,effectif_tranche,secteur,nb_vm_approx,solution_actuelle,migration_depuis,migration_vers,raison_choix,support,profil_admin,recrutement_difficulte,outil_sauvegarde,restauration_testee,problemes,critere_principal,citation_ok`

## Analyse
- Comptes simples (« 4 réponses sur 7 utilisent... »), jamais de pourcentages si moins de 20 réponses.
- Courtes citations anonymes, marquées comme témoignages.
- Mettre en regard : ce que dit l'enquête vs notre hypothèse (F3, G3). Si l'enquête contredit l'hypothèse, **on le dit** et on ajuste les scénarios du TCO.

## Où l'utiliser dans le rapport
Une page « Mini-enquête » (méthode, nombre de réponses, synthèse, limites) + une phrase dans la page 1 si elle change la recommandation + une référence dans les critères F3 et G3.
