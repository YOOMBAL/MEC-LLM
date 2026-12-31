# -*- coding: utf-8 -*-
"""
V61 — D3 : comparateur programmatique REP ↔ attendus figés (grille PLAN_EVAL_D3.md).
Correspondance par NOM (jamais par identifiant). Inventions = contenu REP absent
de l'attendu ET absent du texte source (drapeaux → revue manuelle obligatoire).
"""
import json
import re
from unicodedata import normalize


def min(s):
    if not isinstance(s, str):
        return s
    s = normalize("NFC", s).lower()
    return s.replace("'", "'").replace("'", "'")


_REPLIE_MEMO = {}


def _replie(s):
    if s in _REPLIE_MEMO:
        return _REPLIE_MEMO[s]
    d = normalize("NFD", s)
    r = "".join(c for c in d if not (0x0300 <= ord(c) <= 0x036F))
    _REPLIE_MEMO[s] = r
    return r


class Comparateur:
    def __init__(self, attendus):
        self.att = attendus

    # ---------- helpers ----------
    @staticmethod
    def _noms(rep):
        return {e["identifiant"]: min(e.get("nom") or "")
                for e in rep.get("entites", [])}

    @staticmethod
    def _champ_entite(rep, noms, val):
        """val peut être un id d'entité, un nom, ou null."""
        if val is None:
            return None
        if isinstance(val, str) and val in noms:
            return noms[val]
        return min(val)

    def _ev_participant_ok(self, rep, noms, ev, champ, attendu_val):
        if attendu_val is None:
            return True   # clé absente : non contraint
        got = self._champ_entite(rep, noms, ev.get(champ))
        if attendu_val is False or attendu_val == "null":
            return got is None
        return got == min(attendu_val)

    def _match_ev(self, rep, noms, att_ev):
        cands = [e for e in rep.get("evenements", [])
                 if e.get("verbe") == att_ev.get("verbe")]
        if not cands:
            return None, "verbe_absent"
        for f in ("temps", "etat", "polarite"):
            if f in att_ev and cands and all(
                    e.get(f) != att_ev[f] for e in cands):
                return None, f + "_divergent"
        bon = [e for e in cands if all(
            self._ev_participant_ok(rep, noms, e, c, att_ev[c])
            for c in ("agent", "patient", "destinataire", "lieu")
            if c in att_ev)]
        if not bon:
            return None, "participants_divergents"
        return bon[0], None

    # ---------- dimensions ----------
    def dims(self, rep, att):
        noms = self._noms(rep)
        d, notes = {}, {}

        # 1. événements
        if att.get("evenements"):
            fails = []
            for a in att["evenements"]:
                e, why = self._match_ev(rep, noms, a)
                if e is None:
                    fails.append("%s(%s)" % (a["verbe"], why))
            d["evenements"] = not fails
            if fails:
                notes["evenements"] = "; ".join(fails)

        # 2. participants (sous-mesure dédiée)
        spec = [a for a in att.get("evenements", [])
                if any(c in a for c in ("agent", "patient", "destinataire",
                                        "lieu"))]
        if spec:
            fails = []
            for a in spec:
                e, _ = self._match_ev(rep, noms, a)
                if e is None:
                    fails.append(a["verbe"])
                    continue
                for c in ("agent", "patient", "destinataire", "lieu"):
                    if c in a and not self._ev_participant_ok(
                            rep, noms, e, c, a[c]):
                        fails.append("%s/%s≠%s" % (a["verbe"], c, a[c]))
            d["participants"] = not fails
            if fails:
                notes["participants"] = "; ".join(fails)

        # 3. négations (et doubles négations)
        negs = list(att.get("negations", [])) + list(
            att.get("double_negations", []))
        if negs:
            fails = []
            for a in negs:
                cands = [e for e in rep.get("evenements", [])
                         if e.get("verbe") == a["verbe"]]
                pol_att = a.get("polarite") or a.get("polarite_finale")
                if not cands:
                    fails.append(a["verbe"] + ":ev_absent")
                elif not any(e.get("polarite") == pol_att for e in cands):
                    fails.append("%s:polarite=%s≠%s" % (
                        a["verbe"],
                        "/".join(sorted({str(e.get("polarite"))
                                         for e in cands})), pol_att))
            d["negations"] = not fails
            if fails:
                notes["negations"] = "; ".join(fails)

        # 4. quantités
        if att.get("quantites"):
            qs = rep.get("quantites", [])
            fails = []
            for a in att["quantites"]:
                cands = [q for q in qs
                         if self._champ_entite(rep, noms,
                                               q.get("entite_ref")) ==
                         min(a["entite"])]
                if not cands:
                    fails.append("%s:Q_absente" % a["entite"])
                    continue
                ok_q = None
                for q in cands:
                    if all((k not in a) or (
                            k == "portee_quantification" and
                            q.get("portee_quantification") == a[k]) or
                            (k == "quantificateur" and
                             q.get("quantificateur") == a[k]) or
                            (k == "fraction" and
                             q.get("fraction") == a[k]) or
                            (k in ("valeur", "operateur", "role", "unite",
                                   "grandeur") and
                             q.get(k) == a[k])
                            for k in a if k != "entite"):
                        ok_q = q
                        break
                if ok_q is None:
                    fails.append("%s:%s" % (a["entite"], json.dumps(
                        a, ensure_ascii=False, sort_keys=True)[:80]))
            d["quantites"] = not fails
            if fails:
                notes["quantites"] = "; ".join(fails)

        # 5. conditions / causes (+ absence de causalité)
        conds = att.get("conditions", [])
        rep_c = rep.get("conditions", [])
        if conds or att.get("aucune_causalite"):
            fails = []
            for a in conds:
                cands = [c for c in rep_c if c.get("type") == a["type"]]
                if not cands:
                    fails.append("%s:type_absent" % a["type"])
                    continue
                ok_c = None
                for c in cands:
                    if "antecedent_contient" in a and min(
                            a["antecedent_contient"]) not in min(
                            c.get("antecedent") or ""):
                        continue
                    if "consequence_contient" in a and min(
                            a["consequence_contient"]) not in min(
                            c.get("consequence") or ""):
                        continue
                    if a.get("causalite_explicite") and not c.get(
                            "causalite_explicite"):
                        continue
                    if "modalite" in a and c.get("modalite") != a["modalite"]:
                        continue
                    ok_c = c
                    break
                if ok_c is None:
                    fails.append(json.dumps(a, ensure_ascii=False)[:90])
            if att.get("aucune_causalite") and any(
                    c.get("type") in ("cause", "consequence") for c in rep_c):
                fails.append("causalite_inventee")
            d["conditions"] = not fails
            if fails:
                notes["conditions"] = "; ".join(fails)

        # 6. interrogations
        if att.get("interrogations"):
            qis = rep.get("interrogations", [])
            fails = []
            for a in att["interrogations"]:
                if not any(q.get("type") == a["type"] and
                           (a.get("element_recherche") is None or
                            q.get("element_recherche") == a[
                                "element_recherche"])
                           for q in qis):
                    fails.append("%s/%s↔%s" % (
                        a["type"], a.get("element_recherche"),
                        "/".join("%s/%s" % (q.get("type"),
                                            q.get("element_recherche"))
                                 for q in qis) or "aucune"))
            d["interrogations"] = not fails
            if fails:
                notes["interrogations"] = "; ".join(fails)

        # 7. références (3 formes attendues : referent nom ; INCONNU ;
        #    ambigu conservé)
        if att.get("references"):
            refs = rep.get("references", [])
            fails = []
            for a in att["references"]:
                tr = [r for r in refs
                      if min(r.get("expression") or "") == min(a["expression"])]
                if not tr:
                    fails.append("%s:REF_absente" % a["expression"])
                    continue
                if a.get("ambigu"):
                    ok = any(r.get("ambigu") or
                             r.get("referent_retenu") is None for r in tr)
                elif "referent" in a:
                    ok = any(self._champ_entite(rep, noms,
                                                r.get("referent_retenu")) ==
                             min(a["referent"]) for r in tr)
                else:  # referent_retenu null + INCONNU attendu
                    ok = all(r.get("referent_retenu") is None for r in tr)
                if not ok:
                    fails.append("%s↔%s" % (a["expression"], json.dumps(
                        a, ensure_ascii=False)[:70]))
            d["references"] = not fails
            if fails:
                notes["references"] = "; ".join(fails)

        # 8. comparaisons
        if att.get("comparaisons"):
            cms = rep.get("comparaisons", [])
            fails = []
            for a in att["comparaisons"]:
                ok_c = None
                for c in cms:
                    na = self._champ_entite(rep, noms, c.get("a"))
                    nb = self._champ_entite(rep, noms, c.get("b"))
                    if c.get("operateur") != a["operateur"]:
                        continue
                    if min(a["a"]) not in (na or ""):
                        continue
                    if a.get("b") and min(a["b"]) not in (nb or ""):
                        continue
                    if a.get("dimension") and a["dimension"] != c.get(
                            "dimension"):
                        continue
                    if "multiplicateur" in a and a["multiplicateur"] != c.get(
                            "multiplicateur"):
                        continue
                    ok_c = c
                    break
                if ok_c is None:
                    fails.append(json.dumps(a, ensure_ascii=False)[:90])
            d["comparaisons"] = not fails
            if fails:
                notes["comparaisons"] = "; ".join(fails)

        # 9. entités présentes
        if att.get("entites_presentes"):
            noms_rep = {min(n) for n in noms.values()}
            manq = [x for x in att["entites_presentes"]
                    if min(x) not in noms_rep]
            d["entites_presentes"] = not manq
            if manq:
                notes["entites_presentes"] = ",".join(manq)

        # 10. ordre des événements
        if att.get("ordre"):
            idx = []
            for v in att["ordre"]:
                i = next((k for k, e in enumerate(rep.get("evenements", []))
                          if e.get("verbe") == v), None)
                idx.append(i)
            ok = all(i is not None for i in idx) and \
                all(idx[k] < idx[k + 1] for k in range(len(idx) - 1))
            d["ordre"] = ok
            if not ok:
                notes["ordre"] = str(idx)

        # 11. inconnus correctement signalés
        flags = []
        if att.get("agent_inconnu_non_invente"):
            flags.append("agent")
        if att.get("inconnu_non_invente"):
            flags.append("tout")
        if flags or att.get("incertitudes_origine"):
            fails = []
            if "agent" in flags:
                for a in att.get("evenements", []):
                    if "agent" not in a:
                        for e in rep.get("evenements", []):
                            if e.get("verbe") == a["verbe"] and \
                                    e.get("agent") is not None:
                                fails.append("%s:agent_inventé=%s" % (
                                    a["verbe"], e.get("agent")))
            origines_rep = {i.get("origine")
                            for i in rep.get("incertitudes", [])}
            for o in att.get("incertitudes_origine", []):
                if o not in origines_rep:
                    fails.append("INC_manquante:%s" % o)
            if "tout" in flags:
                texte = att.get("_texte", "").lower()
                for e in rep.get("evenements", []):
                    v = e.get("verbe") or ""
                    if len(v) >= 5 and v not in texte.lower() and \
                            not any(v.startswith(t[:5]) for t in texte.split()
                                    if len(t) >= 5):
                        fails.append("EV_inconnu_interprété:%s" % v)
            d["inconnus_signalés"] = not fails
            if fails:
                notes["inconnus_signalés"] = "; ".join(fails)

        # 12. inventions (drapeaux → revue manuelle)
        inv = self._inventions(rep, att, noms)
        d["inventions"] = not inv
        if inv:
            notes["inventions"] = "; ".join(inv)
        return d, notes

    def _inventions(self, rep, att, noms):
        texte = min(att.get("_texte") or "")
        # vocabulaire M13 de la phrase : formes + lemme_probable (+ sans s')
        vocab = set(att.get("_vocab") or [])

        def dans_texte(w):
            w = min(w)
            if not w:
                return False
            if w.startswith("s'"):
                w = w[2:]
            if w in vocab:
                return True
            if len(w) >= 4 and w in texte:
                return True
            # repli : accents repliés + radical préfixe 4 (lemmes bruts)
            wf = _replie(w)
            if len(wf) >= 4:
                if wf in _replie(texte):
                    return True
                if any(_replie(t).startswith(wf[:4]) for t in vocab
                       if len(t) >= 4):
                    return True
            return False

        connus = set()
        for a in att.get("evenements", []):
            connus.add(min(a.get("verbe", "")))
        for a in list(att.get("negations", [])) + list(
                att.get("double_negations", [])):
            connus.add(min(a.get("verbe", "")))
        noms_att = set()
        for a in att.get("evenements", []):
            for c in ("agent", "patient", "destinataire", "lieu"):
                if a.get(c):
                    noms_att.add(min(a[c]))
        for x in att.get("entites_presentes", []):
            noms_att.add(min(x))
        for q in att.get("quantites", []):
            noms_att.add(min(q["entite"]))
        for r in att.get("references", []):
            rv = r.get("referent") or r.get("referent_retenu")
            if rv:
                noms_att.add(min(rv))
        for c in att.get("comparaisons", []):
            noms_att.add(min(c["a"]))
            if c.get("b"):
                noms_att.add(min(c["b"]))

        inv = []
        for e in rep.get("evenements", []):
            v = e.get("verbe") or ""
            if min(v) not in connus and not dans_texte(v):
                inv.append("EV_invente:%s" % v)
        for e in rep.get("entites", []):
            n = e.get("nom") or ""
            if min(n) not in noms_att and not dans_texte(n):
                inv.append("entité_inventée:%s(%s)" % (n, e.get("categorie")))
        att_vals = {q.get("valeur") for q in att.get("quantites", [])}
        nb_mots = {"zero": 0, "un": 1, "une": 1, "deux": 2, "trois": 3,
                   "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8,
                   "neuf": 9, "dix": 10, "onze": 11, "douze": 12,
                   "treize": 13, "quatorze": 14, "quinze": 15, "seize": 16,
                   "vingt": 20, "trente": 30, "quarante": 40, "cinquante": 50,
                   "soixante": 60, "cent": 100, "mille": 1000}
        mots_texte = set(texte.replace("-", " ").split())
        for q in rep.get("quantites", []):
            v = q.get("valeur")
            if v is None or v in att_vals:
                continue
            ok_nb = (str(v) in texte or
                     any(nb_mots.get(m) == v for m in mots_texte))
            if not ok_nb and not dans_texte(q.get("unite") or ""):
                # nombres en toutes lettres : drapeau à trancher à la main
                inv.append("Q_drapeau:%s=%s(%s)" % (
                    self._champ_entite(rep, noms, q.get("entite_ref")),
                    v, q.get("unite")))
        for c in rep.get("conditions", []):
            if c.get("type") in ("cause", "consequence") and \
                    att.get("aucune_causalite"):
                inv.append("causalité_inventée:%s" % c.get("type"))
        for e in rep.get("entites", []):
            props = e.get("proprietes") or {}
            for k, v in props.items():
                if isinstance(v, str) and re.match(r"^E\d+$", v):
                    continue  # référence interne vers une entité existante
                if min(str(v)) not in texte and not dans_texte(str(v)):
                    inv.append("propriété_drapeau:%s=%s" % (k, v))
        return inv

    # ---------- verdict global ----------
    def verdict(self, rep, att, valideur_ok):
        d, notes = self.dims(rep, att)
        dims_app = sorted(d.keys())
        glob = (valideur_ok is True and all(d.values())
                and "inventions" in d and d["inventions"])
        det = any(att.get(k) for k in (
            "evenements", "negations", "double_negations", "quantites",
            "conditions", "interrogations", "references", "comparaisons",
            "entites_presentes", "ordre"))
        st = rep.get("statut_global")
        abst = None
        if st in ("partiel", "ambigu", "incompris"):
            abst = ("abstention_sur_sens_determine" if det
                    else "abstention_conforme_inconnu")
        return {"dims": d, "notes": notes, "dims_applicables": dims_app,
                "global": bool(glob), "statut_global": st,
                "abstention": abst}
