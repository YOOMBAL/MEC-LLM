# -*- coding: utf-8 -*-
"""
MEC-LLM — ESPACE EXPÉRIMENTAL E · campagne C11 : MÉMOIRE LONGUE À VOLUME RÉEL
=============================================================================
Génère des jeux DEV et VAL distincts (graines différentes, domaines nommés
différemment) et conduit la campagne §8 du mandat C11 sur les composants RÉELS :
1000 connaissances (e1), 500 relations (e2), 100 expériences (e1 épisodique),
100 décisions (e6), 300+ recherches (e7), 5 sessions de fermeture/reprise.
Le jeu VAL n'est JAMAIS utilisé pour adapter le moteur (règle absolue) :
mêmes assertions, données différentes.
"""
import hashlib, json, os, random, shutil, tempfile, time

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue


def generer_et_conduire(seed, nom_jeu, dossier_travail, volumes=None):
    """Conduit une campagne complète sur un espace NEUF. Retourne les résultats
    réels (comptages logiques, sans horodatages)."""
    volumes = volumes or {}
    N_KN = volumes.get("connaissances", 1000)
    N_REL = volumes.get("relations", 500)
    N_EXP = volumes.get("experiences", 100)
    N_DEC = volumes.get("decisions", 100)
    N_RECH = volumes.get("recherches", 300)
    alea = random.Random(seed)
    racine = os.path.join(dossier_travail, nom_jeu)
    os.makedirs(racine, exist_ok=True)

    m = MemoireConnaissances()
    r = MemoireRelations(m)
    dec = RegistreDecisions(m)
    ml = MemoireLongue(m, r, decisions=dec)
    sources = ["%s-src-%02d" % (nom_jeu, i) for i in range(12)]
    ids = {"identite": [], "definition": [], "fait": [], "regle": [],
           "methode": [], "experience": [], "erreur": [], "decision": []}

    # ---------- A/B/D : 1000 connaissances ----------
    t0 = time.time()
    plan = ([("identite", 120), ("definition", 200), ("fait", 280), ("regle", 100),
             ("methode", 80), ("experience", 100), ("erreur", 40), ("decision", 50), ("source", 30)])
    compteur = 0
    for type_entree, nombre in plan:
        for i in range(nombre):
            compteur += 1
            source = alea.choice(sources)
            confiance = round(alea.uniform(0.35, 0.95), 3)
            if compteur % 13 == 0:  # provenance incertaine déclarée
                source = "source-incertaine-%s-%03d" % (nom_jeu, compteur)
                confiance = round(alea.uniform(0.15, 0.35), 3)
            statut = alea.choices(["hypothese", "validee", "contested"],
                                  weights=[45, 35, 20])[0]
            contenu = {"concept": "%s-notion-%04d" % (nom_jeu, i),
                       "description": "%s notion %d %s avec propriete %d"
                                      % (nom_jeu, i, type_entree, alea.randint(1, 99)),
                       "jeu": nom_jeu}
            if type_entree == "identite":
                eid = ml.enregistrer_identite("%s-notion-%04d" % (nom_jeu, i),
                                              {"nom": "%s-notion-%04d" % (nom_jeu, i),
                                               "description": contenu["description"],
                                               "jeu": nom_jeu},
                                              source, confiance,
                                              categorie="concept", statut=statut)
            elif type_entree == "experience":
                contenu["mesure"] = "resultat %d" % alea.randint(1, 50)
                contenu["protocole"] = "%s-proto-%03d" % (nom_jeu, i)
                eid = m.ajouter("experience", contenu, source, confiance, statut=statut)
            else:
                eid = m.ajouter(type_entree, contenu, source, confiance, statut=statut)
            if type_entree in ids:
                ids[type_entree].append(eid)
    assert m.nb() == N_KN, "volume connaissances : %d ≠ %d" % (m.nb(), N_KN)

    # doublons sémantiques : 25 quasi-doublons (espaces/variantes légères)
    for i in range(25):
        modele = m.consulter(ids["definition"][i])["contenu"]
        m.ajouter("definition", {k: (v + " " if k == "description" else v)
                                 for k, v in modele.items()},
                  "src-doublon-%s-%02d" % (nom_jeu, i), 0.5)
    # révisions : 150 entrées (contenu v2 tracé)
    cibles_revision = alea.sample(ids["fait"] + ids["definition"], 150)
    for k, eid in enumerate(cibles_revision):
        contenu = m.consulter(eid)["contenu"]
        contenu["revision"] = "v2-%d" % k
        m.reviser(eid, contenu=contenu, motif="campagne révision %d" % k,
                  source="revision-%s" % nom_jeu)
    # réfutations : 60 entrées (conservées, jamais supprimées)
    for eid in alea.sample(ids["hypothese"] if False else ids["fait"], 60):
        m.refuter(eid, "campagne réfutation %s" % nom_jeu, "arbitre-%s" % nom_jeu)
    duree_kn = time.time() - t0

    # ---------- C : 500 relations (types déclarés e2/e7) ----------
    t1 = time.time()
    pool = ids["fait"] + ids["definition"] + ids["regle"]
    comptes_types = {"ASSOCIATION": 200, "DEPENDANCE": 120, "CAUSALITE": 60,
                     "HIERARCHIE": 60, "EQUIVALENCE": 30}
    preuve = lambda i, s: {"description": "preuve %d de la campagne" % i,
                           "source": s, "confiance": round(alea.uniform(0.5, 0.95), 3)}
    i_rel = 0
    for type_rel, nombre in comptes_types.items():
        for _ in range(nombre):
            i_rel += 1
            a, b = alea.sample(pool, 2)
            if a == b:
                b = pool[(pool.index(a) + 1) % len(pool)]
            try:
                if type_rel == "CAUSALITE":
                    r.ajouter(type_rel, a, b, [preuve(i_rel, alea.choice(sources)),
                                               preuve(i_rel, alea.choice(sources))],
                              mecanisme="mecanisme campagne %d" % i_rel)
                elif type_rel == "NEGATION_ASSOCIATION":
                    r.ajouter(type_rel, a, b, [preuve(i_rel, alea.choice(sources))],
                              forcer=True)
                else:
                    r.ajouter(type_rel, a, b, [preuve(i_rel, alea.choice(sources))])
            except Exception:
                i_rel -= 1  # doublon/contradiction refusés : nouvelle tentative ci-dessous
                r.ajouter(type_rel, b, a, [preuve(i_rel, alea.choice(sources))],
                          mecanisme=("mecanisme campagne %d" % i_rel
                                     if type_rel == "CAUSALITE" else None),
                          forcer=(type_rel == "NEGATION_ASSOCIATION"))
    assert r.nb() == N_REL - 30, "volume relations : %d ≠ %d" % (r.nb(), N_REL - 30)
    # 30 contradictions RÉELLES : négation de 30 associations existantes (mêmes
    # extrémités ordonnées) → consignées « contested » avec contradiction liée (§5) ;
    # les deux côtés COEXISTENT — aucun arbitrage automatique
    associations = [rel for rel in r.chercher(type_rel="ASSOCIATION")
                    if rel["statut"] != "refutee"]
    for rel in alea.sample(associations, 30):
        r.ajouter("NEGATION_ASSOCIATION", rel["source_id"], rel["cible_id"],
                  [preuve(i_rel, alea.choice(sources))], forcer=True)
        i_rel += 1
    assert r.nb() == N_REL, "volume relations : %d ≠ %d" % (r.nb(), N_REL)
    duree_rel = time.time() - t1

    # ---------- D/E : 100 décisions (e6) + 20 remplacements + expériences ----------
    t2 = time.time()
    # 100 « expériences » supplémentaires de type experience sont déjà dans le plan ;
    # pour le volume épisodique demandé, on vérifie le nombre d'entrées experience :
    nb_exp = len(m.chercher(type_entree="experience"))
    assert nb_exp == N_EXP, "volume expériences : %d ≠ %d" % (nb_exp, N_EXP)
    files_preuve = {}
    for i in range(20):  # fichiers réels pour les décisions appliquées
        chemin = os.path.join(racine, "preuve_dec_%02d.txt" % i)
        with open(chemin, "w", encoding="utf-8") as f:
            f.write("preuve %d\n" % i)
        files_preuve[i] = (chemin, hashlib.sha256(open(chemin, "rb").read()).hexdigest())
    for i in range(N_DEC):
        statut = ("appliquee" if i % 5 == 0 else
                  "provisoire" if i % 5 in (1, 2) else "proposee")
        if statut == "appliquee":
            chemin, empreinte = files_preuve[i % 20]
            empreintes = {chemin: empreinte}
        else:
            empreintes = {}
        params = dict(description="décision campagne %s %03d" % (nom_jeu, i),
                      composant="e%d" % (1 + i % 6),
                      type_decision=("technique" if i % 3 else "correctif"),
                      motif="justification campagne %d" % i, source="agent-%s" % nom_jeu,
                      empreintes_fichiers=empreintes,
                      statut=statut, cycle="CAMP-%s-%d" % (nom_jeu, i // 20),
                      contexte="campagne mémoire longue", probleme="conservation à volume",
                      options=["option A", "option B"],
                      option_retenue=("option A" if i % 2 else None),
                      preuves=alea.sample(ids["fait"] + ids["definition"], 3))
        if statut == "proposee":  # la voie réservée aux propositions (point d'arrêt e6)
            dec.proposer_au_decideur(params["description"], ["option A", "option B"],
                                     params["motif"], params["source"], cycle=params["cycle"])
        else:
            dec.enregistrer_decision(**params)
    # 20 remplacements non destructifs (uniquement appliquée/provisoire : les
    # propositions ne peuvent ni être appliquées ni être « remplacées » — e6)
    eligibles = [did for did in dec.decisions_par_statut()
                 if dec.consulter(did)["statut"] in ("appliquee", "provisoire")]
    remplacements = 0
    for i in range(0, 40, 2):
        dec.remplacer(eligibles[i], eligibles[i + 1], "campagne remplacement %d" % i, "agent")
        remplacements += 1
    assert dec.nb() == N_DEC, "volume décisions : %d ≠ %d" % (dec.nb(), N_DEC)
    duree_dec = time.time() - t2

    # ---------- §4 : 300+ recherches réelles ----------
    t3 = time.time()
    stats_recherche = {"termes": 0, "statut": 0, "type": 0, "origine": 0, "periode": 0,
                       "decision": 0, "experience": 0, "sans_resultat_explicite": 0}
    notions_existantes = list({e["contenu"]["concept"] for e in m.chercher()
                               if "concept" in e["contenu"]})
    for i in range(200):  # recherche par terme (concepts RÉELLEMENT existants)
        terme = alea.choice(notions_existantes)
        res = ml.recuperer(termes=[terme])
        stats_recherche["termes"] += 1
        assert res, "terme existant non retrouvé : %s" % terme
        assert all(res_["raisons"] for res_ in res), "résultat sans raison"
        assert any(terme in _canon_sans(m.consulter(res_["identifiant"])["contenu"])
                   for res_ in res), "terme introuvable dans les résultats"
    for statut in ("hypothese", "validee", "contested", "refutee"):
        res = ml.recuperer(statut=statut)
        stats_recherche["statut"] += 1
        assert all(res_["statut"] == statut for res_ in res)
        assert res, "aucun résultat pour %s" % statut
    for type_entree in ("identite", "definition", "fait", "regle", "methode",
                        "experience", "erreur", "decision"):
        res = ml.recuperer(type_entree=type_entree)
        stats_recherche["type"] += 1
        assert res and all(res_["type"] == type_entree for res_ in res)
    for source in sources:
        res = ml.recuperer(origine=source)
        stats_recherche["origine"] += 1
        assert res, "aucun résultat pour %s" % source
    for i in range(50):  # période : créations de la campagne (dates récentes)
        res = ml.recuperer(periode=("2000-01-01", "2999-12-31"))
        stats_recherche["periode"] += 1
        assert res
    for did in alea.sample(dec.decisions_par_statut(), 40):
        res = ml.recuperer(decision=did)
        stats_recherche["decision"] += 1
        d = dec.consulter(did)
        attendus = {p["entree"] for p in d["preuves"] if "entree" in p}
        assert {res_["identifiant"] for res_ in res} == attendus, \
            "preuves de décision mal retrouvées pour %s" % did
    for exp_id in alea.sample(ids["experience"], 30):  # recherche par expérience
        res = ml.recuperer(experience=exp_id)
        stats_recherche["experience"] += 1
        assert res and any(res_["identifiant"] == exp_id for res_ in res), \
            "expérience non retrouvée : %s" % exp_id
    for i in range(25):  # informations insuffisantes explicites
        reponse = ml.reponse(termes=["terme-absent-%s-%d" % (nom_jeu, i)])
        assert reponse["informations_suffisantes"] is False
        stats_recherche["sans_resultat_explicite"] += 1
    assert stats_recherche["termes"] + stats_recherche["statut"] + stats_recherche["type"] \
        + stats_recherche["origine"] + stats_recherche["periode"] + stats_recherche["decision"] \
        + stats_recherche["sans_resultat_explicite"] >= N_RECH, "volume recherches insuffisant"
    duree_rech = time.time() - t3

    # ---------- contradictions / doublons / obsolètes (§5) ----------
    contradictions = ml.contradictions()
    doublons = ml.doublons_semantiques()
    obsoletes = ml.signaler_obsoletes()
    index = ml.index_compact()
    assert doublons["nb_candidats"] >= 25, "quasi-doublons non détectés"
    assert index["contenus_uniques"] < index["entrees_totales"], "index compact non informatif"
    assert obsoletes["refutees"], "aucune réfutée signalée"

    # ---------- §6 : 5 sessions de fermeture/reprise ----------
    # composition du volume conservé : 1000 plan + 25 quasi-doublons +
    # 100 entrées « decision » créées par e6 (catégorie E reliée à e1, par conception)
    nb_kn = m.nb()
    assert nb_kn == N_KN + 25 + N_DEC, \
        "volume total conservé : %d ≠ %d" % (nb_kn, N_KN + 25 + N_DEC)
    t4 = time.time()
    chemins = {cle: os.path.join(racine, "%s.json" % cle)
               for cle in ("memoire", "relations", "decisions", "memoire_longue")}
    instantanes = []
    for session in range(5):
        # session de travail : références vers la mémoire longue
        ml.ouvrir_session("SESS-%s-%d" % (nom_jeu, session))
        echantillon = alea.sample(ids["fait"], 10)
        ml.noter_travail(echantillon, "travail de session %d" % session)
        ml.cloturer_session()
        # ---- fermeture : export puis abandon des objets ----
        m.exporter(chemins["memoire"])
        r.exporter(chemins["relations"])
        dec.exporter(chemins["decisions"])
        ml.exporter(chemins["memoire_longue"])
        empreinte_avant = {cle: _empreinte_fichier(chemin)
                           for cle, chemin in chemins.items()}
        comptes_avant = {s: len(m.chercher(statut=s))
                         for s in ("hypothese", "validee", "contested", "refutee")}
        del m, r, dec, ml
        # ---- rechargement complet ----
        m2 = MemoireConnaissances.charger(chemins["memoire"])
        r2 = MemoireRelations.charger(chemins["relations"], m2)
        dec2 = RegistreDecisions.charger(chemins["decisions"], m2)
        ml2 = MemoireLongue.charger(chemins["memoire_longue"], m2, r2, decisions=dec2)
        # ---- vérifications après redémarrage ----
        assert m2.nb() == nb_kn, "entrées après rechargement : %d ≠ %d" % (m2.nb(), nb_kn)
        assert r2.nb() == N_REL and dec2.nb() == N_DEC
        assert ml2.stats()["sessions"] == session + 1
        # récupération exacte après redémarrage (échantillon)
        for eid in echantillon:
            res = ml2.recuperer(identifiant=eid)
            assert res and res[0]["contenu"] == m2.consulter(eid)["contenu"]
        # aucune transformation automatique de statut (comparaison aux comptes d'avant)
        comptes_apres = {s: len(m2.chercher(statut=s))
                         for s in ("hypothese", "validee", "contested", "refutee")}
        assert comptes_apres == comptes_avant, \
            "statuts modifiés au rechargement : %s vs %s" % (comptes_avant, comptes_apres)
        instantanes.append({"session": session,
                            "entrees": m2.nb(), "relations": r2.nb(),
                            "decisions": dec2.nb(),
                            "propositions": len(dec2.en_attente_decideur()),
                            "empreintes_stables": empreinte_avant})
        m, r, dec, ml = m2, r2, dec2, ml2
    duree_sessions = time.time() - t4

    return {"jeu": nom_jeu, "seed": seed,
            "volumes": {"connaissances": m.nb(), "relations": r.nb(),
                        "experiences": nb_exp, "decisions": dec.nb(),
                        "recherches_reelles": sum(stats_recherche.values()),
                        "sessions_reprise": 5},
            "statuts": {s: len(m.chercher(statut=s))
                        for s in ("hypothese", "validee", "contested", "refutee")},
            "categories": ml.compter_par_categorie(),
            "recherches": stats_recherche,
            "contradictions_actives": len(contradictions["contradictions_actives"]),
            "versions_concurrentes": len(contradictions["versions_concurrentes_contested"]),
            "doublons_semantiques": doublons["nb_candidats"],
            "obsoletes": {k: len(v) for k, v in obsoletes.items()},
            "index_compact": {"uniques": index["contenus_uniques"],
                              "total": index["entrees_totales"]},
            "remplacements": remplacements,
            "durees_secondes": {"connaissances": round(duree_kn, 2),
                                "relations": round(duree_rel, 2),
                                "decisions": round(duree_dec, 2),
                                "recherches": round(duree_rech, 2),
                                "sessions": round(duree_sessions, 2)},
            "instantanes_sessions": instantanes}


def _canon_sans(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False)


def _empreinte_fichier(chemin):
    return hashlib.sha256(open(chemin, "rb").read()).hexdigest()


def main():
    with tempfile.TemporaryDirectory() as dossier:
        resultats = []
        # DEV d'abord (développement), puis VAL (validation indépendante, jamais
        # utilisée pour adapter le moteur) — mêmes assertions, données différentes
        for nom, graine in (("DEV", 20261231), ("VAL", 31122026)):
            print("=== campagne %s (seed %d) ===" % (nom, graine))
            sortie = generer_et_conduire(graine, nom, dossier)
            resultats.append(sortie)
            print(json.dumps({k: sortie[k] for k in ("volumes", "statuts",
                  "recherches", "contradictions_actives", "versions_concurrentes",
                  "doublons_semantiques", "obsoletes", "index_compact",
                  "durees_secondes")}, ensure_ascii=False, indent=1))
        # invariants croisés DEV/VAL (structure identique, données différentes)
        assert resultats[0]["volumes"] == resultats[1]["volumes"]
        assert resultats[0]["recherches"] == resultats[1]["recherches"]
        # comptes dérivés du CONTENU (seeds différents) : seuils réels, pas égalité
        for res_ in resultats:
            assert res_["doublons_semantiques"] >= 25, "quasi-doublons non tous détectés"
            assert res_["contradictions_actives"] >= 30, "contradictions non consignées"
            assert res_["versions_concurrentes"] >= 100, "versions concurrentes absentes"
            assert res_["obsoletes"]["refutees"] == 60 and res_["obsoletes"]["remplacees"] == 20
        doc = {"format": "MEC-LLM-campagne-C11/1.0", "note": "résultats réels ; "
               "le jeu VAL n'a jamais servi à adapter le moteur",
               "campagnes": resultats}
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "RESULTATS_C11_CAMPAGNE.json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        print("résultats écrits :", chemin)


if __name__ == "__main__":
    main()
