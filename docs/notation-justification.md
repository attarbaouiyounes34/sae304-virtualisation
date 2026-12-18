# Notation croisee : justification des notes

> **Realise par :** Younes, Maxime et Florent (travail de groupe)
> **Proposition a valider en relecture croisee.** Notes deduites des tests (`docs/annexes/`), du bareme (`docs/methodologie/02-bareme-notation.md`), de la documentation (`docs/documentation/`) et du TCO (`docs/methodologie/tco-profil-A.md`). ND = non determine, jamais 0. Echelle /5.

> **Sensibilite (important) :** l'avance de Proxmox est robuste. En revanche XCP-ng, Hyper-V et vSphere sont tres proches et le classement entre eux depend des **hypotheses F2/F3 non sourcees** (cout de migration et de competence). Si on neutralise F2 et F3 (poids egaux), XCP-ng et Hyper-V reviennent au coude a coude.

## Proxmox  (pondere 4.11/5, 0 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | 4 | HA ha-manager, redemarrage auto (P10) ; nested |
| T2 Migration a chaud | 5 | Migration a chaud avec ET sans stockage partage (P06) |
| T3 Stockage | 5 | ZFS replique + NFS + Ceph ; panne d'un noeud testee sans perte (P05/P10) |
| T4 Replication/PRA | 4 | Replication ZFS native 5 min ; bascule non chronometree |
| T5 Snapshots/sauvegarde | 5 | Snapshots + PBS planifiable ; restauration testee, empreinte OK (P08) |
| T6 Reseau | 4 | VLAN + trunk + isolation (P03) en CLI ; SR-IOV DOC |
| T7 Migration depuis vSphere | 3 | Import OVF integre ; essai synthetique, vrai export vSphere ND |
| S1 Chiffrement | 3 | Chiffrement LUKS/ZFS et PBS, TLS (DOC) |
| S2 Comptes/2FA/journaux | 4 | RBAC + AD/LDAP + journaux + 2FA TOTP (DOC) |
| S3 Isolation/durcissement | 4 | Pare-feu integre, separation reseaux, correctifs dates (DOC) |
| S4 Souverainete | 5 | Editeur UE (Autriche), hors ligne |
| E1 Installation | 4 | Install rapide, 2 pieges mineurs (4/5 Florent) |
| E2 Prise en main | 4 | 5 taches CLI 0,8-4,2 s ; 1 essai |
| E3 Supervision | 4 | Metriques + alertes, export Prometheus/SNMP (DOC) |
| E4 API/automatisation | 5 | API REST + Terraform/Ansible maintenus |
| E5 Mises a jour | 4 | Vidage d'hote + MAJ sans arret VM (DOC) |
| F1 Cout recurrent | 4 | TCO 5 ans ~8 250 EUR (Standard+PBS) vs ~30 000 vSphere |
| F2 Couts ponctuels | 3 | HYPOTHESE : migration ~40 VM + formation Linux/CLI ; a affiner |
| F3 Cout de competence | 3 | HYPOTHESE : competences en hausse mais moins repandues |
| G1 Ouverture/reversibilite | 5 | Formats ouverts (qcow2, raw), open source |
| G2 Perennite | 4 | Editeur stable, communaute large, feuille de route publique |
| G3 Ecosysteme/support | 4 | Veeam et outils compatibles, integrateurs FR |
| G4 Previsibilite tarifaire | 4 | Modele stable, sans multiplicateurs de coeurs |

## XCP-ng  (pondere 3.46/5, 0 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | 4 | HA disque heartbeat, VM relancee 127 s (P10) ; 1 essai |
| T2 Migration a chaud | 5 | Migration a chaud avec ET sans stockage partage (P06) |
| T3 Stockage | 3 | SR NFS teste ; XOSTOR exige 3 hotes, non teste a 2 noeuds |
| T4 Replication/PRA | 3 | Replication via Xen Orchestra (outil a part) ; RPO reglable (DOC) |
| T5 Snapshots/sauvegarde | 4 | Snapshots + sauvegarde xe (.xva) restauree, empreinte OK ; planif via XO |
| T6 Reseau | 4 | VLAN + isolation (P03), Open vSwitch ; SR-IOV DOC |
| T7 Migration depuis vSphere | 3 | Import OVA + V2V via XO ; OVA fait, vrai export vSphere ND |
| S1 Chiffrement | 2 | Chiffrement reseau (OVS IPsec) ; sauvegarde xe non chiffree |
| S2 Comptes/2FA/journaux | 3 | RBAC via XO, AD/LDAP ; 2FA selon version |
| S3 Isolation/durcissement | 3 | Separation manuelle ; dom0 a durcir ; correctifs publies (DOC) |
| S4 Souverainete | 5 | Editeur UE (Vates, France), hors ligne |
| E1 Installation | 4 | Install nested OK ; XO a deployer a part |
| E2 Prise en main | 3 | 5 taches via xe ; courbe d'apprentissage (different de KVM) |
| E3 Supervision | 3 | Metriques via XO ; alertes selon version |
| E4 API/automatisation | 4 | CLI xe + xo-cli + Terraform via XO |
| E5 Mises a jour | 4 | Rolling pool update via XO sans arret ; LTS |
| F1 Cout recurrent | 4 | TCO 5 ans ~10 000 EUR (Vates Essential 2000/an) vs ~30 000 vSphere |
| F2 Couts ponctuels | 3 | HYPOTHESE : migration ~40 VM (V2V) + formation Xen/xe |
| F3 Cout de competence | 2 | HYPOTHESE : competences les plus rares des quatre |
| G1 Ouverture/reversibilite | 4 | Open source ; export XVA proprietaire mais VMDK/VHD via XO |
| G2 Perennite | 3 | Vates actif mais acteur plus petit ; dependance |
| G3 Ecosysteme/support | 3 | Veeam a venir ; support Vates FR ; ecosysteme plus reduit |
| G4 Previsibilite tarifaire | 4 | Gratuit + support optionnel ; stable |

## Hyper-V  (pondere 3.62/5, 0 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | 4 | Cluster de basculement, redemarrage auto (P10) ; nested fragile |
| T2 Migration a chaud | 4 | Live migration (P06) ; sans stockage partage non confirme |
| T3 Stockage | 3 | S2D (DOC) + SMB/iSCSI ; exige Datacenter, mesure limitee |
| T4 Replication/PRA | 4 | Hyper-V Replica natif, RPO jusqu'a 30 s (DOC) |
| T5 Snapshots/sauvegarde | 4 | Export/Import natif a chaud (P08 VM-L) ; chiffrement/planif non testes, VM-W ND |
| T6 Reseau | 3 | VLAN + isolation sur vSwitch prive (pas de trunk physique) (P03) |
| T7 Migration depuis vSphere | 2 | VMDK->VHDX via qemu-img (tiers), >=2 interventions ; synthetique, T7 ND |
| S1 Chiffrement | 4 | BitLocker + VM blindees + TLS, natif Windows (DOC) |
| S2 Comptes/2FA/journaux | 5 | AD natif, RBAC, 2FA, audit Windows (DOC) |
| S3 Isolation/durcissement | 4 | Pare-feu Windows, separation, correctifs mensuels (DOC) |
| S4 Souverainete | 1 | Editeur hors UE + activation en ligne |
| E1 Installation | 4 | Role en 1 redemarrage ; nested fragile, SID a gerer (4/5 Maxime) |
| E2 Prise en main | 3 | 5 taches PowerShell 1,1-10,8 s (3 essais) ; VM-W ND |
| E3 Supervision | 4 | Compteurs Windows + WAC + SCOM (DOC) |
| E4 API/automatisation | 4 | PowerShell + DSC ; Terraform/Ansible via provider |
| E5 Mises a jour | 4 | Cluster-Aware Updating sans arret (DOC) |
| F1 Cout recurrent | 3 | TCO 5 ans ~18 800 EUR (Datacenter perpetuel) + CAL ; marginal si Windows deja la |
| F2 Couts ponctuels | 3 | HYPOTHESE : migration ~40 VM ; formation faible si equipe Windows |
| F3 Cout de competence | 5 | HYPOTHESE : administrateurs Windows tres repandus |
| G1 Ouverture/reversibilite | 3 | VHDX ouvert mais ecosysteme ferme |
| G2 Perennite | 5 | Microsoft, gouvernance claire, support long |
| G3 Ecosysteme/support | 5 | Tous outils majeurs, integrateurs, support (DOC) |
| G4 Previsibilite tarifaire | 3 | Licences Windows par coeur ; hausses documentees |

## vSphere  (pondere 3.61/5, 5 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | ND | MESURE, non teste (pas de licence) |
| T2 Migration a chaud | ND | MESURE, non teste |
| T3 Stockage | 5 | DOC : vSAN + SAN + NFS (reference) ; non mesure |
| T4 Replication/PRA | 3 | DOC : vSphere Replication / SRM, licence sup. |
| T5 Snapshots/sauvegarde | 4 | DOC : snapshots + Veeam ; non mesure |
| T6 Reseau | 5 | DOC : vDS, NSX, SR-IOV (reference) ; non mesure |
| T7 Migration depuis vSphere | ND | Non applicable (migration depuis vSphere) |
| S1 Chiffrement | 4 | DOC : VM/vSAN Encryption + TLS |
| S2 Comptes/2FA/journaux | 5 | DOC : SSO, roles fins, 2FA, audit (reference) |
| S3 Isolation/durcissement | 4 | DOC : separation et durcissement documentes |
| S4 Souverainete | 1 | Editeur hors UE + activation en ligne |
| E1 Installation | ND | MESURE, non teste |
| E2 Prise en main | ND | MESURE, non teste |
| E3 Supervision | 5 | DOC : vCenter + alarmes + API (reference) |
| E4 API/automatisation | 5 | DOC : API + Terraform/PowerCLI (reference) |
| E5 Mises a jour | 4 | DOC : Lifecycle Manager ; MAJ plus frequentes (enquete) |
| F1 Cout recurrent | 1 | Reference de cout (VVF ~135 USD/coeur/an, plancher 72 conteste) |
| F2 Couts ponctuels | 5 | Rester sur vSphere = pas de cout de migration |
| F3 Cout de competence | 5 | HYPOTHESE : competences VMware largement disponibles (enquete) |
| G1 Ouverture/reversibilite | 2 | OVF export mais formats/outils proprietaires |
| G2 Perennite | 3 | Mature mais rachat Broadcom aux consequences tarifaires |
| G3 Ecosysteme/support | 4 | Ecosysteme le plus large mais support juge difficile (enquete W05) |
| G4 Previsibilite tarifaire | 1 | Changement de modele majeur (Broadcom), fortes hausses |
