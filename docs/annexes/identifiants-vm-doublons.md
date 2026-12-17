# Identifiants de VM en double : problèmes et corrections

> **Réalisé par :** Younes
> **Technicien :** Younes ATTARBAOUI · **Date :** 18/12/2026 · **Statut :** recherche documentaire, **aucun test réalisé par nous** sur ce sujet.

## 1. Le problème

Une VM porte plusieurs identifiants, qui peuvent se retrouver en double après une copie, un clone, une importation ou un déplacement : l'UUID de la VM, l'UUID BIOS, les adresses MAC, le `machine-id` du système invité, le nom d'hôte, les clés SSH.

### XCP-ng

- Des utilisateurs rapportent l'erreur `DUPLICATE_VM` en migrant une VM entre hôtes ou pools, avec le message « Cannot restore this VM because it would create a duplicate », alors qu'aucun doublon d'UUID n'est visible sur l'hôte de destination.
- Dans plusieurs cas, les VM concernées avaient été **importées** (OVA depuis VirtualBox, ou depuis ESXi) plutôt que créées sur XCP-ng.
- Une piste trouvée sur le forum : deux VM portaient la **même valeur `mac_seed`** dans leur `other-config` (à relever avec `xe vm-param-list`). La correction exacte n'est pas donnée dans l'extrait lu : à présenter comme **cause probable**, pas comme solution validée.

### VMware vSphere / ESXi

- Chaque VM reçoit un UUID, stocké dans le descripteur SMBIOS.
- Au premier démarrage d'une VM déplacée ou copiée, vSphere demande si elle a été **déplacée** ou **copiée**. En cas de doute, la réponse indiquée par l'éditeur est « I copied it ».
- Copiée : un nouvel UUID est généré et les adresses MAC des cartes virtuelles peuvent changer.
- Des UUID BIOS en double gênent les outils autour : un outil de sauvegarde ne découvre que les VM à UUID BIOS unique, et la vérification de santé vSAN exige des `bios.uuid` uniques.

### Système invité Linux (Proxmox, KVM)

- Une VM dupliquée garde le même nom d'hôte, les mêmes clés SSH et parfois les mêmes adresses MAC. Sous Proxmox, un clone reçoit en général une nouvelle MAC.
- Le doublon d'adresse IP peut malgré tout persister : sous Linux, le serveur DHCP identifie souvent le client par son **`machine-id`**, qui ne change pas tout seul au clonage.
- Un test publié sur 100 clones d'un même modèle donne le même `machine-id` et le même UUID de système de fichiers racine.

## 2. Corrections citées dans les sources

| Où | Correction |
|---|---|
| vSphere | répondre « I copied it » au démarrage, ou éteindre la VM et retirer la ligne `uuid.bios` du `.vmx` (un nouvel UUID est généré au démarrage) |
| Invité Linux cloné | changer le nom d'hôte, `/etc/hosts` et `/etc/network/interfaces` ; régénérer le `machine-id` ; sur un modèle, lancer `cloud-init clean --logs --reset -c all` avant de le figer |
| Adresse MAC en double | changer la MAC dans la VM règle le doublon |
| XCP-ng `DUPLICATE_VM` | comparer UUID et `mac_seed` des VM (`xe vm-param-list`) ; correction exacte non confirmée dans les sources lues |

## 3. Lien avec ce que nous avons fait

- **Vécu :** le clone `vm-l2` (créé par `xe vm-clone` depuis `vm-l`) a gardé l'IP et le nom d'hôte de la source ; nous les avons changés à la main (`/etc/network/interfaces`, `/etc/hosts`, `hostnamectl`). De même, la VM restaurée en P08 reprend l'IP de `vm-l`, d'où l'arrêt de l'original avant le test. C'est un conflit **d'adresse**, pas d'UUID.
- **Non vérifié :** nous n'avons pas relevé le `machine-id` de `vm-l` et `vm-l2` : à noter comme point de vigilance, pas comme incident constaté.
- **Non rencontré :** aucune erreur `DUPLICATE_VM` ni collision d'UUID dans nos tests. `xe vm-import`, `vm-clone` et `vm-copy` ont généré de nouveaux UUID sans conflit.
- **Pour P12 :** l'import d'une VM depuis ESXi ou VirtualBox est cité par la communauté comme cause de blocages de migration ultérieurs. Risque documenté, non observé chez nous.
- **Numéros de VM Proxmox :** `xcpng1` = 200 et `xcpng2` = 210, dans la plage 200-299 réservée à Younes ; les VM 201 et 202 sont celles de Florent. C'est une règle d'organisation, pas un incident.

## 4. Sources

1. XCP-ng Forum, « Migrating VM fails with DUPLICATE_VM error part2 » : https://xcp-ng.org/forum/post/43658
2. XCP-ng Forum, « Migrating VM fails with DUPLICATE_VM error » (VM importées par OVA depuis VirtualBox) : https://xcp-ng.org/forum/post/28757
3. XCP-ng Forum, même sujet, piste du `mac_seed` identique : https://xcp-ng.org/forum/post/43881
4. XCP-ng Forum, VM importées depuis ESXi : https://xcp-ng.org/forum/post/43884
5. Broadcom, « Changing or keeping a UUID for a moved virtual machine » : https://knowledge.broadcom.com/external/article?articleNumber=320246
6. Broadcom, même article, version ESXi 6.x (message « moved or copied ») : https://knowledge.broadcom.com/external/article/320246
7. Thomas-Krenn Wiki, « This virtual machine may have been moved or copied » (effet sur UUID et MAC) : https://www.thomas-krenn.com/de/wiki/This_virtual_machine_may_have_been_moved_or_copied_Meldung_in_VMware
8. Broadcom, « Unable to discover specific VM via Cohesity Backup Solution » (clones à UUID BIOS dupliqué) : https://knowledge.broadcom.com/external/article/419932/unable-to-discover-specific-vm-via-cohes.html
9. VMware KB 2002506, UUID BIOS uniques et vSAN : https://kb.vmware.com/kb/2002506
10. Proxmox VE Wiki, « Duplicate Virtual Machines » : https://pve.proxmox.com/wiki/Duplicate_Virtual_Machines
11. Proxmox Forum, « IP Address duplicates/conflicts when cloning from a template » : https://forum.proxmox.com/threads/ip-address-duplicates-conflicts-when-cloning-from-a-template.84237/post-370011
12. Proxmox Forum, « Issues cloning a new VM, machine ID stays the same » : https://forum.proxmox.com/threads/issues-cloning-a-new-vm-machine-id-stays-the-same.156227/
13. Proxmox Forum, « Cloned VMs from template receive the same DHCP IP address » : https://forum.proxmox.com/goto/post?id=868763
14. Habr, test de 100 clones (machine-id et UUID du système de fichiers identiques) : https://habr.com/en/articles/1077654/

> Les forums sont des retours d'utilisateurs, pas de la documentation officielle : à recouper avec la documentation de l'éditeur avant d'en faire une affirmation ferme dans le rapport.
