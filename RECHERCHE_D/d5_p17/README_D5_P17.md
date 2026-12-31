# D5-P17 — adaptateur vers la mémoire native E1/E7

## But
P17 raccorde l'apprentissage contrastif P15/P16 à l'architecture cognitive existante au lieu de créer une seconde mémoire persistante.

- E1 demeure l'unique support d'écriture et d'historique des jugements.
- E7 retrouve chaque jugement par le même identifiant E1.
- P15 reconstruit une vue de travail à partir des seuls jugements humains validés.
- P16 sélectionne les prochaines paires à faire arbitrer par un humain.
- Une prédiction du moteur n'est jamais écrite comme un jugement humain.

## Contrat d'enregistrement
Un jugement est écrit dans E1 comme entrée de type decision avec le schéma MEC-LLM/D5-P17/JUGEMENT_CONTRASTIF/1. L'auteur, la justification, la référence de jugement et les preuves des deux observations sont conservés.

Le statut E1 validee signifie ici « étiquette explicitement validée par un décideur humain pour l'apprentissage supervisé ». Il ne prouve ni la vérité universelle de l'énoncé, ni l'authenticité indépendante du document d'origine. Les entrées hypothese, contested et refutee restent conservées, mais ne sont pas utilisées pour entraîner la vue P15.

## Corrections
Une correction est une nouvelle entrée E1 qui cite l'identifiant de jugement remplacé. La paire doit être identique, après normalisation de son ordre. L'ancien enregistrement reste intact dans E1. Deux décisions actives pour la même paire, sans lien de correction explicite, provoquent un refus.

## Persistance et reprise
L'adaptateur n'écrit aucun fichier de mémoire séparé. Pour persister/recharger, utiliser les opérations natives MemoireConnaissances.exporter() et MemoireConnaissances.charger(), puis reconstruire MemoireLongue(e1). Les tests exécutent réellement le cycle export/rechargement/reconstruction.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p17 -p "test_*.py" -v

Tests internes de développement, non indépendants. P17 ne démontre pas une compréhension autonome du français ni une intelligence générale.


## Démonstration reproductible
Exécuter depuis la racine du dépôt :

`python RECHERCHE_D/d5_p17/demo_apprentissage_e1_e7_d5_p17.py`

Le scénario imprime un JSON avec : première proposition EQUIVALENT, correction humaine DISTINCT, export/rechargement E1, reconstruction E7/P15, vérification de l'invariance à l'ordre de la paire, et abstention sur un cas éloigné. Les exemples sont synthétiques et auto-déclarés; le scénario vérifie le cycle logiciel, pas la validité sémantique des étiquettes.
