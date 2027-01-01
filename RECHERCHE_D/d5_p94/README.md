# D5-P94 — Scorer aveugle de généralisation

## But
Mesurer séparément la généralisation compositionnelle, lexicale et le transfert à
des constructions nouvelles, tout en rendant visibles les erreurs, les abstentions
et les concentrations par source/construction.

## Architecture sans fuite
Le moteur reçoit uniquement le paquet VAL et renvoie un JSONL de prédictions.
Le dépositaire indépendant conserve le manifeste avec les attendus. Le scorer P94
réunit les deux après exécution et vérifie l'empreinte du paquet. Les prédictions
doivent contenir exactement : case_id, prediction, abstention, motif_abstention.
Tout champ supplémentaire (dont un attendu) est refusé.

## Mesures
Exactitude sur tous les cas (une abstention compte comme non-réussite), couverture,
exactitude sur les réponses, erreurs affirmées, abstentions, ventilations par strate,
source et construction, intervalles de Wilson descriptifs. Une baseline majoritaire
peut être fournie seulement si sa classe a été calculée sur TRAIN.

## Strates
- GENERALISATION_COMPOSITIONNELLE : éléments connus combinés d'une manière nouvelle.
- GENERALISATION_LEXICALE : transfert nécessitant des formes lexicales nouvelles.
- TRANSFERT_CONSTRUCTION : structure nouvelle, définie et annotée par le dépositaire.
- CONTROLE_DISTRIBUTION : cas de contrôle pour détecter les biais de distribution.

Les définitions et les attendus doivent être fixés par un dépositaire indépendant
avant de soumettre le paquet au moteur. P94 ne crée pas lui-même un banc VAL aveugle.

## Limites
Aucun vrai paquet indépendant n'est inclus. Les tests utilisent des fixtures
synthétiques et valident le scorer, pas les capacités linguistiques de MEC-LLM.
L'intervalle de Wilson ne corrige pas la dépendance entre cas. Un résultat élevé
ne prouve pas une compréhension générale du français.
