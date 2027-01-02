# D5-P122 — sandbox système Linux fail-closed

P122 construit une commande bubblewrap avec une racine tmpfs vide. Elle ne
monte jamais la racine hôte, /home, /root ou /mnt. Seuls le runtime Python,
les répertoires système nécessaires et les répertoires de code MEC-LLM requis
sont montés en lecture seule. Le répertoire de travail isolé est le seul bind
inscriptible. Les namespaces sont désolidarisés avec `--unshare-all`.

P118 peut l'utiliser avec `require_os_sandbox=True` /
`--require-os-sandbox`. Si Linux, bubblewrap ou les permissions des namespaces
manquent, la campagne est refusée sans repli non isolé.

Attention : les tests vérifient la construction de la commande et les échecs
fermés ; ils ne prouvent pas que le noyau de chaque hôte autorise l'exécution.
Le rapport distingue donc disponibilité et exécution réellement vérifiée.

Tests : `python -m unittest discover -s RECHERCHE_D/d5_p122 -p "test_*.py" -v`.
