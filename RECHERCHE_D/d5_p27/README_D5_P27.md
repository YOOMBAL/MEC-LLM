# D5-P27 — contrôle optionnel de l'accord du passif français

## Objectif
Ne pas confondre une forme passive lexicalement reconnue avec une forme grammaticalement accordée lorsque le lexique contient assez d'informations.

## Nouveaux traits lexicaux
Les entrées d'entité peuvent déclarer :
- genre : masculin / feminin;
- nombre : singulier / pluriel.

Les entrées verbales passives peuvent déclarer :
- accord_genre du participe;
- accord_nombre du participe.

Ces champs sont optionnels afin de préserver la compatibilité des anciens lexiques.
Les formes verbales utilisent désormais une normalisation sensible aux accents : « mesure » et « mesuré » restent deux formes distinctes. Les noms d'entités conservent la normalisation lexicale tolérante historique.

## Deux modes
- Mode permissif (défaut) : conserve le candidat si l'accord ne peut pas être contrôlé; le résultat porte explicitement accord_grammatical_non_verifie.
- Mode strict (`verifier_accord_passif=True`) : si les traits requis manquent, retourne INDETERMINE.
- Tout désaccord effectivement observable entre patient, auxiliaire et participe retourne REFUS dans les deux modes.

## Contrôles
- Patient singulier/pluriel comparé à est/sont.
- Genre et nombre déclarés du patient comparés aux traits déclarés du participe.
- Formes participiales ambiguës avec des traits incompatibles restent AMBIGU.
- P23 transmet le statut de vérification d'accord au contexte de l'observation P17.

## Limites
Ce contrôle ne résout pas l'accord général du français. Il couvre uniquement le passif contrôlé P22 avec lexique annoté. Les traits lexicaux sont fournis manuellement; le parseur ne devine ni genre ni nombre. L'accord correct ne prouve pas la vérité de la proposition. Tests internes, non indépendants.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p27 -p "test_*.py" -v
