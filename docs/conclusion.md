# Conclusion : réponse à la problématique

> **Réalisé par :** Younes, Maxime et Florent (synthèse d'équipe)
> Brouillon de conclusion, à relire. Les notes chiffrées détaillées (`data/scores-solutions-detail.csv`) restent à finaliser ensemble ; cette conclusion est qualitative, appuyée sur nos tests (`docs/annexes/`), la documentation des éditeurs (`docs/documentation/`) et la veille (`docs/enquete/`).

## La question

Depuis le rachat de VMware par Broadcom, les licences vSphere coûtent beaucoup plus cher. La question du projet : **une autre solution de virtualisation peut-elle remplacer vSphere** dans une salle comme la nôtre (profil d'une PME / usine, quelques hôtes, environ 40 VM), et à quel prix (technique, humain, financier) ?

On a comparé **Proxmox VE, XCP-ng et Hyper-V**, tous montés en imbriqué (nested) sur un socle Proxmox commun, vSphere servant de référence documentaire.

## Ce que chaque solution apporte, ses défauts, son utilité, ses limites

### Proxmox VE (testé par Florent)
- **Ce qu'il apporte :** installation rapide et classique (E1 : 4/5), interface web claire, cluster Corosync avec QDevice, **réplication ZFS qui fonctionne dès 2 noeuds**, sauvegarde intégrée (PBS), stockage Ceph en option. Toutes les fonctions du protocole ont été faites.
- **Défauts et limites :** Ceph (l'équivalent de vSAN) demande plutôt **3 à 5 noeuds** et un bon réseau pour la production ; à 3 hôtes c'est le minimum technique, pas une recommandation de prod. Le PBS s'est retrouvé **plein** faute de rétention adaptée (incident réel, à corriger).
- **Utilité :** le meilleur candidat généraliste open source pour notre contexte (simplicité, coût, complétude), ce que confirme la dynamique actuelle du marché.

### XCP-ng (testé par Younes)
- **Ce qu'il apporte :** **toutes les fonctions du protocole disponibles en nested** (pool, NFS partagé, migration à chaud avec et sans stockage partagé, HA, sauvegarde et restauration). La **CLI `xe` couvre tout** et se scripte bien. Xen Orchestra joue un rôle proche de vCenter.
- **Défauts et limites :** le confort (import OVA/VMDK, V2V depuis vSphere, sauvegardes planifiées) passe par **Xen Orchestra**, à installer à part : l'appliance XOA est commerciale, l'installation depuis les sources est gratuite mais sans support ni assurance qualité. C'est **un poste de TCO**. **XOSTOR** (la réponse à vSAN) demande **au moins 3 hôtes** ; à 2 noeuds, Proxmox s'en sort mieux (réplication ZFS). Outils invités Windows capricieux.
- **Utilité :** l'expérience la plus « proche de VMware » quand on veut un outil central de type vCenter.

### Hyper-V (testé par Maxime)
- **Ce qu'il apporte :** **inclus dans Windows Server, sans licence d'hyperviseur séparée** ; cluster de basculement, live migration, Storage Spaces Direct (S2D), intégration native avec l'écosystème Microsoft (Active Directory, Windows Admin Center, PowerShell).
- **Défauts et limites :** virtualisation imbriquée **fragile** (écran bleu), **pas d'agent invité par défaut** (pilotage à distance à monter à la main), SDN moins mature que VMware NSX, et surtout **difficile de sortir du socle Windows** : on troque un verrouillage VMware contre un verrouillage Microsoft. La VM Windows n'a pas pu être créée chez nous faute de place sur le stockage (incident documenté).
- **Utilité :** pertinent **surtout si l'entreprise est déjà sous Windows Server** (licence déjà payée) ; sinon l'intérêt chute.

## La conclusion de chaque technicien

- **Florent (Proxmox) :** solution **intuitive**, qu'il **utilisait déjà en perso**, avec des **options plus claires et plus précises** que les autres. C'est pour lui le choix le plus naturel pour une petite infrastructure.
- **Maxime (Hyper-V) :** **bon pour un parc Windows**, où la licence est déjà là et l'intégration Active Directory est immédiate ; mais **difficile de sortir de ce socle**. Hyper-V enferme autant qu'il dépanne, et n'a vraiment d'intérêt que dans un environnement déjà Microsoft.
- **Younes (XCP-ng) :** **c'est une bonne solution**, mais il la trouve **assez différente de KVM et de Proxmox**, alors que c'est pourtant du Linux ; il faut **apprendre les commandes `xe`** et l'écosystème Xen. La prise en main n'est pas immédiate quand on vient du monde KVM.

## Réponse à la problématique

Oui, **les trois peuvent remplacer vSphere** pour échapper aux licences Broadcom, mais pas de la même manière :
- **Proxmox** : le choix généraliste par défaut (simple, complet, bon à petite échelle).
- **XCP-ng** : le plus proche de l'expérience VMware grâce à Xen Orchestra, pour qui veut un équivalent de vCenter.
- **Hyper-V** : pertinent seulement si on est déjà Windows Server, sinon on change surtout de verrou.

Et il faut le dire honnêtement (voir les limites) : **rester sur vSphere peut rester défendable** sur certains critères, la migration est **longue** (Gartner : 2 à 4 ans selon la taille) et **le vrai coût est humain** (les compétences), pas seulement les licences.

## Ce que nos tests ne permettent pas d'affirmer
- Qu'une solution est « plus rapide » : tout est mesuré en **nested** (durées et débits gonflés, pas de vraie panne matérielle).
- Un classement de performance : vSphere n'est testé qu'en **documentaire** (pas de licence vCenter), à 2 ou 3 hôtes et quelques VM.
- Les critères DOC (sécurité, API, mises à jour, PRA) reposent sur la documentation des éditeurs, avec notation croisée pour limiter le biais de propriétaire.

## Et après
- Finaliser la **notation croisée** (`data/scores-solutions-detail.csv`) et les **radars** pour chiffrer ce verdict qualitatif.
- Chiffrer le **TCO** par solution (licences, Xen Orchestra, support, formation).
