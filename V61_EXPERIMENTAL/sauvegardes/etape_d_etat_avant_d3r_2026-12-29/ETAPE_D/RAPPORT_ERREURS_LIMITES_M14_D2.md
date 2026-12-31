# RAPPORT ERREURS / LIMITES / CAS NON PRIS EN CHARGE — M14_semantique (D2)

**Date** : 2026-12-29 · **Étape** : D2 (autorisation EXCLUSIVE D2/M14 — ni D3, ni D4, ni D5, ni banc 130) · **Module** : `modules/mec_m14_semantique_v61.py` (v2 + patchs v3→v26, 1781 lignes) · **Réserve permanente** : absence de relecture humaine indépendante ; résultats rapportés par Arena AI, non reproduits indépendamment.

## 1. Erreurs découvertes puis corrigées pendant D2 (toutes documentées, aucune rétroactive)

1. **v1 abandonnée** : première écriture du module non conforme à la marche déclarée → réécriture complète en v2 (marche linéaire + clusters calculés une fois). v1 n'a jamais été re-patchée.
2. **Ancres de patch fantômes (v3, v12b ×2, v14 essai 1)** : patchs écrits en fin de bloc par ancre — ancre fausse = rien d'écrit. Protocole corrigé : grep de l'état réel avant chaque patch + `assert count == 1`.
3. **« février » classé forme_verbale par M13** (« Les branches ont été taillées en février », D-005) → événement fantôme « février » + « en » lu pronom. Correction : noms temporels (mois/jours/saisons) dans les exceptions nominales, jamais verbes (R-D-65) ; « en » + temporel = complément.
4. **« sera » present_ou_imparfait chez M13 (futur réel)** : d'abord jamais clusterisé, puis EV « être » temps inconnu + AMBIGU. Décision G.4 : conservé ambigu (honnêteté — M14 ne corrige pas M13 en silence).
5. **« n'a pas fini les fondations »** : « fini » = nom_adjectif_probable chez M13 → participe non reconnu (1/20 invalide v13) → relecture participiale d'un nominal après auxiliaire (R-D-64/63).
6. **« les fondations » = forme_verbale imparfait 1p chez M13** → nominalisation après déterminant plein, temps ≠ présent (R-D-64) ; le temps présent reste un pronom objet (« elle le comprend »).
7. **Break attribut après avoir** (« les branches ont été taillées » → « taillées » coupé) : le break adjectif ne vaut que pour être non réfléchi ; après avoir ou s'est, c'est un participe (R-D-63).
8. **« Elle s'est lavée »** : break adjectif après aux réfléchi → restriction supplémentaire : auxiliaire réfléchi = participe réel (R-D-63).
9. **« S'il pleut »** : « s' » pris pour un réfléchi → lemme fantôme « s'pleuvoir » + contexte brisé. Correction : réfléchi strictement ADJACENT au cluster ; « s' » + « il » = si élidé → condition (R-D-66).
10. **« En mars, ils ont planté des arbres »** : segment « En mars » traité comme dislocation → « ils » sans agent + incise mono-token acceptée → gardes : incise prépositionnelle exclue des segments disloqués, virgule bloquante pour la déduction coréférentielle (R-D-65/70) ; lemme plant→planter (R-D-68).
11. **« Après la pluie, le sol est mouillé »** : « pluie » candidat unique → REF DEDUIT fantôme → virgule entre candidat et pronom bloque la déduction (R-D-70).
12. **« Elle le comprend » → GN fantôme** : « le » + forme au présent = pronom objet, jamais GN (R-D-64).
13. **`_quantite_num` : quantité perdue sur nominal relu** (« Bineta a quatre chèvres ») → relecture flexible dans le retour d'index (R-D-69).
14. **KeyError 'texte'** : banc D0 = items dicts {id, phrase, note} — lecture corrigée (`it["phrase"]`), le banc n'a JAMAIS été modifié.
15. **Crash AttributeError (porteur_probable null, impératif « Ne verse pas »)** : repli porteur = forme du token idx_p (v17), jamais `.get()` sur None.
16. **Assouplissement v16 « tout temps accepté » sans gardes** → EV fantômes (« salée » verbe) → gardes obligatoires (participe_passe exclu, ADJECTIFS_M14, nominal) — règle : ne jamais assouplir le filtre de temps sans garde déclarée.

## 2. Limites déclarées de M14 (acceptées en l'état, documentées pour D3+)

1. **« Awa préfère le thé »** (D-004) : préférence non verbalisée non événementialisée → statut partiel (evs=[]).
2. **Impératifs coordonnés sans négation** (D-015 « Achète du sucre et rends la monnaie ») : le sauvetage d'impératif ne couvre que les porteurs de négation → evs=[] partiel.
3. **Pronoms sans antécédent intra-phrase** (Ils/y/Elle/en/l') → INCONNU + statut partiel (abstention R-D-56) ; 1re/2e personne jamais déduites d'un nominal.
4. **« Il dit que Marie viendra »** : EV « dire » sans agent résolu quand le sujet est un pronom sans antécédent (la baseline C liait le GN objet — convention non reprise, écart déclaré).
5. **Dépendance « a besoin de »** : relation `dependance` non déposée (règle R-D-51 déclarée, implémentation incomplète) — écart vs baseline C.
6. **Inversion interrogative** (« Où va-t-il ? ») : sujet grammatical null (inconnu honnête), pas de déduction du porteur d'inversion.
7. **Lemme brut conservé** quand le radical est hors lexique (« prevenu ») — jamais de lemme inventé.
8. **PQP impersonnel** (D-017) : agent null.
9. **Coréférence inter-phrases interdite** (M15) — REF intra-phrase seulement (R-D-56/62).
10. **Hérité M13 gelé** (contourné, non corrigé) : « sera » ambigu ; noms en -er résolus infinitif ; « fini »/« fondations » relectures contextuelles ; noms classés verbes (argent, travail) → compléments du nom sautés ; porteur_probable null sur impératifs.

## 3. Cas non pris en charge (déclarés, non simulés)

- Condition par inversion (« Fut-il riche qu'il… ») ; subordonnées de comparaison négatives (« plus que je n'osais ») ; « ne…ni…ni » ; discours indirect multi-phrase ; phrases sans ponctuation finale ; segments elliptiques longs sans verbe porteur.
- **Banc d'évaluation 130** : NON consulté, NON exécuté (interdit pendant D2).

## 4. Preuves

- Suite de tests : `tests/mec_tests_m14_v61.py` — **39/39 OK** (5 parties GO §6).
- Banc de développement D0 : **20/20 valide_structure** — statuts : 9 interprete, 10 partiel, 1 ambigu, 0 incompris, 0 contradictoire.
- Régression (batterie 32 + suite étendue = 46 phrases) : **crash=0, invalide=0**.
- Traces : `ETAPE_D/TRACES_M14_D2.json` · Baseline : `ETAPE_D/BASELINE_M14_BANC_DEV.sha256` (cc42af81…) · Gel : `ETAPE_D/manifestes/GEL_M14_D2.json`.
