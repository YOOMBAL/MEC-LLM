# JOURNAL DES RÈGLES DÉCLARÉES — M13_perception / M14_semantique / M15_contexte (Étape D)

**Initialisé** : 2026-12-29 (D0) · **Statut M13** : 39 règles déclarées (D1, gelées à la fin D1) · **M14** : 0 règle (non commencé — point d'arrêt respecté) · **M15** : 0 règle (non commencé).

## Rôle de ce journal (anti « banc collé au moteur »)

Toute règle ajoutée à M13, M14 ou M15 pendant l'ingénierie DOIT être enregistrée ici **au moment de son ajout**, avec :

1. **ID** : R-D-<n> (séquentiel, jamais réutilisé) ;
2. **Module** : M13 | M14 | M15 ;
3. **Règle de langue générale invoquée** : formulation LINGUISTIQUE (ex. « en français, le complément d'agent d'une passive exprime l'agent réel ») — JAMAIS une référence à un cas de banc (« pour réussir EVL-xxx ») ;
4. **Exemples de vérification HORS bancs** : au moins deux phrases nouvelles, inventées pour le test de la règle ;
5. **Tests dédiés** : identifiant du test unitaire associé (`tests/mec_tests_m13_v61.py`, parties 1–5) ;
6. **Date d'ajout** + sauvegarde préalable du module édité.

Toutes les règles ci-dessous ont été ajoutées le **2026-12-29** pendant D1, après sauvegarde complète `sauvegardes/etape_d_etat_avant_d1_2026-12-29/`. Aucune règle n'a été conçue en consultant le banc d'évaluation figé (interdit pendant D1) ; aucune n'a été ajustée sur un attendu du banc.

---

## A. Segmentation et tokenisation

**R-D-1 · M13 · Segmentation des phrases.** En français écrit, une phrase se termine par un point, un point d'exclamation, un point d'interrogation ou des points de suspension ; la segmentation coupe sur ces signes. *Exemples hors bancs* : « La brume descend. Le lac dort. » → 2 phrases ; « Il écrit… puis s'arrête. » → 2 phrases. *Tests* : partie 3 (phrase très longue, points de suspension).

**R-D-2 · M13 · Découpage de l'interrogation inversée.** En français, l'inversion interrogative unit verbe et pronom par un trait d'union (avec ou sans -t- euphonique) ; la tokenisation les sépare en tokens distincts, le segment -t- étant marqué « liaison ». *Exemples* : « Où descend-il ? » → descend / -t- / il ; « Quand viendrons-nous ? » → viendrons / nous. *Tests* : partie 1 (inversion_decoupee, inversion_t_liaison).

**R-D-3 · M13 · Élisions détachées avec expansion déclarée.** Les élisions l', d', n', qu', s', c', j', m', t' sont détachées du mot suivant et portent leur expansion probable (qu' → que, n' → ne, etc.). L'apostrophe peut se situer au rang 2 (qu'). *Exemples* : « L'alpiniste qu'elle admire part. » → l' + alpiniste, qu' + elle ; « N'attends pas ! » → n' + attends. *Tests* : partie 1 (elision_l_detache, elision_qu_detache).

**R-D-4 · M13 · Segment de liaison = catégorie « liaison ».** Le segment -t- n'est ni nom ni verbe : il reçoit une catégorie propre. *Exemple* : « Où va-t-il ce soir ? » → -t- catégorisé liaison. *Tests* : partie 1 (liaison_t).

## B. Morphologie et catégories

**R-D-5 · M13 · Tables irrégulières prioritaires.** Les formes irrégulières fréquentes (être, avoir, faire, dire, prendre, mettre, venir, partir, savoir, pouvoir, vouloir, devoir, lire, boire, sortir, dormir, voir, croire, fuir, tenir, servir, mourir, sentir, valoir, vivre, naître, etc.) sont reconnues par tables (lemme + personne/nombre), méthode déclarée « table_irreguliers ». *Exemples* : « Il meurt de froid. » → meurt = mourir 3s ; « Elle tient la corde. » → tient = tenir 3s. *Tests* : partie 1 (irregulier_dit), partie 2 (S15, S24).

**R-D-6 · M13 · Morphologie par suffixes (temps/personne).** Les terminaisons régulières sont analysées : futur (-rai/-ras/-ra/-rons/-rez/-ront, -erai/-era/-eront/-erons/-erez, -irai/-ira/-iront/-irons/-irez), conditionnel (-rais/-rait/-raient/-rions/-riez), imparfait (-ais/-ait/-aient/-ions/-iez), passé simple (-âmes/-âtes/-èrent/-îmes/-îtes/-irent), présent (-ons/-ez/-ends/-end/-ent), participe présent (-ant). Méthodes déclarées « suffixe_… ». *Exemples* : « Ils finiront vite. » → finiront = futur 3p ; « Vous vendez tout. » → vendez = présent 2p. *Tests* : partie 1 (futur_mangeront), partie 2 (S19).

**R-D-7 · M13 · Lemmatisation déclarée (limitée, statut probable).** Futur → radical + « r » (mangeront → manger) ; -endre/-andre → radical + « re » (descend → descendre) ; imparfait/participes accentués → convention 1er groupe (radical + « er »), limites documentées pour le 3e groupe (ex. viendra → le lemme probable reste imparfait). *Exemples* : « Ils courront » hors lemmatique exacte mais temps futur correct ; « Elle descend. » → lemme probable descendre. *Tests* : partie 1 (futur_mangeront).

**R-D-8 · M13 · Suffixes accentués é/és/ée/ées = AMBIGUS.** Un nom peut finir par é/ée (bébé, idée, café) comme un participe (signé, signée) : la forme accentuée est déclarée ambiguë et la résolution contextuelle tranche (auxiliaire → participe passé ; déterminant → nom). *Exemples* : « L'armée défile. » → armée = nom ; « La loi a été votée. » → votée = participe. *Tests* : partie 2 (S17, S3).

**R-D-9 · M13 · Suffixes -is/-it = AMBIGUS.** -is/-it couvre des noms (bruit, colis), des adjectifs (petit, gris) et des formes verbales (finit, remit) : ambiguïté conservée, résolution contextuelle. *Exemples* : « Un bruit sourd monte. » → bruit = nom ; « Il remit sa lettre. » → remit = verbe (auxiliaire avant). *Tests* : partie 2 (S12, S6).

**R-D-10 · M13 · Formes -e/-es/-ent/-ant = AMBIGUES par défaut.** Position grammaticale ≠ fonction : une forme en -e/-es peut être verbe, nom ou adjectif ; l'ambiguïté est conservée puis résolue en 2e passe, gauche à droite, avec le contexte COMPLET de la phrase. *Exemples* : « Le guide raconte. » → guide = nom ; « La touriste guide le groupe. » → guide = verbe. *Tests* : partie 2 (S12, S10), partie 1 (champs_probables).

**R-D-11 · M13 · La négation prime et s'évalue sur la forme brute.** « ne » et « né » se distinguent malgré la normalisation d'accents ; la catégorie négation est attribuée avant toute lecture morphologique. *Exemples* : « Il ne dort pas. » → ne = négation ; « Le chaton est né. » → né = participe (naître). *Tests* : partie 1 (ne_est_negation_brute, ne_accentue_est_pp).

**R-D-12 · M13 · « à » accentué ≠ auxiliaire « a ».** La préposition « à » accentuée n'est jamais analysée comme avoir « a » (garde dans l'analyse morphologique ET dans la détection d'auxiliaire). *Exemples* : « Elle écrit à sa grand-mère. » → à = préposition ; « Il écrit à Paris. » → à = préposition, pas verbe. *Tests* : partie 1 (a_accentue_pas_avoir), partie 2 (S16).

**R-D-13 · M13 · Homographe « entre » : ambiguïté conservée.** « entre » est préposition OU verbe (entrer) ; le contexte (pronom sujet à gauche) tranche ; repli non résolu = préposition. *Exemples* : « Il entre sans bruit. » → verbe ; « Entre les deux tours, un pont. » → préposition. *Tests* : partie 2 (S26), partie 5 (banc dev).

**R-D-14 · M13 · Statut « probable » obligatoire.** Chaque token porte « categorie_probable » (jamais de catégorie définitive) ; les éléments non reconnus sont listés dans elements_inconnus. *Exemples* : « Il fabrique des grenouillères. » → fabrique résolu verbe probable ; mots hors lexique → elements_inconnus. *Tests* : partie 1 (champs_probables, pas_de_categorie_definitive), partie 3.

## C. Résolution contextuelle des ambiguïtés (2e passe, gauche → droite)

**R-D-15 · M13 · Auxiliaire avant → participe passé, sauf adjectif déclaré.** Une forme ambiguë précédée d'être/avoir conjugué (1–2 tokens) est un participe passé, SAUF si elle figure dans la liste ouverte d'adjectifs non participaux (rouge, bonne, sérieuse…) — liste non exhaustive, limite documentée. *Exemples* : « La vitre est cassée. » → cassée = participe ; « La nuit est calme. » → calme = attribut. *Tests* : partie 2 (S1, S16, S21).

**R-D-16 · M13 · Pronom sujet à gauche (≤3 tokens, sans virgule) → verbe au présent.** Un pronom sujet (je, tu, il, elle, on, nous, vous, ils, elles, ce) précédant la forme ambiguë déclenche la lecture verbale. *Exemples* : « Il presse le pas. » → presse = verbe ; « La presse est libre. » → presse = nom (pas de pronom). *Tests* : partie 2 (S10, S13).

**R-D-17 · M13 · Un verbe fini bloque le scan pronominal.** Le scan du sujet pronominal s'arrête sur un verbe fini : deux verbes conjugués voisins ne partagent pas un sujet pronominal à gauche. *Exemples* : « Elle lit, il écrit. » → lit et écrit séparés ; « Elle lit la lettre envoyée hier. » → envoyée = participe (pas un verbe avec sujet « elle »). *Tests* : partie 2 (S13), partie 5.

**R-D-18 · M13 · Segment virgulé (incise) → nom par défaut.** Une forme ambiguë intérieure à un segment virgulé fermé (incise/apposition) est déclassée nom. *Exemples* : « L'auteur, fatigué, s'assoit. » → fatigué = nom/adjectif probable ; « Le pont, rénové l'an passé, rouvre. » → rénové = nom/adjectif probable (modificateur, non traité comme verbe fini). *Tests* : partie 2 (S5).

**R-D-19 · M13 · Sujet nominal à gauche (≤6 tokens, ≤1 frontière virgule) → verbe.** Un nom sujet précédant la forme ambiguë (sans préposition/conjonction/verbe fini entre eux) déclenche la lecture verbale ; un déterminant non pronominal à gauche immédiat (mon, cette, chaque, du…) déclenche au contraire la lecture nominale. *Exemples* : « Le vétérinaire vaccine le chaton. » → vaccine = verbe ; « Cette vaccine date d'hier. » → vaccine = nom. *Tests* : partie 2 (S12, S8 de la suite).

**R-D-20 · M13 · le/la/les/l' : déterminant ou pronom selon le contexte gauche.** le/la/les/l' sont déterminants si le contexte gauche n'indique pas une construction pronominale (pronom sujet, verbe fini, négation, conjonction de subordination, préposition, élision juste avant) ; sinon l'ambiguïté est conservée. *Exemples* : « Le laurier pousse vite. » → le = déterminant ; « Je la presse d'agir. » → la = pronom. *Tests* : partie 2 (S3, S16).

**R-D-21 · M13 · Coordination transparente seulement si complément possible.** Après une coordination (et, ou…), la forme ambiguë n'est lue comme verbe que si elle peut prendre un complément (déterminant/nom à droite) ; sinon lecture nominale. *Exemples* : « Il chante et compose des airs. » → compose = verbe (complément « des airs ») ; « Des robes et chapeaux » → chapeaux nominal. *Tests* : partie 2 (S13).

**R-D-22 · M13 · Série verbale V1 … et V3.** Une forme ambiguë précédée d'une coordination dont la gauche (fenêtre 3 tokens) porte un verbe fini est un verbe de la même série (même temps, mode « coordination_verbiale »). *Exemples* : « Elle ouvre le portail et allume la lanterne. » → allume = verbe (série avec ouvre) ; « Il lit le journal et réfléchit. » → réfléchit verbe direct. *Tests* : partie 2 (S13), partie 5.

## D. Négations et interrogations

**R-D-23 · M13 · Négation à portée déclarée.** Le couple ne…pas (et variantes plus/jamais/rien/personne/aucun) est structuré {noyau, porteur_probable, seconde_partie, portee: proposition_verbale} ; ni…ni et ne…que déclarent negation_portee_complexe. *Exemples* : « Elle ne mange plus de sucre. » → noyau ne, porteur mange, seconde plus ; « Je ne fais que passer. » → restrictif complexe. *Tests* : partie 2 (S6, S9, S24b).

**R-D-24 · M13 · Quatre types d'interrogation déclarés.** est_ce_que ; inversion_pronom (avec liaison) ; mot_interrogatif (quand, où, comment, pourquoi…) ; oui_non_inversion_ou_intonation (intonation seule). *Exemples* : « Où loge-t-il ? » → inversion_pronom ; « Vous restez ? » → intonation. *Tests* : partie 2 (S2, S2b, S2c, S25).

**R-D-25 · M13 · « est » de « est-ce que » = marqueur, pas prédicat.** Dans « est-ce que », le verbe être est un marqueur interrogatif (note déclarée), exclu du décompte des verbes conjugués ; le « que » qui suit n'introduit pas de subordination. *Exemples* : « Est-ce qu'il fera beau demain ? » → 1 prédicat (fera) ; « Est-ce que tu t'ennuies ? » → pas de subordonnée. *Tests* : partie 2 (S2b).

## E. Les structures déclarées (étiquetage syntaxique, pas de rôles sémantiques)

**R-D-26 · M13 · Passive = être conjugué + participe passé (1–2 tokens), hors tour pronominal.** Le tour s'/se/me/te + être + participe n'est PAS une voix passive. *Exemples* : « La ferme a été inondée. » → passive ; « Elle s'est calmée vite. » → pas de passive. *Tests* : partie 2 (S1, S1b, S11).

**R-D-27 · M13 · Complément d'agent « par NP ».** Après un participe de passive, « par » + groupe nominal = complément d'agent probable (étiquette complement_agent_par). *Exemples* : « Le duel a été arbitré par un juge. » → complément d'agent ; « La lettre fut signée par le notaire. » → idem. *Tests* : partie 2 (S1).

**R-D-28 · M13 · Inversion sujet-verbe.** Verbe conjugué en tête suivi d'un sujet nominal, OU pronom inversé après verbe fini ; « est-ce que » exclu. *Exemples* : « Ainsi parla le vieux sage. » → inversion ; « D'où vient-elle ? » → inversion pronominale. *Tests* : partie 2 (S2, S2b, S2c).

**R-D-29 · M13 · Dislocation à gauche et incise tonique (gauche ou droite).** NP + virgule + pronom de reprise → dislocation_gauche ; reprise tonique après virgule en tête ou en fin de phrase (lui, elle… ; ou possessif + nom) → dislocation_incise_tonique. *Exemples* : « La soupe, elle déborde. » → gauche ; « C'est lourd, cette valise. » → tonique droite. *Tests* : partie 2 (S3, S22).

**R-D-30 · M13 · Apposition de groupe nominal vs incise disruptive.** Segment virgulé démarrant par un déterminant → apposition_groupe_nominal ; démarrant par une préposition → incise_disruptive. *Exemples* : « Dakar, la capitale, s'éveille. » → apposition GN ; « Le capitaine, sans un mot, signe. » → incise. *Tests* : partie 2 (S4, S5).

**R-D-31 · M13 · Relative.** Pronom relatif (qui, que, dont, où, lequel…) suivi d'un verbe conjugué → étiquette relative. *Exemples* : « La boulangerie qui ouvre à l'aube embaume la rue. » → relative ; « Le fleuve dont il rêve est loin. » → relative. *Tests* : partie 2 (S23).

**R-D-32 · M13 · Subordonnée (conjonction), hors comparatif et hors marqueur est-ce que.** que/qu' (élidé), quand, lorsque, si, parce que… introduisent une subordonnée ; « plus/moins/aussi/autant … que » comparatif exclu ; « que » du marqueur est-ce que exclu. *Exemples* : « Elle espère qu'il s'excusera. » → subordonnée ; « Il court aussi vite que le vent. » → pas de subordonnée. *Tests* : partie 2 (S7, S7b, S8, S20, S21).

**R-D-33 · M13 · Coordonnées de propositions.** Une conjonction de coordination entre deux verbes conjugués → coordonnees_propositions. *Exemples* : « Le vent se lève et la mer grossit. » → coordonnées ; « Il hésite puis tranchera. » → série. *Tests* : partie 2 (S13, S19).

**R-D-34 · M13 · Multi-événements et multi-participants (probables).** ≥2 verbes conjugués dans une phrase → multi_evenements_probable ; COD probable + complément « à/au/aux/pour » OU coordination de groupes nominaux sujets → multi_participants_probable. Au global, ≥2 verbes conjugués (multi-phrases) → structures_globales = multi_evenements_ou_multi_phrases. *Exemples* : « La greffière transmet le dossier au magistrat. » → multi_participants ; « La grêle tombe et le toit cède. » → multi-événements. *Tests* : partie 2 (S10, S13, S14, S19, S26).

## F. Garde-fous déclarés

**R-D-35 · M13 · Pas de fonction sémantique à ce stade.** M13 identifie et structure : il ne décide ni rôles (agent/bénéficiaire), ni vérité, ni ordre d'antériorité — c'est M14/M15. Toute sortie reste « probable ». *Tests* : partie 1 (pas_de_categorie_definitive).

**R-D-36 · M13 · Robustesse sans exception.** rapport_robustesse et analyser ne lèvent jamais : chaîne vide, symboles, chiffres, langues étrangères, entrée géante → sortie structurée ou éléments inconnus déclarés. *Tests* : partie 3 (11 entrées hostiles).

**R-D-37 · M13 · Nombre/chiffre protégés du mimétisme verbal.** « nombre » et les chiffres ne sont jamais analysés comme verbes par mimétisme de suffixe (exclusion de la lecture startswith « nom »). *Exemples* : « Le nombre des inscrits monte. » → nombre = nom ; « 45 kilogrammes pesés » → chiffre = nombre_chiffre. *Tests* : partie 2 (S12), partie 3 (chiffres).

**R-D-38 · M13 · Formes verbales conjuguées hors infinitifs/participes isolés.** La liste formes_verbales_conjuguees n'inclut un participe passé que s'il est précédé d'un auxiliaire (passé composé/passive). *Exemples* : « Un dossier remis ce matin » (sans auxiliaire) → pas compté comme conjugué ; « Il a remis le dossier. » → remis compté. *Tests* : partie 2 (S1, S18).

**R-D-39 · M13 · Banc de développement = seule base de référence pendant D1.** Aucun test ni règle n'a consulté le banc d'évaluation figé ; la baseline de non-régression est calculée sur le banc de développement 20 phrases (SHA-256 dans ETAPE_D/BASELINE_M13_BANC_DEV.sha256). *Tests* : partie 5.

---

## Classement en revue anti-collage (D4, avant le rapport final)

| ID | Module | Règle (résumé) | Classement (GÉNÉRALE / À JUSTIFIER / À SUPPRIMER) |
|---|---|---|---|
| R-D-1 → R-D-39 | M13 | Segmentation, tokenisation, morphologie, ambiguïtés, négations, interrogations, structures | (classement à effectuer en D4 — chaque règle formulée en langue générale, exemples hors bancs) |
| — | M14 | (aucune règle — module non commencé) | — |
| — | M15 | (aucune règle — module non commencé) | — |
