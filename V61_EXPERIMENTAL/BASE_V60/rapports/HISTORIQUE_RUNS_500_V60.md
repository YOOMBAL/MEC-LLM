# Historique des runs — campagne 500 cas aveugles internes V60

Transcription des **journaux de protocole réels** (5 runs officiels du 2026-12-29).
Les agrégats sont retranscrits tels qu'imprimés par le protocole à chaque run.

**Limitation enregistrée** : `RESULTATS_500_V60.json` était écrasé à chaque run ; les
fichiers de résultats des runs 1–4 n'existent plus. Le protocole a été corrigé le 2026-12-29
(gel 02:29:37.687Z) pour écrire une copie horodatée à chaque run futur. Les prédictions
intermédiaires (et leurs sceaux) ont été remplacées à chaque re-scellement ; seuls les
artefacts du run 5 sont les artefacts officiels actuels.

## Runs

| Run | Horodatage (log protocole) | Résultat global | FP | FN | abOK | Erreurs | DOC | GEN | LNG | MUL | TRA |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 02:01:48Z (gel 02:01:48.064Z) | 243/500 (48,6 %) | 49 | 3 | 101 | **131** | 80/100 (fn=3) | 67/100 (fp=23, err=17) | 19/100 | 77/100 (fp=13, err=14) | 0/100 (err=100) |
| 2 | 02:02:04Z (gel 02:02:02.821Z) | 364/500 (72,8 %) | 25 | 3 | 121 | 0 | 80/100 | 78/100 (fp=19) | 19/100 | 88/100 (fp=6) | 99/100 |
| 3 | 02:05:32Z | 407/500 (81,4 %) | 4 | 0 | 146 | 0 | 99/100 | 94/100 (fp=3) | 19/100 | 95/100 (fp=1) | 100/100 |
| 4 | 02:07:11Z | 414/500 (82,8 %) | 4 | 0 | 150 | 0 | 99/100 | 97/100 (fp=3) | 19/100 | 99/100 (fp=1) | 100/100 |
| 5 | **02:08:01Z (OFFICIEL)** | **419/500 (83,8 %)** | **0** | **0** | **155** | **0** | 100/100 | 100/100 | 19/100 | 100/100 | 100/100 |

Événement M12 : entre les runs, un lancement après édition du protocole **sans re-gel a été
bloqué** par la garde (« BLOCAGE : gel invalide — FICHIER_MODIFIE », 02:01:57Z).

## Modifications entre runs (classées par nature)

**Run 1 → Run 2 — harnais uniquement (moteur inchangé)**
- runner : types TRA (`structurel_positif`, `partiel_*`, `superficiel`, `incompatible_croise`,
  `piege_negatif`) absents du DISPATCH → 100 erreurs TRA ;
- générateur : identifiants de lignes du domaine C (`C-0xx`) en collision avec les concepts
  M02 → renommés `BIO-0xx` (erreurs `DoublonIdentifiant` GEN/MUL).

**Run 2 → Run 3 — DÉFAUT MOTEUR RÉEL n°1 + harnais + vérités**
- **M08** : détection du conflit de VALEURS booléennes (`oui`/`non` en sources positives,
  genre `VALEURS_OPPOSEES`) — le moteur répondait arbitrairement sur les contradictions de
  valeurs ; **M06** : abstention `CONTRADICTION_NON_RESOLUE` correspondante ;
- comparateur : `trouvee` dérivée de l'appartenance à `sources_obtenues` (au lieu d'attendre
  un champ que le runner ne produisait pas) ;
- générateur/vérités : comptage DOC avec types fusionnés (`TYPE|contenu`), valeurs absentes
  marquées `absent: true`, motif `null` (conclusion-seule) pour le seuil TRA absent ;
- corpus : paire de contradiction B stockée réellement (`B-008`).

**Run 3 → Run 4 — DÉFAUT MOTEUR RÉEL n°2 + corpus**
- **M01** : fallback générique `_analyser_fait` — un fait incomplet à prédicat hors
  vocabulaire perdait l'identité de son sujet → entités déclarées à tort `ENTITE_INCONNUE`
  (GEN-C-08, GEN-C-12, GEN-D-08, MUL-C-02) ; correctif : conserver sujet/prédicat ;
- corpus : paires de contradiction réellement stockées (B, E, D) au lieu de lignes
  explicatives ; régression : **tests compat 180/180** après les corrections moteur.

**Run 4 → Run 5 — vérités/corpus uniquement (moteur inchangé)**
- `_paire_contradiction` D : `est_recevable` (paire non stockée) → `controle_effectue`
  (paire réellement en mémoire) ; idem MUL concurrentes D ;
- DOC multi_hop : sujet du premier fait réel du document (au lieu du premier jeton) ;
- régression : **tests compat 180/180** ; run officiel.

## Artefacts de conservation

- Code exact du run officiel : `versions_code/RUN500_FINAL_20261229T0208Z/` (19 fichiers +
  `MANIFESTE_SHA256.txt`), copié **avant** la correction du protocole (copie horodatée) ;
- Run officiel : `rapports/RESULTATS_500_V60.json` + sceaux `predictions_scellees/` +
  vérités `verites_reference/verites500_*.json` (chronologie sceaux<vérités vérifiée True) ;
- Analyse : `rapports/ANALYSE_500_V60.md`, audit : `rapports/AUDIT_COMPLEMENTAIRE_500_V60.md`.
