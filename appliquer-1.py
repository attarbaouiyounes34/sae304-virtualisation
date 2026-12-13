#!/usr/bin/env python3
# À lancer depuis la racine du dépôt, puis supprimer ce fichier avant "git add".
import os, shutil, sys
ok = True
shutil.copy("CONTRIBUTING.md", "CONTRIBUTING.md.bak") if os.path.exists("CONTRIBUTING.md") else None
print("CONTRIBUTING.md : remplacé (ancienne version dans CONTRIBUTING.md.bak, à supprimer)")
p = "README.md"
s = open(p, encoding="utf-8").read()
old = "Alternatives open source à VMware vSphere Enterprise pour échapper au vendor lock-in."
new = "Alternatives à VMware vSphere Enterprise (Proxmox VE, XCP-ng, Hyper-V) pour échapper au vendor lock-in."
if old in s:
    open(p, "w", encoding="utf-8").write(s.replace(old, new, 1)); print("README.md : phrase d'introduction corrigée")
elif new in s:
    print("README.md : déjà corrigé")
else:
    ok = False; print("README.md : phrase non trouvée telle quelle. À corriger à la main : Hyper-V n'est pas open source, retirer « open source ».")
sys.exit(0 if ok else 1)
