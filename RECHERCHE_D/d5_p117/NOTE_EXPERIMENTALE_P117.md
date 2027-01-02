# NOTE EXPÉRIMENTALE P117 — Évaluation dimensionnelle REP V61

**Statut :** scorer dimensionnel intégré ; tests synthétiques internes ; aucune VAL indépendante.

P117 comble une limite des scores à égalité JSON stricte : une REP sémantique
contient des identifiants et métadonnées, et un score exact intégral ne dit pas
quelle capacité est réussie ou défaillante. Le scorer utilise donc la fonction
comparer_dimension du ValideurSemantique V61 pour D1-D7, avec numérateurs et
dénominateurs propres à chaque dimension.

Le contrôle d'inventions réutilise le scanner du comparateur D3 historique,
avec la phrase source et un vocabulaire de surface simple. Il est heuristique
et tout drapeau demande une revue ; il ne prouve pas automatiquement qu'une
REP n'invente rien.

Les abstentions correctes, fausses abstentions et fausses affirmations sont
séparées. Les dimensions absentes des références ne sont pas notées. Une
comparaison M/A est appariée sur les mêmes case_id et les mêmes références.

Les fixtures internes utilisent « Fatou a lavé les habits. » et des attendus
rédigés dans le test, non un paquet VAL externe. Cette suite valide la mécanique
de scoring, pas la justesse du moteur sur le français en général. Les résultats
D3 historiques de V61 avaient déjà montré un NO-GO sur la fidélité sémantique
stricte ; P117 ne modifie ni ces résultats ni le banc gelé.
