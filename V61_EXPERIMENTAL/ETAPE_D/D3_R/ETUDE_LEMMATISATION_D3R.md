# ÉTUDE — MÉTHODE GÉNÉRALE DE LEMMATISATION FRANÇAISE (PRIORITÉ ABSOLUE, GO D3-R §3)

**Contraintes** : aucune liste de correspondances calée sur les mots observés en D3 ; méthode paradigmatique déclarée ; conservation du probable/inconnu plutôt que fabrication de certitude ; M13 gelé → la couche s'implémente côté M14 (option A) ou en module auxiliaire appelé par M14 ; re-développement uniquement sur bancs inédits.

## 1. Diagnostic du besoin (évidence D3)

Le « lemme » produit par M13 pour toute forme hors tables est un **radical de troncature** : {examine→examin, coupée→coup, attendaient→attender, finissait→finisser, construit→constru, partis→part, prenons→pren, terminés→termin}. 29/71 événements D3 portent un tel radical ; 43 non-conformités en découlent directement. La table manuelle M14 (96 entrées) n'est pas une solution : elle ne couvre que le vocabulaire déjà vu — c'est l'anti-pattern « banc fitting ».

## 2. Doctrine : lemme = TRIPLET à confiance graduée

Toute forme verbale reçoit : `{lemme_probable, methode, confiance}` avec confiance ∈ {**table** (irrégulier confirmé), **paradigme** (règle de groupe confirmée par le contexte), **rejet** (radical conservé, lemme incertain), **inconnu**}. Doctrine : M14 émet `verbe = lemme_probable` quand confiance ∈ {table, paradigme} ; sinon `verbe = radical` **avec `lemme_inconnu: true` + statut honnête** (jamais un radical déguisé en lemme). Le comparateur D3-R créditants deux niveaux (strict et « radical reconnu ») mesurera l'effet sans jamais confondre les deux.

## 3. Conception par paradigmes (règles générales, gardes déclarées)

### 3.1 Table d'irréguliers — liste FERMÉE et DÉCLARÉE (~100 verbes haute fréquence)

Être, avoir, faire, dire, aller, venir, pouvoir, vouloir, savoir, devoir, prendre (et composés : apprendre, comprendre, surprendre, reprendre), mettre (permettre, promettre, admettre, remettre, soumettre), tenir (maintenir, obtenir, retenir), venir/revenir/devenir/parvenir, sortir, partir, dormir, sentir, servir, courir, mourir, naître, connaître (paraître, apparaître, reconnaître), plaire, taire, rire, suivre, vivre, écrire (décrire, inscrire), lire (élire, relire), boire, croire, voir (prévoir), craindre, joindre, peindre, éteindre, atteindre, feindre, conduire, construire, produire, détruire, traduire, cuire, moudre, résoudre, coudre, moudre, suffire, battre, rompre, interrompre, résoudre, absoudre,cueillir, ouvrir, offrir, souffrir, couvrir, découvrir, décevoir, recevoir, acquérir, enquérir, asseoir, valoir, falloir, pleuvoir, envoyer, appeler, jeter, acheter (correction -ète/-etons), geler, signer, haïr, fuir, envoyer, bénir, embellir…

Chaque verbe entre dans la table avec son paradigme compressé : radical_instable + groupe + PP. La liste est **fermée, numérotée et gelée** dans le journal — ajout = règle déclarée, jamais un correctif silencieux pour un cas de banc.

### 3.2 Paradigmes par groupe (règles avec gardes)

**1er groupe (-er)** — le plus régulier, mais avec sous-règles :
- présent : -e/-es/-e/-ons/-ez/-ent ; garde -ge-/-ce- (mangeons/commençons), -ye- (payent/paient), é/è alternants (achète/achetons, préfère/préférons) — **règle de restitution** : radical en -et/-ev/-em/-ec avec è → e (achet→acheter ✓) ; radical en -ièr/-ier → yer probable.
- imparfait : -ais/-ait/-aient/-ions/-iez → radical+er (confirmé 1er groupe si le radical+er passe les gardes ci-dessous).
- futur/conditionnel : -rai/-ras/-ra/-rons/-rez/-ront/-rais/-rait/-raient → radical+r.
- PP : -é/-ée/-és/-ées → radical+er, **avec garde nominale** : si la forme est précédée d'un déterminant ET n'est pas un attribut/participe confirmé par auxiliaire → lecture nominale (idée, journée, portée, pensée) → lemme refusé, entité.
- passe simple : -ai/-as/-a/-âmes/-âtes/-èrent → radical+er.

**2e groupe (-ir, -issant)** : marqueur **-iss-** dans le paradigme : finissait→finir (radical -iss → strip iss + ir) ; présent -is/-it/-issons/-issez/-issent ; PP -i/-ie/-is/-ies → radical+ir. Garde : certains -ir du 3e groupe (partir, sortir, sentir, servir, dormir, courir, mourir) sont dans la table.

**3e groupe (-re/-ir/-oir irréguliers)** :
- présent 1p/2p en -ons/-ez avec radical consonantique ≠ radical 3s (prenons→prendre : table ; menez→mener 1er) ;
- motifs productifs déclarés : radical en **-end/-and/-ond/-ord → -re probable** (attendre, descendre, vendre, perdre, répondre, mordre) ; radical en **-uis/-uit/-uisson → -uire** (construire, produire, détruire) ; radical en **-is→ -ir ou -re AMBIGU** (partis→partir probable, mis→mettre table) ; PP en **-u → -re probable avec ambiguïté conservée** (vendu→vendre probable, tendu→tendre, perdu→perdre ; rendu→rendre ; battu/mu/cru/su/voulu/pu/connu → table) ;
- futur en -iendrai/-iendra → -enir/-enir (table viendra→venir) ; -errai → -er (j'errai…) non nécessaire.
- passe simple : -i/-îmes/-irent → -ir/-re (probable, ambiguïté conservée) ; -us/-ut/-ûmes → -ndre probable (vendit) sinon table.

### 3.3 Homographes (arbitrage par CONTEXTE, jamais par liste muette)

est/a/sait/sans/sont/ont/mange/pers/mer/vers/tient/lie/sang (sauf)/entre/présente/reflets… : règle générale = la forme reçoit **plusieurs lemmes probables** ; l'arbitrage reste du ressort sémantique (M14) avec les garde-fous existants (déterminant ⇒ nominal, présent après déterminant plein ⇒ pronom objet, etc.). Nouveauté déclarée : la forme `entre`/`puis` reçoivent une **lecture connecteur PRÉFÉRENTIELLE** en tête de segment ou après virgule/coordination.

### 3.4 Formes inconnues et incertitude

Si aucune règle à confiance ≠ rejet ne s'applique : sortie `{radical, lemme_probable: null, inconnu: true}`. M14 : événement avec `verbe = radical` + `lemme_inconnu: true` + statut partiel + incertitude `formulation_inhabituelle` quand la phrase contient des formes inconnues (couvre EVL-124/122/034). **Un radical n'est JAMAIS présenté comme un lemme certifié.**

### 3.5 Noms déverbaux et faux verbes (garde globale « nominal d'abord »)

Avant tout cluster : si la forme est (a) précédée d'un déterminant (direct ou Adjectif intercalé), (b) dans la liste fermée de noms déverbaux fréquents déclarée (fini→fin ? non : la liste est des NOUNS : école, fondations, argent, travail, mois… + motifs -tion/-ment/-eur/-ée nominale avec déterminant), (c) une conjonction/connecteur connu (puis, entre, par contre…) → PAS de cluster. Le cluster n'est construit que si la lecture verbale reste la plus probable.

## 4. Pourquoi ce n'est pas « une liste des mots de D3 »

- Les 29 radicaux D3 se ramènent à **8 paradigmes généraux** (présent 1er groupe, PP -é/-ée/-és/-ées 1er groupe, imparfait -iss 2e groupe, -is 3e groupe, -ons/-ez présent, futur/conditionnel +r, PP -u 3e groupe, irréguliers table). La table d'irréguliers (~100 verbes) est une liste fermée indépendante de D3 ; chaque règle est testée sur des verbes ABSENTS de D3 et de D0.
- La couverture de validation est le banc inédit B-DEV (formulations jamais vues) + corpus de conjugaison interne ; aucun mot de D3/D0 n'entre dans aucune table.

## 5. Corpus de validation interne (sans accès réseau)

Conjugaison déclarée embarquée pour ~60 verbes représentatifs × ~40 formes (≈ 2 400 couples forme→lemme), construite PAR VERBE-TÉMOIN de chaque paradigme (ex. marcher, finir, partir, attendre, vendre, prendre, mettre, connaître, vivre, écrire, boire, faire, aller, venir, pouvoir, savoir, vouloir, ouvrir, recevoir, construire, haïr, envoyer, acheter, payer, manger, commencer, préférer, jeter, appeler, geler, créer, copier, suivre, plaire, rire, vivre, lire, dire, voir, asseoir, battre, rompre, cueillir, offrir, souffrir, tenir, venir, naître, mourir, courir, serv-…). Propriétés testées : lemme exact ou inconnu affiché — **jamais un lemme faux silencieux** ; idempotence ; non-verbalisation des noms en -ée avec déterminant.

## 6. Risques et coût

- Risque principal : **faux lemmes plausibles** (attendaient→attender est réellement « attendre » ; la règle -end→-re donne le bon résultat ici mais peut échouer sur « brandaient »→brander au lieu de brandir) → la sortie reste un PROBABLE + incertitude quand le paradigme est rare ; la mesure tient compte des deux niveaux.
- Coût : implémentation ~350-500 lignes + tables ; tests ~1 200 lignes ; régression complète (tests M13 65/65 inchangés, tests M14 re-déclarés).
- Interdiction maintenue : ne pas toucher M13 (option A) sauf nouvelle autorisation explicite (option B, cf. `DIAGNOSTIC_M13_D3R.md` §6).
