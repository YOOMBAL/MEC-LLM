# D5-P80 — Note expérimentale

Date : 2027-01-01

## Question

Comment confronter des classes apprises sans annotations au jugement de personnes indépendantes, sans leur montrer les scores ni les décisions du moteur ?

## Protocole technique

P80 crée des items anonymisés à partir des paires internes aux classes TRAIN et des contextes immédiats de ces formes dans TEST. L'ordre des items et des formes est déterminé par une graine. Les scores, classes et prédictions du moteur ne sont pas exportés.

Chaque évaluateur reçoit un gabarit distinct, relié à l'empreinte du paquet, et choisit OUI, NON ou INDETERMINE. Le scorer vérifie l'exhaustivité et l'unicité des évaluateurs, puis calcule l'accord brut, le kappa de Cohen par paire d'évaluateurs et les décisions majoritaires ou désaccords.

## Non-réinjection

Les annotations sont conservées dans le flux du scorer indépendant. Elles ne sont jamais transmises à P74, P76 ou P77.

## Portée

P80 prépare l'infrastructure. Tant que de vrais évaluateurs n'ont pas annoté un TEST réellement indépendant, aucun accord humain ni validation linguistique n'est revendiqué.
