# CONTRAT DE REPRÉSENTATION D2 (v1) — SERRE HORTICOLE

Contrat commun aux 4 hypothèses concurrentes du front-end linguistique.
Le banc et le lexique sont SCELLÉS avant l'écriture des prototypes.

## Fragment canonique (une ligne, format)

```
OBJET: <id>                          entité nommée (article supprimé)
FAIT: <pred>(<arg>[,<arg2>])         affirmation positive
NEGATION: <pred>(<arg>)              négation explicite (pas/jamais/plus/aucun)
QUESTION: <pred>(<arg>|?V)           interrogation sur un prédicat
PROPRIETE: <objet>,<valeur>          propriété d'une entité
TEMPORALITE: <expression>            repère temporel explicite de la phrase
CAUSE_CANDIDATE: <pred>(<a>) -> <pred>(<b>)   causalité EXPRIMÉE (parce que) —
                                              candidate, preuve unique, JAMAIS validée
REGLE_CANDIDATE: si <pred>(<a>) alors <pred>(<b>)   condition exprimée (si...alors)
INCONNU: <terme>                     mot hors lexique — conservé, jamais inventé
AMBIGU: <ligne1> | <ligne2>          deux lectures concurrentes, AUCUN choix
RELATION: seq(<pred1>(<a>),<pred2>(<b>))        ordre explicite (puis, ensuite, d'abord)
```

## Règles d'or

1. Chaque fragment doit être JUSTIFIÉ par un segment du texte (span cité).
2. Une négation N'EST JAMAIS un fait positif ; une question N'EST JAMAIS un fait.
3. Un mot hors lexique → INCONNU (l'argument reste enregistrable, le prédicat inconnu n'est jamais inventé).
4. Une ambiguïté réelle → AMBIGU (jamais de choix automatique).
5. La causalité exprimée → CAUSE_CANDIDATE uniquement (association ≠ causalité).
6. Les accords/conjugaisons sont ramenés au LEMME du lexique (arrosée/é/es → arroser).

## Lexique du domaine (connaissance statique commune — prior, PAS un attendu)

```json
{"predicats": {"arroser": {"surface": ["arrose", "arrosé", "arrosée", "arrosés",
        "arrosées", "arrosage", "arrosement", "arrosait", "arrosa"], "args": 1},
   "semer": {"surface": ["seme", "semé", "semée", "semés", "semées", "semis",
        "semailles", "sema"], "args": 1},
   "traiter": {"surface": ["traite", "traité", "traitée", "traités", "traitées",
        "traitement", "traitait"], "args": 1},
   "recolter": {"surface": ["récolte", "récolté", "récoltée", "récoltés",
        "récoltées", "cueillette"], "args": 1},
   "ouvrir": {"surface": ["ouvre", "ouvert", "ouverte", "ouverts", "ouvertes",
        "ouverture"], "args": 1},
   "mesurer": {"surface": ["mesure", "mesuré", "mesurée", "mesurer"], "args": 2},
   "malade": {"surface": ["malade", "malades"], "args": 1},
   "humide": {"surface": ["humide", "humides", "humidité"], "args": 1},
   "seche": {"surface": ["sec", "sèche", "secs", "sèches", "séchée"], "args": 1},
   "pousser": {"surface": ["pousse", "poussé", "poussée", "poussent"], "args": 1},
   "porter_fruits": {"surface": ["porte des fruits", "porté des fruits"], "args": 1},
   "maladie": {"surface": ["maladie", "maladies"], "args": 1}},
 "homonymes": {"pousse": ["pousse(nom)", "pousser(verbe)"],
               "porte": ["porte(nom)", "porter(verbe)"]},
 "objets": ["serre_A", "serre_B", "serre_C", "basilic", "tomate", "plants",
            "planton", "capteur_humidite", "porte_serre_B", "feuille", "graine"],
 "temporalite": ["hier", "ce matin", "demain", "la semaine dernière",
                 "avant-hier", "ce soir", "cette nuit", "lundi dernier", "la semaine prochaine",
                 "chaque matin"],
 "negations": ["pas", "jamais", "plus", "aucun", "aucune", "ne"],
 "sequentiel": ["puis", "ensuite", "d'abord", "après quoi", "enfin"],
 "cause": ["parce que", "car", "puisque"],
 "condition": ["si"],
 "question_mots": ["combien", "quand", "est-ce que", "quelle", "quel"]}
```

La surface citée dans la justification reste le texte ORIGINAL (aucune invention).
