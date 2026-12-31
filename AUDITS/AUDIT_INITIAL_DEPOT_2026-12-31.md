# AUDIT INITIAL DU DEPOT MEC-LLM — 2026-12-31

## Portee et methode

Audit realise en lecture seule sur l'arbre Git de la branche `main`, commit `a9e51738ca3ea8e3dfa606d07232ac82d4173589`. L'arbre GitHub retourne `truncated=false`.

Aucun fichier historique n'a ete supprime, deplace ou reecrit. Cet audit est un inventaire structurel a distance ; il ne constitue pas une execution des tests Python ni une verification du contenu de chaque base SQLite.

## Constats mesures

- 10 297 objets fichier (blobs) et 1 373 arbres de dossiers.
- Taille cumulee declaree par GitHub : 117 302 082 octets.
- Aucun fichier individuel n'atteint 100 Mo.
- Les repertoires V24 a V61, ESPACE_EXP_E, C12_EXPERIMENTAL et RECHERCHE_D sont presents.
- Des copies historiques et sauvegardes imbriquees sont presentes, notamment sous V61_EXPERIMENTAL/sauvegardes.
- Des bases SQLite, journaux, exports JSON et bancs de test sont versionnes. Ils doivent etre classes par role avant toute proposition de nettoyage.
- Le dossier D5-P01 est present sur la branche historique `dev/d5-abstraction`, mais pas dans l'arbre `main` audite. Il ne faut donc pas confondre l'etat de main et celui de cette branche de recherche.

## Anomalies / points a traiter

1. Le nombre de fichiers Git (10 297) depasse de trois le nombre de fichiers annonces dans l'archive initiale (10 294). Cette difference est compatible avec des fichiers de depot ajoutes apres import, mais doit etre rapprochee d'un manifeste local avant de conclure a une egalite octet par octet.
2. La somme des tailles Git (117 302 082) differe de 462 octets de la taille decompressee annoncee pour l'archive (117 301 620). Aucun fichier n'a ete presume manquant sur cette seule base.
3. README.md et INVENTAIRE_IMPORT_2026-12-31.md indiquent encore que l'import complet reste a faire, alors que l'arbre main contient desormais 10 297 fichiers. Cette documentation est devenue obsolete et doit etre corrigee.
4. Le depot contient des fichiers binaires et des bases de donnees historiques. Ne pas les supprimer automatiquement : GitHub recommande de limiter la taille du depot et de reserver les gros fichiers binaires / donnees generees a des mecanismes adaptes lorsque cela est necessaire.
5. Les tests et les scripts n'ont pas ete executes dans cet audit distant. Aucune mention de tests "PASS" n'est ajoutee.

## Politique de conservation

- Conserver V24-V61, ESPACE_EXP_E, C12, D1-D4, bancs scelles, journaux et sauvegardes tant qu'une matrice de provenance et une decision explicite n'ont pas identifie les originaux, les copies exactes et les copies divergentes.
- Ne jamais remplacer un fichier historique par une version reconstruite.
- Toute amelioration se fait dans une branche et un dossier experimental distincts.
- Les fichiers de resultats, bases SQLite et journaux ne sont pas des sources de code de reference par defaut.
- Toute future operation de deduplication doit commencer par un rapport SHA-256, sans suppression automatique.

## Suite recommandee

1. Produire un inventaire local avec SHA-256 et comparer les 10 297 fichiers suivis.
2. Classer les fichiers : source active, test, banc scelle, resultat, base de donnees, journal, copie exacte, copie divergente.
3. Auditer les secrets et donnees personnelles avant de rendre le depot public.
4. Executer les tests par sous-projet dans un environnement Python compatible et consigner commandes, versions et sorties.
5. Continuer D5-P02 dans une branche experimentale ; P01 et les bancs VAL restent immuables.

## Verdict

**Sauvegarde structurelle visible et complete au niveau de l'arbre Git examine ; integrite bit-a-bit de l'archive et executabilite globale non encore demontrees.** Aucun nettoyage destructif n'est autorise sur la base de cet audit.
