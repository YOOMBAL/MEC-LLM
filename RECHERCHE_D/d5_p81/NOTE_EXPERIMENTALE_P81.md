# D5-P81 — Note expérimentale

Date : 2027-01-01

## Changement

Ajout d'un lanceur local qui exécute de façon déterministe les étapes D5-P71, P73, P74, P75, P76, P78, P79 et P80 à partir d'un manifeste JSONL local.

## Garde-fous

- séparation TRAIN/TEST par document via P71 ;
- provenance et licences conservées dans P73 ;
- induction P74 limitée au TRAIN ;
- évaluation P75/P76 sur TEST tenu à part ;
- audits P78/P79 limités au TRAIN ;
- annotation P80 exportée séparément, sans réinjection dans le modèle ;
- rapport sans textes complets, protégé par SHA-256 ;
- écriture sans écrasement par défaut.

## Portée

Les tests utilisent quatre documents synthétiques. Ils valident l'assemblage et les protections techniques, pas la qualité de généralisation du modèle ni les droits de sources réelles. Aucune source externe n'est téléchargée.
