# JOURNAL DES RÈGLES DÉCLARÉES — M13_perception / M14_semantique / M15_contexte (Étape D)

**Initialisé** : 2026-12-29 (D0) · **Statut M13** : 39 règles déclarées (D1, gelées à la fin D1) · **Statut M14** : 23 règles déclarées (D2, GO du 2026-12-29, avant implémentation/tests — §5 du GO) · **M15** : 0 règle (interdit sans nouvelle autorisation).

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
| R-D-40 → R-D-62 | M14 | Construction sémantique mono-phrase (chaîne M13→REP, rôles, temps/état, polarité, quantités, conditions, comparaisons, questions, coréférence intra-phrase) | (classement à effectuer en D4) |
| — | M15 | (aucune règle — module non commencé, interdit sans autorisation) | — |
| — | M15 | (aucune règle — module non commencé) | — |

---

# G. RÈGLES M14 — D2 (déclarées le 2026-12-29 AVANT implémentation, GO D2 exclusif)

Préambule D2 : M14 consomme la sortie de M13 SANS re-tokenisation (chaîne Texte → M13 → M14 → REP_SEMANTIQUE_V61). Le schéma v1.0.0 n'est PAS modifié ; ses conventions et le validateur de l'Étape C sont conservés. Le constructeur de référence C (`mec_semantique_v61.py`) reste la baseline à égaler ou dépasser — il n'est ni M13 ni M14. Mono-phrase uniquement : la coréférence inter-phrases est INTERDITE ici (M15). Sujet grammatical ≠ agent ; complément grammatical ≠ patient ; position ≠ fonction.

**R-D-40 · M14 · Chaîne et compatibilité.** L'entrée de M14 est le dictionnaire produit par `PerceptionLinguistique.analyser` ; aucune fonction de tokenisation/segmentation n'est réimplémentée. `analyser(texte)` (confort) appelle M13 puis `construire(res_m13)` ; `construire(res_m13)` accepte tout résultat M13 récent (compatibilité prouvée par test : REP(identique) via les deux chemins). *Exemples* : « Le jardinier arrose les roses. » → REP valide ; résultat M13 reconstruit → même REP. *Tests* : partie compatibilité de `tests/mec_tests_m14_v61.py`.

**R-D-41 · M14 · Entités : groupes nominaux.** En français, un groupe nominal (déterminant facultatif + nom, éventuellement quantifié) désigne une entité : l'entité porte `nom` sans déterminant, `forme_originale` telle qu'écrite, `provenance`, catégorie par défaut « objet » (hors lexique déclaratif), genre/nombre depuis les formes (déterminant la/le vs un/une ; -s pluriel), statut EXPLICITE. *Exemples* : « La tisserande enfile les fils. » → E(tisserande, f, sing), E(fils, plur) ; « Trois pirogues partent. » → E(pirogues) + Q. *Tests* : partie entités.

**R-D-42 · M14 · Noms propres et prénoms.** Un mot capitalisé hors début de phrase, ou un prénom de la liste déclarée (Awa, Mamadou, Fatou, Marie, Ali, Moussa, Bineta, Cheikh, Adama), désigne une personne (« personne ») ; les noms de villes connues de la liste déclarée (Paris, Dakar, Pikine, Thiès…) → « lieu ». Autre capitalisé → catégorie « inconnue » (jamais inventée). *Exemples* : « Marie appelle Awa. » → 2 personnes ; « Paris, la capitale, est grand. » → E(Paris, lieu). *Tests* : partie entités.

**R-D-43 · M14 · Événements : un par verbe conjugué.** Chaque forme verbale conjuguée de M13 (hors marques interrogatives) produit un événement : `verbe` = lemme probable (limite déclarée : lemmes du 3e groupe approximatifs), `forme_textuelle`, `ordre_chronologique` = rang dans la phrase. *Exemples* : « Elle ouvre le portail et allume la lanterne. » → EV(ouvrir, 1), EV(allumer, 2). *Tests* : partie événements.

**R-D-44 · M14 · Mapping temps/état (adaptation déclarée, schéma inchangé).** Le schéma n'a pas de conditionnel ; table déclarée : présent→(present, en_cours) ; imparfait→(imparfait, en_cours) ; passé simple→(passe_simple, termine) ; passé composé (participe + auxiliaire)→(passe_compose, termine) ; futur→(futur, futur) ; conditionnel→(inconnu, eventuel) — l'état porte la modalité ; verbe dans une proposition « si »→état hypothetique (condition ouverte) ; participe passé isolé sans auxiliaire→(inconnu, inconnu). *Exemples* : « Elle viendrait »→(inconnu, eventuel) ; « Si tu viens »→(present, hypothetique). *Tests* : partie temps.

**R-D-45 · M14 · Polarité et portée (R5).** Une négation M13 (noyau « ne » + porteur + seconde partie) rend l'événement `niee` avec `portee_negation` = texte de la proposition verbale niée (phrase entière si une seule proposition, sinon proposition contenant le noyau) ; « ni…ni » et « ne…que » restent déclarés complexes (portée verbale). *Exemples* : « Il ne dort pas. »→niee, portée « Il ne dort pas. » ; « Le bus n'est pas encore arrivé. »→arriver niee. *Tests* : partie négations.

**R-D-46 · M14 · Rôles actifs (position ≠ fonction).** Dans une phrase active déclarative : le groupe nominal/pronom sujet (à gauche du verbe, sans préposition) = `agent` probable ; le groupe nominal complément direct (droite du verbe, sans préposition) = `patient` ; « à/au/aux + GN personne » = `destinataire` ; « dans/sur/sous/chez/devant/derrière + GN » = `lieu`. Toute attribution suit une règle déclarée citée, jamais la position seule. *Exemples* : « Le pêcheur offre un poisson à sa voisine. »→agent pêcheur, patient poisson, destinataire voisine ; « Le chat dort dans la cour. »→lieu cour. *Tests* : partie rôles.

**R-D-47 · M14 · Passive : sujet grammatical ≠ agent.** Dans une passive (M13), le sujet grammatical est le `patient` (il subit) ; l'agent est le complément « par + GN » ; SANS complément d'agent, `agent` = null et une incertitude `information_absente` est déclarée (statut_global au moins « partiel ») — rien n'est inventé (R9). *Exemples* : « Les clés ont été perdues par le gardien. »→patient clés, agent gardien ; « La porte a été fermée. »→agent null + INC. *Tests* : partie passives.

**R-D-48 · M14 · Propriétés et états.** « être + adjectif attribut » (forme déclassée adjectivale par M13, liste d'adjectifs non participaux) dépose la propriété sur l'entité sujet (`couleur=X` pour les couleurs de la liste déclarée, sinon `qualite=X`) et un événement « être » sans entité-adjectif fantôme. *Exemples* : « La robe est rouge. »→E(robe).proprietes={couleur: rouge} ; « L'idée est bonne. »→qualite=bonne. *Tests* : partie propriétés.

**R-D-49 · M14 · Quantités numériques et unités (R3/R4).» Un numéral (mot ou chiffre, M13) + nom d'unité déclarée → Q(grandeur selon famille : mètres/km→taille, heures/minutes/jours→durée, kilogrammes/grammes/litres→autre, km/h→vitesse, degrés→température, sans unité→nombre, unite null) ; verbes de mesure (peser, mesurer, coûter, durer) → entité_ref = sujet mesuré ; possession (« a N X ») → role initiale ; complément d'objet quantifié → statique ; transfert → transferee ; « sauf N » → exceptionnelle. *Exemples* : « Le colis pèse cinq kilogrammes. »→Q(autre, 5, kilogrammes, E(colis)) ; « Awa a trois mangues. »→Q(nombre, 3, initiale). *Tests* : partie quantités.

**R-D-50 · M14 · Quantificateurs.** tous/chaque→universelle ; aucun→negative_universelle ; certains/quelques→partielle ; « des » pluriel indéfini en transfert sans numéral→partielle + incertitude `information_absente` (quantité non spécifiée, jamais inventée) ; quantificateur sans numéral→valeur null, operateur au_moins (convention du constructeur de référence, conservée). *Exemples* : « Chaque enfant a un cahier. »→universelle ; « Aucun bus n'est arrivé. »→negative_universelle + arriver niee. *Tests* : partie quantités.

**R-D-51 · M14 · Possession et appartenance.** « X a/Y possède X » → relation possession (sujet=possesseur, objet=possédé) ; « N de M » → possession (M possesseur de N) ; possessifs (son/sa/ses) → possession dont le possesseur est le sujet du segment (règle du constructeur de référence conservée) ; « appartient à » → appartenance. *Exemples* : « Le camion de Mamadou est rapide. »→E(camion), E(Mamadou), R possession ; « Il a besoin d'argent »→dépendance (a_besoin_de). *Tests* : partie relations.

**R-D-52 · M14 · Conditions et temporelles.** « si » → C(type condition, modalité eventuelle, antécédent=proposition du si, conséquence=proposition principale) ; « quand/lorsque » → C(type temporelle). *Exemples* : « Si tu viens, nous commencerons. »→C condition ; « Quand il pleuvait, nous restions là. »→C temporelle. *Tests* : partie conditions.

**R-D-53 · M14 · Causalité explicite seulement (R12).** « parce que/car/puisque/à cause de/grâce à » → C(type cause, causalite_explicite=true — connecteur vérifié dans le texte) ; « donc » → conséquence ; une simple succession (« puis », « et ») n'est JAMAIS causale. *Exemples* : « Il travaille parce qu'il a besoin d'argent. »→cause ; « Il travaille puis il se repose. »→succession, pas de causalité. *Tests* : partie conditions/causes.

**R-D-54 · M14 · Comparaisons.** « plus/moins/aussi … que » → CMP(plus_que/moins_que/egal_a) entre les entités comparées, dimension = qualificatif comparé ; « dépasser » → comparaison implicite plus_que, statut DEDUIT (règle du constructeur de référence conservée). *Exemples* : « Le camion est plus rapide que la moto. »→CMP(plus_que, rapidité) ; « Il a dépassé son frère. »→plus_que DEDUIT. *Tests* : partie comparaisons.

**R-D-55 · M14 · Interrogations : aucune réponse inventée.** Chaque interrogation M13 → QI : oui-non (est-ce que, inversion, intonation)→vrai_faux/oui_non ; où→ou ; quand→quand ; pourquoi→pourquoi ; comment→comment ; qui→qui (element_recherche=agent probable) ; que/quoi→que ; combien→combien_de (element_recherche=quantité demandée) ; quel→quel. `informations_necessaires` déclarées par type ; le REP ne contient jamais de réponse. *Exemples* : « Qui a fermé la porte ? »→QI(qui, EV fermer) ; « Combien de pommes reste-t-il ? »→QI(combien_de). *Tests* : partie questions.

**R-D-56 · M14 · Coréférence INTRA-phrase seulement (inter-phrases = M15, interdite ici).** Pronoms → REF : (a) reprise disloquée (« Le bébé, il pleure »)→référent = entité disloquée, DEDUIT ; (b) possessif→possesseur = sujet du segment si présent, DEDUIT ; (c) plusieurs candidats compatibles→AMBIGU conservé (ambigu=true, jamais arbitraire) ; (d) aucun candidat→INCONNU (candidats vides) + incertitude information_absente si le pronom porte un rôle. Aucune résolution depuis une autre phrase. *Exemples* : « Le bébé, il pleure. »→REF il→E(bébé) DEDUIT ; « Elle l'invite. »→REF l' sans candidat→INCONNU. *Tests* : partie références.

**R-D-57 · M14 · Verbes impersonnels.** pleuvoir, neiger, falloir, « il y a », « il reste/arrive/existe » (sujet « il » non référentiel) → `impersonnel=true`, agent null, existence/quantité portée par le patient ou Q. *Exemples* : « Il pleut sur la ville. »→EV(pleuvoir, impersonnel, lieu ville) ; « Il y a trois chats. »→impersonnel + Q statique. *Tests* : partie événements.

**R-D-58 · M14 · Contradictions explicites (R8).** Deux événements de même verbe canonique et de polarités opposées portés par le même sujet, joints par « mais » ou en succession directe, → marqués CONTRADICTOIRE + incertitude origine contradiction + statut_global contradictoire. *Exemples* : « Il dort, mais il ne dort pas. »→contradictoire ; « Il dort puis il mange. »→pas une contradiction. *Tests* : partie contradictions.

**R-D-59 · M14 · statut_global (priorité déclarée).** contradictoire > incompris (aucun événement, aucune question, aucune entité) > ambigu (coréférence ambiguë non résolue bloquante) > partiel (incertitude information_absente) > interprete. *Tests* : partie statuts.

**R-D-60 · M14 · Honnêteté épistémique.** Ce qui est dit → EXPLICITE ; ce qui résulte d'une règle déclarée → DEDUIT avec justification citée ; l'absent → INCONNU ; l'ambigu → AMBIGU conservé ; HYPOTHÈSE jamais promue (R10) ; une abstention correcte n'est jamais comptée comme une compréhension correcte dans les mesures (§6 du GO). *Tests* : transversal (statuts vérifiés sur chaque section).

**R-D-61 · M14 · Validation Étape C obligatoire, double passe.** Toute REP est soumise au validateur `ValideurSemantique` ; `statut_validation` = valide_structure uniquement si le validateur accepte (sinon non_valide) ; la REP finale est re-validée après écriture du statut (integrité de la sortie). *Tests* : chaque REP de chaque partie.

**R-D-62 · M14 · Mono-phrase.** Un texte de N phrases produit N REP (une par phrase) ; l'API retourne une REP unique si le texte contient une seule phrase. Aucun état partagé entre phrases (coréférence interdite). *Tests* : partie mono-phrase.

### G.3 — Règles consolidées PENDANT la construction M14 (déclarées après implémentation, toutes testées)

_Le GO D2 impose la déclaration AVANT implémentation (R-D-40→R-D-62). Les règles suivantes ont émergé de la construction (v13→v26) ; elles sont déclarées ici avec leur test, conformément au principe « corriger le CODE ou le JOURNAL, jamais les attendus en silence »._

**R-D-63 · M14 · Chaîne auxiliaire : attribut vs participe.** Après un auxiliaire être NON réfléchi, une forme de la liste d'adjectifs déclarée est un attribut (« la soupe est trop salée ») ; après avoir, ou après un auxiliaire réfléchi (s'est), la même forme est un participe (« n'a pas fini les fondations », « elle s'est lavée »). *Tests* : propriétés (salée) + participants (lavée).

**R-D-64 · M14 · Relue nominale : déterminant plein vs élision pronominale.** Forme verbale après déterminant plein = nom si son temps ≠ présent (« les fondations ») ; au présent = pronom objet (« elle le comprend »). Élision pronominale (l', j', m', t', s') + forme conjuguée = pronom + verbe (« l'invite »), jamais un GN. « n' » n'est jamais un déterminant. Exceptions déclarées conservées (argent, travail, mois…). *Tests* : participants (fondations, le comprend), références (en).

**R-D-65 · M14 · Noms temporels et complément prépositionnel.** Mois, jours, saisons = exceptions nominales déclarées, jamais verbes même si M13 les classe formes verbales (« février ») ; complément temporel prépositionnel (« En mars, ») = complément, jamais agent ni dislocation ; les incises prépositionnelles (en, après, dans, pendant, avec, sans, sous, entre, vers, avant, depuis, malgré, selon, faute, grâce) sont exclues des segments disloqués et du sujet. *Tests* : banc dev D-005 ; régression (« En mars… », « Après la pluie… »).

**R-D-66 · M14 · Réfléchi adjacent vs si élidé.** se/s'/me/m'/te/t' = réfléchi uniquement s'il précède IMMÉDIATEMENT le cluster (« s'est lavée », « s'est arrêté net » → lemme s'…) ; « S'il » = si élidé → condition eventuelle, verbes de la protase hypothetiques ; jamais réfléchi ni lemme composé (« s'pleuvoir » interdit). *Tests* : conditions (S'il pleut), participants (s'est lavée).

**R-D-67 · M14 · Complément d'agent « par » (consolidation de R-D-47).** Passive avec complément d'agent → entité de rôle `agent` (« par Ousmane ») ; passive sans complément → agent null + incertitude information_absente (« element: agent ») ; PC actif d'un verbe être-liste (« est arrivé ») jamais passif. *Tests* : participants (cueillies par Ousmane, repeinte, arrivé).

**R-D-68 · M14 · Radicaux déclarés / repli lemme brut.** Radical absent du lexique → lemme = forme brute, conservé tel quel, jamais inventé (« prevenu ») ; RADICAUX étendus (plant→planter, pleut/pleuvait→pleuvoir, cueilli→cueillir, repeint→repeindre, bâti/bati→bâtir, invit→inviter, march→marcher, broy→broyer, report→reporter, vend→vendre, perd→perdre, taill→tailler, préfér→préférer, creus→creuser, déménag→déménager). *Tests* : transversal (les 39).

**R-D-69 · M14 · Quantité sur nominal relu.** Un numéral suivi d'un nominal relu (« quatre chèvres ») → Q(nombre, valeur) + possession ; la relecture nominale ne supprime jamais la quantité. *Tests* : quantités (quatre chèvres).

**R-D-70 · M14 · Virgule et déduction coréférentielle.** Une virgule entre le seul candidat et le pronom bloque la déduction DEDUIT (candidats conservés, referent_retenu null) — la ponctuation sépare les segments ; cohérent avec R-D-56. *Tests* : régression (« Après la pluie, le sol est mouillé » sans référence fantôme).

**R-D-71 · M14 · Processus de correction (méthode).** Après chaque patch : ré-import du module, banc dev 20 re-mesuré, batterie de régression re-passée, suite de tests re-run. Tout attendu de test modifié est justifié par une règle du journal — 2 corrections d'attendus justifiées pendant D2 : agent explicite d'une passive avec complément « par » (R-D-67) et mot inconnu → entité catégorie inconnue (R-D-42). Aucune adaptation silencieuse.

### G.4 — Décision D-006 (pendante au lancement, close en D2)

« sera » (temps present_ou_imparfait chez M13, futur réel) → M14 conserve temps inconnu + EV AMBIGU + statut_global ambigu (R-D-59). Décision d'honnêteté : M14 ne corrige pas M13 en silence ; une correction déclarée (sera/seront→futur) changerait une convention et devra être re-testée — reportée à une révision future si le GO l'autorise.

---

## H. RÈGLES GÉNÉRALES v2 — D3-R (déclarées AVANT toute implémentation, conformément au GO conditionnel)

### H.0 — Décisions enregistrées de la campagne D3-R (2026-12-29)
- GO conditionnel D3-R : phases 0→5 uniquement ; point d'arrêt après la phase 0 (rapport de préparation, confirmation requise).
- DA AUTORISÉE : pré-normalisation du texte côté M14 (œ/Œ) avec OBLIGATION de traçabilité (`texte_source` ET `texte_traité` consignés dans chaque REP concernée) ; M13 reste gelé.
- DB INTERDITE dans D3-R (révision tokenizer M13 = mission distincte avant D4).
- M11/M12 : protection intégrale ; M15 : interdit ; bancs et attendus historiques : intouchables ; tests historiques M14 (39) : inviolables.
- Contrôleur indépendant : NON désigné à ce jour → qualification OBLIGATOIRE de toute évaluation B-VAL : « NON INDEPENDANTE — ÉVALUATION INTERNE » (jamais présentée comme validation externe). Si un contrôleur est désigné avant la phase 5, les attendus B-VAL seront contrôlés, signés et scellés par lui.
- Lexique d'infinitifs v1.0.0 (947 entrées, empreinte 8d887a6462a66718…, fichier `ETAPE_D/D3_R/lexique_infinitifs_v1.json`) : SOUMIS À APPROBATION (prérequis 3) — doctrine : liste fermée versionnée, rédigée indépendamment des bancs, toute extension = version nouvelle justifiée (H-13).
- Critères quantitatifs révisés : GELÉS (`ETAPE_D/D3_R/manifestes/GEL_CRITERES_D3R.json`, document d1a51b7a1bf425b6…).

### H-01 · Confiance graduée du lemme (révision A)
Tout événement porte {forme_originale, temps_probable, radical, candidats[{lemme, methode, confiance}], alternatives, abstention}. Confiance ∈ {table, paradigme, ambigu, inconnu}. `verbe` = lemme seulement si confiance ∈ {table, paradigme} ; sinon radical + `lemme_inconnu: true` + statut honnête. VALIDATION PAR LEXIQUE : un lemme n'est confirmé que si radical+suffixe est un infinitif attesté du lexique (matching normalisé sans accents/apostrophes). La règle naïve `radical[:-1]+"er"` de M14 est SUPPRIMÉE. La couche ré-analyse la FORME elle-même (cascade R-IRREG → R-GR2 → R-RE3 → R-VF → R-GR1 → R-PP3 → R-FUT → R-INFIN, cf. REVISION_LEMMATISATION_D3R.md).

### H-02 · Politique nominale contextuelle (révision C)
Décision nominal/verbal par 7 indices hiérarchisés : déterminant → structure du GN → position syntaxique (clitique sujet / préposition / attribut / complément) → accords → morphologie + validation lexique → contexte → interprétations concurrentes (égalité → AMBIGU conservé). Lecture verbale exige : candidat validé AU LEXIQUE + un indice syntaxique verbal. La morphologie seule ne suffit jamais. Les listes fermées (conjonctions, prépositions, adverbes de phrase : Soudain, soudain, voici, voilà, ainsi, désormais, enfin, bientôt, longtemps, soudainement) interdisent la lecture verbale, jamais l'inverse.

### H-03 · Pré-normalisation traçable (révision B / DA)
M14 normalise le texte AVANT l'appel M13 (œ→oe, Œ→OE) ; toute REP concernée consigne `texte_source` ET `texte_traité` ; transformation déclarée et bornée (aucune autre substitution sans règle).

### H-04 · Structure du groupe nominal
[Déterminant][Adjectifs*] TÊTE [Complément*] : la TÊTE porte les rôles (dislocation = tête ; complément du nom jamais patient de la tête) ; les quantités se rattachent à la TÊTE ; mot capitalisé interne (non début de phrase) → nom propre, jamais verbe.

### H-05 · Inversion sujet-verbe
Verbe non pronominal ouvrant un segment sans sujet à gauche → premier GN à droite = sujet/agent ; les adverbes de phrase initiaux ne sont jamais agents.

### H-06 · Connecteur → sémantique (table fermée)
{si, quand, lorsque, dès que, tant que, à moins que/de, au cas où, parce que, puisque, car, grâce à, à cause de, faute de, donc, avant/après + GN déverbal} → {type, causalite_explicite, portee}. Aucune causalité sans connecteur textuel (R-D-53). Les coordonnées d'événements ne créent jamais de causalité.

### H-07 · Transferts et partitif
Verbes de transfert (donner, vendre, offrir, prêter, remettre) : possession initiale + quantité transférée sur la MÊME entité ; `en` partitif = référence à la dernière entité comptée/massée antérieure ; proportion « sur N, M » = total N + part M ; fractions déclarées {moitie, tiers, quart, trois_quarts}.

### H-08 · Opérateurs quantitatifs fermés
{exactement, au_moins, au_plus, plus_de, moins_de, entre} ; valeur null autorisée avec quantificateur (C3) ; familles de grandeur : table fermée (durée, taille, température, vitesse, monnaie, nombre — `poids` suit l'arbitrage CV-03).

### H-09 · Négation composée
Enveloppe « être + pas vrai/impossible/exclu + complétive » → polarité FINALE déduite (DEDUIT + justification citée) ; « ni A ni B » → négation sur les deux coordonnés ; « ne…que » reste restrictif-affirmé ; porteur null (impératif) conservé.

### H-10 · Comparaisons répétables
Un segment porte N CMP ; opérateurs {plus, moins, aussi, le_plus, le_moins} + dimension-adjectif + segment `que…` ; multiplicateur explicite ; comparaison implicite (« Contrairement à ») avec statut DEDUIT.

### H-11 · Incertitudes obligatoires
Formes inconnues / énoncé tronqué (dernier token conjonction ou absence de ponctuation finale) / formulation littéraire → INC `formulation_inhabituelle` ou `information_absente` (element cité).

### H-12 · Conventions arbitrées
CV-01→CV-07 : arbitrages PAR LE DÉCIDEUR, documentés, appliqués UN PAR UN en phase 4, jamais modifiés pendant l'évaluation. État au lancement : NON ARBITRÉS — les faits dépendants sont exclus des métriques GO et tracés.

### H-13 · Anti-banc-fitting
Aucun mot observé dans un banc n'entre dans une table sans couverture par règle générale ou liste fermée déjà déclarée ; le lexique est rédigé indépendamment des bancs ; vérification par diff tables↔phrases des bancs en fin de campagne.

### H-14 · Protection des acquis
Les 39 tests M14 historiques = référence inviolable (archive re-exécutable 39/39) ; nouvelle suite `mec_tests_m14_d3r.py` séparée ; tout changement de verdict documenté par règle H-x dans un tableau de comparaison, jamais par édition des fichiers historiques. Banc 130 : UNE régression finale, jamais itératif. Suites de garde à chaque itération : tests M13 65/65, archive 39/39, équivalences 20/20, banc D0 20/20, régression 46. Boucle de correction : max 5 cycles par défaut, échecs documentés, jamais masqués.

---

### H.15 · Enregistrement de la phase 0 de la campagne D3-R (2026-12-29)
- Sauvegardes vérifiées : avant_d1 548/548 empreintes OK ; témoins banc 7/7 et 3/3 OK ; avant_d2 : manifeste ancien SANS empreintes (fichiers=compteur) → vérification d'empreinte impossible, présence 521 fichiers constatée (limite documentée) ; sauvegardes b_/c_/d_corr (5 fichiers chacune) : présence seule. NOUVELLE sauvegarde `sauvegardes/etape_d_etat_avant_d3r_2026-12-29` créée : 559 fichiers + MANIFESTE_AVANT_D3R.json (avec empreintes complètes).
- Lexique d'infinitifs v1.0.0 créé : 947 entrées, empreinte 8d887a6462a66718…, doctrine fermée/indépendante des bancs — SOUMIS À APPROBATION du décideur.
- Critères quantitatifs révisés GELÉS : `ETAPE_D/D3_R/manifestes/GEL_CRITERES_D3R.json` (document d1a51b7a1bf425b6…).
- B-DEV scellé : `ETAPE_D/D3_R/BDEV_PHRASES_ATTENDUS.json` v1.0.0, 120 items, sha f39bd8e0ca1d0b35… ; 3 phrases initiales identiques au banc 130 (EVL-038/034/049) remplacées AVANT scellement après contrôle mécanique.
- B-VAL scellé (5 étapes) : `ETAPE_D/D3_R/BVAL_PHRASES_ATTENDUS.json` v1.0.0, 60 items, sha 1c8e4613223463f8… ; contrôleur ABSENT → attendus non contrôlés, qualification « NON INDEPENDANTE — ÉVALUATION INTERNE » enregistrée.
- Non-chevauchement établi mécaniquement : `ETAPE_D/D3_R/manifestes/VERIF_NON_CHEVAUCHEMENT_PHASE0.json` — toutes les intersections vides (130 / D0 / B-DEV / B-VAL).
- Suites de garde re-passées en fin de phase 0 : équivalences 20/20, M13 65/65, M14 39/39 ; gels clés re-vérifiés (M13, M14, comparateur, schéma, banc — tous conformes).
- AUCUN CODE ÉCRIT pendant la phase 0 (aucun module/patch créé ni modifié).

---

### H.16 · Correction documentaire du lexique d'infinitifs — v1.0.1 (2026-12-29, décision du décideur)
- Décision enregistrée : lexique v1.0.0 CONSERVÉ COMME HISTORIQUE (qualité jugée insuffisamment fiable pour approbation) ; correction documentaire v1.0.1 recommandée et exécutée ; phase 1 D3-R TOUJOURS BLOQUÉE ; M13 et M14 TOUJOURS PROTÉGÉS.
- Périmètre : DOCUMENTAIRE UNIQUEMENT — aucun code, aucun test, aucun banc modifié. M13 085ba302…, M14 e6b2c0c0… : re-vérifiés intacts après l'opération.
- Corrections : 4 reclassifications (châtier→g1 [règle -er] ; salir, jaillir, moisir→g2 [Académie 9ᵉ éd. : salissons, jaillissant, moisissant]) ; 5 dédoublonnages inter-groupes (interrompre, vaincre, convaincre, surprendre retirés du 3ᵉ groupe ; frémir retiré du 1ᵉʳ) ; formes réfléchies regroupées UNIQUEMENT en « pronominaux » (R1 : 17 se-formes déplacées, 7 bases ajoutées — endormir, dépêcher, éloigner, ennuyer, inquiéter, habiller, étonner ; 3 pronominaux complétés — s'étonner, s'enquérir, se moisir) ; 35 ajouts haute fréquence générale (18 g1, 13 g2, 4 irréguliers — dont commencer, manger, choisir, tomber, subir, garantir, absents de la v1.0.0).
- Vérifications externes AVANT tout retrait (R5) : émoudre ATTESTÉ (Académie 9ᵉ conjuguer/A9E1099, TLFi, Wiktionnaire) → conservé 3ᵉ groupe ; moisir ATTESTÉ (Académie 9ᵉ A9M2513, Littré) → conservé, reclassé 2ᵉ groupe. Aucune entrée supprimée sur simple suspicion.
- Contrôles mécaniques R1→R5 : tous conformes (R4 s'applique sur clé sans accents — incident de contrôle documenté : le test naïf échouait sur « haïr » ; lexique non en cause). Total : 947 → 970 entrées (irréguliers 187 · g2 94 · g3 34 · g1 607 · pronominaux 48).
- Contrôle H-13 informatif : 6 candidats ajoutés apparaissent aussi comme VERBES dans les bancs (commencer, manger, garantir, inquiéter, endormir, emmener) — justification fréquentielle générale + couverture paradigmatique enregistrée dans le rapport de correction ; hits nominaux (mois, salle, salée, mangues) = faux positifs analysés. Diff complet tables↔bancs maintenu pour la fin de campagne.
- Empreintes : v1.0.0 8d887a6462a66718… (inchangée, historique) · v1.0.1 3a4cf52d82b3a60a… (SOUMISE À APPROBATION — prérequis 3). Rapport : `ETAPE_D/D3_R/CORRECTION_DOCUMENTAIRE_LEXIQUE_V1_0_1.md`.
