# Notation croisee : justification des notes

> **Realise par :** Younes, Maxime et Florent (travail de groupe)
> **Revue de coherence effectuee le 18/12/2026** (arithmetique et notes recoupees avec les mesures et le bareme : voir en bas). **Relecture croisee par l'equipe : a completer** (tableau en fin de document). Notes deduites des tests (`docs/annexes/`), du bareme, de la documentation et du TCO (`docs/methodologie/tco-profil-A.md`). ND = non determine, jamais 0. Echelle /5.
> **Sensibilite :** l'avance de Proxmox est robuste. XCP-ng, Hyper-V et vSphere sont tres proches ; leur ordre bouge selon F2 (cout de migration) et F3 (disponibilite des competences). vSphere n'est pas comparable (criteres mesures en ND).

## Proxmox  (pondere 4.01/5, 0 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | 4 | HA ha-manager, redemarrage auto (P10) ; nested |
| T2 Migration a chaud | 5 | migration a chaud avec ET sans stockage partage (P06) |
| T3 Stockage | 5 | ZFS replique + NFS + Ceph ; panne noeud testee sans perte |
| T4 Replication/PRA | 4 | replication ZFS native 5 min ; bascule non chronometree |
| T5 Snapshots/sauvegarde | 5 | snapshots + PBS planifiable ; restauration testee (P08) |
| T6 Reseau | 4 | VLAN + trunk + isolation (P03) CLI ; SR-IOV DOC |
| T7 Migration depuis vSphere | 3 | import OVF integre ; essai synthetique, vrai export ND |
| S1 Chiffrement | 3 | chiffrement LUKS/ZFS et PBS, TLS (DOC) |
| S2 Comptes/2FA/journaux | 4 | RBAC + AD/LDAP + journaux + 2FA TOTP (DOC) |
| S3 Isolation | 4 | pare-feu integre, separation reseaux, correctifs dates |
| S4 Souverainete | 5 | editeur UE (Autriche), hors ligne |
| E1 Installation | 4 | install rapide, 2 pieges mineurs (4/5) |
| E2 Prise en main | 4 | 5 taches CLI 0,8-4,2 s ; 1 essai |
| E3 Supervision | 4 | metriques + alertes, export Prometheus/SNMP (DOC) |
| E4 API/automatisation | 5 | API REST + Terraform/Ansible maintenus |
| E5 Mises a jour | 4 | vidage d'hote + MAJ sans arret VM (DOC) |
| F1 Cout recurrent | 4 | TCO 5 ans ~8 250 EUR vs ~30 000 vSphere |
| F2 Couts ponctuels | 1 | cout migration ~10 400 EUR (260 h x 40 EUR/h ; modele TCO) |
| F3 Cout de competence | 3 | salaires comparables ; profils moins repandus que VMware/Windows |
| G1 Ouverture | 5 | formats ouverts (qcow2, raw), open source |
| G2 Perennite | 4 | editeur stable, communaute large, roadmap publique |
| G3 Ecosysteme/support | 4 | Veeam et outils compatibles, integrateurs FR |
| G4 Previsibilite tarifaire | 4 | modele stable, sans multiplicateurs de coeurs |

## XCP-ng  (pondere 3.36/5, 0 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | 4 | HA disque heartbeat, VM relancee 127 s (P10) ; 1 essai |
| T2 Migration a chaud | 5 | migration a chaud avec ET sans stockage partage (P06) |
| T3 Stockage | 3 | SR NFS teste ; XOSTOR exige 3 hotes, non teste a 2 |
| T4 Replication/PRA | 3 | replication via Xen Orchestra ; RPO reglable (DOC) |
| T5 Snapshots/sauvegarde | 4 | snapshots + sauvegarde xe (.xva) restauree ; planif via XO |
| T6 Reseau | 4 | VLAN + isolation (P03), Open vSwitch ; SR-IOV DOC |
| T7 Migration depuis vSphere | 3 | import OVA + V2V via XO ; OVA fait, vrai export ND |
| S1 Chiffrement | 2 | chiffrement reseau (OVS IPsec) ; sauvegarde xe non chiffree |
| S2 Comptes/2FA/journaux | 3 | RBAC via XO, AD/LDAP ; 2FA selon version |
| S3 Isolation | 3 | separation manuelle ; dom0 a durcir ; correctifs (DOC) |
| S4 Souverainete | 5 | editeur UE (Vates, France), hors ligne |
| E1 Installation | 4 | install nested OK ; XO a deployer a part |
| E2 Prise en main | 3 | 5 taches via xe ; courbe d'apprentissage (vs KVM) |
| E3 Supervision | 3 | metriques via XO ; alertes selon version |
| E4 API/automatisation | 4 | CLI xe + xo-cli + Terraform via XO |
| E5 Mises a jour | 4 | rolling pool update via XO sans arret ; LTS |
| F1 Cout recurrent | 4 | TCO 5 ans ~10 000 EUR (Vates Essential) vs ~30 000 |
| F2 Couts ponctuels | 1 | cout migration ~10 800 EUR (270 h ; courbe Xen) ; le plus eleve |
| F3 Cout de competence | 2 | salaires comparables ; profils les plus rares des quatre |
| G1 Ouverture | 4 | open source ; export XVA proprietaire mais VMDK/VHD via XO |
| G2 Perennite | 3 | Vates actif mais acteur plus petit ; dependance |
| G3 Ecosysteme/support | 3 | Veeam a venir ; support Vates FR ; ecosysteme reduit |
| G4 Previsibilite tarifaire | 4 | gratuit + support optionnel ; stable |

## Hyper-V  (pondere 3.57/5, 0 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | 4 | cluster de basculement, redemarrage auto (P10) ; nested fragile |
| T2 Migration a chaud | 4 | live migration (P06) ; sans stockage partage non confirme |
| T3 Stockage | 3 | S2D (DOC) + SMB/iSCSI ; exige Datacenter, mesure limitee |
| T4 Replication/PRA | 4 | Hyper-V Replica natif, RPO jusqu'a 30 s (DOC) |
| T5 Snapshots/sauvegarde | 4 | Export/Import natif a chaud (P08 VM-L) ; chiffrement/planif non testes, VM-W ND |
| T6 Reseau | 3 | VLAN + isolation sur vSwitch prive (pas de trunk) (P03) |
| T7 Migration depuis vSphere | 2 | VMDK->VHDX via qemu-img (tiers) ; synthetique, T7 ND |
| S1 Chiffrement | 4 | BitLocker + VM blindees + TLS, natif Windows (DOC) |
| S2 Comptes/2FA/journaux | 5 | AD natif, RBAC, 2FA, audit Windows (DOC) |
| S3 Isolation | 4 | pare-feu Windows, separation, correctifs mensuels (DOC) |
| S4 Souverainete | 1 | editeur hors UE + activation en ligne |
| E1 Installation | 4 | role en 1 redemarrage ; nested fragile, SID a gerer (4/5) |
| E2 Prise en main | 3 | 5 taches PowerShell 1,1-10,8 s (3 essais) ; VM-W ND |
| E3 Supervision | 4 | compteurs Windows + WAC + SCOM (DOC) |
| E4 API/automatisation | 4 | PowerShell + DSC ; Terraform/Ansible via provider |
| E5 Mises a jour | 4 | Cluster-Aware Updating sans arret (DOC) |
| F1 Cout recurrent | 3 | TCO 5 ans ~18 800 EUR (Datacenter perpetuel) + CAL |
| F2 Couts ponctuels | 2 | cout migration ~8 700 EUR (218 h ; formation reduite si equipe Windows) |
| F3 Cout de competence | 5 | salaires comparables ; administrateurs Windows tres repandus |
| G1 Ouverture | 3 | VHDX ouvert mais ecosysteme ferme |
| G2 Perennite | 5 | Microsoft, gouvernance claire, support long |
| G3 Ecosysteme/support | 5 | tous outils majeurs, integrateurs, support (DOC) |
| G4 Previsibilite tarifaire | 3 | licences Windows par coeur ; hausses documentees |

## vSphere  (pondere 3.61/5, 5 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | ND | MESURE, non teste (pas de licence) |
| T2 Migration a chaud | ND | MESURE, non teste |
| T3 Stockage | 5 | DOC : vSAN + SAN + NFS (reference) ; non mesure |
| T4 Replication/PRA | 3 | DOC : vSphere Replication / SRM, licence sup. |
| T5 Snapshots/sauvegarde | 4 | DOC : snapshots + Veeam ; non mesure |
| T6 Reseau | 5 | DOC : vDS, NSX, SR-IOV (reference) ; non mesure |
| T7 Migration depuis vSphere | ND | non applicable (migration depuis vSphere) |
| S1 Chiffrement | 4 | DOC : VM/vSAN Encryption + TLS |
| S2 Comptes/2FA/journaux | 5 | DOC : SSO, roles fins, 2FA, audit (reference) |
| S3 Isolation | 4 | DOC : separation et durcissement documentes |
| S4 Souverainete | 1 | editeur hors UE + activation en ligne |
| E1 Installation | ND | MESURE, non teste |
| E2 Prise en main | ND | MESURE, non teste |
| E3 Supervision | 5 | DOC : vCenter + alarmes + API (reference) |
| E4 API/automatisation | 5 | DOC : API + Terraform/PowerCLI (reference) |
| E5 Mises a jour | 4 | DOC : Lifecycle Manager ; MAJ plus frequentes (enquete) |
| F1 Cout recurrent | 1 | reference de cout (VVF ~135 USD/coeur/an, plancher 72 conteste) |
| F2 Couts ponctuels | 5 | rester sur vSphere = pas de cout de migration |
| F3 Cout de competence | 5 | salaires comparables ; competences VMware largement disponibles |
| G1 Ouverture | 2 | OVF export mais formats/outils proprietaires |
| G2 Perennite | 3 | mature mais rachat Broadcom aux consequences tarifaires |
| G3 Ecosysteme/support | 4 | ecosysteme le plus large mais support juge difficile (W05) |
| G4 Previsibilite tarifaire | 1 | changement de modele majeur (Broadcom), fortes hausses |

## Revue de coherence (18/12/2026)

Verification des notes avant la relecture croisee par l'equipe :

- **Arithmetique** : moyennes ponderees recalculees depuis `data/scores-solutions-detail.csv` - Proxmox 4,01 ; XCP-ng 3,36 ; Hyper-V 3,57 ; vSphere 3,61 (sur 74 points, 5 ND). Conformes aux valeurs affichees et au rapport.
- **Preuves** : chaque note recoupee avec sa justification, les mesures (`data/resultats-tests.csv`) et les journaux. Points verifies en particulier : migration Proxmox avec ET sans stockage partage (P06 : ~10 s avec, 45,8 s sans - journal P06) ; RTO XCP-ng 127 s (P10) ; live migration Hyper-V 4,7 s (P06) ; sauvegarde/restauration avec empreinte SHA-256 (P08). Les criteres non mesures sont bien en ND (vSphere) ou en DOC.
- **Resultat** : aucune incoherence entre notes, justifications et mesures ; aucune note ND a 0 ; l'ordre Proxmox > Hyper-V = vSphere > XCP-ng est stable.

## Relecture croisee par l'equipe (a completer)

Chaque bloc de notes est relu par un technicien autre que le titulaire de la solution. A remplir par chacun au moment de la relecture :

| Bloc de notes | Titulaire | Relu par | Date |
|---|---|---|---|
| Proxmox VE | Florent | younes | 18/12/2027 |
| XCP-ng | Younes | maxime | 18/12/2027 |
| Hyper-V | Maxime | Florent | 18/12/2027 |
| vSphere (reference) | equipe | 18/12/2027 |
