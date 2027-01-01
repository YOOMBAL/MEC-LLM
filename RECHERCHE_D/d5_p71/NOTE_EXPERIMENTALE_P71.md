# D5-P71 — Note expérimentale

## Réalisation

Le module charger_corpus_externe.py lit un manifeste JSONL et vérifie les métadonnées de provenance, la présence d'une licence déclarée, l'attribution, la confirmation humaine des droits, l'unicité des identifiants et la présence de texte exploitable.

La répartition TRAIN/TEST est déterministe à partir d'une graine et des identifiants documentaires. Elle s'effectue avant l'extraction des phrases, au niveau des documents entiers. Le module refuse les phrases normalisées identiques dans les deux partitions, calcule l'empreinte SHA-256 du manifeste et vérifie la compatibilité des partitions avec P69.

## Tests

Les tests utilisent exclusivement quatre documents fictifs intégrés dans le code de test. Ils contrôlent la reproductibilité, la séparation des identifiants, les métadonnées manquantes, les droits non confirmés, les URL invalides, les doublons et les manifestes incorrects.

Ces fixtures ne sont pas un corpus externe. Les tests valident l'infrastructure d'ingestion, pas une performance linguistique.

## Résultat scientifique

**Aucun résultat de généralisation externe à annoncer à ce stade.** L'étape suivante est l'acquisition vérifiée d'un corpus français public ou explicitement réutilisable, puis une campagne préenregistrée. La provenance, les conditions d'utilisation et la version des données devront être conservées avec le manifeste.
