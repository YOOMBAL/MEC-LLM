# D5-P95 — Induction, contre-exemples et révision contrôlée

## Objet
P95 met en place un cycle expérimental explicite : observations étiquetées,
production d'hypothèses conjonctives, prédiction candidate, confrontation par
contre-exemples et réinduction. Une évaluation séparée mesure ensuite le transfert
sur des cas cachés, sans les ajouter aux données d'apprentissage.

## Fichiers
- `induction_revision.py` : induction, prédiction prudente, confrontation,
  journal d'empreintes et évaluation séparée.
- `test_induction_revision.py` : tests de contrat et démonstration synthétique.

## Exemple de portée
Le micro-jeu de test associe la couleur rouge à A et bleu à B, avec des formes
cercle/carré pendant l'apprentissage, puis triangle à l'évaluation. Le moteur
peut proposer une règle `couleur=rouge` transférable à triangle. Ce résultat
est construit par l'auteur du test : il vérifie le comportement logiciel, pas
une découverte autonome dans le monde ni une compétence linguistique.

Un contre-exemple rouge/triangle étiqueté B est intégré au jeu de confrontation.
La réinduction recalcule les hypothèses et conserve les empreintes avant/après.
Ce jeu de confrontation ne doit pas être confondu avec le jeu de validation final.

## Garde-fous
- L'inducteur ne reçoit que les observations d'apprentissage explicitement passées.
- Les cas cachés et leurs attendus ne sont acceptés que par la fonction d'évaluation.
- Les identifiants sont uniques entre observations et contre-exemples.
- Les hypothèses restent `HYPOTHESE_NON_VALIDEE`; aucune promotion automatique.
- En absence de règle, le moteur s'abstient ; en désaccord entre hypothèses minimales,
  il signale un conflit.
- Le plafond d'énumération évite une explosion combinatoire non maîtrisée.
- Le journal conserve des empreintes, pas une preuve de provenance externe.

## Limites
Le monde des caractéristiques et les étiquettes sont structurés et fournis par
l'expérimentateur. La méthode énumère des conjonctions simples ; elle ne découvre
pas ses propres capteurs, n'extrait pas les caractéristiques du français brut,
ne vérifie pas la vérité des labels et ne garantit pas la causalité. Les cas cachés
de la suite de tests ne constituent pas un banc indépendant détenu par un tiers.
Aucune découverte scientifique ou compréhension générale n'est revendiquée.

## Exécution
```bash
python -m unittest discover -s RECHERCHE_D/d5_p95 -p "test_*.py" -v
```
