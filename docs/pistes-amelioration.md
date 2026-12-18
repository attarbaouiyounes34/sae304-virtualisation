# Pistes d'amélioration

> **Réalisé par :** équipe (travail de groupe)
> Ce qu'on améliorerait avec plus de temps ou de matériel, et ce que recommandent les retours publics.

## Technique
- **Sortir du nested :** refaire au moins un test sur **matériel réel** (bare metal) pour mesurer de vraies performances (débit disque et réseau, RTO réel) et un vrai comportement de panne, que la virtualisation imbriquée interdit.
- **Migration réelle depuis vSphere :** tester une vraie chaîne V2V (Veeam, NAKIVO, ou l'assistant d'import) sur une VM réellement exportée d'ESXi, pour lever les ND du critère T7 et valider la **requalification de la sauvegarde** et les **pilotes VirtIO** sur Windows.
- **Automatisation (critère E4) :** industrialiser avec **Ansible** (configuration) et **Packer** (images), pour une migration reproductible par lots (voir `annexes/automatisation-ansible-packer.md`).
- **Durcissement :** appliquer un référentiel **CIS** par solution et déployer la **MFA** sur les accès.
- **Hyper-V à 3 nœuds :** finir HyperV-3 (sysprep, cluster, S2D) et créer la VM Windows (bloquée par le manque de stockage) pour compléter P02 et P08.

## Méthode et rendu
- **Finaliser les fiches** `docs/documentation/*` (encore des points « non vérifié » en v0.1).
- **Valider la notation** en relecture croisée et **affiner F2/F3 + le TCO** avec de vrais devis revendeur et des heures de migration mesurées (le modèle actuel est fondé sur des sources publiques).
- **Élargir la mini-enquête** (une seule réponse directe aujourd'hui) et confirmer l'écosystème et le support francophone par solution.

## Inspiré des retours publics (veille)
- Les guides de migration insistent sur la **fenêtre de bascule** (la couverture de sauvegarde y est la plus faible) et sur les **pilotes VirtIO Windows à installer avant** : à intégrer comme checklist de migration.
- Les migrations réelles se font **par lots, plateformes en parallèle**, pas d'un bloc : un plan de bascule progressif serait un plus pour le rapport.
