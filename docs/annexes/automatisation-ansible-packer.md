# Automatisation (Ansible / Packer) : concept et intérêt pour une sortie de VMware

> **Réalisé par :** Younes, Maxime et Florent (travail de groupe)
> **Bonus non réalisé** faute de temps (les 9 tests prioritaires d'abord). Note de cadrage : le concept et son intérêt dans le contexte du projet (critère E4, traité en DOC).

## Le concept
- **Packer** (HashiCorp) construit des images de VM (modèles) de façon **reproductible**, à partir d'un fichier texte : la même recette produit une image pour Proxmox, XCP-ng, Hyper-V ou vSphere.
- **Ansible** configure machines et services **sans agent**, en décrivant l'état voulu dans des fichiers (playbooks). Il pilote aussi bien un hôte Proxmox, un pool XCP-ng (API / `xo`) qu'un cluster Hyper-V (WinRM / PowerShell).

## Pourquoi c'est utile pour sortir de VMware
- **Migration de masse :** recréer ~40 VM à la main est long et source d'erreurs ; un playbook rejoue la configuration à l'identique sur la nouvelle plateforme.
- **Réversibilité / indépendance :** décrire l'infra en texte réduit le verrouillage (critère G1) ; on peut reconstruire ailleurs.
- **Images homogènes :** Packer produit un modèle unique décliné par solution, utile pour comparer à configuration identique.
- **Reproductibilité :** la bascule devient testable et rejouable (labo puis production), ce que la veille présente comme une bonne pratique (migration par lots, plateformes en parallèle).

## Pourquoi on ne l'a pas fait
Périmètre et temps. Les trois solutions exposent une API ou une CLI compatible (Terraform / Ansible pour Proxmox, `xo` / `xe` pour XCP-ng, PowerShell / DSC pour Hyper-V) : le critère **E4 (API / automatisation)** est donc noté en **DOC**, pas mesuré.
