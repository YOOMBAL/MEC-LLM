# RÉVISION E — INDÉPENDANCE DE B-VAL : RESPONSABILITÉS ET SCELLEMENT (GO révision §E)

## 1. Correction apportée par cette révision

La v1 (`PROTOCOLE_DEV_EVAL_D3R.md`) laissait ambiguë la rédaction des attendus B-VAL (« rédigés par le contrôleur OU rédigés par l'auteur puis contrôlés ») et n'imposait pas de mécanisme de scellement vérifiable. La v2 fixe : **rédaction contrôleur OU rédaction auteur + contrôle ligne à ligne, mais dans les deux cas : contrôle → signature → gel → exécution → scellé des sorties → SEULEMENT ALORS accès de l'auteur aux attendus.**

## 2. Matrice des responsabilités

| Tâche | Auteur du moteur | Contrôleur indépendant | Décideur |
|---|---|---|---|
| Rédiger les 60 phrases B-VAL | propose | révise/complète | — |
| Rédiger les attendus B-VAL | **interdit seul** | rédige, OU révise ligne à ligne toute rédaction auteur | — |
| Signer les attendus (empreinte + date + nom) | — | **OUI (seul signataire)** | — |
| Geler le fichier attendus | exécute l'opération de gel | — | — |
| Confirmer par déclaration l'absence d'accès aux attendus | **OUI** | — | — |
| Exécuter le run | oui | observe (peut assister) | — |
| Sceller les sorties | oui | — | — |
| Publier attendus à l'auteur | reçoit | publie | — |
| Comparaison + rapport | rédige | contre-signature sur les mesures | valide le GO/NO-GO |

## 3. Séquence de scellement (obligatoire, horodatée)

1. `BVAL_PHRASES.json` gelé + empreinte publiée.
2. `BVAL_ATTENDUS.json` rédigé → révisé ligne à ligne → **signé** (le fichier contient : nom du contrôleur, date, empreinte du fichier de phrases) → gel + empreinte publiée dans un manifeste.
3. **Déclaration écrite de l'auteur** : « je n'ai ni lu ni eu accès au contenu de BVAL_ATTENDUS.json à la date du run » (archivée).
4. Run M14 sur les phrases → scellé des sorties (empreinte).
5. Publication : l'auteur reçoit l'accès aux attendus ; comparaison par le comparateur publié ; contre-signature du contrôleur sur les mesures.
Tout manquement (accès anticipé, signature manquante) → run invalide, déclaré comme tel.

## 4. Si AUCUN contrôleur indépendant n'est disponible (limite déclarée, pas contournée)

Le GO révision l'exige : **ne pas qualifier artificiellement l'évaluation d'indépendante.** Formulation obligatoire dans le rapport :
> « Évaluation NON indépendante : attendus rédigés par l'auteur du moteur, scellés avant le run (empreinte publiée), sorties scellées avant comparaison, publication intégrale pour audit a posteriori. La réserve « absence de relecture humaine indépendante » est MAJORÉE en limitation principale. »
Conséquences à inscrire : les seuils GO/NO-GO restent applicables mais le rapport ne peut pas conclure à une validation indépendante ; une re-qualification exigera un contrôle a posteriori par un tiers.

## 5. Mécanique technique d'accès (dans l'environnement actuel)

Le bac à sable n'impose pas de permissions par fichier : la garantie est **procédurale** (gels + empreintes + déclarations + publication) et non cryptographique. Mesures concrètes : fichier attendus stocké hors du répertoire de travail de l'auteur pendant le run (ex. `ETAPE_D/D3_R/bval_scelle/`), empreinte publiée AVANT le run dans un manifeste horodaté, aucun outil de l'auteur ne lit ce chemin tant que le scellé des sorties n'existe pas (vérifiable par l'absence de lecture dans les journaux d'actions). Limite assumée et documentée.

## 6. B-DEV (rappel corrigé)
Attendus B-DEV : rédigés par l'auteur, **revus ligne à ligne par le contrôleur avant gel** (corrections du contrôleur prévalentes) ; l'auteur y a accès (banc de développement). Aucun recouvrement avec B-VAL ni avec les bancs historiques (cf. révision G).
