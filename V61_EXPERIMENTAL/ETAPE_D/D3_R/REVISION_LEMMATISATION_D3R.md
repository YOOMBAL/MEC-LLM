# RÉVISION A — LEMMATISATION : PARADIGMES DES TROIS GROUPES (GO révision §A)

Remplace les §3.1–3.5 de `ETUDE_LEMMATISATION_D3R.md`. Modifications apportées par cette révision : **(1)** ajout d'un lexique de validation des infinitifs (candidat ≠ radical plausible), **(2)** cascade ordonnée de règles avec conditions explicites, **(3)** abstention formelle, **(4)** la couche re-analyse la FORME elle-même (ne dépend plus du fv M13, qui rate `rend`, `vis`), **(5)** sortie canonique à 5 champs. Aucun code écrit — document de conception.

## 0. Sortie canonique (obligatoire, conservation intégrale)

Toute forme verbale candidate produit :

```
{ forme_originale,          # ex. "coupée" (jamais normalisée)
  temps_probable,           # hérité M13 OU re-déduit par la couche
  radical,                  # ex. "coup"
  candidats: [ {lemme, methode, confiance} ... ],
  alternatives,             # candidats non retenus mais valides
  abstention: bool }        # vrai si aucun candidat validé
```

Confiance ∈ {`table` (irrégulier confirmé), `paradigme` (règle + validation lexique unique), `ambigu` (≥ 2 candidats validés), `inconnu` (abstention : radical conservé, jamais présenté comme lemme)}. M14 émet `verbe = lemme` seulement si confiance ∈ {table, paradigme} ; en cas d'`ambigu`, il prend le candidat retenu par le contexte EN CONSERVANT le flag ; en `inconnu`, verbe = radical + `lemme_inconnu: true` + statut honnête.

## 1. Lexique de validation (la démonstration exigée par le GO)

**Principe** : un lemme n'est confirmé que si `radical + suffixe` est un **infinitif attesté** du lexique (matching par forme normalisée sans accents). C'est la démonstration que le lemme proposé n'est pas « simplement un radical plausible » : `attender` et `finisser` sont plausibles mais ABSENTS du lexique → rejetés ; `attendre`, `finir` y sont → confirmés.
**Statut de la ressource** : liste fermée de ~1 200–1 500 infinitifs français courants, déclarée, versionnée, justifiée comme ressource générale (l'équivalent embarqué d'un dictionnaire) — ce n'est PAS une correspondance de formes observées en D3 ; toute entrée doit pouvoir être justifiée hors banc (fréquence lexicale générale). Validation par un contrôleur avant gel.

## 2. Règles paradigmatiques (cascade ordonnée ; la première règle qui s'applique avec validation gagne)

### R-IRREG — Table d'irréguliers (confiance `table`)
- **Base linguistique** : verbes à conjugaison non prédictible (supplétifs, radicaux multiples) — convention grammaticale standard.
- **Conditions** : forme exacte (normalisée sans accents) dans la table fermée ~100 verbes (être, avoir, faire, aller, venir/devenir/revenir, pouvoir, vouloir, savoir, devoir, prendre et composés, mettre et composés (admettre, permettre, promettre…), tenir, sortir, partir, dormir, servir, sentir, courir, mourir, naître, connaître et composés, vivre, suivre, écrire, lire, boire, croire, voir, plaire, rire, taire, craindre, joindre/peindre/éteindre/atteindre, conduire et -uire (construire, produire, détruire, traduire, cuire), coudre, moudre, résoudre, battre, rompre, suffire, ouvrir/offrir/souffrir/couvrir/découvrir, cueillir, recevoir/décevoir, acquérir, asseoir, valoir, falloir, pleuvoir, envoyer, appeler, jeter, acheter, geler, signer, haïr, fuir, bénir…).
- **Homographes internes** : `est` (être) vs `est` (est de la France, nom) ; `a` (avoir) vs `à` — déjà gardés par M13 (règle « à » ≠ a) et la couche contextuelle (H-02 v2).
- **Contre-exemples (hors table)** : `couvre`, `travaille`, `rend`, `vis` — sondes : `couvre`/`ouvre` SONT déjà en table M13 (lemme couvrir/ouvrir confirmés), `travaille` non, `rend`/`vis` n'ont MÊME PAS de fv chez M13 → R-IRREG ne s'applique pas, cascade continue.
- **Abstention** : n/a (table = verdict).
- **Démonstration non-plausibilité** : le lemme vient d'une table de formes attestées, pas d'une concaténation.

### R-GR2 — 2e groupe : marqueur `-iss-` (confiance `paradigme`)
- **Base linguistique** : le suffixe inchoatif `-iss-` marque les verbes du 2e groupe (finir→finissait, finissent ; grandir→grandissent) — régularité morphologique majeure du français.
- **Conditions** : radical M13/produit finit par `-iss` ET `radical[:-3] + "ir"` ∈ lexique ; aucun déterminant immédiatement à gauche (garde H-02 v2) ; sujet pronominal ou GN sujet compatible 3p/1p/2p.
- **Homographes** : `nourrissons` (nous nourrissons, 1p) vs `les nourrissons` (nom) — le déterminant `les` bloque la lecture verbale ; `finissions` (imparfait 1p) sans ambiguïté réelle.
- **Contre-exemples** : `haïr` (il hait, sans -iss-) → reste hors règle (table) ; `assortir`, `fleurir`, `rajeunir` — 2e groupe ✓ ; aucun 3e groupe productif en -iss- identifié ; garde : si `radical[:-3]+"ir"` absent du lexique → règle non appliquée.
- **Abstention** : radical ambigu non résolu (ex. forme nominale) → abstention.
- **Démonstration** : `finiss→finisser` rejeté (absent du lexique) ; `finiss→finir` confirmé. Corrige EVL-067 (finissait).

### R-RE3 — 3e groupe en `-re` : radicaux `-end/-and/-ond/-ord/-urd` (confiance `paradigme`)
- **Base linguistique** : famille productives attendre/descendre/perdre/vendre/répondre/mordre/fendre/tondre/tordre/défendre/interrompre — radical du présent/PP en consonne + d.
- **Conditions** : radical finit par ces motifs ET `radical + "re"` ∈ lexique ; contexte verbal (sujet à gauche, pas de déterminant).
- **Homographes** : `les attendes` ? inexistant ; `bond` (nom) — mais `bond` n'a pas de fv M13 (-ond non suffixe) ; `descend` aussi nom rare — le déterminant trancherait.
- **Contre-exemples** : `il vend` déjà couvert ? non (`vend` → None chez M13 !) — R-RE3 s'applique sur la FORME re-analysée : `vend + re` = vendre ∈ lexique ✓ ; `fonds` (nom) — fv absent, règle non déclenchée.
- **Abstention** : `radical+"re"` hors lexique → abstention.
- **Démonstration** : `attend→attender` rejeté ; `attend→attendre` confirmé. Corrige EVL-046 (attendaient).

### R-VF — Familles `-vrir/-frir/-eillir/-euillir/-aillir` (confiance `paradigme`)
- **Base linguistique** : tous les verbes en -vrir/-frir conjugués comme ouvrir (ouvre/ouvrent → ouvrir) ; -eillir/-euillir comme cueillir (cueille/accueille → cueillir/accueillir) ; -aillir : travailler (1er groupe, -aill+er) vs cueillir-like ? non — seuls cueillir/accueillir/recueillir/-euillir.
- **Conditions** : radical finit par `-vr/-fr/-ueill/-eill/-uil` ET `radical+"ir"` ∈ lexique (offr→offrir ✓, souffr→souffrir ✓, couvr→couvrir ✓, cueill→cueillir ✓, accueil+? accueilli+?).
- **Homographes** : `offre` (nom : une offre) vs `il offre` — déterminant vs clitique (H-02 v2).
- **Contre-exemples** : aucun -vr/-fr verbal en -er identifié ; garde lexique suffit (`travail+ir` = `travaillir` absent → retombe sur R-GR1 → travailler ✓).
- **Abstention** : candidat non validé.
- **Démonstration** : `offr→offrer` (hors lexique) rejeté au profit de `offrir`.

### R-GR1 — 1er groupe : présent/imparfait/PP `-e/-ent/-ons/-ez/-ait/-aient/-ais/-ait/-és/-ées/-ée/-é` → `radical + "er"` (confiance `paradigme`)
- **Base linguistique** : conjugaison régulière du 1er groupe ; l'imparfait ne distingue PAS les groupes mais la validation lexique tranche (voir ordre) ; PP -é/-és/-ées/-ée marque le 1er groupe de façon quasi exclusive (sauf -u/-it des autres groupes, traités avant).
- **Conditions** (ordre : R-GR2, R-RE3, R-VF d'abord) ; gardes orthographiques déclarées : radical en `-ag/-ang` + cons. → `-ger/-ger` (mang→manger ✓, mangeons) ; `-et/-ev/-ec/-em/-ep` avec alternance è/e → restitution e (achet→acheter ✓, rêm→rêmer ?) ; `-yel/-il` → y/ill (paie/payent) ; final `èr→ér` non nécessaire au lemme. Garde nominale H-02 v2 (déterminant ⇒ nominal) AVANT application.
- **Homographes** : `table` (nom) vs `tabl+er=tabler` (verbe rare attesté) — les DEUX validés → candidats multiples, contexte décide, ambiguïté déclarée si indécidable ; `peuple` vs `peupl+er=peupler` (attesté) — idem ; `chante/chants` ; `coupe` (nom/verbe) ; `aides` (nom pl/verbe) ; `livre` (nom/verbe, radical `livr` → livrer ✓ mais `livre` a aussi lecture nominale directe — contexte) ; `mange` vs `mangeoire` (nom, -oire non suffixe verbal).
- **Contre-exemples (abstention)** : `courage` → `courag+er=courager` HORS lexique → rejeté → reste nominal (démonstration clé : le radical plausible « courager » est refusé) ; `étage` → `étag+er=étager` absent → nominal ✓ ; `classe` → `class+er=classer` ∈ lexique → candidat verbal VALIDÉ mais contexte nominal (déterminant) impose nominal — la règle morphologique ne suffit JAMAIS seule (articulation avec H-02 v2).
- **Abstention** : `radical+er` hors lexique → lemme inconnu (radical conservé + flag).
- **Démonstration** : tout lemme émis par R-GR1 existe dans le lexique (examiner, grincer, sonner, terminer, baisser, arracher, visiter, rater, louer, préparer, réparer, planter…) — corrige 29 radicaux D3 dont les corruptions `repaer/prépaer` (la règle `[:-1]+"er"` de M14 est SUPPRIMÉE).

### R-PP3 — PP du 3e groupe en `-u/-us/-ut/-is/-it/-ie/-ies` (confiance `paradigme`/`ambigu`)
- **Base linguistique** : PP -u caractéristique des -re/-ir forts (vendu, perdu, tendu, entendu, rendu, mordu) ; -is/-it/-ie/-ie(s) communs aux -ir (parti, dormi, fini, grandi) ET 1er groupe (bâti? bâtir -ir ; loui? ). 
- **Conditions** : table d'abord ; sinon `radical+"re"` ∈ lexique → candidat 1 ; `radical+"ir"` ∈ lexique → candidat 2 ; les deux → AMBIGU (alternatives conservées, contexte/auxiliaire aide) ; aucun → abstention.
- **Homographes** : `vis` (je vis, présent vivre / PP viser / nom le vis — pluriel vis) — candidats multiples + fv absente M13 → ambiguïté déclarée ; `mis` (mettre table vs mite?) ; `pli` (le pli, nom / plier) — identique à la sonde `plient→pli`.
- **Contre-exemples** : `partis` → partir (re) confirmé ; `vendus` → vendre ; `chartis`? hors lexique → abstention.
- **Abstention** : explicite.
- **Démonstration** : `rat→rater` via R-GR1 (raté : -é) ; `adm→admettre` via table (composés de mettre présents) ; `lou→louer` via -é ; `aid→aider` via -é ; `conduis?`.

### R-FUT — futur/conditionnel `radical+"r"` → `radical+"er/ir/re"` (confiance `paradigme`)
- **Base linguistique** : l'infinitif est la base du futur/conditionnel ; le r final du radical M13 est le début de -ra/-re.
- **Conditions** : temps futur/conditionnel ; `radical[:-1]+"er/ir/re"` ∈ lexique ; conflits → candidats multiples.
- **Contre-exemples** : verbes à futur irrégulier (envoyer→enverra : table) ; `pourras→pouvoir` (table).
- **Démonstration** : `gard+er=garder` ✓ ; la règle naïve `[:-1]+"er"` seule est supprimée (c'est elle qui fabrique `repaer`).

### R-INFIN — infinitifs non reconnus (`rend`, `vis`, hors fv M13)
- **Base** : M13 ne donne PAS de fv pour certaines formes 3s du 3e groupe (`rend` → None, sonde) ; la couche re-analyse la FORME : patterns `‑nd/-ndr → re` (rend→rendre ✓), `‑is → vis/…` ambigu (vivre/viser), `‑t` (bat, met table).
- **Conditions/Homographes/Abstention** : comme ci-dessus ; `rendez` (2p présent) → `rend+ez` → rendre.

### R-INC — Abstention formelle
Forme sans candidat validé après cascade → `{radical, lemme_probable: null, abstention: true, confiance: inconnu}` + M14 : `lemme_inconnu: true`, statut honnête, INC `formulation_inhabituelle` si la phrase accumule les formes inconnues. **Aucun radical n'est jamais transformé silencieusement en lemme confirmé** — exigence du GO, garantie par la validation lexique.

## 3. Articulation avec H-02 v2 (obligatoire)
La morphologie propose des CANDIDATS ; la décision nominal/verbal appartient à la procédure contextuelle H-02 v2 (déterminant, GN, position, accords). Une règle paradigmatique ne produit jamais seule un événement. Exemple complet : `La classe est bonne` — R-GR1 valide `classer` (candidat) mais H-02 v2 (déterminant + GN + absence de clitique sujet) → nominal, candidat verbal stocké dans `alternatives`.

## 4. Corrélation avec les 29 radicaux D3 (vérification de couverture — exercice fait sur formes réelles des sondes, hors banc)

| Classe (sonde) | Règle | Lemme validé | Statut |
|---|---|---|---|
| examine→examin | R-GR1 | examiner | paradigme |
| coupée→coup | R-GR1 (é) | couper | paradigme |
| attendaient→attend | R-RE3 (ordre avant GR1) | attendre | paradigme |
| finissait→finiss | R-GR2 | finir | paradigme |
| vendu (pas de fv) | R-PP3 | vendre | paradigme |
| raté→rat ; aidé→aid ; loué→lou ; admis→adm | R-GR1/table | rater, aider, louer, admettre | paradigme/table |
| s'inquiète→s'inquiet | R-GR1 + garde è→e | s'inquiéter | paradigme |
| répare→repar ; préparée→prépar | R-GR1 (norm accents) | réparer, préparer | paradigme (fin des corruptions repaer/prépaer) |
| couvre/offrent/souffre | R-VF/table | couvrir, offrir, souffrir | table/paradigme |
| rend (fv absente) | R-INFIN | rendre | paradigme |
| travaille/cueille | R-GR1/R-VF (validation) | travailler / cueillir | paradigme |

## 5. Risques de la révision
1. Lexique incomplet → hausse des abstentions (honnêtes, mesurées ; pas de faux lemmes).
2. Collisions norm (vis : vivre/viser/vis-nom) → alternatives obligatoires, ambiguïté conservée.
3. Verbes rares hors lexique → abstention + possibilité d'extension déclarée du lexique (versionné, justifiée hors banc).
4. Interaction avec les gardes D2 existantes (ADJECTIFS_M14, PARTICIPE) → re-run complet obligatoire.
5. Coût CPU du matching lexique (~1 500 entrées) négligeable (dict).
