# ÉTUDE DE CONVERGENCE D1 — VERS L'OBJECTIF FINAL MEC-LLM

**Mandat :** MEC-LLM — MASTER INTELLIGENCE DISCOVERY 1.0 · **Date :** 30–31 décembre 2026
**Portée :** ÉTAPES 1–6 du mandat §18 + premières expériences discriminantes (réellement exécutées).
**Qualification :** analyse interne, traces vérifiables ; toute source externe est citée et datée ; aucun résultat inventé.

---

## 1. État réel de MEC-LLM (audit sur les fichiers, pas sur les rapports)

**Vérifié directement dans le workspace (30 déc. 2026) :**

| Objet | État vérifié |
|---|---|
| e1–e7 (`ESPACE_EXP_E/`) | 269/269 tests sur 9 suites (re-exécuté cette session) ; e7 = mémoire à statuts, jamais de suppression, historiques, réversibilité |
| C12 (`C12_EXPERIMENTAL/`) | moteur 42/42 + intégration réelle e1–e7 16/16 ; contrôleur C12 : reprise_possible, 0 écart ; manifeste 95 fichiers conformes |
| Bancs scellés | DEV `30b9564169cb908d…` / VAL `ac3f364bd0be75da…`, 1000 problèmes chacun, 6000 réponses brutes conservées |
| Protection historique | contrôleur C10 sur l'espace réel : 35 empreintes conformes, 0 absent, 0 corruption ; 3 « décalages » = exactement les fichiers légitimement modifiés par la consignation C12 ; 16/16 protégés V61 intacts (liste descriptive de l'état) |
| Registre | D-0001…D-0007 ; 4 propositions décideur D-0002…D-0005 intactes ; exécution C12 consignée |
| Environnement d'exécution | **sandbox ≠ cible** : Linux 2 vCPU, ~1 Go RAM, 20 Go disque, Python 3.13, numpy/scipy/sklearn, SANS GPU et sans possibilité d'exécuter des LLM ; cible (§4 mandat) : Windows, Python 3.14.7, 16 Go RAM, 100–250 Go, GPU à identifier |

**Examen sans complaisance exigé par le mandat §18 — chronologie des bancs :**

- Les bancs C12 ont été **régénérés 4 fois** (sceaux successifs ba42ec2b → abc6e42b → 12e15b81/d3339e94 → 30b95641/ac3f364b), **à chaque fois à la suite d'une correction documentée du GÉNÉRATEUR** (bugs : faits intermédiaires fournis, conjonction sur prédicat absent, cible impossible, dict `regles:[]` codé en dur).
- Après le dernier correctif générateur, les sceaux sont restés **constants à 30b95641/ac3f364b** à travers 4 re-exécutions malgré des corrections du moteur et de l'évaluateur → les bancs n'ont pas bougé pendant la mesure finale.
- **Mais** : le banc final est co-conçu avec le moteur (même auteur, mêmes conventions, générations correctives post-observation des échecs). Les scores de la passe finale (C = 1.000) mesurent donc la **cohérence moteur-banc**, pas une compétence générale. Deux changements de l'ÉVALUATEUR ont aussi augmenté les scores sans changement moteur : normalisation du vocabulaire (`deduction`↔`conclusion`, bug de convention réel) et restriction du critère d'effet mémoire aux expériences mémoire-dépendantes (C-NON exclue) — tous deux défendables mais **consignés comme affectant le score**.
- Éléments **contre** l'hypothèse « artifice total » : en condition A (sans mémoire) les expériences mémoire-dépendantes tombent à 0.000 (le banc n'est pas trivialement facile) ; l'expérience D1-E2 ci-dessous a **réussi un transfert vers un domaine absent de tous les bancs** (pisciculture), preuve hors co-conception.
- Chevauchement DEV∩VAL : 33 problèmes identiques sur 2000 (graines distinctes, petits domaines) — faible mais non nul.

## 2. Capacités réellement démontrées (et leur portée exacte)

1. **Mémoire longue épistémiquement propre** (e1/e7) : statuts, historiques, contradictions coexistantes, jamais de suppression, révisions non destructives, récupération avec justifications — **supérieure en sémantique à plusieurs systèmes commerciaux de mémoire d'agents** qui écrasent l'ancien sans historique (Mem0 : updates destructifs, provenance perdue [5](https://arxiv.org/html/2608.29606)) ; Zep/Graphiti (bi-temporel, invalidation) est le plus proche de la philosophie e7 [3](https://maidul-haque.vercel.app/blog/agent-memory-architectures-2026/).
2. **Raisonnement contrôlé et traçable** : chaînes 2–4 étapes rejouables, plafonnement conclusion ≤ prémisses, 0 causalité inférée, refus justifiés, calcul exact en fractions (C12).
3. **Transfert structurel** : règle générique apprise appliquée à un domaine **jamais vu** avec redémarrage réel (D1-E2 T1 : `autorise_export(bassin_7)` déduit correctement) — mais **uniquement à prédicats identiques**.
4. **Abstention disciplinée** : 5 modalités de refus ; un refus justifié est compté comme réussite ; contrôle négatif C-NON sans invention.
5. **Apprentissage + persistance** : enseignement → suppression mémoire → rechargement réel → réutilisation (EXP E) ; apprentissage post-problème avec proposition toujours en statut hypothèse.
6. **Méthodologie anti-auto-illusion** : rôles séparés, scellements SHA-256, évaluateur séparé, réponses brutes conservées avant comparaison, double exécution refusée au registre.

## 3. Capacités encore absentes (mesurées, pas supposées)

| Capacité manquante | Preuve réelle |
|---|---|
| **Comprendre du français naturel** | D1-E1 : **0/24** phrases naturelles acceptées par le moteur (`fragment sans type explicite`) — le front-end est structurellement absent |
| **Acquérir des connaissances depuis des textes** | aucun module ; dépend de V1 |
| **Abstraction au-delà de l'identité de prédicat** | D1-E2 T2 : la synonymie (`valide_permis`→`permet_vente`) casse le transfert → refus justifié |
| **Récupération sémantique à l'échelle** | D1-E3 : récupération O(n) ≈ 68 ms à 5k, 278 ms à 20k, **~1,4 s extrapolé à 100k** (sandbox 2 vCPU) ; insertion qui ralentit (anti-doublon O(n) par item) |
| Prédiction/simulation du monde, planification multi-étapes réelle, dialogue, métacognition de méthode | non implémentées (e4/e5 existent mais en boucle interne, pas de simulation d'actions) |

## 4. Limites architecturales structurelles

1. **Front-end typé** : `ComprehensionSituation` exige des fragments `PRED:/OBJET:/QUESTION:` — verrou d'entrée de tout le reste (V1).
2. **Identité de prédicat = sémantique** : aucune similarité conceptuelle, aucune paraphrase, aucun réseau lexical (V4).
3. **Persistance linéaire** : scans O(n) à la récupération et à l'insertion (V3).
4. **Évaluation co-conçue** : le banc et le moteur partagent auteur et conventions (V6).
5. **Monde fermé** : pas de simulation, pas de temps, pas de perception (V5, plus tard).

## 5. Recherches scientifiques et techniques effectuées (sources datées)

- **Modèles locaux 2026** : Qwen3.5-4B (Q4 ≈ 3,4 Go, 262K contexte, pensée+outils, 201 langues) recommandé sur machines 8–16 Go ; Phi-4-mini 3.8B (2,5 Go, MIT, raisonnement/math à la meilleure marge mémoire, texte seul) ; Gemma 3 4B (3,3 Go, multilingue+vision) ; Llama 3.2 3B (2 Go, le plus rapide) ; les 8B (5–5,1 Go Q4) passent confortablement sur **16 Go** ; vitesse CPU-only réaliste : ~6–12 tok/s en 3–4B, ~3–5 tok/s en 8B [1](https://atomic.chat/blog/guides/best-local-llm-8gb) [2](https://localaimaster.com/blog/best-local-ai-models-8gb-ram) [3](https://pinggy.io/blog/small_llms_that_fit_in_8gb_memory/) [4](https://webscraft.org/blog/ollama-na-8-gb-ram-yaki-modeli-pratsyuyut-u-2026?lang=en) [5](https://quantized.fyi/models/best-llm-models-for-8gb-vram-in-2026-tested-ranked/). Q4_K_M est le bon défaut ; le KV cache conditionne la mémoire réelle [5](https://quantized.fyi/models/best-llm-models-for-8gb-vram-in-2026-tested-ranked/).
- **Spécialisation française à petite échelle** : Luth (fine-tunes 1,2–1,7B de Qwen3/LFM2) : +3 à +11 points sur benchmarks français ; Qwen3-1.7B brut = 28,5 MMLU-FR vs Luth-1.7B 49,8 → la spécialisation française compte beaucoup en petit modèle [2](https://arxiv.org/html/2510.05846v1). Attention : de **petites variations de formulation françaises font basculer des décisions** de modèles 4B–32B (benchmark de perturbations) → un front-end NL doit être testé en robustesse, pas seulement en exactitude [1](https://bytez.com/docs/arxiv/2610.33493/paper).
- **Mémoires d'agents** : taxonomie construction/retrieval (MemGPT/Letta, Mem0, HippoRAG v2, GraphRAG, Zep) ; Mem0 <0,1 s/requête vs ~38 s en long-contexte [1](https://arxiv.org/html/2606.06448v1) ; HippoRAG 2 = « apprentissage continu non-paramétrique », +7% sur tâches associatives vs meilleur retriever dense [4](https://mnemoverse.com/docs/library/knowledge-graph-memory-for-agents) ; limites connues : updates destructifs (Mem0), pas de sémantique temporelle (HippoRAG), benchmarks LoCoMo partiellement faux (audit Penfield : 6,4 % de clés erronées) [4](https://mnemoverse.com/docs/library/knowledge-graph-memory-for-agents) — prudence méthodologique à copier.
- **Neuro-symbolique** : cadre **LLM-Modulo** (Kambhampati, ICML 2024) : le LLM est un « générateur approximatif », la certification vient de **critiques symboliques** (vérificateurs, exécution) [1](https://daicelabs.com/research/program-synthesis) ; l'insight pass@k : « la synthèse neuronale est un échantillonneur, pas un solveur — la vérification symbolique est essentielle » [1](https://daicelabs.com/research/program-synthesis) ; **DreamCoder** (wake/sleep, bibliothèque d'abstractions apprises : redécouvre map/filter/fold ; 3,7 % → 79,6 % sur édition de texte) [5](https://www.cs.cornell.edu/~ellisk/documents/dreamcoder_with_supplement.pdf) ; **LILO** (LLM-guidé + compression de bibliothèque, +33 pts REGEX ; la documentation automatique des abstractions est nécessaire) [3](https://web.eecs.umich.edu/~comar/courses/590/w26/bibliographies/neurosymbolic-program-synthesis-annotated-bibliography.pdf) ; **AlphaProof** (Nature 2025) : preuves Lean vérifiées, niveau médaille d'argent IMO, apprentissage par essais Lean-vérifiés [4](https://www.nature.com/articles/s41586-025-09833-y).
- **Architecture cognitive + LLM** : **CogRec** (déc. 2025) — Soar comme « cerveau symbolique », LLM comme source de règles initiales et de secours aux impasses ; les sorties LLM sont transformées en règles symboliques via chunking → surpasse GPT4Rec et LLM-Direct [3](https://arxiv.org/html/2512.24113v1). La traduction LLM→ACT-R/Soar reste fragile : syntaxe OK, **hallucinations (noms de buffers inexistants) exigent la vérification humaine/formelle** [1](https://arxiv.org/abs/2611.40487).
- **Bancs d'abstraction** : ARC-AGI-1 saturé (~93 %) ; ARC-AGI-2 ≈ 68,8 % (frontier), 24 % pour l'efficace (NVARC, TTT + 7M params) ; **ARC-AGI-3 (mars 2026) : <1–13 % pour les systèmes, 100 % humain** — tâches interactives où **ni les règles ni le but ne sont donnés** [2](https://notes.iwase.dev/en/recursive-reasoning/arc-agi) [3](https://www.alphaxiv.org/abs/2601.10904) [4](https://huggingface.co/papers?q=ARC-AGI-1). TRM : 7M paramètres = 45 % sur ARC-AGI-1 → la petite taille n'exclut pas l'abstraction test-time [4](https://huggingface.co/papers?q=ARC-AGI-1).

## 6. Architectures concurrentes étudiées (≥3 voies + 2 découvertes)

**VOIE A — Tout construire de zéro (symbolique pur, chemin actuel e1–e7).**
Conserver le noyau ; ajouter l'acquisition NL à la main (lexiques, parseurs, réseaux lexicaux français).
✔ explicabilité totale, mémoire épistémique propre, coût nul en RAM.
✘ D1-E1 : 0/24 en NL ; construire la compréhension du français sans modèle = décennie de travail pour un sous-ensemble ; aucune acquisition à partir de textes réalistes.

**VOIE B — LLM local préentraîné comme système principal (RAG + prompts).**
✔ NL immédiat, acquisition, dialogue ; Qwen3.5-4B/Phi-4-mini tiennent sur la cible.
✘ pas de mémoire épistémique propre (updates destructifs ailleurs [5](https://arxiv.org/html/2608.29606)) ; pas de garantie de rejouabilité ; hallucinations (y compris dans des tâches symboliques simples [1](https://arxiv.org/abs/2611.40487)) ; les capacités de raisonnement des petits modèles s'écroulent sur multi-étapes [5](https://quantized.fyi/models/best-llm-models-for-8gb-vram-in-2026-tested-ranked/) ; une passe finale « réussie » ne prouverait rien de rejouable.

**VOIE C — Hybride LLM frontal + noyau symbolique MEC-LLM (LLM-Modulo appliqué).**
Le LLM local traduit NL→représentation typée et **propose** des faits/règles/statuts ; **le noyau e1–e7 valide, plafonne, mémorise, raisonne, refuse** ; les propositions entrent toujours en statut `hypothese` (machinerie e1/e6 déjà existante) ; boucle e5 pour tester les hypothèses par expériences. C'est le pattern validé par CogRec [3](https://arxiv.org/html/2512.24113v1) et la thèse LLM-Modulo [1](https://daicelabs.com/research/program-synthesis).
✔ réutilise TOUT l'acquis démontré ; chaque sortie LLM devient vérifiable, rejouable, explicable ; NL débloqué.
✘ dépendance à la qualité du petit modèle en français (mitigation : contrats de schéma + tests de robustesse aux perturbations [1](https://bytez.com/docs/arxiv/2610.33493/paper)) ; latence CPU ~3–12 tok/s → nécessite des appels courts et structurés.

**VOIE D — Apprentissage de bibliothèque (DreamCoder/LILO adapté au noyau).**
Après résolution de problèmes, phase « sommeil » : compression des règles résolues en **règles génériques à variables** stockées dans e1 — c'est exactement le mécanisme qui transformerait T2 en T1 de D1-E2 (la synonymie reste hors portée, mais la structure se généralise).
✔ attaque directement V4 (abstraction) ; cohérent avec e1 (les règles sont déjà des entrées versionnées).
✘ nécessite un corpus de problèmes résolus ; compression non triviale.

**VOIE E — Banc interactif type ARC-AGI-3 (exploration sans règles ni but).**
Pas une architecture mais un **banc cible** : problèmes nouveaux où MEC-LLM doit découvrir règles+but par essais, mesurés sans fuite des attendus — la formalisation du critère ultime du mandat §16 [2](https://notes.iwase.dev/en/recursive-reasoning/arc-agi).

## 7. Tableau comparatif (critères du mandat §8)

| Critère | A (zéro) | B (LLM seul) | C (hybride) | D (bibliothèque) |
|---|---|---|---|---|
| Compréhension NL français | ✘ (0/24) | ✔✔ | ✔ (LLM+schéma) | ✘ (dépend de C) |
| Mémoire durable épistémique | ✔✔ | ✘ | ✔✔ (e7) | ✔ |
| Rejouabilité/explicabilité | ✔✔ | ✘ | ✔✔ | ✔✔ |
| Refus justifiés / anti-hallucination | ✔✔ | ✘ | ✔✔ (statuts+plafond) | ✔ |
| Généralisation/abstraction | ✘ (prédicats) | ~ | ~ + D | ✔ (structure) |
| Acquisition depuis textes | ✘ | ✔✔ | ✔ | ~ |
| Coût de développement | très élevé | faible | **modéré (réutilise e1–e7)** | modéré |
| Ressources (cible 16 Go) | négligeables | ✔ (4B Q4) | ✔ (4B + noyau ≈ 4–6 Go) | ✔ |
| Hors ligne total | ✔ | ✔ | ✔ | ✔ |
| Risque d'auto-illusion | faible | **élevé** | contrôlable (rôles séparés) | contrôlable |

## 8. Verrous fondamentaux (classés §7 du mandat)

| # | Verrou | Bloque | Difficulté | Coût | Priorité | Preuve |
|---|---|---|---|---|---|---|
| **V1** | **Interface langage naturel** (NL→représentation typée, robuste aux reformulations) | A, B, E, L, M | moyenne | 1 proto + banc | **1** | D1-E1 : 0/24 |
| **V2** | **Acquisition depuis textes** (extraction faits/règles → statut hypothèse → validation e5) | A, G | moyenne (après V1) | 1 proto | **2** | absent |
| **V3** | **Récupération à l'échelle** (index inversé stat. / embeddings+ANN ; décision D-0005 informée, reste humaine) | D, F à 10^5 | faible-moyenne | 1 proto | **3** | D1-E3 : 1,4 s @100k |
| **V4** | **Abstraction conceptuelle** (synonymie, analogie ; bibliothèque de règles génériques) | C, F, résolution de problèmes nouveaux | élevée | protos D | **4** | D1-E2 T2 |
| **V6** | **Évaluation indépendante** (bancs disjoints générés par processus séparé + auteur adversarial + évaluateur externe) | confiance de TOUT | faible (méthode) | 1 banc | **5** (transversal) | §1 audit |
| V5 | Simulation/prédiction d'actions | H, J | élevée | plus tard | 6 | — |
| V7 | Latence CPU (LLM 3–12 tok/s) | interaction temps réel | faible (design) | — | 7 | sources §5 |

**Les 10 questions du mandat §7 pour V1** (les autres au journal) : capacité manquante = lecture NL→fragments typés ; cause = architecture (pas de module) ; approches connues = LLM local + schéma JSON, parseurs grammaticaux français, transformers NLU légers ; approche nouvelle = contrat de schéma **avec contre-traduction vérifiée** (représentation→NL→représentation, égalité exigée) ; test minimal = 100 phrases françaises d'un domaine restreint → ≥80 % correctes ET 0 invention de fait ; coût = jours ; concluant si = le taux tient sur des reformulations adversariales ; risque de score artificiel = phrases trop proches du banc → banc écrit AVANT le proto ; abandon si = le LLM local 4B échoue → essayer 8B puis parseur symbolique dédié.

## 9. Hypothèses concurrentes pour les verrous prioritaires (ne pas choisir prématurément)

**V1 (front-end NL)** : H1 = LLM local 4B + schéma strict de fragments + validation par le noyau ; H2 = 8B si 4B insuffisant ; H3 = parseur symbolique dédié (grammaire contrôlée française) sans LLM ; H4 = hybride LLM→k candidats + re-ranking par la mémoire e7 (pertinence) et par contre-traduction. **Test discriminant D2** : même banc de 100 phrases × 4 hypothèses, métrique unique (exactitude de représentation + robustesse aux reformulations + refus corrects sur ambiguïtés).
**V2 (acquisition)** : H1 = extraction par LLM → entrées `hypothese` → expérience e5 automatique de validation ; H2 = extraction par patterns symboliques (cheap, précis, limité) ; H3 = combinaison (LLM propose, patterns filtrent). Test : lire un petit texte français d'un domaine inconnu ; questions de compréhension avant/après.
**V3 (échelle)** : H1 = index inversé TF-IDF pur Python (fonctionne dès maintenant dans le sandbox, sklearn présent) ; H2 = embeddings légers + ANN sur la cible (sqlite-vec/hnswlib) ; H3 = hybride BM25+dense (recommandé par la littérature mémoire [1](https://arxiv.org/html/2606.06448v1)). Test D3 : latence <50 ms à 100k + rappel@10 sur requêtes paraphrasées.
**V4 (abstraction)** : H1 = compression wake/sleep des règles résolues (DreamCoder adapté) ; H2 = analogie structurelle déclarée (mapping de structures, avec justification) ; H3 = LLM propose la généralisation, noyau vérifie par expériences. Test : D1-E2 T2 comme banc minimal (synonymes).

## 10. Coûts et contraintes matérielles réelles

- **Sandbox (ici)** : 2 vCPU, ~1 Go RAM, sans GPU, 20 Go disque → **aucun LLM ni modèle d'embeddings neuronal exécutable** ; sklearn/scipy/numpy disponibles ; les prototypes ici = noyau symbolique, index statistiques, contrats+mocks.
- **Cible (Windows 16 Go)** : 4B Q4 (2,5–3,4 Go) confortable avec marge pour le noyau Python + index ; 8B Q4 (~5 Go) possible ; CPU-only ~6–12 tok/s en 4B [4](https://webscraft.org/blog/ollama-na-8-gb-ram-yaki-modeli-pratsyuyut-u-2026?lang=en) ; GPU à identifier peut tout changer (Ollama/llama.cpp : 40+ tok/s en 4B sur GPU 8 Go) [5](https://quantized.fyi/models/best-llm-models-for-8gb-vram-in-2026-tested-ranked/) ; stockage 100–250 Go largement suffisant (modèle + index + mémoire e7 = <20 Go pour des années de travail).
- Design imposé : **appels LLM courts et structurés** (extraction/traduction), jamais de génération de raisonnement long par le LLM (le raisonnement reste dans le noyau, instantané et gratuit).

## 11. Première série d'expériences (D1 exécutée ; D2–D5 recommandées)

- **D1-E1 (fait)** : écart NL — 0/24 lecture moteur ; 20/24 avec extraction lexicale côté mémoire → verrou V1 isolé au front-end.
- **D1-E2 (fait)** : transfert domaine invisible — T1 ✔ après redémarrage réel ; T2 ✘ (synonymie) → plafond d'abstraction mesuré.
- **D1-E3 (fait)** : échelle — O(n) confirmé ; exigence d'index (informe D-0005, décision humaine conservée).
- **D2 (prochain, discriminant)** : banc 100 phrases françaises adversariales (écrites AVANT les prototypes, hors vocabulaire des bancs C12) × hypothèses H1–H4 de V1.
- **D3** : prototype index mémoire (TF-IDF pur Python maintenant ; embeddings sur la cible) → latence+rappel à 100k.
- **D4** : prototype acquisition (texte français → hypothèses e1 → validation e5) sur un domaine totalement neuf.
- **D5** : prototype bibliothèque (compression règles→génériques) sur le banc D1-E2 T2.
- **D6** : banc interactif type ARC-AGI-3 miniature (règles+but à découvrir), sans fuite d'attendus.

## 12. Stratégie optimale estimée

**VOIE C + D : « noyau épistémique symbolique conservé + LLM local comme organe linguistique-propositionneur contrôlé + apprentissage de bibliothèque ».**
Justification courte : (a) c'est le seul chemin qui réutilise l'acquis réellement démontré (mémoire épistémique, déduction contrôlée, refus, traçabilité) au lieu de le jeter ; (b) il suit le pattern validé dans la littérature (LLM-Modulo, CogRec, AlphaProof : le neurone propose, le symbolique certifie) [1](https://daicelabs.com/research/program-synthesis) [3](https://arxiv.org/html/2512.24113v1) [4](https://www.nature.com/articles/s41586-025-09833-y) ; (c) il est faisable sur la cible 16 Go ; (d) il rend chaque sortie LLM falsifiable (statut hypothèse → expérience → statut validé), ce qui transforme le principal risque (hallucination) en procédure mesurable. La machinerie e1/e5/e6 n'est PAS à reconstruire : elle devient la couche de confiance absente des systèmes LLM actuels.

## 13. Risques et incertitudes

1. **Qualité du front-end LLM 4B en français** : perturbations de formulation → décisions basculées [1](https://bytez.com/docs/arxiv/2610.33493/paper) ; mitigation : contre-traduction vérifiée + banc adversarial + repli 8B.
2. **Auto-illusion persistante** : tout banc co-conçu reste une démonstration interne ; l'évaluation extérieure (mandat §12) reste à obtenir — les fichiers de vérification seront préparés pour un évaluateur tiers.
3. **GPU cible inconnu** : plan CPU-first ; si GPU présent, gains de vitesse seulement.
4. **Benchmark commerciaux peu fiables** (benchmarks de mémoire partiellement faux [4](https://mnemoverse.com/docs/library/knowledge-graph-memory-for-agents)) → ne jamais importer un « SOTA » sans re-mesure locale.
5. **Sur-ingénierie documentaire** : le mandat demande la rigueur SANS bureaucratie → D2–D6 sont des protos courts, un journal léger, pas des cycles C01-style.
6. **Latence** : le noyau est instantané ; le LLM ajoute des secondes par phrase en CPU → acceptable hors ligne, à mesurer tôt (D2 mesurera le temps réel).

## 14. Plan de progression autonome (boucle continue, sans attendre de feuille de route)

- **D2** : banc NL indépendant + 4 prototypes V1 → sélection mesurée. *(prochaine session de travail)*
- **D3** : index mémoire à l'échelle (informe D-0005).
- **D4** : acquisition depuis un texte français réel.
- **D5** : bibliothèque d'abstractions (V4).
- **D6** : banc interactif sans attendus révélés.
- **D7** : intégration contrôlée du LLM réel sur la machine cible (runbook fourni ; le sandbox ne peut pas l'exécuter).
- **D8+** : boucle §9 du mandat (observer→comprendre→prototyper→mesurer→sélectionner→intégrer) sur la capacité la plus faible restante.
- À chaque étape : sauvegarde, espace séparé, tests de non-régression, échecs conservés, décisions humaines réservées intactes (v1.0.3, D3-R phase 1 restent suspendues à décision ; D-0005 reste en attente, informée mais non tranchée par cette recherche).

## 15. Prochaines actions techniques précises (immédiates)

1. Écrire `RECHERCHE_D/banc_nl/` : 100 phrases françaises (référence + 3 paraphrases adversariales chacune), attendus = représentations typées, écrits AVANT tout prototype.
2. Prototype H1 (contrat de schéma + mock déterministe + contre-traduction) exécutable dans le sandbox, mesurable en exactitude de schéma et refus d'ambiguïtés — le même contrat branchera le vrai modèle sur la cible.
3. Prototype D3 (index TF-IDF sur e7, pur Python) : latence + rappel@10 à 100k, sans toucher aux modules e1–e7 historiques (copie de travail dans RECHERCHE_D).
4. Runbook cible : installation Ollama/llama.cpp + Qwen3.5-4B/Phi-4-mini, contrat d'API local, script d'évaluation du front-end sur le banc NL — exécution possible dès la machine disponible.
5. Préparer le paquet d'évaluation externe (bancs + attendus + protocole) pour un évaluateur tiers (mandat §12).

---
*Conformité : aucune version historique modifiée ; recherche en espace séparé `RECHERCHE_D/` ; échecs réels consignés (0/24, T2, O(n)) ; sources citées et datées ; aucune capacité affirmée au-delà des mesures.*
