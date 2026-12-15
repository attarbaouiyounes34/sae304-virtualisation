# SAÉ 3.04 — Des alternatives à VMware vSphere

**En une phrase :** depuis le rachat de VMware par Broadcom, les licences vSphere coûtent beaucoup plus cher. On a donc testé *pour de vrai* trois autres solutions de virtualisation — **Proxmox VE**, **XCP-ng** et **Hyper-V** — pour voir laquelle pourrait remplacer vSphere dans une salle comme la nôtre, et à quel prix.

Trois techniciens, trois serveurs Dell, le tout monté en **virtualisation imbriquée** (chaque hyperviseur tourne dans une VM) sur un socle **Proxmox** commun. vSphere sert de **référence** : vCenter est documenté (pas de licence au département) et un ESXi « témoin » limité sert de point de comparaison.

> BUT Réseaux & Télécoms — IUT de Béziers · rendu Classroom le **11/12/2026**.

---

## 👥 L'équipe

| Technicien | GitHub | Sa partie |
|---|---|---|
| **Younes** | [@attarbaouiyounes34](https://github.com/attarbaouiyounes34) | XCP-ng + coordination (README, GitHub, Jira) |
| **Maxime** | [@zombiexcool](https://github.com/zombiexcool) | Hyper-V : cluster, stockage S2D, migration, haute dispo |
| **Florent** | [@florentyoussef-crypto](https://github.com/florentyoussef-crypto) | Proxmox nested, stockage, réseau (Cisco/HPE), référence vSphere |

---

## 📖 À lire en premier (dans l'ordre)

Si vous découvrez le projet, suivez ce parcours :

1. **Pourquoi ce projet et comment on s'y prend** → [`docs/plan-C.md`](docs/plan-C.md) (le plan retenu) et [`docs/pourquoi-plan-C.md`](docs/pourquoi-plan-C.md) (pourquoi on a écarté les autres pistes).
2. **Comment on note** → [`docs/methodologie/`](docs/methodologie/) : la [grille de critères](docs/methodologie/01-grille-criteres.md), le [barème](docs/methodologie/02-bareme-notation.md) et le [protocole des tests](docs/methodologie/03-protocole-test.md).
3. **Les résultats des tests** (ce qu'on a réellement mesuré sur le banc) :
   - 🟩 Proxmox VE → [`journal`](docs/annexes/proxmox-nested-journal-tests.md) · [guide d'install](docs/annexes/proxmox-nested-guide-installation.md)
   - 🟦 Hyper-V → [`journal`](docs/annexes/hyperv-journal-tests.md) · [guide d'install](docs/annexes/hyperv-guide-installation.md)
   - 🟧 XCP-ng → [`journal`](docs/annexes/xcpng-journal-tests.md) · [guide d'install](docs/annexes/xcpng-guide-installation.md)
4. **Le réseau de la salle** → [`docs/infra-reseau-cr.md`](docs/infra-reseau-cr.md) : câblage, VLAN, agrégats LACP, routeur/NAT, DNS, sauvegardes PBS et la carte 3D « iso2mesh ».
5. **Les comparaisons chiffrées** → [choix du plan](docs/evaluation-plans.md) et [choix du scénario](docs/evaluation-scenarios.md) (diagrammes en araignée), et le [comparatif stockage](docs/stockage/comparatif-stockage.md).
6. **L'avis des pros** → [`docs/enquete/`](docs/enquete/) : mini-enquête auprès d'intervenants + veille web.
7. **Le rapport final** → [`docs/rapport.md`](docs/rapport.md).

👉 **Index complet et détaillé de toute la doc : [`docs/README.md`](docs/README.md).**

---

## 🗂️ Où est quoi, en bref

```
docs/
├── plan-C.md, pourquoi-plan-C.md   → le choix du projet
├── methodologie/                   → critères, barème, protocole des tests
├── annexes/                        → guides d'install + journaux de tests (Proxmox, Hyper-V, XCP-ng)
├── infra-reseau-cr.md              → compte rendu réseau (Cisco / HPE / Proxmox)
├── evaluation-*.md                 → comparaisons notées (radars)
├── stockage/                       → comparatif des solutions de stockage
├── enquete/                        → mini-enquête pro + veille web
├── vsphere-reference/              → ce qui sert de référence vSphere
├── images/                         → captures (infra, hyperv) + radars
└── rapport.md                      → le rapport
data/                               → mesures, temps passé, scores (CSV)
```

---

## 🤝 Contribuer

Une branche par personne (`younes/…`, `maxime/…`, `florent/…`), commits au format
`type(zone): message [KAN-xx]`, et fusion dans `main` par pull request. Le suivi des tâches est sur Jira (projet **KAN**).
