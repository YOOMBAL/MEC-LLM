# Note expérimentale P122 — réduction de la visibilité du sandbox

Correction importante : la version initiale montait / hôte en lecture seule,
ce qui empêchait les écritures mais laissait les références lisibles. Cette
conception ne protégeait donc pas leur confidentialité.

La version corrigée crée une racine tmpfs et ne monte que le runtime Python,
les bibliothèques système nécessaires, les modules MEC-LLM requis et le
répertoire de travail. /home, /root, /mnt et la racine hôte ne sont pas montés.
Le réseau est isolé par --unshare-all. Le constructeur n'affirme pas que le
sandbox a réellement été exécuté ; seul un test d'intégration sur un hôte
compatible pourrait l'établir.

Limites restantes : les permissions des namespaces, les montages indirects
et la configuration de l'hôte doivent être contrôlés sur la machine réelle.
Les tests unitaires ne constituent pas une preuve de sécurité formelle.
