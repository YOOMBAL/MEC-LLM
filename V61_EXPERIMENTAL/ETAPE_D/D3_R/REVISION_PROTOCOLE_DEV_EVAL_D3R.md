# RÉVISION G — PROTOCOLE B-DEV / B-VAL : NON-CHEVAUCHEMENT, EMPREINTES, ACCÈS (GO révision §G)

Remplace les §2–4 de `PROTOCOLE_DEV_EVAL_D3R.md`. Corrections apportées : mécanique de non-chevauchement vérifiable, empreintes par fichier et par rôle, matrice de visibilité explicite, statut du banc historique précisé.

## 1. Non-chevauchement (vérification mécanique obligatoire)

Avant gel des bancs : pour tout couple de bancs (B-DEV, B-VAL, banc 130, banc D0, régression 46) : `normaliser(phrase)` (minuscules, accents repliés, espaces compressés) — l'intersection doit être **vide**, sinon phrase remplacée avant gel. Le résultat de la vérification (4×4) est archivé dans les manifestes des bancs. Cette vérification est aussi re-jouée en fin de campagne (contrôle qu'aucune phrase n'a migré).

## 2. Empreintes et responsables

| Artefact | Contenu | Responsable rédaction | Responsable contrôle/signature | Visibilité auteur | Gel |
|---|---|---|---|---|---|
| BVAL_PHRASES.json (~60) | phrases | propose (auteur) → révise contrôleur | contrôleur | oui avant run | avant run |
| BVAL_ATTENDUS.json | attendus | contrôleur (ou auteur→contrôle ligne à ligne) | contrôleur (seul signataire) | **NON avant le scellé des sorties** | avant run, empreinte publiée |
| BDEV_PHRASES.json (~120) | phrases | auteur | contrôleur (revue) | oui | avant première itération |
| BDEV_ATTENDUS.json | attendus | auteur | contrôleur (revue ligne à ligne, corrections prévalentes) | oui | avant première itération |
| manifeste de banc | empreintes + vérif non-chevauchement + signature contrôleur + date | — | contrôleur | oui | au gel |
| Sorties de run B-VAL | REP brutes | — | — | scellées par empreinte | après run |
| Banc 130 (+ manifeste, témoins) | historique | — | — | sorties D3 publiées | FIGÉ définitif |

## 3. Conditions de visibilité et interdictions d'accès

1. L'auteur du moteur ne lit pas `BVAL_ATTENDUS.json` avant le scellé des sorties (déclaration écrite archivée — cf. `REVISION_INDEPENDANCE_BVAL_D3R.md` §3, §5).
2. Le chemin de stockage des attendus scellés est séparé (`ETAPE_D/D3_R/bval_scelle/`) ; la garantie est procédurale (empreintes + déclarations + journaux d'actions), la limite technique est documentée.
3. Le contrôleur ne rédige PAS de code moteur et ne touche pas aux tests (séparation des rôles).
4. Aucun mot de B-VAL ne peut inspirer une table du moteur (H-13 : vérification par diff des tables vs phrases des bancs, en fin de campagne).

## 4. Statut du banc historique D3 (rappel durci)

- UNE SEULE exécution de régression, EN FIN de campagne, comparée aux traces scellées D3 (`TRACES_D3_M14_SORTIES.json`).
- Aucune itération de développement ne s'y réfère ; aucun chiffre du banc 130 ne peut apparaître dans un artefact de travail de campagne (seulement dans le rapport final).
- Attendus intouchés pour toujours ; le banc reste le témoin de non-régression (AN-12).

## 5. Flux de campagne révisé (résumé opérationnel)

Autorisation → règles H v2 au journal → B-DEV gelé (phrases+attendus signés) → B-VAL gelé (phrases + attendus scellés) → P0→P3 avec mesure B-DEV par itération → gel code+tables → run B-VAL (scellé sorties) → accès attendus → comparateur publié → régression historique unique → RAPPORT_D3R (GO/NO-GO selon critères révisés) → GEL_D3R.

## 6. Reproductibilité (inchangé, rappel)
Chaque itération archive : empreintes code, empreintes bancs, sorties horodatées, journal des règles actives ; la réserve « résultats rapportés par Arena AI, non reproduits indépendamment » est rappelée dans chaque rapport.
