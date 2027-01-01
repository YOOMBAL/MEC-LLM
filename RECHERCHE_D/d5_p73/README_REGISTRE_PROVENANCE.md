# D5-P73 — Registre de provenance vérifiable

**Statut : infrastructure ajoutée ; aucun corpus externe réel n'est intégré.**

## Objectif

P71 sépare les documents en TRAIN et TEST. P73 ajoute un registre indépendant qui conserve, pour chaque document, son identifiant, son titre, son créateur, son URL source, sa licence déclarée, son attribution, l'attestation humaine des droits, son affectation TRAIN/TEST, le nombre de phrases et l'empreinte SHA-256 du texte.

Le registre ne contient pas le texte source. Il contient aussi l'empreinte SHA-256 du manifeste P71, la graine de partition et un résumé recomptable.

## Utilisation

Depuis la racine du dépôt, après avoir obtenu les objets \`documents\` et \`partition\` via P71 :

    from registre_provenance import construire_registre, ecrire_registre, lire_registre

    registre = construire_registre(documents, partition)
    ecrire_registre(registre, "registre_corpus.json")
    registre_verifie = lire_registre("registre_corpus.json")

Par défaut, l'écriture refuse d'écraser un fichier existant. Le remplacement doit être explicitement autorisé avec \`autoriser_remplacement=True\`.

## Vérifications

- Couverture exacte des documents entre TRAIN et TEST, sans chevauchement.
- Au moins un document dans chaque partition et quatre documents au total.
- Empreinte du manifeste au format SHA-256.
- Comptage des phrases cohérent avec les deux partitions P71.
- Refus des phrases normalisées identiques entre TRAIN et TEST.
- Conservation de la licence, de l'attribution et de la source pour chaque document.
- Empreinte propre du registre, recalculée à la lecture.
- Empreinte SHA-256 du texte de chaque document, sans enregistrer le texte lui-même.
- Détection d'une altération du registre et protection contre l'écrasement accidentel.

## Limites

Une empreinte prouve l'identité des octets qui lui ont été soumis, pas l'authenticité d'une source ni la validité juridique d'une licence. \`droits_verifies\` reste une attestation humaine. P73 ne télécharge aucun texte, ne contourne aucun accès et ne constitue pas une validation scientifique du modèle. Les documents de test ne deviennent pas indépendants par le seul fait d'être inscrits dans le registre.

## Tests

    python -m unittest discover -s RECHERCHE_D/d5_p73 -p "test_*.py" -v

Les fixtures sont synthétiques et servent uniquement à vérifier les contrôles techniques.
