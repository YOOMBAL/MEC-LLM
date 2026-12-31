# RAPPORT D2 — M14_SEMANTIQUE — CONSTRUCTION, MESURES, GEL

**Date** : 2026-12-29 · **Étape** : D2 (autorisation EXCLUSIVE D2/M14 — ni D3, ni D4, ni D5, ni banc d'évaluation 130) · **Module** : `modules/mec_m14_semantique_v61.py` (1781 lignes, v2 + patchs v3→v26) · **Statut** : **D2 TERMINÉ — GO**, M14 gelé, point d'arrêt respecté.

**Réserve permanente** : absence de relecture humaine indépendante ; résultats rapportés par Arena AI, non reproduits indépendamment.

## 1. Objet et autorisation

GO D2 du 2026-12-29 : construire M14 (constructeur sémantique Texte → M13 → REP conforme au schéma v1.0.0), avec exclusivité stricte : banc d'évaluation 130 NON consulté NON exécuté ; M15 interdit ; M11/M12/M13 intacts (gels vérifiés) ; protections §7 posées AVANT toute écriture + sauvegarde `sauvegardes/etape_d_etat_avant_d2_2026-12-29/` (521 fichiers + manifeste).

## 2. Ce qui a été construit

1. **M14** (`mec_m14_semantique_v61.py`) : chaîne complète M13 → REP ; 23 règles déclarées AVANT implémentation (R-D-40→R-D-62, journal section G) + **9 règles consolidées pendant la construction** (R-D-63→R-D-71, journal G.3) + décision D-006 close (G.4) ; réutilise sans modifier M13 et le validateur Étape C (double passe R-D-61).
2. **Suite de tests** (`tests/mec_tests_m14_v61.py`, 429 lignes) — 5 parties du GO §6, phrases toutes NOUVELLES (aucune phrase du banc 130, du banc dev, ni des sondages) :
   - P1 participants/rôles (agent-patient, passives ± agent, destinataire, relatif) — 7 tests ;
   - P2 propriétés/états, quantités, négations — 8 tests ;
   - P3 conditions, causes explicites, comparaisons, questions — 7 tests ;
   - P4 références, impersonnels, contradictions, statuts, abstention — 10 tests ;
   - P5 chaîne, schéma, mono-phrase, coréférence inter-phrases interdite — 7 tests.
3. **Traces reproductibles** (`ETAPE_D/TRACES_M14_D2.json`) : REP complète pour chacun des 20 items du banc dev + statuts + décisions + régression.
4. **Baseline de non-régression** (`ETAPE_D/BASELINE_M14_BANC_DEV.sha256`, cc42af81…) : SHA-256 du JSON canonique (sort_keys, indent=1) des {id, phrase, statut_global, statut_validation} des 20 items — toute évolution D3+ de M14 doit la justifier.
5. **Journal** : section G étendue à 32 règles M14 (40→62 déclarées avant, 63→71 après, toutes testées ; 2 corrections d'attendus de test justifiées par règle — R-D-71).
6. **Gel** `ETAPE_D/manifestes/GEL_M14_D2.json` (dernière opération).

## 3. Résultats mesurés

| Mesure | Résultat |
|---|---|
| Suite de tests M14 (5 parties) | **39/39 OK** |
| Banc de développement D0 (20) | **20/20 valide_structure** |
| Statuts banc dev | interprete 9 · partiel 10 · ambigu 1 · incompris 0 · contradictoire 0 |
| Régression (batterie 32 + 14 = 46) | **crash=0, invalide=0** |
| Banc d'évaluation 130 | **NON exécuté** (interdit pendant D2) |
| Comparaison baseline M13/D1 | M13 : 20/20 perception sans erreur (D1) ; M14 : 20/20 valide — la couverture dépasse la baseline C sur les passives ± agent, négations « ne…pas », conditions « si/quand », comparaisons, quantités, interrogations QI, contradiction « mais » (faiblesses listées de la baseline C, toutes adressées par règles déclarées) |

Abstentions honnêtes conservées (non comptées comme compréhensions) : pronoms sans antécédent → INCONNU/partiel (D-003/011/014) ; « sera » → ambigu (D-006, décision G.4) ; préférence non verbalisée → partiel (D-004) ; impératifs coordonnés sans négation → partiel (D-015) — liste complète dans `RAPPORT_ERREURS_LIMITES_M14_D2.md`.

## 4. Décisions de D2

1. **D-006 « sera »** : conservé AMBIGU (temps inconnu, statut ambigu) — M14 ne corrige pas M13 en silence (G.4).
2. **Deux corrections d'attendus de test**, chacune justifiée par une règle du journal : agent explicite d'une passive avec complément « par » (R-D-67) ; mot hors lexique → entité catégorie inconnue (R-D-42). Aucune adaptation silencieuse (R-D-71).
3. **Exclusions d'attendus** : R-D-47 précise que « sont arrivés » est un participe actif mais l'analyse passive est réservée aux chaînes être + participe non adjectival ; « être à + adjectif » → qualite (convention D-013).

## 5. Conformité au GO D2 (vérifications d'intégrité re-exécutées en fin de D2)

- Protections §7 : gels D1 (M13 085ba302…, tests M13 f1d5a69c…), M11/M12 (GEL_CODE_V61.json), schéma 6d93c156…6bfc (INCHANGÉ), banc 130 figé v1.0.1 + témoins — **empreintes re-calculées et identiques** (détail en fin de gel).
- Banc 130 : jamais ouvert en exécution ; aucun contenu consulté au-delà du manifeste de gel.
- M15 : aucun code, aucune règle implémentée.
- Coréférence : intra-phrase uniquement (R-D-56/62), testée en P5.

## 6. Livrables de D2

```
modules/mec_m14_semantique_v61.py           (gel)
tests/mec_tests_m14_v61.py                  (gel)
ETAPE_D/TRACES_M14_D2.json                  (gel)
ETAPE_D/JOURNAL_REGLES_M13M14M15.md         (étendu, gel)
ETAPE_D/RAPPORT_ERREURS_LIMITES_M14_D2.md   (gel)
ETAPE_D/RAPPORT_D2.md                       (ce rapport, gel)
ETAPE_D/BASELINE_M14_BANC_DEV.sha256        (gel)
ETAPE_D/manifestes/GEL_M14_D2.json          (empreintes, écrit EN DERNIER)
```

## 7. Verdict : GO

M14 satisfait les critères GO §5/§6 : règles déclarées au journal (avant et pendant, toutes testées) ; suite de tests 39/39 ; banc dev 20/20 valide sans crash ni invalidité en régression ; abstention ≠ compréhension respectée ; aucun accident structurel ; livrables écrits puis gelés.

**Point d'arrêt** : ni D3, ni D4, ni D5, ni exécution du banc d'évaluation 130 sans nouveau GO explicite. M14 est gelé ; toute retouche doit rompre le gel, re-mesurer la baseline (cc42af81…) et être justifiée au journal.
