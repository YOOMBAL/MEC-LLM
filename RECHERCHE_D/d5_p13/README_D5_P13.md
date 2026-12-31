# D5-P13 — ancrage par identité de sens relationnel

P13 ajoute un identifiant de sens relationnel partagé entre la relation source et la relation cible. Cette identité permet de proposer des correspondances même lorsque les mots employés sont différents, et de refuser des relations lexicalement proches mais documentées comme des sens différents.

## Contrat
- Un seul ancrage de sens par prédicat et domaine.
- L'identifiant de sens, les rôles argumentaux, la polarité et les références documentaires sont obligatoires.
- Les rôles et la polarité de l'ancrage doivent correspondre à la description de relation.
- Un identifiant différent bloque une proximité lexicale trompeuse; un identifiant absent donne INDETERMINE.
- Plusieurs relations cibles partageant le même identifiant donnent AMBIGUE.
- Le contrat final est vérifié par P10 sur les faits cibles.
- Un succès reste CANDIDAT_A_VERIFIER.

## Limites
Les identifiants de sens sont fournis manuellement; P13 ne découvre pas le sens et ne prouve pas que deux identifiants identiques sont justes. Les preuves documentaires sont citées, pas authentifiées. Cette brique est une interface possible vers une future mémoire de concepts MEC-LLM, pas encore une intégration à cette mémoire. Tests internes, non indépendants.
