# D5-P11 — proposition de correspondances de prédicats depuis le français

P11 ajoute un premier mécanisme lexical de proposition des correspondances entre relations. Il compare les mots de contenu de définitions françaises, vérifie des rôles argumentaux canoniques explicitement annotés, contrôle la polarité/negation, puis soumet le contrat à P10.

## Mécanisme
- Normalisation Unicode et casse; extraction de mots.
- Retrait d'une liste limitée de mots vides; aucune lemmatisation, analyse syntaxique ou désambiguïsation.
- Similarité Jaccard sur les mots de contenu; au moins deux mots communs.
- Les rôles canoniques doivent former le même ensemble; leur ordre détermine la permutation d'arguments.
- Une contradiction explicite de négation bloque le transfert.
- Les égalités de score produisent AMBIGUE; absence de candidat produit INDETERMINE.
- Les deux définitions doivent avoir extrait et localisateur; P10 vérifie ensuite les faits cibles.
- Le résultat positif reste CANDIDAT_A_VERIFIER.

## Limites
Les définitions et rôles sont fournis par des sources ou annotateurs; P11 ne les apprend pas. Le score lexical n'est ni une probabilité ni une preuve de synonymie. Il ne gère pas les synonymes absents du texte, la morphologie française, la polysémie, les métaphores ou la causalité. Les tests sont internes et non indépendants. Aucun résultat ne démontre une compréhension générale du français.
