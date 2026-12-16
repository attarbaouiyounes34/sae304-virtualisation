# Mini-enquête - réponse d'un professionnel (n°1)

> **Réalisé par :** Younes

> **Source identifiée (traçabilité interne).** Conformément à notre méthode et au message d'invitation (« pas de nom, pas d'entreprise »), le **rapport citera ce témoignage de façon anonyme** : « un ingénieur d'une DSI d'un grand groupe public ». À la question de la citation, l'intervenant a répondu « peu importe ».

- **Intervenant :** Kilian Toulliou - kilian.toulliou@umontpellier.fr (intervenant)
- **Organisation :** Groupe La Poste, branche DSI (BA)
- **Date de la réponse :** 2026-12-14
- **Ticket :** KAN-25

## 1. Taille et parc
Groupe d'environ **220 000 personnes** (La Poste), périmètre DSI branche BA. Parc d'environ **500 VM** pour **20 hôtes ESX**.

## 2. Solution utilisée
**VMware vSphere.**

## 3. Ancienneté / migration
Pas de migration depuis une autre solution.

## 4. Licences vSphere / étude d'un départ
Un départ de vSphere **a été étudié, mais au niveau du groupe**, par d'autres équipes : la décision est centralisée pour **conserver une expertise VMware commune**, plutôt que de laisser chaque entité décider seule.

## 5. Décision et support
Choix **décidé par le groupe**, en réunion avec l'éditeur. **Support maximum**, licences **négociées** (volume groupe).

## 6. Profils et recrutement
Administré par un(e) **ingénieur(e) Windows/VMware** et un(e) **ingénieur(e) système**.
Recrutement **difficile** : beaucoup de demande pour peu d'offres, et il est compliqué de trouver un profil compétent au niveau de salaire proposé. On recherche aussi des **soft skills** : gestion de projet, communication.

## 7. Sauvegarde et reprise d'activité
Outil : **Veeam**. Une **restauration complète a déjà été testée** - un **test de restauration est obligatoire** pour valider une mise en production.

## 8. Deux plus gros problèmes d'exploitation
Les **mises à jour VMware sont de plus en plus fréquentes** (d'environ tous les 2 mois à toutes les quelques semaines). En entreprise, elles ne sont **pas automatiques** : la mise à jour et sa configuration sont **manuelles**.

## 9. Critère décisif
Choix fait par l'entreprise sur un critère de **compétences / auditabilité** : « tout le monde sait auditer un ESX/VMware, personne ne sait auditer Proxmox ». La disponibilité de l'expertise prime.

## 10. Citation anonyme
Réponse : « peu importe ». Par prudence, citation **anonymisée** dans le rapport.

## Ce que ce témoignage apporte au rapport
- Appuie le **coût de compétence (F3)** et l'**auditabilité** : le *vendor lock-in* passe autant par les compétences disponibles que par la technique.
- Montre que la question des **licences VMware** se traite au niveau **groupe**, pas d'une entité.
- Donne un coût d'exploitation concret : **cadence de mises à jour manuelles** en hausse.
