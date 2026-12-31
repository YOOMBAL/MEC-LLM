# -*- coding: utf-8 -*-
"""EXEMPLE CONCRET — une semaine avec MEC-LLM (e1–e7) dans une pépinière.

Scénario réel exécuté de bout en bout : un maraîcher note ce qu'il observe,
pose des questions, teste, corrige, décide — et le système mémorise TOUT
avec sources, dates, statuts et raisons, sans jamais trancher à sa place.

Données purement synthétiques (démo) — répertoire temporaire, rien d'réel
n'est modifié. Qualification : NON INDEPENDANTE — ÉVALUATION INTERNE.
"""
import os, shutil, tempfile, time, hashlib
from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue

L = 74


def jour(titre):
    print("\n" + "—" * L)
    print("  " + titre)
    print("—" * L)


def dit(texte):
    print("  " + texte)


tmp = tempfile.mkdtemp(prefix="exemple_pepiniere_")
try:
    m = MemoireConnaissances()
    r = MemoireRelations(m)
    dec = RegistreDecisions(m)
    ml = MemoireLongue(m, r, decisions=dec)

    # ================================================================ JOUR 1
    jour("JOUR 1 — le maraîcher enregistre ce qu'il observe (chaque note = source)")
    o1 = m.ajouter("fait", {"parcelle": "A", "constat": "feuilles jaunissantes "
                    "sur 12 plants de tomate", "date_releve": "jour-1"},
                   "carnet-maraicher", 0.9)
    o2 = m.ajouter("fait", {"parcelle": "A", "constat": "sol sec sur 5 cm, "
                    "arrosage espacé cette semaine", "date_releve": "jour-1"},
                   "carnet-maraicher", 0.9)
    o3 = m.ajouter("fait", {"enonce": "le voisin dit : « chez lui le fumier a "
                            "corrigé le même jaunissement »"}, "voisin", 0.4)
    h_eau = m.ajouter("fait", {"enonce": "le jaunissement vient du manque d'eau"},
                      "carnet-maraicher", 0.5)
    h_nema = m.ajouter("fait", {"enonce": "le jaunissement vient de nématodes"},
                       "carnet-maraicher", 0.3)
    r.ajouter("ASSOCIATION", o1, h_eau, [{"description": "observation → explication "
                                          "candidat", "source": "carnet-maraicher",
                                          "confiance": 0.5}])
    r.ajouter("ASSOCIATION", o1, h_nema, [{"description": "observation → explication "
                                           "candidat", "source": "carnet-maraicher",
                                           "confiance": 0.3}])
    ids_obs = [o1, o2, o3]
    dit("observations notées : %d | hypothèses candidates : %d (statut « hypothese », "
        "aucune validée)" % (3, 2))
    time.sleep(1.1)

    # ================================================================ JOUR 2
    jour("JOUR 2 — il pose des questions ; le système répond AVEC SES RAISONS")
    rep = ml.reponse(termes=["jaunissement"])
    dit("question : « que sait-on sur le jaunissement ? » (%d résultats, chacun "
        "avec ses raisons)" % rep["nb"])
    for x in rep["resultats"][:4]:
        dit("  • [%s | %s] %s" % (x["statut"], x["source"],
                                  str(x["contenu"].get("enonce",
                                      x["contenu"].get("constat", "")))[:58]))
        dit("    raisons : %s | pertinence %.2f" % ("; ".join(x["raisons"])[:55],
                                                    x["pertinence"]))
    dit("  → le système PRÉSENTE les candidats et leurs statuts ; il ne dit PAS "
        "lequel est vrai")
    rep2 = ml.reponse(termes=["traitement-nematode-efficace"])
    dit("question hors mémoire : « quel nématicide acheter ? » → "
        "informations_suffisantes = %s (%s…)" % (rep2["informations_suffisantes"],
                                                 rep2.get("message", "")[:45]))
    time.sleep(1.1)

    # ================================================================ JOUR 3
    jour("JOUR 3 — expérience contrôlée : arroser 5 plants, ne pas arroser 5 autres")
    exp = m.ajouter("experience",
                    {"protocole": "5 plants arrosés chaque jour / 5 témoins non "
                     "arrosés", "duree": "5 jours", "resultat": "groupe arrosé : "
                     "feuilles récupérées sur 4/5 ; témoins : aggravation 5/5",
                     "parcelle": "A"}, "carnet-maraicher", 0.9)
    for eid in ids_obs + [h_eau, h_nema]:
        r.ajouter("DEPENDANCE", eid, exp,
                  [{"description": "séquence expérimentale du jour 3",
                    "source": "carnet-maraicher", "confiance": 0.9}])
    dit("expérience E enregistrée, reliée aux observations et hypothèses (%d liens)"
        % 5)

    # ================================================================ JOUR 4
    jour("JOUR 4 — l'expérience CONFIRME une hypothèse (acte explicite, tracé) et "
         "l'autre reste hypothèse")
    m.reviser(h_eau, statut="validee",
              motif="confirmée par l'expérience du jour 3 (4/5 vs 5/5 aggravation)",
              source="carnet-maraicher")
    dit("H1 « manque d'eau » → statut %s (motif + source inscrits dans l'historique)"
        % m.consulter(h_eau)["statut"])
    dit("H2 « nématodes » → statut %s (rien ne la confirme ; elle n'est PAS "
        "supprimée)" % m.consulter(h_nema)["statut"])
    dit("NB : 3 répétitions de la même note n'auraient RIEN changé — le statut ne "
        "bouge que par un acte motivé")

    # contradiction réelle : le voisin affirme « fumier → cause », l'expérience
    # du jour 3 le conteste ; les deux relations coexistent, consignées et liées
    assoc_v = r.ajouter("ASSOCIATION", o3, h_eau,
                        [{"description": "chez le voisin, le fumier a corrigé le "
                          "même jaunissement", "source": "voisin", "confiance": 0.4}])
    neg = r.ajouter("NEGATION_ASSOCIATION", o3, h_eau,
                    [{"description": "l'expérience du jour 3 montre que la cause est "
                      "le manque d'eau, pas l'absence de fumier",
                      "source": "carnet-maraicher", "confiance": 0.9}], forcer=True)
    dit("l'affirmation du voisin (%s) est CONTREDITE par l'expérience (%s) → "
        "contradiction consignée %s, les DEUX coexistent (aucun effacement)"
        % (assoc_v, neg, r.consulter(neg)["contradictions"]))
    time.sleep(1.1)

    # ================================================================ JOUR 5
    jour("JOUR 5 — décision technique justifiée par des preuves (fichiers réels)")
    chemin = os.path.join(tmp, "resultats_experience.txt")
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("jour-3 : 4/5 arrosés récupérés, 5/5 témoins aggravés\n")
    empreinte = hashlib.sha256(open(chemin, "rb").read()).hexdigest()
    d = dec.enregistrer_decision(
        description="installer un goutte-à-goutte sur la parcelle A",
        composant="parcelle-A", type_decision="technique",
        motif="cause dominante identifiée : manque d'eau (expérience jour-3)",
        empreintes_fichiers={chemin: empreinte}, source="maraicher",
        statut="appliquee", cycle="SAISON-1",
        contexte="pépinière, parcelle A, 12 plants affectés",
        probleme="jaunissement des feuilles sur 12 plants de tomate",
        options=["goutte-à-goutte", "fumier (voisin)", "traitement nématodes"],
        option_retenue="goutte-à-goutte",
        preuves=[exp],
        hypotheses_utilisees=["l'eau est la cause dominante du jaunissement"])
    dit("décision %s (%s) — preuve : fichier réel empreinte %s…"
        % (d, dec.consulter(d)["statut"], empreinte[:12]))

    # ================================================================ JOUR 6
    jour("JOUR 6 — fermeture… puis reprise : la mémoire est retrouvée à l'identique")
    dossier = os.path.join(tmp, "reprise")
    os.mkdir(dossier)
    chemins = {k: os.path.join(dossier, k + ".json")
               for k in ("memoire", "relations", "decisions", "memoire_longue")}
    m.exporter(chemins["memoire"])
    r.exporter(chemins["relations"])
    dec.exporter(chemins["decisions"])
    ml.exporter(chemins["memoire_longue"])
    nb_avant, dec_avant = m.nb(), dec.en_attente_decideur()
    del m, r, dec, ml
    m = MemoireConnaissances.charger(chemins["memoire"])
    r = MemoireRelations.charger(chemins["relations"], m)
    dec = RegistreDecisions.charger(chemins["decisions"], m)
    ml = MemoireLongue.charger(chemins["memoire_longue"], m, r, decisions=dec)
    dit("après redémarrage : %d entrées (avant %d) | décision %s → %s"
        % (m.nb(), nb_avant, d, dec.consulter(d)["statut"]))

    # ================================================================ JOUR 7
    jour("JOUR 7 — « que savions-vous AVANT l'expérience ? » — replay à la date du jour 2")
    horo_j2 = m.consulter(h_eau)["historique"][0]["horodatage"]  # création
    etat = ml.etat_a_date(h_eau, horo_j2)
    dit("statut de H1 reconstruit à la date du jour 2 : %s (contenu : « %s »)"
        % (etat["statut"], etat["contenu"]["enonce"][:44]))
    dit("→ l'ancien n'est pas « faux » : il avait sa période de validité, "
        "l'évolution complète reste consultable")

    # ================================================================ BILAN
    jour("BILAN — ce que MEC-LLM vient de faire, concrètement")
    for ligne in [
        "1. mémorisé chaque observation AVEC sa source et sa confiance",
        "2. répondu aux questions avec raisons + pertinence (pertinence ≠ vérité)",
        "3. refusé de répondre hors mémoire (« informations insuffisantes »)",
        "4. relié expérience → observations → hypothèses (relations dans les 2 sens)",
        "5. changé le statut d'UNE hypothèse par acte motivé — pas par répétition",
        "6. consigné une contradiction et laissé coexister les deux côtés",
        "7. enregistré une décision avec preuve à empreinte (fichier réel)",
        "8. survécu au redémarrage : tout retrouvé à l'identique",
        "9. rejoué le passé : ce qu'on savait à n'importe quelle date",
        "10. laissé la décision finale au humain (aucune auto-approbation)",
    ]:
        dit(ligne)
    print()
    dit("ce qu'il N'A PAS fait : comprendre la botanique, savoir que le fumier")
    dit("est utile, choisir tout seul — il a tenu la mémoire disciplinée et")
    dit("rendu chaque réponse expliquable. Qualification : NON INDEPENDANTE —")
    dit("ÉVALUATION INTERNE. (répertoire temporaire supprimé à la fin)")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
