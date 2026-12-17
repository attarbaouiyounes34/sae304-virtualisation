# XCP-ng : P12, import d'une VM depuis un format VMware (OVA)

> **Technicien :** Younes ATTARBAOUI · **Solution :** XCP-ng 8.3 (nested dans Proxmox) · **Date :** 17/12/2026
> **Ticket Jira :** KAN-63 · **Outil :** Xen Orchestra 5.217 (installé depuis les sources)
> **Statut :** fait avec une OVA publiée pour VMware, **pas avec un export de notre vSphere** (voir « Limites »).

## 1. Ce qui a été fait

| Étape | Horodatage / mesure | Capture |
|---|---|---|
| Installation de Xen Orchestra sur `vm-l2` (Debian 13, 4 Gio) | 15:20 à 16:06 (4 incidents, section 3) | P12-A1 à A5 |
| Relance de XO après fermeture du terminal | 22:48 à 22:50 | P12-01 |
| Ajout du pool `xcpng1` (192.168.20.21, root) dans XO | 22:53 | P12-02 |
| Téléchargement de l'OVA sur le poste | 22:57, 653 Mo | P12-03 |
| Lecture de l'OVA par XO (VM détectée) | avant 23:05:30 | P12-04 |
| **Import vers le SR `NFS-commun`** | **23:05:30 → 23:28:40 = 23 min 10 s (1 390 s)**, source : menu Tasks de XO | P12-05, 06, 07 |
| VM importée, état « Halted » | 23:30 | P12-08 |
| Démarrage : le BIOS trouve le disque | `Boot device: Hard Disk - success.` | P12-09 |
| **Invite `ubuntu login:` atteinte** | **23:34:23** | P12-10 |

Le démarrage n'a pas été chronométré avec précision : l'heure exacte du clic sur **Start** n'a pas été relevée. On ne retient donc que l'heure d'arrivée au login (23:34:23), pas une durée de démarrage.

## 2. Choix et méthode

- **Outil : Xen Orchestra.** L'import d'OVA/VMDK et la conversion depuis VMware passent par XO (le protocole le cite pour XCP-ng). XO se compile depuis les sources : gratuit, mais **sans support ni mises à jour** (le bandeau de l'interface le répète). L'appliance XOA, qui apporte le support, est l'offre commerciale : c'est un poste à compter dans le TCO.
- **Source : `jammy-server-cloudimg-amd64.ova`** (Ubuntu 22.04, 653,01 Mio), publiée par Canonical pour VMware et VirtualBox. Nous n'avons pas d'export réel de notre vSphere (ESXi nested non disponible côté équipe pour P12). Cette OVA est un paquet OVF avec disque VMDK conçu pour VMware ; c'est donc un test valable du **chemin d'import OVA vers XCP-ng**, mais pas de la **compatibilité d'une VM issue de vSphere**.
- **Cible : SR `NFS-commun`** (partagé), pour rester cohérents avec P05, P06 et P10.
- **Paramètres lus par XO dans l'OVA** (P12-04) : 2 vCPU, 1 Gio de RAM, disque de 10 Gio, réseau « Pool-wide network 0 ». Nous les avons laissés tels quels.
- **Contrôle du résultat :** la VM démarre sur son disque importé (BIOS puis système) jusqu'à l'invite de connexion. Cette image n'a pas de mot de passe par défaut (elle attend cloud-init) : **aucune connexion n'a été tentée**, la preuve s'arrête au login.

## 3. Problèmes rencontrés (techniques)

| Problème | Cause | Solution |
|---|---|---|
| `yarn` échoue après 3 min 45 s | Node 20.19.2 (version de Debian 13) refusé par `vitest@5.1.2`, qui exige Node ≥ 22.12, 24 ou ≥ 26 | Node 24 installé dans `~/node` depuis l'archive officielle (SHA-256 vérifié) |
| `yarn build` s'arrête, « JavaScript heap out of memory » | Étape *type-check* de la nouvelle interface (`@xen-orchestra/web`, v6) : ≈ 1,9 Go de tas, **limite par défaut de V8**, pas la RAM de la VM (4 Gio). 36 tâches sur 37 réussies | Non corrigé : l'interface v5 (complète) suffit. Piste : `NODE_OPTIONS=--max-old-space-size` |
| `yarn start` : `libfuse.so.2` introuvable | Le module de montage des sauvegardes a besoin de FUSE | Paquet `libfuse2t64` (nom sous Debian 13) |
| Interface web introuvable | Les chemins relatifs du fichier de configuration sont résolus depuis `~/.config/xo-server/` | Chemins absolus, port 8080 (utilisateur non root), dossier `/var/lib/xo-server` créé |
| XO inaccessible le soir (`ERR_CONNECTION_REFUSED`) | XO tournait dans une fenêtre de terminal : fermer le terminal a arrêté le processus | Relance depuis la console XO Lite de `vm-l2` avec `setsid nohup`, détaché du terminal. À mettre en service systemd pour un usage réel |
| Import long : 23 min 10 s pour 653 Mo | Disque de 10 Gio écrit par NFS (partagé avec d'autres équipes), passage par le navigateur puis par `vm-l2` (4 Gio), nested | Aucune : mesure à prendre comme ordre de grandeur. Progression suivie dans Tasks (69 % après 16 min, fin annoncée à +7 min) |

## 4. Limites à écrire dans le rapport

- **Pas un export vSphere réel** : pas de test de pilotes VMware Tools, de contrôleur disque VMware ni de carte réseau VMXNET ; l'onglet **From VMware** de XO (conversion directe depuis vCenter/ESXi) n'a pas été testé faute de source.
- **Un seul essai** (protocole : 3 souhaités). Durée gonflée par le nested et par le NFS partagé : à ne pas comparer en valeur absolue.
- **Pas de guest tools XCP-ng** dans la VM importée (pas de connexion possible) : sans eux, XAPI n'affiche ni IP ni version d'OS (P12-08, « Guest tools : - »), et les opérations à chaud (P02) ne seraient pas possibles.
- **Ce qu'il manque pour une vraie migration** : planifier la coupure, réinstaller les outils invités, reconfigurer réseau et stockage, tester les applications. Non mesuré ici.
- **Xen Orchestra depuis les sources** : sans support. À comparer à XOA dans le TCO.

## 5. Mesures prêtes pour `data/resultats-tests.csv`

Colonnes : `date,technicien,solution,contexte,test_id,mesure,valeur,unite,essai,preuve,commentaire`

```
2026-12-17,Younes,xcpng,nested,P12,duree_import_ova,1390,s,1,docs/images/xcpng/P12-07-import-fin-tasks.png,OVA Ubuntu 22.04 de 653 Mio vers SR NFS-commun; pas un export vSphere
2026-12-17,Younes,xcpng,nested,P12,installation_xo_yarn,141,s,1,docs/images/xcpng/P12-A1-incident-node20-vitest.png,apres changement de Node (24)
2026-12-17,Younes,xcpng,nested,P12,installation_xo_build,393,s,1,docs/images/xcpng/P12-A2-incident-heap-v8-build.png,interface v6 en echec (limite V8); v5 OK
2026-12-17,Younes,xcpng,nested,P12,demarrage_vm_importee,login atteint a 23:34:23,-,1,docs/images/xcpng/P12-10-login-atteint.png,duree non chronometree
```

## 6. Fichiers

Les captures sont dans le zip `XCP-ng P12 captures.zip`, numérotées dans l'ordre : `P12-01` à `P12-10` (déroulé) et `P12-A1` à `P12-A5` (installation de XO et incidents). Chaque annexe du dépôt doit porter la date, le temps passé et le nom du technicien : le temps passé sur P12 est à renseigner dans `data/temps-younes.csv` (non calculé ici).

## 7. Reste à nettoyer en fin de projet

VM `ubuntu-jammy-22.04-cloudimg-20261216` (sur `NFS-commun`), VM `vm-l2` (XO), puis remise à blanc générale.


## 8. Captures

**Deroule de l'import :**

![XO demarre](../images/xcpng/P12-01-xo-demarre.png)
![Pool xcpng1 ajoute](../images/xcpng/P12-02-pool-ajoute.png)
![Telechargement de l'OVA](../images/xcpng/P12-03-telechargement-ova.png)
![OVA lue par XO (VM detectee)](../images/xcpng/P12-04-import-ova-detecte.png)
![Import en cours](../images/xcpng/P12-05-import-en-cours.png)
![Progression 69%](../images/xcpng/P12-06-import-progression-69pct.png)
![Fin de l'import (23 min 10 s)](../images/xcpng/P12-07-import-fin-tasks.png)
![VM importee, Halted](../images/xcpng/P12-08-vm-importee-arretee.png)
![BIOS : disque trouve](../images/xcpng/P12-09-demarrage-bios-disque-ok.png)
![Invite ubuntu login atteinte](../images/xcpng/P12-10-login-atteint.png)

**Installation de Xen Orchestra et incidents :**

![Incident Node 20 / vitest](../images/xcpng/P12-A1-incident-node20-vitest.png)
![Incident heap V8](../images/xcpng/P12-A2-incident-heap-v8-build.png)
![Incident libfuse](../images/xcpng/P12-A3-incident-libfuse.png)
![XO sur le port 8080](../images/xcpng/P12-A4-xo-demarre-port-8080.png)
![Accueil XO](../images/xcpng/P12-A5-xo-accueil.png)

## Documentation officielle (éditeur)

Pour vérification :

- XCP-ng, migrer depuis VMware / KVM : https://docs.xcp-ng.org/installation/migrate-to-xcp-ng
- XCP-ng, import / export de VM (OVA, `xe`) : https://docs.xcp-ng.org/vms/import-export/
- Xen Orchestra, guide de migration V2V (VMware vers XCP-ng) : https://docs.xen-orchestra.com/guides/v2v-migration-guide
- VMware vSphere, documentation (côté source de la VM exportée) : https://docs.vmware.com/en/VMware-vSphere
