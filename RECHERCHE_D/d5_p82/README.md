# D5-P82 — Porte d'admission des sources et droits

## But
Empêcher qu'un manifeste P71 soit utilisé dans une campagne MEC-LLM sans une
politique d'usage explicite et une liste blanche exacte de licences approuvées
par le responsable du projet.

## Règles
- L'usage doit être déclaré : `commercial`, `non_commercial` ou
  `recherche_interne`.
- Une liste blanche non vide doit être fournie par l'opérateur. Les libellés
  de licence sont comparés exactement ; aucune licence n'est interprétée.
- Chaque document doit avoir un identifiant unique, une licence autorisée,
  `droits_verifies=true`, une attribution non vide et une URL HTTP(S).
- Les documents non conformes sont refusés individuellement ; aucun document
  refusé n'est implicitement admis.
- Le rapport garde la licence déclarée et les motifs de refus.

## Exemple
```python
from charger_corpus_externe import lire_manifeste_jsonl
from porte_admission_droits import qualifier_admission

documents, empreinte = lire_manifeste_jsonl("manifeste.jsonl")
rapport = qualifier_admission(
    documents,
    usage_declare="recherche_interne",
    licences_autorisees={"LIBELLE_EXACT_VERIFIE_PAR_LE_RESPONSABLE"},
)
print(rapport.vers_dict())
if rapport.nombre_refuses:
    raise SystemExit("Campagne bloquée : documents non admis")
```

## Limites non négociables
Cette porte est un garde-fou technique, pas un avis juridique. Elle ne vérifie
pas les textes de licence, les droits de tiers incorporés, les exceptions,
les obligations d'attribution ou de partage à l'identique. La liste blanche
doit être établie après lecture des conditions officielles pour l'usage visé.
Le système ne télécharge aucune donnée et ne choisit pas de licence à la place
du propriétaire du projet.

Aucune source externe réelle n'est déclarée admissible par défaut.
