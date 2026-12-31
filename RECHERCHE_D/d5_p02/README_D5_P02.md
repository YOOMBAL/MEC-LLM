# D5-P02 — durcissement du transfert structurel

Statut : prototype experimental en cours. Aucun resultat de test n'est revendique tant que la suite n'a pas ete executee dans l'environnement local cible.

## Evolutions par rapport a P01

- Les faits doivent correspondre au domaine cible.
- Les statuts inconnus ou refuses sont bloques ; seuls `hypothese` et `validee` sont acceptes.
- La provenance de chaque fait est obligatoire.
- Les contre-exemples deviennent des motifs relationnels exacts et types, et leur presence bloque le transfert.
- La liaison des variables est coherente entre toutes les premisses.
- La sortie reste toujours `CANDIDAT_A_VERIFIER`, epistemiquement `hypothese`.
- Aucune promotion dans e1, aucune ecriture memoire, aucun appel LLM.

## Limites

Les predicats restent des symboles exacts : synonymes, paraphrases, sous-types, ambiguite du langage naturel, causalite et verification de la verite ne sont pas traites. Les domaines et statuts sont des declarations fournies par l'appelant, pas des preuves. Le moteur ne doit pas etre qualifie de comprehension generale.

## Execution locale

Depuis ce dossier :

```powershell
python -m unittest -v
```

Conserver la sortie complete. Le banc D5 VAL ne doit pas etre utilise pour ajuster ce prototype ; developper sur DEV et sceller VAL avant toute evaluation.


## Banc DEV

Le script `banc_dev_d5_p02.py` execute 120 situations structurelles deterministes reparties en huit familles : correspondances exactes, domaines invalides, types incompatibles, preconditions absentes, exceptions, contre-exemples, statuts non admissibles et predicats differents.

Execution depuis la racine du depot :

```powershell
python RECHERCHE_D/d5_p02/banc_dev_d5_p02.py
```

La CI GitHub compile le module, execute les tests unitaires et lance ce banc. La revision du 31-12-2026 a passe ces trois etapes sous Python 3.11.

**Attention :** ce banc est un banc DEV co-construit avec le prototype. Il n'est ni indépendant ni scellé. Il ne remplace pas le banc VAL prévu par le protocole D5.
