# SAÉ 3.04 : infrastructure virtualisée

Alternatives open source à VMware vSphere Enterprise pour échapper au vendor lock-in. Trois techniciens, trois Dell, virtualisation imbriquée (nested) sur un socle Proxmox VE.

| Technicien | GitHub | Rôle | Branche |
|---|---|---|---|
| Younes | [@attarbaouiyounes34](https://github.com/attarbaouiyounes34) | XCP-ng 8.3 + Xen Orchestra | `younes/xcpng` |
| Maxime | [@zombiexcool](https://github.com/zombiexcool) | Hyper-V sur Windows Server | `maxime/hyperv` |
| Florent | [@florentyoussef-crypto](https://github.com/florentyoussef-crypto) | Proxmox VE nested, stockage, référence vSphere | `florent/esxi-stockage` |

vSphere est une référence **documentaire, non testée** (pas de licence) : chaque valeur cite une source datée.

## Documentation

| Guide | Contenu |
|---|---|
| [Plan C](docs/plan-C.md) | architecture retenue, répartition, protocole de test, limites du nested |
| [Pourquoi le plan C](docs/pourquoi-plan-C.md) | pourquoi les plans A et B ont été écartés |
| [Méthodologie](docs/methodologie/) | grille de critères, barème, protocole de test, cadre financier |
| [Socle Proxmox](docs/Proxmox.md) | installation, ZFS, cluster, notes du socle commun |
| [Accès distant Tailscale](docs/tailscale-config.md) | deux subnet routers LXC, accès au labo depuis l'extérieur, test de bascule |
| [Référence vSphere](docs/vsphere-reference/) | fonctionnalités et tarifs, sources datées |
| [Comparatif stockage](docs/stockage/comparatif-stockage.md) | ZFS, Ceph, NFS/iSCSI |
| [Annexes](docs/annexes/_TEMPLATE.md) | modèle d'annexe : technicien, date, temps passé, ticket Jira |
| [Mini-enquête](docs/enquete/) | retours de professionnels et d'anciens étudiants |
| [Données](data/) | temps passé, scores des plans et des scénarios |
| [Diagrammes](scripts/radar.py) | génération des diagrammes en araignée |
| [Contribuer](CONTRIBUTING.md) | branches, commits, pull requests |

## Règles

- Une branche par personne et par thème, jamais de commit direct sur `main`.
- Commits : `type(zone): message [KAN-xx]`, fusion des PR avec « Create a merge commit ».
- Chaque session : mettre à jour `data/temps.csv`.
- Aucun mot de passe, clé ou token dans le dépôt.
