# D5-P37 — parcours intégré de deux pronoms résolus vers E6

## Objectif
Relier les résolutions anaphoriques P35 aux observations P17 puis à la chaîne C12/P19/P18/E6, sans perdre les preuves des antécédents.

## Étapes
1. P35 résout chaque clitique le/la/les seulement à partir d'une mention antérieure exacte, sourcée et unique.
2. P36 transforme chaque résultat candidat en ObservationRelation P17 tout en conservant la phrase originale et la référence de l'antécédent.
3. P37 construit les fragments C12 `FAIT: PREDICAT(agent,patient)` depuis les identités résolues.
4. P19 vérifie les fragments exacts et leurs prédicats/arités.
5. P18 soumet une proposition E6 avec EQUIVALENT / DISTINCT / ABSTENTION.

## Garde-fous
- Si une phrase est AMBIGU ou INDETERMINE, la chaîne s'arrête avant E6.
- Les domaines source/cible doivent être distincts.
- E1/E6/E7/C12 doivent partager les mêmes instances de mémoire.
- E6 reste `proposee`, sans option retenue; aucune décision appliquée ni label P17 n'est créé.
- Les preuves des antécédents et les phrases originales sont conservées.

## Limites
P37 ne résout que des pronoms objets simples pris en charge par P35. Le lexique, les antécédents et leurs sources sont fournis explicitement. Tests internes, non indépendants.


## Extension P38 / raccord P39

Le parcours P37 route maintenant les clitiques objets par P38 :
- « le / la / les » restent traités par P35 ;
- « l' / l’ » sont traités par P38, avec exigence d'une identité singulière unique ;
- les deux familles rejoignent le même pont P36 et la même chaîne C12/P19/E6.

Le banc P37 ajoute deux scénarios de bout en bout : deux élisions résolues vers une proposition E6 non appliquée, et deux antécédents singuliers possibles qui bloquent le parcours. Tests internes, non indépendants.


## Extension P40 / raccord P41

P37 accepte désormais, en plus des clitiques simples P35/P38, une forme contrôlée au passé composé avec auxiliaire avoir et COD antéposé. L'appelant fournit explicitement le lexique des participes passés P40. Les deux phrases continuent par le même pont P36 et la chaîne C12/P19/E6.

Deux tests intégrés vérifient :
- deux phrases au passé composé correctement accordées conduisent à une proposition E6 non appliquée ;
- un participe incompatible avec les traits de l'antécédent bloque le parcours avant E1/E6.

La forme composée ne prend pas en charge la négation, le passif, l'auxiliaire être ou les formes non lexicalisées. Tests internes, non indépendants.


## Extension P42 — négation au passé composé

Le routeur P40 délègue désormais le patron négatif explicite à P42 : `ne/n + clitique + a/ont + pas/point + participe`. P42 restitue la polarité négative dans l'observation P17, tout en laissant à P40 la vérification du COD, du participe et de l'auxiliaire.

Un test supplémentaire fait traverser deux phrases négatives au parcours C12/P19/E6 et vérifie que les deux polarités restent négatives. Toute décision E6 demeure une proposition humaine non appliquée.


La négation intégrée P42 est conservée à deux niveaux : la polarité structurée des observations P17, comparée par P17, et deux propriétés explicites dans la situation C12. Le parseur C12 actuel stocke ces propriétés ; il ne réalise pas encore une inférence logique générale sur la polarité.


## Extension P43 — négation aux temps simples

Le routeur P40 délègue désormais les formes `ne/n + clitique + verbe + pas/point` au module P43 lorsque le verbe appartient au lexique P22 au présent, à l'imparfait ou au futur simple. P35/P38 réalisent la résolution du clitique sur une phrase affirmative technique ; P43 restaure la phrase négative, sa polarité et ses offsets.

Un test intégré compare une phrase à l'imparfait et une phrase au futur, toutes deux négatives, jusqu'à une proposition E6 non appliquée.


## Extension P44 — variantes négatives « jamais » et « plus »

P42 (passé composé) et P43 (temps simples) acceptent désormais les marqueurs finaux « jamais » et « plus », en plus de « pas » et « point ». Ils conservent la polarité négative et délèguent l'antécédent et les contrôles grammaticaux aux résolveurs existants. Un parcours intégré vérifie une phrase au passé composé avec « jamais » et une phrase au présent avec « plus ».


## Extension P45 — destinataire indirect « lui / leur »

Le parcours accepte désormais une construction dative explicite avec deux rôles `agent` et `destinataire`. P36 transporte ces rôles tels quels vers P17 ; le destinataire n'est jamais renommé en patient COD.

Un test intégré fait traverser « lui » (singulier) et « leur » (pluriel) jusqu'à une proposition E6 non appliquée.


## Extension P46 — négation des pronoms indirects

Le routeur délègue désormais `ne/n + lui/leur + verbe + pas/point/jamais/plus` à P46. P46 réutilise P45 pour l'identité et le rôle destinataire, puis restaure la négation. Un test intégré traverse « lui » et « leur » à la forme négative jusqu'à une proposition E6, en gardant le rôle `destinataire`.


## Extension P47 — « lui/leur » au passé composé

Le parcours prend maintenant en charge les pronoms indirects avec « a/ont + participe » au moyen de P47. Le lexique du participe précise la forme support P45 adaptée au nombre du sujet. Le nombre du sujet détermine l'auxiliaire ; le destinataire COI ne déclenche pas d'accord du participe. Deux parcours intégrés vérifient les formes positives et négatives jusqu'à une proposition E6 non appliquée.


## Extension P48 — double clitique COD + COI

Le parcours P37 reçoit maintenant deux contextes séparés lorsque la phrase contient les deux clitiques. P35 résout le COD dans le contexte patient, P45 résout le COI dans le contexte destinataire. P48 assemble les rôles `agent/patient/destinataire`, et P17/P19/C12 conservent les trois arguments. Le test intégré vérifie deux phrases ternaires jusqu'à une proposition E6 non appliquée.


## Extension P49 — négation du double clitique

Le parcours reconnaît aussi `ne/n + COD + COI + verbe + pas/point/jamais/plus`. P49 délègue les deux antécédents à P48 et restaure la polarité négative. Le test intégré combine « ne le lui donne jamais » et « ne la leur donne plus », conserve les trois rôles et vérifie les faits C12 ternaires avant la proposition E6.


## Extension P50 — double clitique au passé composé

P37 route les formes positives `COD + COI + a/ont + participe` à P50. P40 contrôle l'accord du participe avec le COD antéposé ; P47 vérifie l'identité du destinataire et l'accord du sujet avec l'auxiliaire sans accorder le participe avec le COI. Le parcours ternaire complet est testé avec `donné` (COD masculin) et `donnée` (COD féminin).


## Extension P51 — négation du double clitique au passé composé

Le parcours prend maintenant en charge `ne/n + COD + COI + a/ont + pas/point/jamais/plus + participe`. P51 délègue les deux antécédents et les contrôles d'accord à P50/P40/P47, puis restaure la polarité négative. Le test intégré compare « ne le lui a jamais donné » et « ne la leur a plus donnée » jusqu'à E6 en gardant les trois rôles.


## Extension P52 — COD pluriel et accord croisé

P52 compile les formes de participe explicitement déclarées pour COD masculin/féminin, singulier/pluriel et produit les supports P47 du sujet singulier/pluriel. P37 teste les paires « les leur a donnés » (sujet singulier, COD masculin pluriel) et « les leur ont données » (sujet pluriel, COD féminin pluriel) jusqu'à E6.


## Extension P53 — négation au passé composé avec COD pluriel

P37 route les phrases négatives contenant le COD pluriel `les` vers P53 si un lexique d'accord P52 est fourni. P53 compile les formes et supports explicitement déclarés, puis délègue à P51/P50/P40/P47. Le test intégré combine un sujet pluriel et un COD masculin pluriel, puis un sujet singulier et un COD féminin pluriel, jusqu'à une proposition E6 non appliquée.


## Extension P54 — complément indirect nominal introduit par « à »

Le parcours P37 route les phrases avec trois groupes nominaux vers P54 lorsque le verbe est lexicalisé dans P22 et P45. Les contextes anaphoriques ne sont pas utilisés : le sujet, le COD et le destinataire sont directement localisés dans la phrase. Le test intégré vérifie deux domaines jusqu'à une proposition E6 non appliquée.


## Extension P55 — contractions « au / aux »

P37 route désormais les contractions `au/aux` vers P55 avant le patron non contracté P54. P55 développe techniquement le groupe destinataire pour l'analyse, puis restaure la surface originale dans le résultat et P17. Le test intégré compare une relation au singulier (« au client ») et une relation au pluriel (« aux opérateurs ») jusqu'à E6.
