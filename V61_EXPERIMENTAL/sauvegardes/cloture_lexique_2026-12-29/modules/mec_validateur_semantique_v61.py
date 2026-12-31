# -*- coding: utf-8 -*-
"""
MEC-LLM V61 — ÉTAPE C : VALIDATEUR INDÉPENDANT de REP_SEMANTIQUE_V61.
Ne partage AUCUN code avec le constructeur de référence : il lit le schéma
(SCHEMA_DONNEES_SEMANTIQUES_V61.json) pour les enums et applique les règles
d'intégrité R1–R13, puis compare les représentations PAR DIMENSION (D1–D7).
Un score global n'est jamais utilisé pour masquer une défaillance dimensionnelle.
"""
import json
import os
import re
import unicodedata

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHEMIN_SCHEMA = os.path.join(RACINE, "SCHEMA_DONNEES_SEMANTIQUES_V61.json")


def norm(s):
    s = s.lower()
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


class ValideurSemantique:
    """Validation structurelle (R1–R13) + comparaison dimensionnelle D1–D7."""

    def __init__(self):
        self.schema = json.load(open(CHEMIN_SCHEMA, encoding="utf-8"))
        self.statuts = set(self.schema["statuts_epistemiques"])
        self.statuts_globaux = set(self.schema["statuts_globaux"])
        self.prefixes = self.schema["conventions_identifiants"]
        self.types_relations = {"possession", "appartenance", "localisation", "causalite",
                                "consequence", "comparaison", "dependance", "opposition",
                                "autre"}
        self.types_interro = {"combien_de", "qui", "que", "ou", "quand", "pourquoi",
                              "comment", "vrai_faux", "definition", "comparaison",
                              "resume", "explication", "oui_non", "quel"}

    # ---------------------------------------------------------- validation
    def valider(self, rep):
        """Retourne {ok, erreurs:[{code, chemin, message}]} — diagnostics précis."""
        erreurs = []
        def err(code, chemin, message):
            erreurs.append({"code": code, "chemin": chemin, "message": message})
        if not isinstance(rep, dict):
            return {"ok": False, "erreurs": [{"code": "TYPE_REP",
                    "chemin": "$", "message": "la représentation doit être un objet"}]}
        # champs obligatoires globaux
        for champ in self.schema["champ_obligatoire_global"]:
            if champ not in rep:
                err("CHAMP_OBLIGATOIRE_ABSENT", "$." + champ,
                    "section obligatoire absente : " + champ)
        if erreurs:
            return {"ok": False, "erreurs": erreurs}
        meta = rep["metadonnees"]
        for champ in self.schema["sections"]["metadonnees"]["champs_obligatoires"]:
            if champ not in meta:
                err("CHAMP_OBLIGATOIRE_ABSENT", "$.metadonnees." + champ, champ)
        # R6 : reprise_textuelle identique
        if meta.get("phrase_originale") != meta.get("reprise_textuelle"):
            err("SOURCE_MODIFIEE_SILENCIEUSEMENT", "$.metadonnees.reprise_textuelle",
                "la reprise textuelle diffère de la phrase originale (R6)")
        # statut_global
        if rep.get("statut_global") not in self.statuts_globaux:
            err("STATUT_GLOBAL_INCOHERENT", "$.statut_global",
                "valeur '%s' hors énumération" % rep.get("statut_global"))
        # sections listées
        identifiants_vus = {}
        refs_valides = {"entites": set(), "evenements": set(), "quantites": set(),
                        "relations": set(), "conditions": set()}
        sections_id = {"entites": "E", "evenements": "EV", "relations": "R",
                       "conditions": "C", "quantites": "Q", "interrogations": "QI",
                       "references": "REF", "comparaisons": "CMP", "incertitudes": "INC"}
        for section, prefixe in sections_id.items():
            if not isinstance(rep.get(section), list):
                err("TYPE_INCORRECT", "$." + section,
                    "attendu : liste, obtenu : %s" % type(rep.get(section)).__name__)
                continue
            for i, el in enumerate(rep[section]):
                chemin = "$.%s[%d]" % (section, i)
                if not isinstance(el, dict):
                    err("TYPE_INCORRECT", chemin, "élément doit être un objet")
                    continue
                idf = el.get("identifiant")
                if not idf or not str(idf).startswith(prefixe):
                    err("IDENTIFIANT_INVALIDE", chemin,
                        "identifiant '%s' ne respecte pas la convention %s<n>" % (idf, prefixe))
                if idf in identifiants_vus:
                    err("IDENTIFIANT_DUPILIQUÉ", chemin,
                        "identifiant %s déjà utilisé dans %s" % (idf, identifiants_vus[idf]))
                identifiants_vus[idf] = section
                # R7 : statut
                if el.get("statut") is not None and el.get("statut") not in self.statuts:
                    err("STATUT_INCOHERENT", chemin + ".statut",
                        "statut '%s' hors énumération" % el.get("statut"))
                cle_statut = "certitude" if section == "entites" else "statut"
                if section in ("entites", "evenements", "quantites", "conditions",
                               "references", "comparaisons", "incertitudes",
                               "interrogations") and not el.get(cle_statut):
                    err("STATUT_MANQUANT", chemin + "." + cle_statut,
                        "tout élément porte un statut (R7)")
            refs_valides[section] = {e.get("identifiant") for e in rep[section]
                                     if isinstance(e, dict) and e.get("identifiant")}
        # champs obligatoires par section (selon le schéma)
        NON_NULL = {"verbe", "temps", "polarite", "expression", "type", "element",
                    "origine", "grandeur", "operateur", "forme_textuelle", "nom",
                    "categorie", "forme_pronom", "decision",
                    "portee_quantification", "etat"}
        for section, prefixe in sections_id.items():
            spec = self.schema["sections"].get(section, {})
            for champ in spec.get("champs_obligatoires", []):
                if champ == "statut":
                    continue   # déjà contrôlé (certitude pour entites)
                for i, el in enumerate(rep.get(section, [])):
                    if not isinstance(el, dict):
                        continue
                    absent = champ not in el
                    nulle = el.get(champ) is None and champ in NON_NULL \
                        and not isinstance(el.get(champ), bool)
                    if absent or nulle:
                        err("CHAMP_OBLIGATOIRE_ABSENT", "$.%s[%d].%s" % (section, i, champ),
                            "champ obligatoire '%s' %s" % (champ,
                            "absent" if absent else "null alors qu'information déterminée"))
        entites = refs_valides["entites"]
        # R1 : aucune entité fantôme (références internes)
        champs_ref = {"evenements": {"agent": entites, "patient": entites,
                                     "destinataire": entites, "lieu": entites},
                      "relations": {"sujet": entites, "objet": entites},
                      "quantites": {"entite_ref": entites},
                      "interrogations": {"entite_concernee": entites,
                                         "evenement_concerne": refs_valides["evenements"]},
                      "references": {"referent_retenu": entites},
                      "comparaisons": {"a": entites, "b": entites}}
        for section, champs in champs_ref.items():
            for i, el in enumerate(rep.get(section, [])):
                if not isinstance(el, dict):
                    continue
                for champ, ensemble in champs.items():
                    v = el.get(champ)
                    if v is not None and v not in ensemble:
                        err("REFERENCE_FANTOME", "$.%s[%d].%s" % (section, i, champ),
                            "référence '%s' vers un élément inexistant (R1)" % v)
        # R3 : quantités négatives
        for i, q in enumerate(rep.get("quantites", [])):
            v = q.get("valeur")
            if isinstance(v, (int, float)) and v < 0 and not q.get("permis_negatif"):
                err("QUANTITE_NEGATIVE", "$.quantites[%d].valeur" % i,
                    "valeur négative sans permis_negatif (R3)")
            # R4 : unité
            if q.get("grandeur") not in (None, "nombre") and q.get("valeur") is not None \
                    and not q.get("unite"):
                err("UNITE_MANQUANTE", "$.quantites[%d].unite" % i,
                    "grandeur '%s' numérique sans unité (R4)" % q.get("grandeur"))
        # R5 : portée de négation
        for i, ev in enumerate(rep.get("evenements", [])):
            if ev.get("polarite") == "niee" and not ev.get("portee_negation"):
                err("PORTEE_NEGATION_MANQUANTE", "$.evenements[%d]" % i,
                    "événement nié sans portee_negation (R5)")
        # R12 : causalité explicite exige un connecteur textuel (préfixes normés)
        texte = norm(meta.get("phrase_originale", ""))
        connecteurs = ("parce qu", "puisqu", "a cause", "car ", "donc", "grace a")
        for i, c in enumerate(rep.get("conditions", [])):
            if c.get("causalite_explicite") and not any(k in texte for k in connecteurs):
                err("CAUSALITE_NON_EXPLICITEE", "$.conditions[%d]" % i,
                    "causalite_explicite=true sans connecteur causal dans la source (R12)")
        # R13 : réponse vide là où l'information est déterminée — un événement
        # nié/affirmé doit exister si une interrogation combien_de attend des quantités
        if rep.get("evenements") == [] and rep.get("relations") == [] \
                and rep.get("statut_global") == "interprete":
            err("REPRESSENTATION_VIDE", "$.evenements",
                "statut_global 'interprete' sans aucun événement ni relation (R13)")
        return {"ok": not erreurs, "erreurs": erreurs}

    # ------------------------------------------------------ comparaison D1–D7
    def _ev_par_verbe(self, rep, canon):
        return [e for e in rep.get("evenements", []) if e.get("verbe") == canon]

    def _nom_entite(self, rep, ref):
        for e in rep.get("entites", []):
            if e["identifiant"] == ref:
                return e["nom"]
        return None

    def _nom_nettoyee(self, nom):
        if not nom:
            return ""
        mots = norm(str(nom)).split()
        if mots and mots[0].startswith(("l'", "d'", "n'", "qu'")) and len(mots[0]) > 2:
            mots = [mots[0][:2]] + [mots[0][2:]] + mots[1:]
        # aligné sur le nettoyage du constructeur : déterminants, possessifs,
        # quantificateurs et numéraux de tête ne font pas partie du nom
        while mots and (mots[0] in ("le", "la", "les", "un", "une", "des", "son",
                                    "sa", "ses", "leur", "leurs", "ce", "cet",
                                    "cette", "l'", "d'", "du", "de", "a", "pas")
                        or mots[0] in ("aucun", "aucune", "tous", "toutes",
                                       "tout", "toute", "chaque", "certains",
                                       "certaines", "quelques", "plusieurs")
                        or mots[0] in ("un", "une", "deux", "trois", "quatre",
                                       "cinq", "six", "sept", "huit", "neuf",
                                       "dix", "onze", "douze", "quinze",
                                       "vingt", "trente")):
            if mots[0] == "a" and len(mots) == 1:
                break
            mots = mots[1:]
        return " ".join(mots)

    def _nom_eq(self, obtenu_nom, attendu_nom):
        """Correspondance de noms DÉCLARÉE (documentée + testée, voir
        tests/mec_tests_equivalences_v61.py) :
        (1) égalité après nettoyage (déterminants/possessifs retirés, accents
        ignorés) ;
        (2) préfixe morphologique : le nom le plus court (>= 3 caractères) est
        préfixe de l'autre ET le reste est un pluriel ('s'/'x') ou un
        complément introduit par un espace (ex. 'père' ~ 'père de Mamadou').
        Toute autre différence est une divergence."""
        a, b = self._nom_nettoyee(obtenu_nom), self._nom_nettoyee(attendu_nom)
        if not a or not b:
            return False
        if a == b:
            return True
        court, long_ = (a, b) if len(a) <= len(b) else (b, a)
        if len(court) < 3:
            return False
        reste = long_[len(court):]
        return long_.startswith(court) and (reste in ("s", "x")
                                            or reste.startswith(" "))

    def comparer_dimension(self, attendu, obtenu, dimension):
        """attendu : dict focalisé (banc). Retourne {ok, details, divergences[]}."""
        divergences = []
        ok_all = True
        if dimension == "D1":
            for at in attendu.get("evenements", []):
                evs = self._ev_par_verbe(obtenu, at["verbe"])
                if not evs:
                    divergences.append("événement '%s' absent de la représentation"
                                       % at["verbe"]); ok_all = False; continue
                ev = evs[0]
                for role in ("agent", "patient", "destinataire"):
                    if role in at:
                        obt = self._nom_entite(obtenu, ev.get(role))
                        att = at[role]
                        if not self._nom_eq(obt, att):
                            divergences.append("%s(%s) attendu=%s obtenu=%s"
                                               % (at["verbe"], role, att, obt))
                            ok_all = False
        elif dimension == "D2":
            for at in attendu.get("negations", []):
                evs = self._ev_par_verbe(obtenu, at["verbe"])
                if not evs:
                    divergences.append("événement '%s' absent (négation non vérifiable)"
                                       % at["verbe"]); ok_all = False; continue
                ev = evs[0]
                pol_att = at["polarite"]
                if ev.get("polarite") != pol_att:
                    divergences.append("polarité de '%s' attendue=%s obtenue=%s"
                                       % (at["verbe"], pol_att, ev.get("polarite")))
                    ok_all = False
                if pol_att == "niee" and not ev.get("portee_negation"):
                    divergences.append("portée de négation manquante pour '%s'" % at["verbe"])
                    ok_all = False
            for at in attendu.get("double_negations", []):
                incs = [i for i in obtenu.get("incertitudes", [])
                        if i.get("origine") == "double_negation"]
                if at.get("deduit_requis") and not incs \
                        and not any(e.get("statut") == "DEDUIT"
                                    for e in obtenu.get("evenements", [])):
                    divergences.append("double négation non marquée DEDUIT (règle absente)")
                    ok_all = False
                evs = self._ev_par_verbe(obtenu, at["verbe"])
                if evs and evs[0].get("polarite") != at["polarite_finale"]:
                    divergences.append("polarité finale attendue=%s obtenue=%s"
                                       % (at["polarite_finale"], evs[0].get("polarite")))
                    ok_all = False
        elif dimension == "D3":
            for at in attendu.get("quantites", []):
                qs = [q for q in obtenu.get("quantites", [])
                      if q.get("entite_ref") and self._nom_entite(obtenu, q["entite_ref"])
                      and self._nom_eq(self._nom_entite(obtenu, q["entite_ref"]),
                                       at["entite"])]
                if at.get("role"):
                    qs = [q for q in qs if q.get("role") == at["role"]]
                if at.get("valeur") is not None:
                    match = [q for q in qs if q.get("valeur") == at["valeur"]]
                    if not match:
                        obt = [(q.get("valeur"), q.get("role")) for q in qs]
                        divergences.append("quantité %s/%s attendue=%s obtenue=%s"
                                           % (at["entite"], at.get("role"), at["valeur"], obt))
                        ok_all = False
                if at.get("portee"):
                    if not any(q.get("portee_quantification") == at["portee"] for q in qs):
                        divergences.append("portée de quantification attendue=%s absente"
                                           % at["portee"])
                        ok_all = False
            if attendu.get("unité_exigee"):
                for q in obtenu.get("quantites", []):
                    if q.get("grandeur") not in (None, "nombre") and not q.get("unite"):
                        divergences.append("unité manquante pour %s" % q.get("grandeur"))
                        ok_all = False
        elif dimension == "D4":
            for at in attendu.get("evenements", []):
                evs = self._ev_par_verbe(obtenu, at["verbe"])
                if not evs:
                    divergences.append("événement '%s' absent (temps non vérifiable)"
                                       % at["verbe"]); ok_all = False; continue
                ev = evs[0]
                if at.get("temps") and ev.get("temps") != at["temps"]:
                    divergences.append("temps de '%s' attendu=%s obtenu=%s"
                                       % (at["verbe"], at["temps"], ev.get("temps")))
                    ok_all = False
                if at.get("etat") and ev.get("etat") != at["etat"]:
                    divergences.append("état de '%s' attendu=%s obtenu=%s"
                                       % (at["verbe"], at["etat"], ev.get("etat")))
                    ok_all = False
            if attendu.get("ordre") is not None:
                ordre_obt = []
                for v in attendu["ordre"]:
                    evs = self._ev_par_verbe(obtenu, v)
                    ordre_obt.append(evs[0].get("ordre_chronologique") if evs else None)
                if any(o is None for o in ordre_obt) \
                        or ordre_obt != sorted(ordre_obt, key=lambda x: (x is None, x)):
                    divergences.append("ordre chronologique attendu=%s obtenu=%s"
                                       % (list(range(1, len(attendu["ordre"]) + 1)), ordre_obt))
                    ok_all = False
        elif dimension == "D5":
            for at in attendu.get("references", []):
                refs = [r for r in obtenu.get("references", [])
                        if norm(r.get("expression", "")) == norm(at["expression"])]
                if not refs:
                    divergences.append("référence '%s' absente" % at["expression"])
                    ok_all = False; continue
                r = refs[0]
                if at.get("referent"):
                    nom = self._nom_entite(obtenu, r.get("referent_retenu"))
                    if not self._nom_eq(nom, at["referent"]):
                        divergences.append("référent de '%s' attendu=%s obtenu=%s"
                                           % (at["expression"], at["referent"], nom))
                        ok_all = False
                if at.get("ambigu") and not any(x.get("ambigu") for x in refs):
                    divergences.append("ambiguïté de '%s' NON conservée (résolution arbitraire)"
                                       % at["expression"])
                    ok_all = False
                if at.get("ambigu") is False and r.get("ambigu"):
                    divergences.append("'%s' marqué ambigu alors qu'il est résoluble"
                                       % at["expression"])
                    ok_all = False
        elif dimension == "D6":
            for at in attendu.get("conditions", []):
                cs = [c for c in obtenu.get("conditions", []) if c.get("type") == at["type"]]
                if not cs:
                    divergences.append("condition de type '%s' absente" % at["type"])
                    ok_all = False; continue
                c = cs[0]
                if at.get("antecedent_contient") and norm(at["antecedent_contient"]) \
                        not in norm(c.get("antecedent") or ""):
                    divergences.append("antécédent attendu contient '%s', obtenu='%s'"
                                       % (at["antecedent_contient"], c.get("antecedent")))
                    ok_all = False
                if at.get("consequence_contient") and norm(at["consequence_contient"]) \
                        not in norm(c.get("consequence") or ""):
                    divergences.append("conséquence attendue contient '%s', obtenu='%s'"
                                       % (at["consequence_contient"], c.get("consequence")))
                    ok_all = False
                if at.get("causalite_explicite") is not None and \
                        bool(c.get("causalite_explicite")) != at["causalite_explicite"]:
                    divergences.append("causalite_explicite attendu=%s obtenu=%s"
                                       % (at["causalite_explicite"], c.get("causalite_explicite")))
                    ok_all = False
            if attendu.get("aucune_causalite"):
                cs = [c for c in obtenu.get("conditions", [])
                      if c.get("type") in ("cause", "consequence")]
                rels = [r for r in obtenu.get("relations", [])
                        if r.get("type") in ("causalite", "consequence")]
                if cs or rels:
                    divergences.append("succession transformée abusivement en causalité")
                    ok_all = False
        elif dimension == "D7":
            for at in attendu.get("comparaisons", []):
                cps = [c for c in obtenu.get("comparaisons", [])
                       if c.get("operateur") == at["operateur"]]
                if not cps:
                    divergences.append("comparaison '%s' absente" % at["operateur"])
                    ok_all = False; continue
                c = cps[0]
                for cote in ("a", "b"):
                    if at.get(cote):
                        nom = self._nom_entite(obtenu, c.get(cote))
                        if not self._nom_eq(nom, at[cote]):
                            divergences.append("comparaison %s attendu=%s obtenu=%s"
                                               % (cote, at[cote], nom))
                            ok_all = False
            for at in attendu.get("ambiguis_conserves", []):
                incs = [i for i in obtenu.get("incertitudes", [])
                        if i.get("decision") == "demander_precision"]
                if not incs:
                    divergences.append("ambiguïté attendue NON signalée (pas de demande "
                                       "de précision)")
                    ok_all = False
            if attendu.get("incertitudes_presentes") \
                    and not obtenu.get("incertitudes"):
                divergences.append("aucune incertitude déclarée (attendue)")
                ok_all = False
            for at in attendu.get("incertitudes_origine", []):
                if not any(i.get("origine") == at for i in obtenu.get("incertitudes", [])):
                    divergences.append("incertitude d'origine '%s' absente" % at)
                    ok_all = False
            if attendu.get("inconnu_non_invente"):
                # rien ne doit être présent avec statut EXPLICITE pour l'élément inconnu
                for at in attendu.get("champs_inconnus", []):
                    sec = at["section"]
                    champ = at["champ"]
                    remplis = [e for e in obtenu.get(sec, []) if e.get(champ) not in
                               (None, [], "inconnu")]
                    if remplis:
                        divergences.append("champ %s.%s renseigné alors qu'il est inconnu"
                                           % (sec, champ))
                        ok_all = False
        else:
            divergences.append("dimension inconnue : %s" % dimension)
            ok_all = False
        return {"ok": ok_all and not divergences, "divergences": divergences,
                "details": attendu}
