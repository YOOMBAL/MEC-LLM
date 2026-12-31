# D5-P23 — pont P22 vers ObservationRelation P17

## But
Permettre à une phrase reconnue par le micro-parseur P22 de devenir une observation structurée compatible avec P17, sans écrire de connaissance et sans attribuer de label.

## Champs transportés
- prédicat et polarité extraits par P22;
- rôles agent/patient, uniquement pour la grammaire SVO prise en charge;
- identifiants et types d'arguments provenant du lexique explicite P22;
- phrase source exacte, conservée comme définition et extrait de preuve;
- SHA-256 recalculé sur l'extrait UTF-8;
- domaine, identifiant de preuve, localisateur et contexte fournis par l'appelant.

## Garde-fous
- P22 doit retourner CANDIDAT_A_VALIDER; AMBIGU/INDETERMINE/REFUS ne produisent aucune observation.
- Domaine, preuve et localisateur sont obligatoires.
- Aucune écriture E1, aucun label P17, aucune décision E6.
- La validation humaine reste requise avant tout réemploi dans un transfert inter-domaines.

## Limites
La conversion n'ajoute aucune compréhension au parseur P22. Les rôles restent une convention grammaticale limitée, le lexique est manuel et le hash prouve l'intégrité de l'extrait reçu, pas la vérité de son contenu.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p23 -p "test_*.py" -v

Tests internes, non indépendants.
