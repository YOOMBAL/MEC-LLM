# D5-P14 — intégrité documentaire des ancrages de sens

P14 relie chaque ancrage P13 à une pièce P05 identifiée. Le lien doit préserver le domaine, l'extrait exact, le localisateur et l'empreinte SHA-256.

## Garde-fous
- Une pièce unique par identifiant.
- Nature attendue : `correspondance`.
- Domaine, extrait et localisateur doivent correspondre exactement à l'ancrage.
- SHA-256 recalculé sur l'extrait UTF-8.
- Pièce absente -> INDETERMINE; incohérence ou hash incorrect -> REFUS.
- Après contrôle, le transfert P13/P10/P09 est exécuté; un succès reste CANDIDAT_A_VERIFIER.

## Limites
Un hash prouve l'intégrité du texte reçu, pas l'authenticité du document original, ni la pertinence sémantique de l'extrait, ni la vérité de l'identifiant de sens. Les ancrages restent déclarés manuellement. Tests internes, non indépendants.
