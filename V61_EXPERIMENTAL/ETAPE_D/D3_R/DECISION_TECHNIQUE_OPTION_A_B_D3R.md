# DÉCISION TECHNIQUE — OPTION A / OPTION B ET LA QUESTION « œ » (GO révision §B)

**Méthode** : faits vérifiés par sondes exécutées sur phrases NOUVELLES (le banc historique n'a pas été exécuté) + lecture du code. Aucun module modifié.

## 1. Question posée par le GO : que reçoit M14, et la normalisation œ→oe est-elle possible après tokenisation ?

### 1.1 M14 reçoit la phrase originale COMPLÈTE (vérifié)
```python
def analyser(self, texte, identifiant=None):
    res = self.m13.analyser(texte, identifiant or "M14-SRC")   # texte original passé à M13
    return self.construire(res, identifiant=identifiant)       # construction depuis la sortie M13
```
M14 a donc la chaîne source en main AU POINT D'ENTRÉE. **Mais** il ne la conserve pas : `metadonnees.texte_source = None` dans la REP (sonde) — lacune de traçabilité à corriger en D3-R (prérequis : logger `texte_source` et, le cas échéant, `texte_traité`).

### 1.2 Après tokenisation : l'information est PERDUE (démontré)
Sondes (tokeniseur M13, gelé) :
```
"Les sœurs gardent les œufs."  -> ['Les', 's', 'urs', 'gardent', 'les', 'ufs', '.']
"Le cœur de la sœur bat fort." -> ['Le', 'c', 'ur', 'de', 'la', 's', 'ur', 'bat', 'fort', '.']
"Un œuvre de charité — vraiment !" -> ['Un', 'uvre', 'de', 'charité', 'vraiment', '!']
```
Constat : « œ » (U+0153, hors classe `[A-Za-zÀ-ÿ…]`) est supprimé ; « sœurs » → `s`+`urs`, « cœur » → `c`+`ur` (ambigus et irrécupérables) ; **le tiret cadratin « — » est lui aussi perdu silencieusement** (hors classes lettres et ponctuation). La reconstruction depuis les tokens est impossible sans le texte source (quels fragments réassembler ?). **Réponse : la normalisation œ→oe APRÈS tokenisation n'est PAS possible.**

### 1.3 MAIS la PRÉVENTION avant l'appel M13 est possible (démontré, sans inventer une capacité)
Puisque M14 détient `texte`, il peut appliquer `texte_norm = texte.replace("œ","oe").replace("Œ","OE")` **AVANT** `m13.analyser` :
```
"Les soeurs gardent les oeufs." -> ['Les', 'soeurs', 'gardent', 'les', 'oeufs', '.']
categoriser("oeufs") -> nom_adjectif_probable_pluriel   ✓
```
C'est une **prévention déclarée** (H-03 v2), pas une récupération. Limites honnêtes :
1. elle ne répare PAS M13 (le tokenizer reste défectueux pour toute autre sortie/consommateur) ;
2. elle ne couvre pas les autres pertes (— –, ligatures ﬁ/ﬂ, ‹›) ;
3. elle fait analyser à M13 une chaîne ≠ source (traçabilité : la REP doit logger texte_source ET texte_traité ; règle déclarée) ;
4. l'équivalence sœur/soeur est Linguistiquement sûre pour la LECTURE, mais la REP reflétera « soeur » — l'honnêteté exige que le texte traité soit tracé.

## 2. Conséquence exacte sur les options

| Option | Défaut « œ » | Autres défauts tokenizer (—, ligatures) | Cause racine RC-03 corrigée ? |
|---|---|---|---|
| **A seule** (M14 uniquement) | **préventible** pour l'analyse M14 (H-03 v2) — mais non réparée dans M13 | non corrigés | **NON** — compensation seulement |
| **A + H-03 v2** | oui pour M14 (prévention + traçabilité) | partiellement (pré-normalisation étendue déclarée) | NON |
| **B ciblé** (révision tokenizer M13 : classe de caractères + classe ponctuation + `nom_propre_probable` + `puis` dans CONJ_COORD) | **oui, à la racine** | oui | **OUI** |
| **B complet** (révision morphologique M13) | oui | oui | oui + RC-01 à la source |

**Reconnaissance exigée par le GO** : l'information étant perdue après tokenisation, l'Option A SEULE ne peut pas corriger ce défaut au niveau de la perception ; elle ne le contourne que par prévention. La correction de la CAUSE exige une **décision distincte concernant M13** (Option B ciblée).

## 3. Décisions proposées au décideur (distinctes, ordonnables)

- **DA — Option A + H-03 v2** (recommandée pour la campagne) : M14 pré-normalise (œ/Œ + optionnellement — → rien? NON : — conservé comme ponctuation déclarée), REP logge `texte_source`/`texte_traité`, M13 intouché. Effet : corrige les fragments EVL-031 (`s`/`urs`) et la famille œ dans la chaîne M14 ; M13 reste gelé.
- **DB — Option B ciblée** (décision séparée, autorisation propre) : révision bornée du tokenizer M13 (4 changements : classe œ/Œ ; classe ponctuation — – ; catégorie `nom_propre_probable` ; `puis` → CONJ_COORD), re-gel M13, re-tests 65/65 avec ajustements JUSTIFIÉS (les tests M13 ne changent pas d'attendus : les 65 ne dépendent pas de ces cas — à vérifier lors de la campagne), empreintes nouvelles. Effet : corrige RC-03 et RC-05 côté perception, bénéficie à toutes les chaînes futures (D4+).
- Recommandation : **DA immédiatement** dans la campagne D3-R ; **DB en décision séparée** si le décideur juge la fidélité M13 nécessaire (recommandé avant D4, où la coréférence inter-phrases rendra la perception M13 plus critique).

## 4. Impact prévisible (aucun code exécuté pour cette projection)

| Défaut D3 | DA | DB ciblé |
|---|---|---|
| EVL-031 fragments `s`/`urs` (entités fantômes) | corrigé (prévention) | corrigé à la racine |
| EVL-127 fragment `s` (ma sœur) | corrigé | corrigé |
| EVL-128 noms propres consommés (`po`, `saint-lou`) | partiellement (garde majuscule M14) | partiellement (catégorie nom_propre) — le reste est du ressort des gardes M14 (H-02 v2) |
| EVL-007/062 verbe fantôme `pu` | partiellement (garde connecteur M14) | corrigé côté perception |
| tiret cadratin perdu | corrigé si pré-normalisation étendue déclarée | corrigé |
