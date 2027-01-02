# D5-P64 — Banc de robustesse et contrôles négatifs

**Statut : audit expérimental du modèle de surface P63 ; aucun résultat de compréhension grammaticale ou sémantique n'est revendiqué.**

## Objectif
Vérifier si les cadres P63 résistent à des changements sans signification pour le corpus (ordre des phrases, ajout d'un doublon) et mesurer les réponses à des contrôles de surface préparés séparément.

## Séparation
- TRAIN : phrases utilisées exclusivement pour induire le cadre P63.
- CONTRÔLES : phrases conservées à part et évaluées après induction.
- Les champs `attendu` décrivent uniquement le type de contrôle de surface prévu par l'expérimentateur ; ils ne sont pas fournis au système d'induction et ne constituent pas une annotation de grammaticalité.

## Mesures
- stabilité du cadre sous permutation de l'ordre des phrases ;
- stabilité des ancrages après ajout d'une copie d'une phrase TRAIN ;
- nombres de réponses compatibles, non conformes et indéterminées ;
- contrôles négatifs détectés et faux positifs sur les contrôles négatifs.

## Limites
Un cadre stable peut être stable et faux. Le doublon peut modifier les fréquences sans modifier les ancrages ; ce contrôle ne mesure donc pas l'indépendance statistique. Les contrôles négatifs sont construits à la main et leur validité dépend du protocole. Le test ne compare pas encore plusieurs corpus indépendants, plusieurs longueurs, ni des permutations lexicales contrôlées. La catégorie « compatible » signifie uniquement que les ancrages connus sont présents aux positions attendues.

## Prochaine étape P65
Construire un protocole multi-corpus avec partitions distinctes, corpus de tailles différentes, structures de longueurs variées, perturbations lexicales/positionnelles, baselines triviales et métriques fixées avant exécution. Faire examiner les contrôles par une personne indépendante avant de les utiliser comme référence.
