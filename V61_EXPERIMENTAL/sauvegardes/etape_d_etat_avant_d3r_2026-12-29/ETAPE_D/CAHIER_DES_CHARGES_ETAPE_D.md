# CAHIER DES CHARGES — ÉTAPE D (mission V61) : PERCEPTION LINGUISTIQUE ET CONSTRUCTION SÉMANTIQUE RÉELLES

**Version** : v2 CONSOLIDÉE — intègre l'« ADDENDUM OBLIGATOIRE » du 2026-12-29 (5 précisions + point d'arrêt).
**Statut** : DOCUMENT DE PRÉPARATION UNIQUEMENT. **Aucune implémentation, aucun nouveau module, aucune modification de M11, du schéma C ou des attendus de test existants** avant GO explicite sur le cahier consolidé + le rapport de préparation D0 (`RAPPORT_PREPARATION_D0.md`).

---

## 1. Objectif central (formulation de référence, non modifiable)

**MEC-LLM doit pouvoir lire une phrase qu'il n'a jamais rencontrée, identifier les éléments qui la composent, comprendre les relations entre ces éléments et produire une représentation fidèle de son sens.**

Application : la chaîne linguistique produit des représentations conformes à `REP_SEMANTIQUE_V61` par **perception linguistique réelle** (morphologie, syntaxe) — pas par un lexique plat de formes mémorisées, pas par des règles ajoutées uniquement pour réussir les cas d'un banc.

## 2. Registre des modules (addendum §1 — inventaire réel effectué, voir D0 rapport)

**Inventaire réel effectué** (docstrings des modules + grep sur tout le code V60 et BASE_V60). Constats :
- **M11 est occupé** : « MEC-LLM V59 — M11 : Dialogue et explication » (`mec_dialogue_explication_v60.py`) ; les « patrons M11 » de l'analyse linguistique vivent dans la configuration (`mec_noyau_v60.py` : `analyse_linguistique: True, # H (V60) — patrons M11`). 8 occurrences dans le code.
- **M12 est occupé** : « MEC-LLM V59 — M12 : Auditeur indépendant » (`mec_auditeur_independant_v60.py`, audit distinct du moteur, verdict OK en V59). 8 occurrences. **La v1 du présent cahier proposait M12 = perception : proposition RETIRÉE (collision)** — aucun numéro occupé n'est réutilisé.
- **M13–M20 sont libres dans le code** (0 occurrence sur V60 + BASE_V60) et **réservés par le plan V61 validé** : M13_perception, M14_semantique, M15_contexte, M16_composition, M17_verificateur, M18_neurone (scores uniquement), M19_pipeline (unique), M20_bilan.
- Tableau complet : `RAPPORT_PREPARATION_D0.md`, section 1 (NUMÉRO | MODULE EXISTANT | RESPONSABILITÉ | NOUVEAU NOM PROPOSÉ | COMPATIBILITÉ).

**Décision de numérotation de l'Étape D** (conforme au plan V61, sans collision) :
- `mec_m13_perception_v61.py` — **M13_perception** : tokenisation, morphologie, structures grammaticales.
- `mec_m14_semantique_v61.py` — **M14_semantique** : syntaxe → rôles, construction de la REP.
- `mec_m15_contexte_v61.py` — **M15_contexte** : coréférence (intra et **inter-phrases**), salience.
M11 reste **intact** (référence comparée + repli) ; M12 (auditeur) reste intact ; le constructeur de référence C reste disponible comme baseline comparative (jamais supprimé ni dégradé).

## 3. Acquis de l'Étape C à préserver (conditions de la validation)

1. **Distinction information absente / référent ambigu** : absent du texte = `INCONNU` (jamais inventé, R9) ; ambiguïté réelle = `AMBIGU` + candidats conservés + `demander_precision` (jamais de résolution arbitraire).
2. **Déduction représentée avec justification et provenance** : `DEDUIT` + règle citée + critères (R10, R11).
3. **Validateur durci** : équivalences de noms déclarées et figées par la table de tests (`tests/mec_tests_equivalences_v61.py`, 20/20 — toute modification doit la faire passer) ; null interdit étendu (R13).
4. **Schéma** : `REP_SEMANTIQUE_V61` v1.0.0 **inchangé** ; extension = révision versionnée documentée, jamais rupture silencieuse.
5. **Discipline de preuves** : sauvegarde horodatée AVANT toute édition (limite de l'Étape C — absence de copie intégrale du générateur initial — documentée et **ne doit pas être effacée des historiques**) ; re-gel après chaque édition ; traces, empreintes, historiques jamais supprimés.

## 4. Indépendance du banc d'évaluation (addendum §2 — à exécuter en D0, AVANT toute implémentation)

1. **≥ 120 phrases inédites** (jamais utilisées pour développer quoi que ce soit), ventilées sur D1–D7 + coréférence inter-phrases + structures syntaxiques (§7) + cas particuliers hérités de C.
2. **Attendus définis indépendamment du moteur** : rédigés par lecture sémantique directe de chaque phrase, sans exécuter aucun code ; toute analogie avec un cas du banc de développement est interdite.
3. **Preuves de rédaction et de validation conservées** : fichier de rédaction horodaté, journal de validation phrase par phrase (choix d'interprétation justifié), sauvegarde témoin externe dans `sauvegardes/`.
4. **Classification obligatoire** : chaque phrase est déclarée **« à interprétation unique »** ou **« réellement ambiguë »** (ambiguïtés attendues = références AMBIGU conservées, jamais résolues arbitrairement).
5. **Vérification indépendante des cas difficiles** : chaque phrase classée difficile (longue, multi-événements, ambiguë, structure rare) relit et validée par une procédure séparée de la rédaction, avec trace.
6. **Empreintes SHA-256 de tous les fichiers du banc + copie témoin externe** ; manifeste.
7. **Après gel : aucune modification du banc d'évaluation.** Toute correction démontrée d'une **erreur de construction** (défaut du banc, pas insuffisance du moteur) : (a) signalée **séparément**, (b) avec **conservation de l'ancienne version** + justification + autorisation, (c) **jamais utilisée pour améliorer rétroactivement les résultats** (les résultats avant/après correction sont publiés séparément ; seul le run final fait foi).
8. Le banc de développement (journalisé) reste séparé du banc d'évaluation figé ; il ne compte jamais comme preuve.

## 5. Coréférence inter-phrases (addendum §3) — évaluation chiffrée spécifique

Mesure **séparée** des six compteurs (dénominateurs exacts, en plus des dimensions D1–D7) :
1. références **correctement résolues** ;
2. références **ambiguës correctement conservées** (AMBIGU + candidats, sans résolution arbitraire) ;
3. références **inconnues correctement signalées** (INCONNU/demande de précision, sans invention) ;
4. références **incorrectement résolues** (faux positifs de résolution) ;
5. **erreurs de changement de référent** (le mauvais antécédent est choisi parmi des candidats plausibles) ;
6. **pertes de contexte entre phrases** (antécédent disponible dans une phrase précédente mais non porté dans l'état de dialogue).

Pronoms et expressions couverts (liste minimale) : **il, elle, ils, elles, le, la, les, lui, leur, en, y, son, sa, ses, celui-ci, celle-ci, ce dernier**. En cas d'insuffisance d'informations : **aucun référent inventé** (statut INCONNU ou AMBIGU avec candidats, selon le cas).

## 6. Renforcement de l'analyse syntaxique et sémantique (addendum §4)

Cas spécifiques exigés dans le banc et les tests :
voix **active et passive** ; **inversion sujet-verbe** ; **dislocation** ; **apposition** ; **propositions subordonnées** ; **propositions coordonnées** ; **relatives** ; **incises** ; **négations à portée complexe** ; **plusieurs événements dans une même phrase** ; **plusieurs participants et destinataires**.

Principe de séparation : **la syntaxe identifie les structures grammaticales** (étiquettes : proposition principale/subordonnée/relative/incise, voix, fonction sujet/COD/COS/complément) ; **la sémantique construit les rôles et les relations à partir de ces structures**. **La position d'un mot ne doit jamais être confondue avec sa fonction grammaticale** (ex. un COD antéposé par passivation ou relativisation reste patient ; un sujet disloqué reste agent).

## 7. Comparaison rigoureuse avec la baseline C (addendum §5)

M14_semantique est comparé au **constructeur de référence de l'Étape C** (`mec_semantique_v61`, intact) **sur les mêmes données** (le banc d'évaluation figé, et à titre indicatif le banc de développement).

Comparaison **par dimension** (D1–D7) **et par catégorie de cas** (simples, complexes, ambiguës, multi-phrases, structures rares). Mesures explicites, pour M14 et pour la baseline :
1. **exactitude** (éléments corrects / éléments attendus, dénominateurs exacts) ;
2. **erreurs** (éléments faux, listés) ;
3. **abstentions** (INCONNU/AMBIGU/demande de précision déclarés) ;
4. **ambiguïtés** (conservées vs résolues arbitrairement) ;
5. **informations inventées** (élément présent sans support textuel — dénombrées une à une, tolérance zéro) ;
6. **erreurs de coréférence** (compteurs §5) ;
7. **régressions** vs baseline (dimension par dimension).

Règles d'imputation : **une abstention correcte n'est JAMAIS comptée comme une compréhension correcte d'une phrase déterminée** (les deux taux sont publiés séparément) ; **une régression sur une dimension est signalée même si le score global augmente** (jamais de score global masquant).

## 8. Anti « banc collé au moteur » (leçon Étape C, conservée de la v1)

1. Banc d'évaluation **figé avant l'implémentation** (§4) — après le premier run d'évaluation, aucune modification.
2. Banc de développement séparé et **journalisé** (fichier + horodatage + raison) ; ne compte jamais comme preuve.
3. **`ETAPE_D/JOURNAL_REGLES_M13M14M15.md`** : toute règle ajoutée y est enregistrée avec (a) la règle de langue générale invoquée (formulation linguistique, jamais une référence à un cas de banc), (b) des exemples de vérification hors bancs, (c) les tests dédiés.
4. **Revue anti-collage (D5)** : chaque règle classée `GÉNÉRALE` / `À JUSTIFIER` / `À SUPPRIMER` (motivée uniquement par un cas de banc) ; toute `À SUPPRIMER` résiduelle compte contre la décision.
5. Honnêteté : dénominateurs exacts ; une dimension en échec reste déclarée en échec même si le global est élevé ; résultats rapportés par l'agent (non reproduits indépendamment — rappelé dans le rapport final) ; jamais de déclaration de « compréhension comme un humain ».

## 9. Couverture de tests exigée

Phrases simples et complexes · pronoms et référents (§5) · négations (portée, doubles, lexicales, à portée complexe §6) · actions et participants (agent/patient/destinataire/lieu, impersonnels) · temps et quantités (chronologie, terminé/éventuel ; valeurs, unités, quantificateurs) · **relations entre plusieurs phrases** (coréférence inter-phrases, enchaînements — représentation multi-énoncés spécifiée en D0) · informations inconnues et ambiguïtés (§3 acquis). Héritage C : fautes tracées, formulations inhabituelles, incomplètes, contradictions. Robustesse 13/13, équivalences 20/20, A–D 26/26 maintenus (non-régression permanente).

## 10. Sous-étapes (chaque jalon : sauvegarde préalable → implémentation → tests → traces → re-gel → point d'arrêt)

- **D0 — Préparation (sur GO ; avant tout code)** : création et gel du banc d'évaluation (§4), banc de développement initial, `JOURNAL_REGLES_M13M14M15.md` initialisé, spécification de la représentation multi-énoncés, plan de tests détaillé. **Point de contrôle GO/NO-GO.**
- **D1 — M13_perception** : tokenisation, morphologie, étiquetage des structures grammaticales (§6) ; tests dédiés.
- **D2 — M14_semantique (mono-phrase)** : REP complète ; parité ou supériorité vs baseline C sur le banc de développement, PUIS premier run sur le banc figé (journalisé).
- **D3 — M15_contexte (coréférence intra et inter-phrases)** : état de dialogue, salience, compteurs §5 ; tests dédiés.
- **D4 — évaluation finale** : run final sur le banc figé ; comparaison rigoureuse §7 ; revue anti-collage ; rapport final (12 items + comparaison baseline + revue + empreintes).
- **D5 — décision GO/NO-GO.**

## 11. Critères de réussite proposés (à confirmer ou ajuster lors du GO)

1. Structure : 100 % des REP conformes R1–R13 sur le banc figé.
2. Chaque dimension D1–D7 : **≥ 85 %** sur le banc figé, dénominateurs exacts, échecs listés.
3. **Aucune régression** vs baseline C non signalée (toute régression est affichée, dimension par dimension).
4. Coréférence : les six compteurs §5 publiés ; références incorrectement résolues et inventions listées une à une ; tolérance zéro sur l'invention.
5. Robustesse 13/13 · équivalences 20/20 · A–D 26/26 · BASE_V60 363/363 · patrimoine 6818/6818 à chaque jalon.
6. Journal des règles : aucune règle `À SUPPRIMER` résiduelle.
7. Les scores ne sont **jamais** présentés comme une preuve de compréhension générale du français (évaluation générale = Étape H, corpus inédit ≥ 600).

## 12. Protections et discipline (rappel obligatoire)

V24–V60 et BASE_V60 = lecture seule permanente ; corrections A–D non rééditables sans justification + autorisation ; M11 et M12 (auditeur) intacts ; expériences uniquement dans `V61_EXPERIMENTAL/` ; copie de secours horodatée avant toute édition d'un fichier existant ; gel après chaque édition ; aucun résultat inventé, simulé ou présenté comme exécuté s'il ne l'a pas été ; ne pas intégrer les résultats expérimentaux à la mémoire officielle ; le réseau neuronal (étapes ultérieures) ne décide jamais de vérité — scores uniquement.

---

**POINT D'ARRÊT (addendum §6)** : la v1 de ce cahier est supercedée par la présente v2 consolidée ; le rapport de préparation D0 est livré (`RAPPORT_PREPARATION_D0.md`). À ce stade : aucune implémentation, aucun nouveau module, aucune modification de M11, du schéma C, ni des attendus de test. **En attente d'une autorisation GO explicite** pour exécuter D0 (création et gel du banc), puis point de contrôle avant D1.
