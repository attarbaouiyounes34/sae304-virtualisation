#!/usr/bin/env python3
# À lancer depuis la racine du dépôt, puis supprimer ce fichier avant "git add".
import os, re, sys

def read(p):
    try: return open(p, encoding="utf-8").read()
    except FileNotFoundError: print(p, ": absent"); return None

def write(p, s): open(p, "w", encoding="utf-8").write(s)

# 1. Tiret cadratin (marqueur typique de texte généré) dans rapport.md et _TEMPLATE.md
for p in ("docs/rapport.md", "docs/annexes/_TEMPLATE.md"):
    s = read(p)
    if s is None: continue
    n = s.count("—")
    write(p, s.replace(" — ", " : ").replace("—", "-"))
    print(p, ":", n, "tiret(s) cadratin remplacé(s)")

# 2. Auteurs dans rapport.md : ajoute Florent si absent
s = read("docs/rapport.md")
if s is not None:
    if "Florent" not in s:
        s2 = re.sub(r"(Younes[^\n]*Maxime)", r"\1, Florent", s, count=1)
        if s2 == s: print("docs/rapport.md : ligne des auteurs non trouvée, ajoute Florent à la main")
        else: write("docs/rapport.md", s2); print("docs/rapport.md : Florent ajouté aux auteurs")
    else: print("docs/rapport.md : Florent déjà présent")

# 3. comparatif-stockage : on NE devine PAS qui a testé quoi, on signale
s = read("docs/stockage/comparatif-stockage.md")
if s is not None and "testé par Younes et Maxime" in s:
    write("docs/stockage/comparatif-stockage.md",
          s.replace("testé par Younes et Maxime", "testé par : à renseigner (nom réel de chaque testeur)"))
    print("comparatif-stockage.md : mention des testeurs remplacée par un champ à renseigner")

# 4. Liste des cases encore vides (rien n'est inventé : à remplir avec vos vraies valeurs)
pat = re.compile(r"AAAA-MM-JJ|\bX h\b|\|\s*\.\.\.\s*\||Solution [12]\b|\[SAE-\d+\]")
print("\n--- Cases à compléter encore présentes ---")
found = 0
for root, _, files in os.walk("docs"):
    for f in files:
        if f.endswith(".md") and f != "_TEMPLATE.md":
            p = os.path.join(root, f)
            for i, l in enumerate(open(p, encoding="utf-8"), 1):
                if pat.search(l):
                    print(f"{p}:{i}: {l.strip()[:90]}"); found += 1
print(found, "ligne(s) à remplir avec vos vraies valeurs (date, durée, nom)")
sys.exit(0)
