# D5-P36 — pont de la résolution pronominale vers P17

## Objectif
Transformer une résolution pronominale P35 candidate en `ObservationRelation` compatible avec P17, sans perdre la phrase originale ni la provenance de l'antécédent.

## Données conservées
- phrase originale complète, y compris le pronom;
- prédicat, polarité, rôles canoniques, identités et types;
- SHA-256 calculé sur la phrase originale;
- identifiant, preuve, localisateur, surface et offsets de l'antécédent;
- offsets exacts du pronom dans la phrase source;
- voix et temps grammaticaux.

## Garde-fous
- Seul un résultat P35 `CANDIDAT_A_VALIDER` devient une observation P17 candidate.
- Le patient doit avoir exactement la même identité que l'antécédent unique résolu.
- AMBIGU et INDETERMINE restent sans observation.
- Aucune écriture E1, aucun label humain, aucune décision E6.
- Le texte source reste la phrase d'origine; l'expansion technique P35 n'est jamais enregistrée comme preuve.

## Limites
P36 ne rend pas la résolution plus autonome; il transporte une résolution explicite déjà faite par P35. Les preuves restent déclarées et doivent être contrôlées avant apprentissage. Tests internes, non indépendants.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p36 -p "test_*.py" -v


## Extension P45 — rôles datifs

P36 accepte désormais deux schémas explicites : `agent/patient` pour le COD et `agent/destinataire` pour les pronoms indirects P45. Le second rôle est vérifié contre l'identité exacte de l'antécédent, puis conservé tel quel dans `ObservationRelation.roles` et `types_par_role`. Aucun destinataire n'est assimilé à un patient.
