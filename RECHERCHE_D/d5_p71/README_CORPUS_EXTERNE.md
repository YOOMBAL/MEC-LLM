# D5-P71 — Corpus français externe : ingestion et séparation sans fuite

**État : infrastructure prête à recevoir un corpus ; aucun corpus réel n'est encore intégré ni évalué.**

## But

Préparer une évaluation de transfert à partir de textes français provenant de sources externes, avec provenance documentée et séparation TRAIN/TEST au niveau du document. Le code ne télécharge aucune donnée et ne déclare aucune licence comme automatiquement suffisante : le responsable doit vérifier les conditions applicables à chaque source.

## Format du manifeste JSONL

Un objet JSON par document, encodé en UTF-8 :

    {"document_id":"sourceA-document001","titre":"Titre du document","createur":"Auteur ou organisme","source_url":"https://exemple.org/document","licence":"Identifiant et version exacts de la licence","attribution":"Mention d'attribution requise","droits_verifies":true,"texte":"Première phrase. Deuxième phrase."}

L'exemple est un gabarit fictif, pas une référence de corpus. Remplacer toutes les valeurs par des métadonnées vérifiées. Ne pas mettre un corpus privé, confidentiel ou dont les conditions de réutilisation ne sont pas établies.

## Règles bloquantes

- Au moins quatre documents sources distincts.
- Identifiants de document uniques.
- URL HTTP(S), titre, créateur, licence, attribution et texte non vides.
- droits_verifies doit être explicitement vrai après vérification humaine. Ce champ n'est pas une décision juridique automatisée.
- Au moins deux phrases par document.
- Répartition déterministe par identifiant de document et graine ; aucun document ne peut être partagé entre TRAIN et TEST.
- Les phrases normalisées identiques entre partitions sont rejetées.
- L'empreinte SHA-256 du manifeste brut est conservée.
- Les partitions sont ensuite vérifiées par le protocole P69.

## Exécution locale

Depuis la racine du dépôt :

    python -m unittest discover -s RECHERCHE_D/d5_p71 -p "test_*.py" -v

Pour l'import Python, ajouter RECHERCHE_D/d5_p71 au PYTHONPATH ou exécuter le script depuis son dossier.

## Ce que P71 ne prouve pas

- Le découpage de phrases par ponctuation peut être imparfait.
- Quatre documents sont un minimum technique de test, pas un échantillon scientifique suffisant.
- Une séparation par document limite la fuite documentaire, mais ne garantit pas l'indépendance thématique ou éditoriale.
- L'empreinte garantit l'identité des octets du manifeste, pas l'authenticité de la source.
- Le système P63/P68 reste une représentation de surface et de voisinage ; aucune compréhension sémantique n'est démontrée.

## Condition de validation externe

Avant toute revendication : sélectionner un corpus réel dont les droits ont été vérifiés, figer la version et le manifeste, préenregistrer les métriques et seuils, conserver les documents TEST hors de l'inducteur, obtenir des annotations indépendantes si une mesure sémantique est envisagée, et publier les résultats y compris les échecs.
