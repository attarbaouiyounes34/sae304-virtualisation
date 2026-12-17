# Utilisation de l'intelligence artificielle dans le projet

> **Réalisé par :** Younes, Maxime et Florent
> Déclaration d'usage de l'IA, par souci de transparence.

> **Clé de lecture :** l'IA a servi d'outil d'aide à la compréhension, à la recherche documentaire et à la rédaction. Les installations imbriquées, les configurations, les tests et les mesures sur le matériel réel ont été réalisés par l'équipe, à la main. L'IA n'a produit aucun résultat de test ni aucune mesure.

## Comment l'IA a été utilisée

| Catégorie d'usage | Prompt (reformulé, forme soignée) | En quoi ça a été utile |
|---|---|---|
| Compréhension d'un concept | « Explique le fonctionnement de SR-IOV (Physical / Virtual Functions, passthrough PCI, rôle de l'IOMMU) et pourquoi il n'est pas exploitable dans une maquette imbriquée. » | A permis de cadrer le critère réseau T6 et de justifier son traitement en documentation plutôt qu'en mesure. |
| Recherche documentaire | « Quels problèmes d'identifiants de VM (UUID, MAC, machine-id) surviennent après un clone ou un import, et quelles corrections les éditeurs recommandent ? » | A orienté l'annexe sur les doublons d'identifiants et le point de vigilance lié à la restauration (P08) et à l'import (P12). |
| Équivalences entre solutions | « Donne les équivalences fonctionnelles entre vSphere (HA, vMotion, vSAN, DRS) et Proxmox, XCP-ng, Hyper-V. » | A aidé à structurer la grille de critères en comparant à périmètre égal. |
| Organisation et méthode | « Fais le point sur ce qu'il reste à faire pour boucler la SAE et propose un ordre de priorité. » | A servi à planifier les journées et à ne rien oublier dans le rendu. |
| Relecture et mise en forme | « Relis ce passage : corrige l'orthographe et la structure, sans changer le fond ni les chiffres. » | A amélioré la lisibilité et l'homogénéité des annexes, le contenu technique restant celui de l'équipe. |
| Vérification de sécurité | « Signale-moi tout mot de passe ou donnée sensible à ne pas publier sur le dépôt. » | A permis un contrôle avant publication : aucune donnée sensible poussée sur le dépôt. |

## Limites de cet usage (assumées dans le rapport)

- L'IA peut se tromper : chaque information issue d'une recherche a été recoupée avec la documentation officielle (liens dans les annexes).
- L'IA n'a pas accès au laboratoire : elle n'a ni installé, ni configuré, ni mesuré quoi que ce soit.
- Les choix structurants (répartition des tâches, barème, verdict final) restent des décisions de l'équipe.
