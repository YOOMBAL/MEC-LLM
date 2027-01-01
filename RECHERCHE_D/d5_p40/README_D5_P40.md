# D5-P40 — pronoms objets COD au passé composé

## Objectif
Reconnaître un périmètre étroit de phrases actives où le pronom COD précède l'auxiliaire avoir : « Le capteur l'a mesurée », « Le technicien les a contrôlées ».

## Lexique requis
Chaque participe passé est déclaré explicitement par :
- sa forme exacte ;
- son lemme et son prédicat ;
- une forme de présent déjà reconnue par P35 ;
- le genre et le nombre attendus pour cette forme du participe.

P40 ne génère pas les conjugaisons. La forme du participe doit correspondre à une entrée P40 unique et à une forme support P35 unique.

## Contrôles
- résolution du clitique par P35 ou P38 à partir d'antécédents explicitement localisés et sourcés ;
- accord du participe passé avec le COD antéposé ;
- accord du nombre du sujet avec « a » / « ont » ;
- conservation de la phrase originale, des offsets, de la provenance et de l'empreinte du texte ;
- abstention ou refus en cas d'ambiguïté, de données grammaticales incomplètes ou d'accord incorrect.

## Périmètre exclu
Négation, auxiliaire être, passif, imparfait, futur, passé antérieur, pronoms indirects, propositions multiples et formes non lexicalisées. Les règles de grammaire ne sont pas extrapolées à ces cas.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p40 -p "test_*.py" -v`

Tests internes, non indépendants ; ils attestent uniquement les comportements explicitement codés.
