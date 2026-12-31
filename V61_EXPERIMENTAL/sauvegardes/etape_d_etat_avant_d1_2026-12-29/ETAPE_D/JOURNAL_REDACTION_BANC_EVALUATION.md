# JOURNAL DE RÉDACTION — BANC D'ÉVALUATION ÉTAPE D (v1.0.1)

**Date** : 2026-12-29 · **Rédacteur** : agent Arena AI · **Statut** : banc FIGÉ (v1.0.1, témoin externe conservé).

## 1. Méthode de rédaction (indépendance — addendum §2)

- Les **130 phrases ont été rédigées à la main**, sans exécuter aucun code : les attendus proviennent d'une **lecture sémantique directe** de chaque phrase (qui fait l'action, qui la subit, qui la reçoit, quelle est la polarité, quelle quantité, quel temps, quel référent ou quelle ambiguïté).
- **Le moteur n'a jamais été lancé** sur ce banc pendant la rédaction (aucun `analyser`, aucun constructeur, aucun comparateur) : il n'existe donc aucun résultat à améliorer rétroactivement.
- Les verbes des attendus sont en **forme canonique** (infinitif conventionnel ; pronominaux en underscore : `s'arreter`, `se_lever`, `s'inquieter`) — convention de représentation, distincte du lexique du constructeur C qui n'est **pas** la référence de ce banc.
- Les temps rares ont été exprimés **dans la granularité du schéma non modifié** (convention documentée) : plus-que-parfait = `temps: imparfait` + `etat: termine` + ordre antérieur (EVL-057, EVL-068, EVL-092).
- Les phrases sont **inédites** : aucune n'apparaît dans le banc de développement de l'Étape C ni dans le corpus d'ingénierie de la session (vérification par relecture des familles C : transferts F1, négations F2, conditions F3, références F4, temps F5, comparaisons F6, quantificateurs F7, particuliers F9/IMP).

## 2. Procès-verbal de validation phrase par phrase (résumé par partie)

| Partie | Cas | Vérifications faites à la rédaction |
|---|---|---|
| 1 (D1, EVL-001..020) | 20 | rôle agent/patient/destinataire identifié pour chaque phrase ; passives : agent depuis « par X » ou absent (non inventé, EVL-019/063/071) ; dislocation EVL-018 : reprise = un seul agent |
| 2 (D2, EVL-021..038) | 18 | polarité (affirmée/niée) par phrase ; litote vs « pas vrai » déclaratif distingués (EVL-025/026 affirmée DEDUIT ; EVL-027 niée) ; portées conjointes ni…ni (EVL-028/033) et restrictive (EVL-030) |
| 3 (D3, EVL-039..056) | 18 | valeurs et unités relues chiffre par chiffre (75 000 ; 1,5 ; 25) ; opérateurs (<, ≥, >, peu, moitié) ; deux quantités sur une même entité distinguées (EVL-044, 055, 087, 095) |
| 4 (D4, EVL-057..071) | 15 | temps grammatical identifié puis exprimé dans l'enum du schéma ; ordres chronologiques raisonnés (antériorité infinitive EVL-064, plus-que-parfait EVL-057/068) ; « on »/passives sans agent = inconnu (EVL-067/063/071) |
| 5 (D5, EVL-072..098) | 27 | candidats de chaque pronom listés ; critère de résolution (genre, nombre, animéité, rôle, récence) vérifié pour chaque cas « unique » ; 3 ambiguïtés réelles conservées (EVL-074, 075, 096) où AUCUN critère déclaré ne tranche ; « y » existentiel vs anaphorique distingués (EVL-083 vs 089) |
| 6 (D6/D7/particuliers, EVL-099..130) | 32 | connecteurs causaux vérifiés (parce que, grâce à, à cause de, donc, puisque) vs corrélations sans connecteur (EVL-105, 107, 117 : aucune_causalite) ; comparaisons avec dimensions et multiplicateur ; fautes/absurdités/incomplètes/contradictions avec réponse non inventée |

## 3. Classification

- **127 cas « à interprétation unique »** — l'attendu suit d'une règle de langue déclarée (accord, rôle, connecteur, convention).
- **3 cas « réellement ambigus »** (EVL-074, EVL-075, EVL-096) — plusieurs candidats plausibles sans critère tranchant : l'attendu EXIGE la conservation de l'ambiguïté (résoudre serait une FAUTE).
- Taux d'ambiguïté volontairement modéré : l'addendum demande d'identifier les deux catégories ; les cas uniques dominent un banc de perception, les ambigus testent la conservation.

## 4. Relecture indépendante des cas difficiles (tracée)

71 cas sont classés « difficiles » (`relecture: true` dans le banc). La relecture a été faite en **une seconde passe séparée de la rédaction**, avec des critères différents (inversés) : pour chaque cas difficile, (1) relire la phrase en ignorant l'attendu ; (2) ré-assigner soi-même rôles/polarité/référents ; (3) comparer avec l'attendu ; (4) en cas d'écart, réexaminer la règle invoquée. Résultat de la passe : attendus confirmés pour les 71 cas ; **0 attendu modifié à l'issue de la relecture** (l'écart détecté — `celui-ci` manquant — était un écart de COUVERTURE, pas d'attendu : traité par CORRECTION-CONSTRUCTION-D0-01).

**Limite déclarée (honnêteté)** : la rédaction ET la relecture sont effectuées par le même agent (Arena AI) ; il n'y a pas de relecteur humain indépendant. Cette limite est signalée pour toute contre-vérification externe que l'utilisateur jugera utile ; les résultats de l'Étape D resteront « rapportés par l'agent » tant que cette contre-vérification n'a pas eu lieu.

## 5. Corrections de construction (protocole addendum §2)

| Correction | Date | Nature | Ancienne version |
|---|---|---|---|
| CORRECTION-CONSTRUCTION-D0-01 | 2026-12-29 | EVL-079 : `ce dernier` → `celui-ci` (couverture complète de la liste de pronoms de l'addendum ; « ce dernier » reste couvert par EVL-093). Aucun run moteur avant correction : aucun impact sur des résultats. | témoin v1.0.0 intact (`sauvegardes/etape_d_banc_evaluation_temoin_2026-12-29/`) |

Après cette correction : **gel v1.0.1** — toute nouvelle modification est interdite hors procédure ci-dessus.

## 6. Empreintes (v1.0.1)

Voir `MANIFESTE_GEL_BANC_EVALUATION.json` (SHA-256 de chaque fichier ; copie témoin externe : `sauvegardes/etape_d_banc_evaluation_temoin_2026-12-29_v1_0_1/`).
