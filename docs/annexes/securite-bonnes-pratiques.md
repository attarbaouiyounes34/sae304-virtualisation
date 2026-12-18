# Annexe : sécurité et bonnes pratiques (cyber)

> **Réalisé par :** équipe (travail de groupe)
> Pratiques de cybersécurité appliquées pendant la SAE, en cohérence avec les recommandations de l'ANSSI et de la CNIL.

## Mots de passe et authentification
- **Mots de passe longs (au moins 13 caractères) et uniques.** C'est la bonne approche : l'ANSSI privilégie désormais **la longueur sur la complexité** (une phrase de passe longue offre plus d'entropie qu'un mot court et tordu) et recommande de ne plus imposer de rotation périodique [A1][A2].
- **Aucun secret dans le dépôt Git.** Les mots de passe du laboratoire sont rangés **hors Git**, sur host1 (`/root/hv-secrets`, droits 600), et ne figurent dans aucun document. Un scan a été passé à chaque lot de commits.
- **Comptes machine assainis :** `sysprep /generalize` sur les nœuds Hyper-V pour obtenir des **SID uniques** (un cluster ne fonctionne pas avec des SID identiques), ce qui **réinitialise aussi le mot de passe administrateur local** avec une valeur aléatoire rangée hors dépôt.
- **Nettoyage des traces :** le fichier de réponses `unattend.xml` (qui contenait un mot de passe) et les scripts temporaires ont été **supprimés**, le dossier `C:\Windows\Panther` nettoyé, et il a été **vérifié qu'aucun mot de passe en clair** ne subsistait.

## Accès et moindre privilège
- Accès aux VM Hyper-V par **clé SSH dédiée** : une seule clé publique autorisée (`hyperv-tests@host1`), **clé privée qui ne quitte pas host1**, et **port 22 restreint à host1**.
- **Compte de service dédié** (`svc-lab`) pour les automatisations, séparé des comptes personnels ; opérations Active Directory lancées sous ce compte.
- Interfaces d'administration des hyperviseurs en **TLS**.

## Cloisonnement réseau
- **Segmentation par VLAN** : administration, cluster/migration, stockage et VLAN de projets séparés ; **isolation vérifiée en test** (P03 : 100 % de perte entre deux VLAN différents).
- **Aucune intervention sur les équipements réseau partagés** de la salle (règle du protocole).

## Limites assumées (honnêteté)
- MFA non déployée en laboratoire (hors périmètre et sans risque externe ici) ; l'ANSSI la recommande dès qu'un accès externe existe [A1].
- Pare-feu Windows laissé par défaut sur certains nœuds de test ; durcissement complet (référentiel CIS) non appliqué. À noter comme pistes d'amélioration.

## Sources
- [A1] ANSSI, Recommandations relatives à l'authentification multifacteur et aux mots de passe (2021, mise à jour 2024) : https://cyber.gouv.fr/publications/recommandations-relatives-lauthentification-multifacteur-et-aux-mots-de-passe
- [A2] CNIL, Mots de passe : recommandations pour maîtriser sa sécurité : https://www.cnil.fr/fr/mot-de-passe
