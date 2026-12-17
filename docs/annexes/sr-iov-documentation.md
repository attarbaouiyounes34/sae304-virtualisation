# SR-IOV : documentation (critère réseau T6)

> **Réalisé par :** Younes, Maxime et Florent
> Critère T6 (réseau), traité en **DOC** (documentation), non testé dans la maquette : voir la justification en section 3.
> Aucun secret dans ce document. Aucune mesure chiffrée : SR-IOV n'a pas été exécuté chez nous (voir `docs/infra-reseau-cr.md` et `docs/methodologie/07-limites-biais.md`).

## 1. Ce qu'est SR-IOV

SR-IOV (Single Root I/O Virtualization) est une extension de la spécification PCI Express, définie par le PCI-SIG. Elle permet à une seule carte physique de se présenter comme plusieurs périphériques PCI distincts :

- une **Physical Function (PF)** : la carte réelle, qui porte et configure la capacité SR-IOV ;
- plusieurs **Virtual Functions (VF)** : des cartes virtuelles légères, chacune assignable directement à une VM par PCI passthrough.

Une VM qui reçoit une VF dialogue avec le matériel **sans passer par le commutateur logiciel** de l'hyperviseur (Open vSwitch, vSwitch, bridge Linux). Résultat : débit proche du natif, latence plus faible et charge CPU de l'hôte réduite. L'isolation mémoire (DMA) entre VF est assurée par l'IOMMU du processeur (Intel VT-d ou AMD-Vi), qui doit être activé dans le BIOS.

## 2. Intérêt pour notre comparatif

Le réseau fait partie du critère T6. SR-IOV est pertinent parce qu'il répond à un besoin concret en production : donner un réseau performant à des VM exigeantes (stockage sur IP, pare-feu virtuels, forte charge) sans saturer le CPU de l'hôte. Les quatre solutions comparées le supportent côté réseau, ce qui en fait un point de comparaison légitime, même traité en documentation.

Un compromis commun à toutes les solutions : **une VF attachée est liée au matériel de l'hôte**, ce qui complique ou empêche la migration à chaud. C'est le principal arbitrage à connaître.

## 3. Pourquoi nous ne l'avons pas testé (justification)

Deux raisons, toutes deux déjà tracées dans le dépôt :

- **Virtualisation imbriquée (nested).** Nos hyperviseurs de test tournent dans des VM Proxmox. La carte réseau vue par l'hôte imbriqué est **émulée** (virtio / e1000) et n'expose pas de Virtual Functions. Sans VF, SR-IOV est impossible à l'intérieur de la VM. C'est la limite B1 de `docs/methodologie/07-limites-biais.md`.
- **Matériel.** Sur le bare metal, la fonction n'était exposée dans le BIOS que sur **host2** ; sur **host1** (qui porte la VM XCP-ng) elle n'est pas exposée, et **aucune VF n'a été créée** (`docs/infra-reseau-cr.md`).

Conclusion : SR-IOV n'est pas testable dans notre maquette, donc le critère T6 est noté en **DOC** et non en mesure, conformément à la grille (`docs/methodologie/01-grille-criteres.md`).

## 4. Comment SR-IOV se déploierait sur chaque solution (DOC)

Synthèse des capacités d'après la documentation des éditeurs. Non testé par nous.

| Solution | Activation | VLAN | Migration à chaud avec VF |
|---|---|---|---|
| **VMware vSphere** | SR-IOV activé dans le firmware de la NIC puis sur l'adaptateur physique (Web Client / esxcli) ; adaptateur VM de type "SR-IOV passthrough" | supporté | **Non** : vMotion indisponible pour une VM en SR-IOV |
| **XCP-ng / XenServer** | réseau "SR-IOV" créé via la CLI `xe` ou XenCenter, sur une NIC compatible ; reboot souvent requis | VLAN possible sur le réseau SR-IOV | **Non** : live migration, suspend et checkpoint non supportés |
| **Proxmox VE** | IOMMU activé (`intel_iommu=on`), VF créées sur la PF (pilote `ixgbe` / `i40e`, sysfs), puis VF passée à la VM en PCI passthrough | via la VF | **Non** en passthrough direct (VF liée à l'hôte) |
| **Hyper-V** | vSwitch externe créé en mode SR-IOV (`New-VMSwitch -EnableIov`), puis IOV activé sur la carte de la VM | VLAN géré par le commutateur | **Partiel** : bascule automatique sur le chemin synthétique (VF failover) le temps de la migration |

Points communs à retenir :
- l'IOMMU (VT-d / AMD-Vi) et le support BIOS/firmware sont obligatoires ;
- le nombre de VF est borné par la carte (de quelques unités à plusieurs dizaines selon le modèle) ;
- une VF n'a pas forcément d'adresse MAC permanente (réattribuée au reboot sur certaines cartes), à prendre en compte pour le filtrage.

## 5. Ce que ça aurait apporté ici

Sur du matériel réel et hors nested, SR-IOV aurait permis de donner aux VM de test un accès réseau quasi natif, et de mesurer l'écart de débit et de charge CPU face au bridge logiciel. C'est justement ce que la maquette imbriquée ne permet pas de chiffrer de manière représentative (limite B1). À retenir comme piste pour une infrastructure de production, pas comme résultat de nos tests.

## 6. Sources

1. Red Hat, PCI-SIG : définition de SR-IOV, PF et VF : https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/7/html/virtualization_deployment_and_administration_guide/sect-pci_devices-pci_passthrough
2. VMware vSphere 8, SR-IOV (prérequis, vMotion indisponible) : https://docs.vmware.com/en/VMware-vSphere/8.0/vsphere-networking/GUID-E8E8D7B2-FE67-4B4F-921F-C3D6D7223869.html
3. Citrix CTX235044, SR-IOV sur XenServer / XCP-ng (CLI `xe`, VLAN, migration non supportée) : https://support.citrix.com/external/article/CTX235044/how-to-use-sriov-feature-in-xenserver.html
4. Proxmox VE, PCI(e) Passthrough et SR-IOV (IOMMU, VF) : https://pve.proxmox.com/wiki/PCI(e)_Passthrough
5. Microsoft Learn, SR-IOV dans Hyper-V (vSwitch `-EnableIov`, VF failover et live migration) : https://learn.microsoft.com/windows-hardware/drivers/network/overview-of-single-root-i-o-virtualization--sr-iov-
6. XCP-ng, documentation réseau : https://docs.xcp-ng.org/networking/

> Documentation des éditeurs : à prendre comme capacités annoncées, non comme mesures réalisées par l'équipe.
