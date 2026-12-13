#!/usr/bin/env python3
# À lancer depuis la racine du dépôt, puis supprimer ce fichier avant "git add".
import re
MARK = "Mise à jour du 2026-12-09"
NOTE = "> **Mise à jour du 2026-12-09.** Cette page décrit le plan tel qu'il a été choisi le 7 décembre, avec un ESXi nested en témoin vSphere. Ce n'est plus le cas : nous n'avons pas de licence VMware, et la version gratuite d'ESXi n'a ni vCenter, ni migration à chaud, ni HA. Le protocole de test commun ne peut donc pas y être passé (voir `docs/vsphere-reference/README.md`). Florent travaille maintenant sur Proxmox VE en nested, en plus du socle en bare metal, et sur le comparatif de stockage. vSphere reste une référence documentaire : chaque valeur cite une source datée, et vSphere n'a pas été testé. Le texte d'origine est conservé ci-dessous pour garder la trace de la décision. Il n'y a plus d'oral : le livrable est le rapport PDF et le dépôt."
EXTRA_EVAL = "\n> Avec ESXi écarté, le critère « Référence de mesure vSphere » du plan C tomberait à 1 et son total à 16, à égalité avec le plan B (16). Dans les faits, nous appliquons aujourd'hui le plan B (Proxmox évalué en nested, référent stockage) complété par la référence vSphere documentaire du plan C. Les notes d'origine ne sont pas modifiées : l'écart est à discuter entre nous avant d'écrire le rapport."

def insert_note(path, extra=""):
    try:
        s = open(path, encoding="utf-8").read()
    except FileNotFoundError:
        print(path, ": fichier absent"); return
    if MARK in s:
        print(path, ": note déjà présente"); return
    lines = s.split("\n")
    for i, l in enumerate(lines):
        if l.startswith("#"):
            lines[i+1:i+1] = ["", NOTE + extra]; break
    else:
        lines[0:0] = [NOTE + extra, ""]
    open(path, "w", encoding="utf-8").write("\n".join(lines))
    print(path, ": note ajoutée")

def replace(path, pairs):
    s = open(path, encoding="utf-8").read(); n = 0
    for a, b in pairs:
        if a in s:
            s = s.replace(a, b); n += 1
        else:
            print(path, ": texte non trouvé, à corriger à la main :", a[:60])
    open(path, "w", encoding="utf-8").write(s); print(path, ":", n, "remplacement(s)")

insert_note("docs/plan-C.md")
insert_note("docs/pourquoi-plan-C.md")
insert_note("docs/evaluation-plans.md", EXTRA_EVAL)
replace("docs/plan-C.md", [
    ("Rapport, oral, remise à blanc.", "Rapport, remise à blanc (pas d'oral)."),
    ("ESXi nested (témoin vSphere) + référent stockage", "Proxmox VE nested + référent stockage (vSphere en référence documentaire)"),
    ("Mêmes tests que les autres sur la référence", "Mêmes tests que les autres sur Proxmox nested"),
    ("ESXi témoin vSphere et stockage (Florent)", "Proxmox nested, stockage et référence vSphere documentaire (Florent)"),
])
