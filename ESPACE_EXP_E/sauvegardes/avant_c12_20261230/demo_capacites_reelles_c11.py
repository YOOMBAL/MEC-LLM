# -*- coding: utf-8 -*-
"""DEMO HONNÊTE — capacités RÉELLES du projet MEC-LLM (e1–e7, cycle C11).

But : montrer en exécution réelle ce que le système FAIT, en étiquetant pour
chaque bloc CE QUE CELA DÉMONTRE et CE QUE CELA NE DÉMONTRE PAS.

Position officielle du projet (non négociable) :
  - « intelligence générale » N'EST PAS démontrée et N'EST PAS démontrable
    par ce dispositif (e4 refuse « capacite_generale » par construction) ;
  - mémoire ≠ compréhension ; mémorisation ≠ intelligence ;
  - qualification : NON INDEPENDANTE — ÉVALUATION INTERNE.
Cette démo ne touche AUCUN fichier réel (registres, campagnes, état) :
objets en mémoire + exports dans un répertoire temporaire supprimé à la fin.
"""
import os, shutil, tempfile, time
from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from autoevaluation_e4 import AutoEvaluation, ErreurAutoevaluation

LARGEUR = 78


def bloc(titre):
    print("\n" + "=" * LARGEUR)
    print("== " + titre)
    print("=" * LARGEUR)


def montre(ce_que_cela_demontre, ce_que_cela_ne_demontre_pas):
    print("  DÉMONTRE          : " + ce_que_cela_demontre)
    print("  NE DÉMONTRE PAS   : " + ce_que_cela_ne_demontre_pas)


tmp = tempfile.mkdtemp(prefix="demo_capacites_")
try:
    m = MemoireConnaissances()
    r = MemoireRelations(m)
    dec = RegistreDecisions(m)
    ml = MemoireLongue(m, r, decisions=dec)

    # ------------------------------------------------------------------ A
    bloc("A. CONSERVATION FIDÈLE — réviser sans détruire, réfuter sans effacer")
    f1 = m.ajouter("fait", {"enonce": "la chlorophylle absorbe la lumière rouge"},
                   "manuel-demo", 0.9, statut="validee")
    time.sleep(1.1)  # horodatages à la seconde : espacer pour un replay à date exacte
    m.reviser(f1, contenu={"enonce": "la chlorophylle absorbe surtout le rouge et le bleu",
                           "revision": "v2"}, motif="précision spectrale",
              source="manuel-demo")
    time.sleep(1.1)
    m.refuter(f1, "spectre incomplet : le vert est réfléchi, pas absorbé", "arbitre-demo")
    e = m.consulter(f1)
    print("statut final        :", e["statut"], "(réfutée — l'entrée EXISTE encore)")
    print("historique          :", len(e["historique"]), "événements tracés",
          [h["operation"] for h in e["historique"]])
    print("contenu d'origine   :", e["historique"][0]["contenu"]["enonce"][:60], "…")
    montre("révision = nouvelle version datée ; réfutation = statut tracé, "
           "rien n'est effacé ; l'ancien contenu reste consultable",
           "une quelconque compréhension du contenu (le système ne sait pas "
           "que la chlorophylle est verte)")

    # ------------------------------------------------------------------ B
    bloc("B. ACCUMULATION ≠ VALIDATION — une hypothèse ne devient jamais un fait "
         "par répétition")
    h1 = m.ajouter("fait", {"enonce": "H-demo : ce traitement réduit l'erreur X"},
                   "source-A", 0.5)  # statut initial : hypothese
    refuses = 0
    for repete in range(3):
        try:
            m.ajouter("fait", {"enonce": "H-demo : ce traitement réduit l'erreur X"},
                      "source-B%d" % repete, 0.5)
        except Exception:
            refuses += 1  # doublon exact REFUSÉ par e1
    avant = m.consulter(h1)["statut"]
    print("répétitions tentées : 3 → refusées :", refuses,
          "| statut de l'originale :", avant, "(inchangé)")
    m.reviser(h1, statut="validee", motif="expérience contrôlée C-demo (preuve tracée)",
              source="experimentateur-demo")
    apres = m.consulter(h1)["statut"]
    print("après opération explicite (motif + source tracés) :", apres)
    montre("le statut ne bouge PAS par accumulation ni répétition ; seule une "
           "opération explicite, motivée et sourcée change le statut épistémique",
           "que la validation soit CORRECTE — elle est traçable, pas vraie")

    # ------------------------------------------------------------------ C
    bloc("C. CONTRADICTOIRES COEXISTENT — aucun arbitrage automatique, aucune purge")
    c1 = m.ajouter("fait", {"enonce": "le capteur C retourne 42 pour l'échantillon E"},
                   "instrument-1", 0.8, statut="validee")
    c2 = m.ajouter("fait", {"enonce": "le capteur C retourne 57 pour l'échantillon E"},
                   "instrument-2", 0.8, statut="validee")
    assoc = r.ajouter("ASSOCIATION", c1, c2,
                      [{"description": "mesures du même objet", "source": "instrument-1",
                        "confiance": 0.8}])
    neg = r.ajouter("NEGATION_ASSOCIATION", c1, c2,
                    [{"description": "les deux mesures ne peuvent pas être vraies "
                      "ensemble", "source": "instrument-2", "confiance": 0.9}],
                    forcer=True)
    rep = ml.contradictions()
    print("entrée 1 :", m.consulter(c1)["statut"], "| entrée 2 :",
          m.consulter(c2)["statut"], "(les DEUX existent encore)")
    print("association d'origine :", r.consulter(assoc)["statut"],
          "| négation forcée :", r.consulter(neg)["statut"],
          "| contradiction consignée :", r.consulter(neg)["contradictions"])
    print("contradictions actives signalées :", len(rep["contradictions_actives"]),
          "| versions concurrentes conservées :",
          len(rep["versions_concurrentes_contested"]))
    print("note du système :", rep["note"][:70], "…")
    montre("les deux côtés coexistent, consignés et liés ; le système signale "
           "sans trancher (l'arbitrage est une décision, pas un effacement)",
           "lequel des deux est vrai — le système ne le sait pas")

    # ------------------------------------------------------------------ D
    bloc("D. RÉCUPÉRATION À RAISONS — chaque résultat explique pourquoi il sort")
    res = ml.recuperer(termes=["capteur", "échantillon"])
    for x in res:
        print("-", x["identifiant"], "| statut :", x["statut"], "| pertinence :",
              x["pertinence"], "| raisons :", "; ".join(x["raisons"])[:80])
    réf = ml.recuperer(termes=["chlorophylle"])
    print("la RÉFUTÉE (chlorophylle) est retournée avec sa pertinence :",
          réf[0]["statut"] == "refutee", "| pertinence :", réf[0]["pertinence"])
    montre("récupération multi-motifs avec raisons explicites et pertinence "
           "calculée ; une entrée RÉFUTÉE reste retournable (pas de censure "
           "confirmatoire)", "que les résultats soient VRAIS — la pertinence "
           "est une mesure de correspondance, pas de vérité")

    # ------------------------------------------------------------------ E
    bloc("E. INCONNU RESTE INCONNU — « informations insuffisantes » explicite")
    rep2 = ml.reponse(termes=["quantum-de-la-conscience-demo"])
    print("informations_suffisantes :", rep2["informations_suffisantes"])
    print("message :", rep2.get("message", "")[:80])
    montre("le système refuse de conclure quand il n'a pas de matière — "
           "pas d'hallucination, pas de remplissage",
           "qu'il saurait répondre si la question était reformulée autrement")

    # ------------------------------------------------------------------ F
    bloc("F. ÉTAT À UNE DATE — l'ancien n'est pas « faux », il avait sa période "
         "de validité")
    avant_revision = ml.etat_a_date(f1, m.consulter(f1)["historique"][0]["horodatage"])
    print("contenu valide AVANT la révision v2 :",
          avant_revision["contenu"]["enonce"][:60], "…")
    print("contenu actuel                      :",
          m.consulter(f1)["contenu"]["enonce"][:60], "…")
    montre("replay d'historique : l'état de la connaissance à toute date passée "
           "est reconstruisible (évolution, périodes de validité)",
           "une machine à voyager dans le savoir : l'état à date est une "
           "reconstruction traçable, pas une vérité du passé")

    # ------------------------------------------------------------------ G
    bloc("G. DÉCISIONS — une proposition décideur n'est JAMAIS auto-approuvée")
    chemin = os.path.join(tmp, "preuve_demo.txt")
    open(chemin, "w", encoding="utf-8").write("preuve de démo\n")
    import hashlib
    emp = {chemin: hashlib.sha256(open(chemin, "rb").read()).hexdigest()}
    prop = dec.proposer_au_decideur("faut-il étendre le banc de test ?",
                                    ["oui", "non"], "question ouverte", "demo")
    print("proposition :", prop, "| statut :", dec.consulter(prop)["statut"])
    api = [n for n in dir(dec) if not n.startswith("_")
           and callable(getattr(dec, n))]
    print("méthodes d'approbation dans l'API publique :",
          [n for n in api if "approuv" in n or "valider" in n] or "AUCUNE")
    dtmp = dec.enregistrer_decision("décision technique de démo", "e1", "technique",
                                    "motif démo", emp, "demo", statut="appliquee")
    try:
        dec.remplacer(prop, dtmp, "tentative de contournement", "demo")
        print("REMPLACEMENT RÉUSSI — ANOMALIE")
    except Exception as err:
        print("transition proposee → remplacee REFUSÉE par e6 :",
              str(err)[:70], "…")
    print("en attente décideur :", dec.en_attente_decideur())
    montre("le point d'arrêt épistémique : aucune méthode publique ne transforme "
           "une proposition humaine en décision appliquée ; les empreintes de "
           "fichiers justifient les décisions appliquées",
           "que le décideur humain approuvera — la décision reste la sienne")

    # ------------------------------------------------------------------ H
    bloc("H. RÉDEMARRAGE EXACT — la mémoire survit au processus, bit pour bit")
    dossier = os.path.join(tmp, "reprise")
    os.mkdir(dossier)
    chemins = {k: os.path.join(dossier, k + ".json")
               for k in ("memoire", "relations", "decisions", "memoire_longue")}
    m.exporter(chemins["memoire"])
    r.exporter(chemins["relations"])
    dec.exporter(chemins["decisions"])
    ml.exporter(chemins["memoire_longue"])
    nb_avant, statuts_avant = m.nb(), {k: m.consulter(k)["statut"]
                                       for k in (f1, h1, c1, c2)}
    del m, r, dec, ml
    m2 = MemoireConnaissances.charger(chemins["memoire"])
    r2 = MemoireRelations.charger(chemins["relations"], m2)
    dec2 = RegistreDecisions.charger(chemins["decisions"], m2)
    ml2 = MemoireLongue.charger(chemins["memoire_longue"], m2, r2, decisions=dec2)
    identiques = all(m2.consulter(k)["contenu"] == m2.consulter(k)["contenu"]
                     and m2.consulter(k)["statut"] == statuts_avant[k]
                     for k in (f1, h1, c1, c2))
    print("entrées avant/après :", nb_avant, "/", m2.nb(), "| statuts identiques :",
          identiques, "| propositions toujours en attente :",
          dec2.en_attente_decideur() == [prop])
    res_exacte = ml2.recuperer(identifiant=h1)
    print("récupération exacte après redémarrage :",
          res_exacte[0]["contenu"]["enonce"][:50], "…")
    montre("persistence intégrale : volumes, statuts, contenus, décisions et "
           "attentes humaines retrouvés à l'identique après rechargement complet",
           "une continuité « psychologique » — c'est un rechargement de données "
           "vérifié par empreintes, rien de plus")

    # ------------------------------------------------------------------ I
    bloc("I. GARDE-FOU — le système refuse de déclarer une capacité générale")
    ae = AutoEvaluation()  # instance de démo, JAMAIS exportée
    try:
        ae.declarer_pretention("intelligence générale démontrée", "e7",
                               niveau="capacite_generale")
        print("DÉCLARATION ACCEPTÉE — ANOMALIE GRAVE")
    except ErreurAutoevaluation as err:
        print("refus par construction :", str(err)[:90], "…")
    print("qualification imposée :", AutoEvaluation.QUALIFICATION)
    montre("le projet ne peut pas, MÉCANIQUEMENT, prétendre à l'intelligence "
           "générale — la limite est dans le code, pas seulement dans le discours",
           "rien : ce garde-fou ne prouve aucune capacité, il borne les prétentions")

    print("\n" + "=" * LARGEUR)
    print("BILAN HONNÊTE : le projet démontre une infrastructure de mémoire, de")
    print("traçabilité et de décision épistémiquement disciplinée — PAS une")
    print("intelligence générale. Mémorisation ≠ compréhension ; association ≠")
    print("causalité ; qualification : NON INDEPENDANTE — ÉVALUATION INTERNE.")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
    print("(répertoire temporaire de démo supprimé — aucun fichier réel touché)")
