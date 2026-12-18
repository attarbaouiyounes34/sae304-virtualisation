# Notation croisee : justification des notes

> **Realise par :** Younes, Maxime et Florent (travail de groupe)
> **Proposition a valider en relecture croisee** (regle du bareme : chaque note est attribuee par un autre technicien que le titulaire, avec preuve). Notes deduites des tests (`docs/annexes/`, `data/resultats-tests.csv`), du bareme (`docs/methodologie/02-bareme-notation.md`) et de la documentation (`docs/documentation/`). ND = non determine, jamais 0.

Echelle /5. Les scores chiffres sont dans `data/scores-solutions-detail.csv`.

## Proxmox  (pondere 4.32/5, 2 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | 4 | HA ha-manager, redemarrage auto teste (P10) ; nested, 1 essai |
| T2 Migration a chaud | 5 | Migration a chaud avec ET sans stockage partage (P06) |
| T3 Stockage | 5 | ZFS replique + NFS + Ceph natifs ; panne d'un noeud testee sans perte (P05/P10) |
| T4 Replication/PRA | 4 | Replication ZFS native, intervalle 5 min testee ; bascule non chronometree |
| T5 Snapshots/sauvegarde | 5 | Snapshots + sauvegarde PBS planifiable ; restauration testee, empreinte OK (P08) |
| T6 Reseau | 4 | VLAN + trunk + isolation verifies (P03), en CLI ; SR-IOV en DOC |
| T7 Migration depuis vSphere | 3 | Import OVF integre (qm importovf) ; essai synthetique, vrai export vSphere ND |
| S1 Chiffrement | 3 | Chiffrement disques (LUKS/ZFS) et PBS, TLS admin (DOC) ; non tout teste |
| S2 Comptes/2FA/journaux | 4 | RBAC fin + AD/LDAP + journaux + 2FA TOTP natif (DOC) |
| S3 Isolation/durcissement | 4 | Pare-feu integre, separation gestion/stockage/VM, correctifs dates (DOC) |
| S4 Souverainete | 5 | Editeur UE (Autriche), fonctionnement hors ligne |
| E1 Installation | 4 | Installation rapide, 2 pieges mineurs (note 4/5 par Florent) |
| E2 Prise en main | 4 | 5 taches CLI 0,8-4,2 s ; interface claire ; 1 technicien, 1 essai |
| E3 Supervision | 4 | Metriques natives + alertes, export Prometheus/SNMP (DOC) |
| E4 API/automatisation | 5 | API REST + provider Terraform/Ansible maintenus |
| E5 Mises a jour | 4 | Vidage d'hote + MAJ sans arret VM (DOC) |
| F1 Cout recurrent | 5 | Sans abonnement obligatoire, support optionnel (estime, a affiner) |
| F2 Couts ponctuels | ND | A chiffrer depuis 05-cadre-financier.md |
| F3 Cout de competence | ND | A chiffrer (cout de competence) |
| G1 Ouverture/reversibilite | 5 | Formats ouverts (qcow2, raw), export/import, open source |
| G2 Perennite | 4 | Editeur stable, communaute large, feuille de route publique |
| G3 Ecosysteme/support | 4 | Veeam et outils compatibles, integrateurs FR, communaute active |
| G4 Previsibilite tarifaire | 4 | Modele stable, sans multiplicateurs de coeurs |

## XCP-ng  (pondere 3.65/5, 2 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | 4 | HA avec disque heartbeat, VM relancee en 127 s (P10) ; 1 essai |
| T2 Migration a chaud | 5 | Migration a chaud avec ET sans stockage partage (P06) |
| T3 Stockage | 3 | SR NFS partage teste ; XOSTOR (hyperconverge) exige 3 hotes, non teste a 2 noeuds |
| T4 Replication/PRA | 3 | Replication via Xen Orchestra (outil a part) ; RPO reglable (DOC) |
| T5 Snapshots/sauvegarde | 4 | Snapshots + sauvegarde xe (.xva) restauree, empreinte OK ; planification via XO (poste a part) |
| T6 Reseau | 4 | VLAN + isolation verifies (P03), Open vSwitch ; SR-IOV en DOC |
| T7 Migration depuis vSphere | 3 | Import OVA + V2V via Xen Orchestra ; import OVA fait, vrai export vSphere ND |
| S1 Chiffrement | 2 | Chiffrement reseau (OVS IPsec) ; sauvegarde xe non chiffree nativement |
| S2 Comptes/2FA/journaux | 3 | RBAC via Xen Orchestra, AD/LDAP ; 2FA selon version |
| S3 Isolation/durcissement | 3 | Separation reseaux manuelle ; dom0 a durcir ; correctifs publies (DOC) |
| S4 Souverainete | 5 | Editeur UE (Vates, France), hors ligne |
| E1 Installation | 4 | Installation nested OK ; XO a deployer a part |
| E2 Prise en main | 3 | 5 taches via xe ; courbe d'apprentissage (different de KVM) ; 1 essai |
| E3 Supervision | 3 | Metriques via Xen Orchestra ; alertes selon version |
| E4 API/automatisation | 4 | CLI xe complete + xo-cli + provider Terraform via XO |
| E5 Mises a jour | 4 | Rolling pool update via XO sans arret ; LTS documente |
| F1 Cout recurrent | 5 | XCP-ng gratuit ; XOA/support optionnels (estime, a affiner) |
| F2 Couts ponctuels | ND | A chiffrer depuis 05-cadre-financier.md |
| F3 Cout de competence | ND | A chiffrer (cout de competence) |
| G1 Ouverture/reversibilite | 4 | Open source ; export XVA proprietaire mais VMDK/VHD via XO |
| G2 Perennite | 3 | Vates actif mais acteur plus petit ; dependance a un editeur |
| G3 Ecosysteme/support | 3 | Veeam a venir ; support Vates FR ; ecosysteme plus reduit |
| G4 Previsibilite tarifaire | 4 | Gratuit + support optionnel ; stable |

## Hyper-V  (pondere 3.59/5, 2 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | 4 | Cluster de basculement, redemarrage auto (P10) ; nested fragile |
| T2 Migration a chaud | 4 | Live migration testee (P06) ; sans stockage partage non confirme |
| T3 Stockage | 3 | S2D natif (DOC) + SMB/iSCSI ; exige edition Datacenter, mesure limitee (incident stockage) |
| T4 Replication/PRA | 4 | Hyper-V Replica natif, RPO jusqu'a 30 s (DOC) ; P09 non mesure |
| T5 Snapshots/sauvegarde | 4 | Export/Import natif a chaud, restauration testee, empreinte OK (P08 VM-L) ; chiffrement/planif non testes, VM-W ND |
| T6 Reseau | 3 | VLAN + isolation OK mais sur vSwitch prive (pas de trunk physique) (P03) |
| T7 Migration depuis vSphere | 2 | Chaine VMDK->VHDX via qemu-img (tiers), >=2 interventions ; essai synthetique, T7 ND |
| S1 Chiffrement | 4 | BitLocker + VM blindees + sauvegarde + TLS, natif Windows (DOC) |
| S2 Comptes/2FA/journaux | 5 | AD natif, RBAC, 2FA (AD/MFA), audit Windows (DOC) |
| S3 Isolation/durcissement | 4 | Pare-feu Windows, separation, correctifs mensuels dates (DOC) |
| S4 Souverainete | 1 | Editeur hors UE (US) + activation/licence en ligne |
| E1 Installation | 4 | Role installe en 1 redemarrage ; nested fragile, SID a gerer (note 4/5 par Maxime) |
| E2 Prise en main | 3 | 5 taches PowerShell 1,1-10,8 s (3 essais) ; VM-W ND ; 1 technicien |
| E3 Supervision | 4 | Compteurs Windows + WAC + SCOM ; export (DOC) |
| E4 API/automatisation | 4 | PowerShell complet + DSC ; Terraform/Ansible via provider |
| E5 Mises a jour | 4 | Cluster-Aware Updating sans arret (DOC) |
| F1 Cout recurrent | 3 | Inclus dans Windows Server mais licences Windows Datacenter a payer |
| F2 Couts ponctuels | ND | A chiffrer depuis 05-cadre-financier.md |
| F3 Cout de competence | ND | A chiffrer (cout de competence) |
| G1 Ouverture/reversibilite | 3 | VHDX ouvert mais ecosysteme ferme ; export/import Windows |
| G2 Perennite | 5 | Microsoft, gouvernance claire, support long documente |
| G3 Ecosysteme/support | 5 | Tous outils majeurs, integrateurs, support (DOC) |
| G4 Previsibilite tarifaire | 3 | Licences Windows par coeur ; hausses documentees mais pas brutales |

## vSphere  (pondere 3.42/5, 7 ND)

| Critere | Note | Justification |
|---|---|---|
| T1 HA | ND | MESURE, non teste (pas de licence) |
| T2 Migration a chaud | ND | MESURE, non teste |
| T3 Stockage | 5 | DOC : vSAN hyperconverge + SAN + NFS (reference) ; non mesure |
| T4 Replication/PRA | 3 | DOC : vSphere Replication / SRM, licence supplementaire |
| T5 Snapshots/sauvegarde | 4 | DOC : snapshots + sauvegarde via Veeam (tiers repandu) ; non mesure |
| T6 Reseau | 5 | DOC : vDS, NSX (SDN), SR-IOV (reference) ; non mesure |
| T7 Migration depuis vSphere | ND | Non applicable (migration depuis vSphere) |
| S1 Chiffrement | 4 | DOC : VM Encryption + vSAN encryption + TLS |
| S2 Comptes/2FA/journaux | 5 | DOC : SSO, roles fins, 2FA, audit (reference) |
| S3 Isolation/durcissement | 4 | DOC : separation et durcissement documentes |
| S4 Souverainete | 1 | Editeur hors UE (US) + activation en ligne |
| E1 Installation | ND | MESURE, non teste |
| E2 Prise en main | ND | MESURE, non teste |
| E3 Supervision | 5 | DOC : vCenter + alarmes + API (reference) |
| E4 API/automatisation | 5 | DOC : API complete + Terraform/PowerCLI (reference) |
| E5 Mises a jour | 4 | DOC : vSphere Lifecycle Manager ; MAJ plus frequentes (enquete) |
| F1 Cout recurrent | 1 | Reference de cout (licences Broadcom en hausse) |
| F2 Couts ponctuels | ND | A chiffrer depuis 05-cadre-financier.md |
| F3 Cout de competence | ND | A chiffrer (cout de competence) |
| G1 Ouverture/reversibilite | 2 | OVF export mais formats et outils proprietaires |
| G2 Perennite | 3 | Produit mature mais rachat Broadcom aux consequences tarifaires (risque documente) |
| G3 Ecosysteme/support | 4 | Ecosysteme le plus large mais support juge difficile (enquete W05) |
| G4 Previsibilite tarifaire | 1 | Changement de modele majeur recent (Broadcom), fortes hausses documentees |
