# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M09 : Transfert des connaissances.

Capacités :
  - Réutiliser les principes appris (statut ACQUIS/VALIDE uniquement).
  - Identifier les ressemblances STRUCTURELLES (rôles et relations) et
    distinguer les ressemblances SUPERFICIELLES (noms voisins) — ces dernières
    sont rejetées : un nom similaire ne réutilise pas un fait d'espèce.
  - Refuser les transferts incompatibles (rôle requis absent) en citant les
    conditions nécessaires.
  - Mesurer la réussite sur des problèmes inédits (via le comparateur externe).
  - Les règles appliquées au problème gardent leurs identifiants des sessions
    précédentes : la provenance reste traçable (vérifiable par l'auditeur M12).
"""
import mec_noyau_v59 as noyau
import mec_memoire_persistante_v59 as mem
import mec_raisonnement_v59 as rais


class Transfert:

    def __init__(self, cfg=None):
        self.cfg = cfg or noyau.configuration()

    def extraire_structure(self, memoire):
        """Extrait la structure abstraite des principes appris :
        rôles (consommateur, ressource, substance, filtre, seuil) et
        relations (consomme, contient, accumule, protège)."""
        principes = [c for c in memoire.chercher() if c["type"] in ("PRINCIPE", "REGLE")
                     and c["statut"] in ("ACQUIS", "VALIDE") and c["actif"]]
        roles, relations, sources = set(), set(), []
        for p in principes:
            st = p.get("conditions") or {}
            if isinstance(st, dict):
                for cond in st.get("si", []):
                    if len(cond) >= 2:
                        relations.add(cond[1])
                if "alors" in st and len(st["alors"]) >= 2:
                    relations.add(st["alors"][1])
                if st.get("sauf"):
                    for cond in st["sauf"]:
                        relations.add("PAS_" + cond[1])
            sources.append({"principe": p["id"], "statut": p["statut"]})
        if "mange" in relations:
            roles.update(["consommateur", "ressource"])
        if "contient" in relations or "accumule" in relations:
            roles.add("substance")
        if any(r.startswith("PAS_possede_filtre") for r in relations):
            roles.add("filtre")
        if any(r == "a_pour_seuil" for r in relations):
            roles.add("seuil")
        return {"roles": sorted(roles), "relations": sorted(relations),
                "principes": sources}

    def identifier_correspondances(self, structure, faits_probleme):
        """Mappe les entités du problème inédit sur les rôles structurels.
        Retourne aussi les ressemblances superficielles rejetées."""
        roles_trouves = {}
        for f in faits_probleme:
            if f["predicat"] == "mange":
                roles_trouves.setdefault("consommateur", f["sujet"])
                roles_trouves.setdefault("ressource", f["objet"])
            if f["predicat"] == "contient" and "toxine" in str(f["objet"]):
                roles_trouves.setdefault("substance", f["objet"])
            if f["predicat"] == "a_pour_seuil":
                roles_trouves.setdefault("seuil", f["sujet"])
            if f["predicat"] == "possede_filtre":
                roles_trouves.setdefault("filtre", f["sujet"])
        requis = {"consommateur", "ressource", "substance"}
        manquants = sorted(requis - set(roles_trouves))
        return {"roles_trouves": roles_trouves, "roles_manquants": manquants,
                "transfert_possible": not manquants,
                "conditions_necessaires": [
                    "un consommateur identifié (relation de consommation)",
                    "une ressource identifiée",
                    "une substance identifiée (contamination)"]}

    def reperer_superficiel(self, faits_probleme, memoire):
        """Ressemblances superficielles : noms du problème proches de noms
        appris (ex. 'Moussom de Mirova' vs 'Moussom'). Ces noms NE réutilisent
        PAS les faits d'espèce du domaine appris."""
        noms_appris = {c.get("sujet") for c in memoire.chercher(type="CONCEPT") if c.get("sujet")}
        rejets = []
        for f in faits_probleme:
            for cote in (f.get("sujet"), f.get("objet")):
                if not cote:
                    continue
                for nom in noms_appris:
                    if cote != nom and (cote.startswith(nom + " ") or nom + " " in cote
                                        or cote == nom + " de " + cote.split(" de ")[-1]):
                        rejets.append({"entite_probleme": cote, "nom_appris": nom,
                                        "rejet": "RESSEMBLANCE_SUPERFICIELLE — les faits "
                                                 "spécifiques de '%s' ne sont PAS réutilisés ; "
                                                 "seuls les principes structurels s'appliquent" % nom})
        # dédoublonne
        vus, uniques = set(), []
        for r in rejets:
            cle = (r["entite_probleme"], r["nom_appris"])
            if cle not in vus:
                vus.add(cle)
                uniques.append(r)
        return uniques

    def preparer_memoire_probleme(self, memoire_session, faits_probleme, session):
        """Construit la mémoire du problème : faits NOUVEAUX du problème +
        règles/principes IMPORTÉS des sessions précédentes (identifiants
        d'origine conservés pour la traçabilité)."""
        mp = mem.MemoirePersistante(mode="ram", session=session, etiquette="probleme")
        compteur = 0
        for f in faits_probleme:
            compteur += 1
            con = noyau.creer_connaissance(
                "PB-%03d" % compteur, "FAIT", f.get("source", "PROBLEME_NOUVEAU"),
                session, statut="ACQUIS", sujet=f["sujet"], predicat=f["predicat"],
                objet=f.get("objet"), negatif=f.get("negatif", False),
                quantites=f.get("quantites") or {}, date=f.get("date"))
            mp.ajouter(con)
        # Import des règles apprises (structure + statut d'origine conservés)
        importees = []
        for r in memoire_session.chercher(type="REGLE"):
            if r["statut"] in ("ACQUIS", "VALIDE") and r["actif"]:
                con = noyau.creer_connaissance(
                    r["id"], "REGLE", r["source"], session,
                    statut=r["statut"], contenu=r["contenu"],
                    conditions=r["conditions"], exceptions=r["exceptions"],
                    confiance=r["confiance"], preuves=["IMPORT_SESSION_MEMOIRE"])
                mp.ajouter(con)
                importees.append(r["id"])
        for r in memoire_session.chercher(type="PRINCIPE"):
            if r["statut"] in ("ACQUIS", "VALIDE") and r["actif"]:
                try:
                    con = noyau.creer_connaissance(
                        r["id"], "REGLE", r["source"], session,
                        statut=r["statut"], contenu=r["contenu"],
                        conditions=r["conditions"], exceptions=r["exceptions"],
                        confiance=r["confiance"], preuves=["IMPORT_SESSION_MEMOIRE"])
                    mp.ajouter(con)
                    importees.append(r["id"])
                except mem.DoublonIdentifiant:
                    pass
        return mp, importees

    def resoudre_probleme(self, memoire_session, faits_probleme, questions, session):
        """Résout un problème inédit : mapping des rôles, contrôle de
        compatibilité, application des principes, réponses motivées."""
        if not self.cfg.get("transfert", True):
            return {"refus": {"motif": "TRANSFERT_DESACTIVE_ABLATION",
                              "roles_manquants": []},
                    "structure_extraite": None, "correspondances": None,
                    "superficiel_rejete": [], "reponses": [], "principes_utilises": []}
        structure = self.extraire_structure(memoire_session)
        corr = self.identifier_correspondances(structure, faits_probleme)
        superficiel = self.reperer_superficiel(faits_probleme, memoire_session)
        solution = {
            "structure_extraite": structure,
            "correspondances": corr,
            "superficiel_rejete": superficiel,
            "principes_utilises": [],
            "reponses": [],
            "limites": [],
        }
        if not corr["transfert_possible"]:
            solution["refus"] = {
                "motif": "TRANSFERT_INCOMPATIBLE",
                "roles_manquants": corr["roles_manquants"],
                "conditions_necessaires": corr["conditions_necessaires"]}
            return solution
        mp, importees = self.preparer_memoire_probleme(memoire_session, faits_probleme, session)
        solution["principes_utilises"] = importees
        moteur = rais.MoteurRaisonnement(mp)
        moteur.chainer()
        for q in questions:
            rep = moteur.deduire_cible(q["sujet"], q["predicat"], q.get("objet"))
            rep["question_id"] = q.get("id")
            solution["reponses"].append(rep)
        # limites : blocages quantitatifs et exceptions rencontrées
        solution["limites"].extend([b["motif"] for b in moteur.blocages])
        solution["exceptions_rencontrees"] = moteur.exceptions_appliquees
        return solution
