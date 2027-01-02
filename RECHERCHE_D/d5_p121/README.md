# D5-P121 — Vérification de provenance des campagnes

P121 relie les cas d'une campagne au registre P73. Si un registre est fourni,
chaque cas doit avoir un `document_id` inscrit et affecté à `TEST` dans P71.
Les documents TRAIN sont refusés. L'empreinte du registre et du manifeste P71
est conservée dans le rapport. P121 ne lit pas les textes sources.

Utilisation : `verifier_fichier_cas(cases, "registre_corpus.json")`.

Sans registre, P118 reste exécutable pour les essais techniques, mais marque
la provenance `NOT_PROVIDED`. Une provenance vérifiée ne prouve pas à elle
seule l'indépendance d'une VAL : les exigences P114, la garde humaine et un
sandbox OS/réseau restent nécessaires. Les tests utilisent des fixtures
synthétiques ; aucune licence n'est certifiée juridiquement.

Tests : `python -m unittest discover -s RECHERCHE_D/d5_p121 -p "test_*.py" -v`.
