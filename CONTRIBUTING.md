# Conventions de travail

## Branches

- `main` : version stable du rapport, mise à jour via Pull Request.
- `younes/<sujet>` et `maxime/<sujet>` : une branche par tâche (ex. `maxime/proxmox-ceph`).

## Commits

Format : `type(zone): message court [CLE-JIRA]`

Exemples :
- `feat(proxmox): cluster 3 nœuds en nested [SAE-4]`
- `docs(annexe): annexe Ceph OSD et pools [SAE-7]`
- `fix(configs): corrige corosync.conf (ringX_addr) [SAE-9]`

Types : `feat`, `docs`, `fix`, `chore`.

## Règles

1. Chacun commit avec **son** compte : c'est la preuve de contribution individuelle.
2. Petits commits fréquents plutôt qu'un gros commit final.
3. Chaque annexe est créée depuis `docs/annexes/_TEMPLATE.md` (date, temps passé, technicien).
4. Chaque session de travail est ajoutée dans `data/temps.csv`.
5. Aucun mot de passe, clé ou token dans le dépôt.
6. Une Pull Request relue par l'autre technicien avant fusion dans `main`.
