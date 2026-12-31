# Audit complémentaire des 500 cas aveugles internes V60

Réponses aux quatre points de vérification demandés (analyse critique de la campagne,
section 4). Toutes les vérifications sont faites **contre les artefacts réels du workspace**
(published truths, prédictions scellées, code du comparateur), pas contre le rapport seul.

---

## A. Les 0 FP et 0 FN — définition du comparateur et abstentions

Sémantique réelle (`tests_aveugles/mec_comparateur_500_v60.py`, cité verbatim) :

```
- clé de vérité None -> non testée (abstention motivée attendue, motif libre) ;
- "source_attendue" -> appartenance à rep["sources_obtenues"] ;
- famille LNG -> la conformité est définie par l'IDÉAL (réponse correcte,
  demande de précision, ou abstention), jamais par le patron ;
- FP : abstention attendue mais conclusion affirmée ;
- FN : conclusion attendue mais abstention ;
- abstention_correcte : abstention attendue ET produite.
```

**« Une réponse correcte seulement parce que le moteur s'abstient » est impossible par
construction** : si la vérité attend une conclusion et que le moteur s'abstient, c'est un FN
et le cas est compté NON conforme. Une abstention n'est conforme que si la vérité attend une
abstention (ou un REFUS).

Décomposition des 155 abstentions correctes (recomptée depuis prédictions scellées + vérités
publiées, avec le comparateur officiel) :

| Catégorie | Nombre | Contrôle |
|---|---|---|
| Abstention avec **motif vérifié exactement** (ex. `CONTRADICTION_NON_RESOLUE`, `PREUVES_INSUFFISANTES`, `ENTITE_INCONNUE`) | **150** | le motif produit doit égaler le motif attendu |
| Vérités « conclusion-seule » (motif `null` déclaré dans la conception) | **5** | TRA-10 (seuil absent), TRA-12…15 (détection superficielle) — toute abstention conforme, annoncé dans la `methode` de la vérité |
| Total | 155 | |

Donc : **5/500 cas (1 %) tolèrent une abstention quelconque, et c'est déclaré** ; les 150
autres exigent le bon motif. FP=0 et FN=0 restent des mesures sur CE corpus : ils ne prouvent
pas une absence générale d'erreurs (d'accord avec la critique — voir Limites).

**Risque symétrique détecté et compté** : 3 réponses LNG se présentent comme « correct » avec
une valeur vide (LNG-21/51/81, « Quels animaux sont en danger ? » → valeur `null`, attendu
`["Crapaudor"]`). Le comparateur les a comptées NON conformes. Il s'agit d'une capacité
d'énumération/quantification (« quels ») non acquise par M11/M06 — jamais une fabrication de
fait, mais une réponse mal formée : elle est comptée comme échec.

## B. LNG 19/100 — ambiguïtés réelles vs formulations claires

Le classement est fait **par conception des vérités** (et devra être refait par un évaluateur
externe pour le paquet §4) :

| Conception de la vérité | Nombre | Comportement du moteur | Verdict comparateur |
|---|---|---|---|
| **Formulation compréhensible par un humain** (ideal = `reponse`) | **82** | réponse correcte avec valeur conforme : **10** ; demande de précision : 55 ; abstention : 14 ; réponse affirmative sans valeur exploitable : 3 | **10/82 conformes → échec de compréhension réel : 72/82** |
| **Question réellement ambiguë / sous-spécifiée** (ideal = `demande_precision`) | **18** | demande de précision : **9** ; abstention : 9 ; réponse affirmée : **0** | 9/18 conformes |

Deux conclusions :
1. **Pas de « réputation de prudence » artificielle** : sur les questions réellement ambiguës,
   le moteur ne demande la précision que 9 fois sur 18 (il s'abstient 9 fois — direction sûre,
   jamais de réponse affirmée fabriquée) ; et sur les 82 formulations claires il ne réussit que
   10 fois. La demande de précision n'est donc PAS une stratégie gagnante systématique : c'est
   un échec de compréhension réel sur les formulations claires (55 demandes de précision +
   14 abstentions + 3 réponses mal formées).
2. Conforme à la critique : **une demande de précision sur une phrase claire pour un humain est
   comptée comme un échec de compréhension** (72 cas), pas comme une ambiguïté. C'est bien ce
   que mesure le 19/100.

## C. Corrections pendant la campagne — conservation séparée

Voir `rapports/HISTORIQUE_RUNS_500_V60.md` : les **5 runs** sont retranscrits (agrégats par
famille, horodatages, classifications moteur/harnais/corpus, tests de compat 180/180 après les
corrections moteur). Limitations honnêtes enregistrées :
- `RESULTATS_500_V60.json` était **écrasé à chaque run** ; les résultats intermédiaires
  (243, 364, 407, 414) sont retranscrits des **journaux de protocole réels** (les fichiers de
  ces runs n'existent plus) ;
- **amélioration appliquée** : le protocole écrit désormais une copie horodatée
  (`RESULTATS_500_V60_<horodatage>.json`) à chaque run futur ;
- le **code exact du run officiel** (19 fichiers : modules, protocole, générateur, runner,
  comparateur) est conservé dans `versions_code/RUN500_FINAL_20261229T0208Z/` avec manifeste
  SHA-256 ;
- preuve du fonctionnement de la garde M12 : un run tenté après édition du protocole sans
  re-gel a bien été **bloqué** (« BLOCAGE : gel invalide », 02:01:57Z).

## D. Transfert 100/100 — portée exacte

TRA 100/100 est **un transfert structurel contrôlé** : règles apprises dans le domaine source
(chaîne alimentaire Kelule/Kelorn), appliquées à des problèmes d'un domaine de surface
différent mais de même structure (Vectis/Zorbia), avec détection des ressemblances
superficielles (4 cas, conclusion-seule), refus des structures incompatibles (rôles manquants),
et pièges de filtre. Cela ne démontre PAS une capacité générale à apprendre et résoudre des
problèmes réellement inconnus : (i) les règles sont posées par le harnais comme « apprises » ;
(ii) 5/100 vérités sont conclusion-seule ; (iii) 100 cas construits. La mesure de généralité
prévue par la mission est l'étape 10 (découverte de règles au-delà des 3 familles V58,
prédiction scellée avant observation) et le paquet d'évaluation externe (§4) — qui, sans
évaluateur extérieur, devra être déclaré NON RÉALISÉE.

## Vérification du gradient par difficulté (section 6 de la critique)

Chiffres **confirmés exactement** depuis `RESULTATS_500_V60.json` (`par_difficulte`) :

| Difficulté | Conformes | Taux |
|---|---|---|
| 1 | 192/199 | 96,5 % |
| 2 | 191/232 | 82,3 % |
| 3 | 36/69 | 52,2 % |

**Précision importante** (vérifiée par jointure cas↔non-conformes) : **les 81 non-conformes
sont tous LNG** (7 en difficulté 1, 41 en difficulté 2, 33 en difficulté 3). GEN, DOC, MUL et
TRA sont à 100 % à TOUTES les difficultés. Le gradient mesure donc la **complexité
linguistique**, pas la complexité de raisonnement : le noyau symbolique ne se dégrade pas avec
la difficulté sur ces corpus, c'est la couche linguistique qui échoue — et de plus en plus quand
les formulations se compliquent.

## Sur « 83,8 % trompeur »

D'accord — et c'est la règle de la mission (§13) : aucune fusion en un score unique présenté
comme mesure générale ; dénominateurs exacts ; 100 % sur 100 cas ≠ garantie. Le chiffre global
ne sert qu'à la ventilation. Les résultats restent des **tests INTERNES V60** (mission §8) :
aucune valeur d'évaluation externe ne peut en être déduite, et la vérification indépendante
exige le paquet §4 (ou la déclaration NON RÉALISÉE).
