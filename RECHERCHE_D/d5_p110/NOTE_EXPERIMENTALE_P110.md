# D5-P110 — Extracteur de caractéristiques de surface françaises

## Objectif
Fournir à P109 une représentation reproductible du texte brut, sans inventer
d'analyse grammaticale. Le module normalise Unicode NFC, segmente mots,
formes avec apostrophe et ponctuation, puis calcule des propriétés observables.

## Caractéristiques produites
Clé lexicale exacte, nombres de tokens/mots/caractères/signes, premier et
dernier token/mot, présence d'apostrophe, de point d'interrogation et
d'exclamation, et majuscule initiale. Toutes les valeurs sont scalaires et
compatibles avec le contrat d'entrée P109.

## Cloisonnement
Les cas bruts ne peuvent contenir que case_id et surface. La fonction de
construction des exemples TRAIN exige un dictionnaire d'étiquettes correspondant
exactement aux identifiants TRAIN. Aucune étiquette de VALIDATION ou TEST n'est
acceptée par cette fonction. Le module n'accède à aucun fichier de référence.

## Limites
Ce n'est ni un lemmatiseur, ni un analyseur morphologique, syntaxique ou
sémantique. « Le chat dort » et « Dort le chat » restent des séquences de surface
différentes. Les features ne disent pas qui est sujet, objet ou agent. B1
mémorise une phrase normalisée exacte ; B2 applique des motifs de surface gelés.

## Qualification
Les tests sont synthétiques et vérifient la segmentation, les compteurs, la
normalisation, le contrat P109 et les refus de fuite d'étiquettes. Ils ne
mesurent pas la qualité d'une analyse linguistique ni la généralisation réelle.
