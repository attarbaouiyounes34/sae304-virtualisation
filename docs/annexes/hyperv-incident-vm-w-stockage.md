# CR d'incident : VM-W non réalisée sur Hyper-V (manque de stockage)

SAÉ 3.04 · Technicien : Maxime · 2026-12-18

Complète `cr-tests-hyperv-P02-P03-P08-P12.md`. Résultat : **VM-W (P02 et P08) = ND**. Voici pourquoi.

## 1. Objectif

Créer VM-W (Windows Server) sur le cluster `HVCLU`, puis la sauvegarder et la restaurer (P08).

## 2. Pourquoi ça ne tient pas

| Constat (18/12) | Valeur |
|---|---|
| Média Windows disponible | ISO Windows Server en `D:` sur HyperV-1 (DVD de la VM Proxmox, pas un fichier ISO) ; `install.wim` Server Core = 11,3 Go une fois appliqué |
| Pool S2D `S2D on HVCLU` | 158 Go, **140 Go alloués**, soit ~18 Go bruts libres (miroir : ~9 Go utiles) |
| Volumes partagés | `Vol1` : 12 Go libres, `Vol2` : 15 Go libres |
| Besoin | ~12 Go pour VM-W **plus** ~12 Go pour son export (P08) |

Conclusion : ni VM-W ni son export ne tiennent sur le stockage actuel.

## 3. Ce qui a été tenté

1. **Disque supplémentaire** : ajout d'un disque de 40 Go (`sata3`) aux VM Proxmox 104 (HyperV-1) et 105 (HyperV-2) sur host1, avec l'accord du technicien. Le disque est **resté invisible** dans Windows après `Update-HostStorageCache` : le SATA ne se branche pas à chaud, un redémarrage des VM est nécessaire.
2. **Redémarrage propre de HyperV-2** : `Suspend-ClusterNode -Drain` lancé. Le drain est resté bloqué (`DrainStatus = InProgress`) plusieurs minutes : `Vol1` et `Vol2` n'ont pas changé de propriétaire et le groupe « SDDC » est resté `Pending`.
3. **Retour arrière** : `Resume-ClusterNode HyperV-2`. Aucun redémarrage n'a été fait.

## 4. État laissé

- Nœuds `HyperV-1` et `HyperV-2` : `Up`. `Vol1` et `Vol2` : `Online`, `Healthy`. `vm-test` : `Online`.
- (!) Groupe « SDDC » : **`Pending`** sur HyperV-2 (il était `Online` avant le drain). Cause **non établie**, à surveiller avant tout redémarrage de nœud.
- Les disques de 40 Go restent attachés aux VM 104 et 105 (retrait : `qm set 104 --delete sata3` et `qm set 105 --delete sata3` sur host1, non fait).
- Aucune VM-W créée ; aucune donnée existante modifiée.

## 5. Pour la suite (décision du groupe)

| # | Action | Qui |
|---|---|---|
| 1 | Vérifier le groupe « SDDC » (`Get-ClusterGroup`, journal des événements du cluster) avant de redémarrer un nœud | Maxime |
| 2 | Si OK : redémarrer les nœuds un par un pour voir les disques de 40 Go, puis étendre le pool et créer un volume pour VM-W | Maxime |
| 3 | Sinon : retirer les disques `sata3` et laisser VM-W en ND dans le rapport | Groupe |
| 4 | Fournir un VHDX ou une ISO Windows Server sous forme de fichier | Responsable licences |
