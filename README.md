# SAÉ 3.04 : infrastructure virtualisée

Alternatives open source à VMware vSphere Enterprise pour échapper au vendor lock-in. Trois techniciens, trois Dell, virtualisation imbriquée (nested) sur un socle Proxmox VE.

## Équipe

| Technicien | GitHub | Rôle | Branche |
|---|---|---|---|
| Younes | [@attarbaouiyounes34](https://github.com/attarbaouiyounes34) | XCP-ng 8.3 + Xen Orchestra | `younes/xcpng` |
| Maxime | [@zombiexcool](https://github.com/zombiexcool) | Hyper-V sur Windows Server | `maxime/hyperv` |
| Florent | [@florentyoussef-crypto](https://github.com/florentyoussef-crypto) | ESXi nested (témoin), stockage, socle Proxmox | `florent/esxi-stockage` |

Proxmox VE est le **socle commun** des trois solutions comparées. Côté vSphere : **vCenter et les fonctions de cluster restent documentaires** (pas de licence) ; seul un **ESXi standalone** sert de **témoin limité** (licence d'évaluation 60 jours, un hôte, sans cluster).

## Par où commencer

- **[Index complet de la documentation](docs/README.md)** — toute l'arborescence `docs/` avec une description par fichier.
- **Choix du projet** : [Plan C retenu](docs/plan-C.md) · [Pourquoi les plans A et B ont été écartés](docs/pourquoi-plan-C.md).
- **Évaluations chiffrées** : [choix du plan](docs/evaluation-plans.md) · [choix du scénario](docs/evaluation-scenarios.md) (diagrammes en araignée).
- **Méthode** : [dossier méthodologie](docs/methodologie/) — grille de critères, barème, protocole, TCO, limites.
- **Fiches par solution** : [Proxmox](docs/documentation/proxmox/) · [Hyper-V](docs/documentation/hyperv/) · [XCP-ng](docs/documentation/xcpng/).
- **Spécialités** : [comparatif stockage](docs/stockage/) · [référence vSphere](docs/vsphere-reference/) · [mini-enquête](docs/enquete/).
- **Mise en place** : [socle Proxmox](docs/Proxmox.md) · [accès distant Tailscale](docs/tailscale-config.md).
- **Preuves et suivi** : [annexes](docs/annexes/) · [données (temps, scores)](data/) · [rapport](docs/rapport.md) · [contribuer](CONTRIBUTING.md).

## Arborescence du dépôt

```
docs/
  plan-C.md, pourquoi-plan-C.md          choix du plan retenu / plans écartés
  evaluation-plans.md, evaluation-scenarios.md   évaluations chiffrées + diagrammes radar
  rapport.md                             rapport final (source du PDF)
  methodologie/                          grille, barème, protocole, TCO, limites (voir son README)
  documentation/                         fiches DOC par solution : proxmox/, hyperv/, xcpng/
  annexes/                               guides d'installation et journaux de tests (preuves)
  stockage/                              comparatif ZFS / Ceph / NFS-iSCSI
  vsphere-reference/                     référence vSphere documentaire (grille, sources)
  enquete/                               mini-enquête + veille web
  Proxmox.md                             socle Proxmox (installation, ZFS, cluster)
  tailscale-config.md                    accès distant au labo
  images/, schemas/                      captures d'écran et schémas
data/
  temps.csv + temps-<nom>.csv            suivi du temps (complet et par personne)
  criteres.csv, scores-*.csv             grille de notation et scores (source des radars)
scripts/
  radar.py                               génère les diagrammes en araignée
configs/                                 configurations réseau réellement utilisées
CONTRIBUTING.md                          conventions de branches, commits et pull requests
```

## Règles

- Une branche par personne et par thème.
- Commits : `type(zone): message [KAN-xx]`, fusion des pull requests avec « Create a merge commit ».
- Chaque session : mettre à jour `data/temps.csv`.
- Aucun mot de passe, clé ou token dans le dépôt.
