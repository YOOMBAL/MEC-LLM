# D5-P84 — Journal conceptuel append-only

P84 conserve les propositions conceptuelles, contre-exemples, révisions et
décisions humaines dans un journal JSONL append-only, chaîné par SHA-256.

## Garanties techniques
- chaque événement est validé avant écriture ;
- chaque ligne référence l'empreinte de la ligne précédente ;
- chaque événement possède une empreinte SHA-256 ;
- les identifiants d'événement sont uniques ;
- toute modification/suppression/réorganisation détectable rompt la chaîne ;
- une décision de validation ou de rejet exige un acteur humain distinct
  du moteur et une justification non vide ;
- la projection de statut est calculée en lecture seule.

## Exemple d'utilisation
```python
from journal_concepts import construire_evenement, ajouter_evenement, lire_journal, projeter_statuts

e = construire_evenement(
    event_id="evt-001", concept_id="CAND-123",
    type_evenement="PROPOSITION", horodatage="2027-01-01T12:00:00Z",
    acteur="mec-llm",
    donnees={"formes": ["chat", "chien"], "empreinte_evidence": "a" * 64},
)
ajouter_evenement("memoire/concepts.jsonl", e)
print(projeter_statuts(lire_journal("memoire/concepts.jsonl")))
```

## Limites
La chaîne de hachage détecte des altérations, mais ne protège pas contre un
attaquant qui réécrit l'intégralité du journal et recalcule toutes les empreintes.
Pour une preuve externe, il faut publier ou conserver séparément l'empreinte
finale (ancrage indépendant). Les horodatages sont fournis par l'appelant et
ne sont pas certifiés. P84 ne prouve pas qu'un concept est vrai : seule une
décision humaine documentée peut changer le statut en validé ou rejeté.
