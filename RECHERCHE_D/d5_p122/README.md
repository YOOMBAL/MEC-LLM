# D5-P122 — voie sandbox système fail-closed

P122 fournit un constructeur de commande bubblewrap pour Linux. La commande
demande des espaces de noms isolés (dont le réseau via \`--unshare-all\`), un
système de fichiers racine en lecture seule, un \`/tmp\` temporaire et un bind
inscriptible limité au répertoire de travail.

Le constructeur ne lance pas la commande. P118 peut l'utiliser avec
\`require_os_sandbox=True\` / \`--require-os-sandbox\`. Si Linux ou bubblewrap
est absent, l'exécution demandée doit être refusée, sans repli silencieux.
La disponibilité de bubblewrap ne garantit pas que les permissions du noyau
autorisent effectivement les namespaces.

Tests : \`python -m unittest discover -s RECHERCHE_D/d5_p122 -p "test_*.py" -v\`.
