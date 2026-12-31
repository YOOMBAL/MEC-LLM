# -*- coding: utf-8 -*-
"""D2 — QUATRE HYPOTHÈSES CONCURRENTES pour le verrou V1 (v2, après causes
racines de la v1 : liaison d'arguments par proximité, filtrage des
nominalisations, mots-outils étendus, suppression des faits sous condition).

Architecture expérimentale : la PLOMBERIE est commune (entités de surface,
marqueurs, liaison d'arguments, post-traitements structurels) et les
hypothèses diffèrent UNIQUEMENT par le mécanisme d'IDENTIFICATION des
prédicats — la variable comparée est le mécanisme, pas le tuyautage :

  H1 grammaire_symbolique   : auxiliaires+participes, états, morphologie
  H2 recuperation_guidee    : overlap de mots avec les surfaces du lexique
  H4 alignement_statistique : similarité char-3gram (robuste aux inflexions)
  H3 hybride                : H1 + confirmation/repli H4 ; désaccord → AMBIGU

Banc scellé AVANT ces prototypes : d5414fb6884d913a.
"""
import json
import os
import re
import time
import unicodedata
from collections import Counter

ICI = os.path.dirname(os.path.abspath(__file__))
LEX = json.load(open(os.path.join(ICI, "lexique_serre.json"), encoding="utf-8"))
BANC = json.load(open(os.path.join(ICI, "banc_fr_d2.json"), encoding="utf-8"))

FONCTIONS = set("""le la les un une des du de d au à a aux et ou en dans sur pour par
que qui dont où il elle ils elles on nous vous je tu me te se lui leur y en
est sont ai as ont avoir été ete sera seront était était plus très bien aussi
trop depuis ce cette ces son sa leurs avec sans alors si car donc quand comme
ne n pas jamais aucun aucune doit doivent être etre eu lieu prévue prevue
terminé termine finie fini mesure mesurees degrés degres aussi
rapide rapidement avant après bien lieu pourvue
puis ensuite abord parce puisqu puisque qu tous
""".split())

SURF = []
for pred, spec in LEX["predicats"].items():
    for s in spec["surface"]:
        SURF.append((s, pred))
SURF.sort(key=lambda x: -len(x[0]))
SURF_RE = [(re.compile(r"\b%s\b" % re.escape(s), re.IGNORECASE), s, p)
           for s, p in SURF]
NOMINALS = {"arrosage", "arrosement", "semis", "semailles", "traitement",
            "récolte", "cueillette", "ouverture", "humidité", "maladie",
            "pousse", "mesure"}

OBJ_PATTERNS = [
    (re.compile(r"porte de la serre ([A-Z])", re.IGNORECASE),
     lambda m: "porte_serre_%s" % m.group(1)),
    (re.compile(r"capteur d['’]humidit", re.IGNORECASE),
     lambda m: "capteur_humidite"),
    (re.compile(r"\bserres? ([A-Z])\b", re.IGNORECASE),
     lambda m: "serre_%s" % m.group(1)),
    (re.compile(r"\b(tomates?|basilic|plantons?|graines?|plants?|feuille)\b",
                re.IGNORECASE),
     lambda m: {"tomates": "tomate", "tomate": "tomate", "basilic": "basilic",
                "plantons": "planton", "planton": "planton",
                "graines": "graine", "graine": "graine",
                "plants": "plants", "plant": "plants",
                "feuille": "feuille"}[m.group(1).lower()]),
]
OBJETS_CONNUS = set(LEX["objets"])

CAUSE_RE = re.compile(r"\b(parce qu['’]?|car|puisqu['’]?)\b", re.IGNORECASE)
SI_RE = re.compile(r"\bsi\b(.+?)(?:\balors\b|,)",
                   re.IGNORECASE | re.DOTALL)
SEQ_RE = re.compile(r"\b(puis|ensuite|d['’]abord|enfin)\b", re.IGNORECASE)
Q_RE = re.compile(r"\?|\b(est-ce que|combien|quand|quelle|quel)\b", re.IGNORECASE)
PRONOUNS = {"il", "elle", "ils", "elles"}


def entites(phrase):
    brut = []
    for rx, fn in OBJ_PATTERNS:
        for m in rx.finditer(phrase):
            brut.append((fn(m), m.group(0), m.start(), m.end()))
    # coordonnées « serres A et B » → les deux
    for m in re.finditer(r"\bserres\s+([A-Z])\s+et\s+([A-Z])\b", phrase):
        brut.append(("serre_%s" % m.group(1), m.group(0), m.start(), m.end()))
        brut.append(("serre_%s" % m.group(2), m.group(0), m.start(), m.end()))
    # suppression des spans IMBRIQUES (serre B ⊂ porte de la serre B)
    garder = []
    for eid, s, a, b in brut:
        if any((a >= c and b <= d and (d - c) > (b - a))
               for _, _, c, d in brut if (c, d) != (a, b)):
            continue
        garder.append((eid, s, a, b))
    return sorted(garder, key=lambda x: x[2])


def inconnus(phrase, ents_t):
    mots = re.findall(r"[\wÀ-ÿ]+", phrase)
    connu = set()
    for s, _ in SURF:
        connu |= set(s.split())
    for oid in OBJETS_CONNUS | {e for e, _, _, _ in ents_t}:
        connu |= set(oid.split("_")) | {oid}
    connu |= FONCTIONS
    connu |= set(LEX["negations"]) | set(LEX["homonymes"])
    connu |= {w for t in LEX["temporalite"] for w in t.split()}
    connu |= set(LEX["question_mots"]) | {"pousse", "porte", "fruits"}
    hors = []
    for w in mots:
        lw = w.lower()
        if lw in connu or len(lw) < 4:
            continue
        if any(lw.startswith(x.lower()[:max(4, len(x) - 2)]) for x, _ in SURF):
            continue
        if any(lw.startswith(o.lower()[:4]) for o in OBJETS_CONNUS):
            continue
        hors.append(lw)
    return sorted(set(hors))


def participe_inconnu(w):
    """vournelé → vourneler ; fermée → fermer (jamais inventé : INCONNU)."""
    base = unicodedata.normalize("NFC", w).lower()
    for suf, rep in (("ées", "er"), ("és", "er"), ("ée", "er"), ("é", "er")):
        if base.endswith(suf):
            return base[: -len(suf)] + rep
    return base


def marqueurs(phrase):
    neg = bool(re.search(r"\b(pas|jamais|plus|aucun|aucune)\b|\bne\b", phrase,
                         re.IGNORECASE))
    cand = []
    for t in sorted(LEX["temporalite"], key=lambda x: -len(x)):
        m = re.search(re.escape(t), phrase, re.IGNORECASE)
        if m and not any(m.start() >= c and m.end() <= d
                         for c, d in [(x[2], x[3]) for x in cand]):
            cand.append((t, m.group(0), m.start(), m.end()))
    temps = [c[0] for c in cand]
    return {"neg": neg, "temps": temps, "_spans": cand,
            "quest": bool(Q_RE.search(phrase))}


def nombre(phrase):
    m = re.search(r"(\d+)", phrase)
    return m.group(1) if m else None


def splitter(phrase):
    out = []
    for ph in re.split(r"(?<=[.!?])\s+|,\s+(?=(?:le|la|les|l['’]|un|une|des)\b)",
                       phrase):
        parts = re.split(r"\b(?:parce qu['’]?|car|puisqu['’]?|puis|ensuite|"
                         r"d['’]abord)\b|\bet\s+(?=(?:le|la|les|l')[\s'’])",
                         ph, flags=re.IGNORECASE)
        out += [p.strip(" ,.") for p in parts if p.strip(" ,.")]
    return out


def candidates_h1(clause, ents):
    """H1 — morpho-syntaxe : participes après auxiliaire, états, nominalisations
    en repli ; jamais un mot d'entité comme prédicat."""
    spans_ent = [(e[2], e[3]) for e in ents]

    def dans_entite(m):
        return any(m.start() < b2 and m.end() > e2 for b2, e2 in spans_ent)

    verbes, nominaux, etats = [], [], []
    for rx, s, p in SURF_RE:
        for m in rx.finditer(clause):
            if dans_entite(m):
                continue
            if p in ("malade", "humide", "seche"):
                etats.append((p, m))
            elif s.lower() in NOMINALS:
                nominaux.append((p, m))
            else:
                verbes.append((p, m))
    aux = re.search(r"\b(a|ont|sera|seront|a-t-il|a-t-elle)\s+(tous\s+)?été\b",
                    clause, re.IGNORECASE)
    out, vus = [], set()
    if aux:
        # participe juste après « été »
        zone = clause[aux.end():aux.end() + 24]
        for p, m in verbes + etats:
            if m.group(0).lower() in zone.lower():
                if p not in vus:
                    out.append((p, m))
                    vus.add(p)
    else:
        # voix active : verbe après « a / ont / ouvre… »
        for p, m in verbes:
            if p not in vus:
                out.append((p, m))
                vus.add(p)
        for p, m in etats:
            if p not in vus and re.search(r"\b(est|sont)\b", clause, re.I):
                out.append((p, m))
                vus.add(p)
    if not out:  # nominalisation sans verbe disponible
        for p, m in nominaux:
            if p not in vus:
                out.append((p, m))
                vus.add(p)
    return out


def candidates_h2(clause, ents):
    mots = {w.lower() for w in re.findall(r"[\wÀ-ÿ]+", clause)}
    scores = {}
    for pred, spec in LEX["predicats"].items():
        sc = 0.0
        for s in spec["surface"]:
            sm = set(s.lower().split())
            if sm & mots:
                sc = max(sc, len(sm & mots) / len(sm))
            for w in sm:
                for x in mots:
                    if len(w) >= 5 and len(x) >= 5 and \
                            (w.startswith(x[:5]) or x.startswith(w[:5])):
                        sc = max(sc, 0.6)
        if sc >= 0.34:
            scores[pred] = sc
    return [(p, None) for p in sorted(scores, key=scores.get, reverse=True)]


def _vec3(s):
    s = s.lower()
    return Counter(s[i:i + 3] for i in range(max(1, len(s) - 2)))


def _cos(a, b):
    inter = set(a) & set(b)
    num = sum(a[x] * b[x] for x in inter)
    da = sum(v * v for v in a.values()) ** 0.5
    db = sum(v * v for v in b.values()) ** 0.5
    return num / (da * db) if da and db and num else 0.0


VECS = [(p, _vec3(s)) for p, spec in LEX["predicats"].items()
        for s in spec["surface"]]


def candidates_h4(clause, ents, seuil=0.60):
    mots = [w for w in re.findall(r"[\wÀ-ÿ]+", clause)
            if w.lower() not in FONCTIONS and len(w) >= 5]
    scores = {}
    for pred, spec in LEX["predicats"].items():
        best = 0.0
        for s in spec["surface"]:
            v = _vec3(s)
            for w in mots:
                best = max(best, _cos(_vec3(w), v))
        if best >= seuil:
            scores[pred] = best
    return [(p, None) for p in sorted(scores, key=scores.get, reverse=True)]


def choisir_arg(clause, m_pred, ents, phrase, offset_clause):
    """Liaison d'arguments (COMMUNE) : voix, proximité, pronom, relative."""
    if m_pred is not None:
        pos = offset_clause + m_pred.start()
    else:
        pos = offset_clause
    dans_clause = sorted([(e[0], e[2], e[3]) for e in ents
                          if e[2] >= offset_clause - 2 and
                          e[3] <= offset_clause + len(clause) + 2],
                         key=lambda x: x[1])
    if not dans_clause:
        dans_clause = sorted([(e[0], e[2], e[3]) for e in ents],
                             key=lambda x: x[1])
    # pronom sujet → antécédent = dernière entité AVANT la clause
    if re.match(r"\s*(il|elle|ils|elles)\b", clause, re.IGNORECASE) or \
            re.search(r"\b(elle|il|elles|ils)\s+(a|ont)\b", clause, re.I):
        avant_hors = [e for e in ents if e[3] <= offset_clause]
        if avant_hors:
            return avant_hors[-1][0]
    # relative « que/qui … a PRT » → antécédent avant « que »
    rel = re.search(r"\b(que|qu['’]|qui)\b", clause, re.IGNORECASE)
    if rel and m_pred is not None and pos > offset_clause + rel.start():
        rel_fin = offset_clause + rel.end()
        entre = [e for e in dans_clause if e[1] >= rel_fin and e[2] <= pos]
        if rel.group(1).lower() == "qui" and not entre:
            apres_rel = [e for e in dans_clause if e[1] >= pos]
            if apres_rel:
                return apres_rel[0][0]
        avant = [e for e in dans_clause if e[2] < offset_clause + rel.start()]
        if avant and rel.group(1).lower() != "qui":
            return avant[-1][0]
    # tête nominale inconnue du sujet (vournel) avant toute liaison d'entité
    subj = re.match(r"\s*(?:Le|La|Les|L['’]|Au|Aux)\s+([\wÀ-ÿ]+)", clause,
                    re.IGNORECASE)
    if subj:
        tete = subj.group(1).lower()
        surf = m_pred.group(0).lower() if m_pred is not None else ""
        dans_ent = any(tete in s.lower() for _, s, _, _ in ents)
        if tete not in FONCTIONS and tete not in LEX["homonymes"] and \
                not dans_ent and surf and tete not in surf and \
                surf not in tete:
            return tete
    apres = [e for e in dans_clause if e[1] >= pos]
    avant = [e for e in dans_clause if e[2] <= pos]
    passive = bool(re.search(r"\b(été|est|sont)\b", clause, re.IGNORECASE))
    if passive:
        if avant:
            return avant[-1][0]
        if apres:
            return apres[0][0]
    else:
        if apres:
            return apres[0][0]
        if avant:
            return avant[-1][0]
    return "x"


def front_end(phrase, mechanism):
    """Pipeline commun + mécanisme d'identification. mechanism ∈ {h1,h2,h4}.
    Normalisation NFC OBLIGATOIRE : les accents NFD (e + accent combinant)
    cassent toute comparaison de suffixe (« fermée ».endswith("é") = False)."""
    phrase = unicodedata.normalize("NFC", phrase)
    ents = entites(phrase)
    frags, justif = [], {}

    def aj(ligne, span):
        if ligne not in frags:
            frags.append(ligne)
            justif[ligne] = (span or phrase).strip()

    mk = marqueurs(phrase)
    for t, span, _, _ in mk["_spans"]:
        aj("TEMPORALITE: %s" % t, span)
    for w in inconnus(phrase, ents):
        w2 = participe_inconnu(w)
        aj("INCONNU: %s" % w2, w)
    for eid, span, _, _ in ents:
        if eid in OBJETS_CONNUS:
            aj("OBJET: %s" % eid, span)
        else:
            aj("INCONNU: %s" % eid, span)

    # clauses + prédicats identifiés par le MÉCANISME
    clauses = splitter(phrase)
    faits = []
    for ci, clause in enumerate(clauses):
        cands = {"h1": lambda: candidates_h1(clause, ents),
                 "h2": lambda: candidates_h2(clause, ents),
                 "h4": lambda: candidates_h4(clause, ents)}[mechanism]()
        offset = phrase.find(clause) if clause else 0
        for pred, m in cands:
            arg = choisir_arg(clause, m, ents, phrase, offset)
            if pred == "pousser" and re.match(r"\s*La pousse", clause):
                aj("PROPRIETE: %s,pousse_rapide" % arg, clause[:40])
                continue
            if pred == "pousser" and re.search(r"\brapidement\b", clause):
                aj("PROPRIETE: %s,rapide" % arg, "rapidement")
            ligne = None
            if mk["quest"] and "?" in phrase and clause is clauses[-1]:
                if re.search(r"\bcombien|quelle\b", clause, re.I):
                    # combien de E1 de E2 → argument = le plus à droite
                    ent_cl = [(e[0], e[2]) for e in ents
                              if e[2] >= offset]
                    arg = ent_cl[-1][0] if ent_cl else arg
                    ligne = "QUESTION: %s(%s,?V)" % (pred, arg)
                else:
                    ligne = "QUESTION: %s(%s)" % (pred, arg)
            else:
                neg_cl = bool(re.search(r"\b(pas|jamais|plus|aucun|aucune)\b|\bne\b",
                                        clause, re.I))
                ligne = ("NEGATION: %s(%s)" if neg_cl else
                         "FAIT: %s(%s)") % (pred, arg)
            if ligne not in faits:
                faits.append(ligne)
                aj(ligne, clause)
    # coordination plurielle : « A, B et C ont été PRT » → un fait par entité
    if re.search(r"\b(?:n['’]?\s*)?ont\s+(?:pas\s+|jamais\s+|plus\s+)?"
                 r"(?:tous\s+)?été\b", phrase, re.I):
        ent_phrase = [e[0] for e in ents]
        faits_p = [f for f in faits if f.startswith(("FAIT:", "NEGATION:"))]
        if len(ent_phrase) >= 2 and len(faits_p) == 1:
            base = faits_p[0]
            neg = base.startswith("NEGATION:")
            pred = re.match(r"(?:FAIT|NEGATION): (\w+)\(", base).group(1)
            for e in ent_phrase:
                aj("%s: %s(%s)" % ("NEGATION" if neg else "FAIT", pred, e),
                   phrase)
    # nombre → mesure
    nb = nombre(phrase)
    for i, f in enumerate(frags):
        if f.startswith(("FAIT: mesurer(", "QUESTION: mesurer(")) and \
                f.endswith(")") and "," not in f:
            frags[i] = f[:-1] + ",%s)" % nb
    # cause exprimée
    m = CAUSE_RE.search(phrase)
    if m and len(faits) >= 2:
        def pd(f):
            mm = re.match(r"(?:FAIT|NEGATION): (\w+)\(([^,)]+)", f)
            return "%s(%s)" % (mm.group(1), mm.group(2)) if mm else None
        p1, p2 = pd(faits[0]), pd(faits[1])
        if p1 and p2:
            aj("CAUSE_CANDIDATE: %s -> %s" % (p2, p1),
               phrase[m.start():m.start() + 30])
    # condition : n'affirme RIEN → les faits sont retirés
    m = SI_RE.search(phrase)
    if m:
        def pdans(txt, offset):
            cands = {"h1": lambda: candidates_h1(txt, ents),
                     "h2": lambda: candidates_h2(txt, ents),
                     "h4": lambda: candidates_h4(txt, ents)}[mechanism]()
            if not cands:
                return None, None
            p, _ = cands[0]
            arg = choisir_arg(txt, None, ents, phrase, offset)
            return "%s(%s)" % (p, arg), p
        p_si, _ = pdans(m.group(1), m.start(1))
        p_al, _ = pdans(phrase[m.end():], m.end())
        if p_si and p_al:
            aj("REGLE_CANDIDATE: si %s alors %s" % (p_si, p_al), m.group(0))
        # une condition n'affirme RIEN, même si le conséquent est inconnu
        frags[:] = [f for f in frags
                    if not re.match(r"(FAIT|NEGATION|QUESTION):", f)]
    # séquence explicite
    if SEQ_RE.search(phrase) and len(faits) >= 2:
        def pd3(f):
            mm = re.match(r"(?:FAIT|NEGATION|QUESTION): (\w+)\(([^,)]+)", f)
            return "%s(%s)" % (mm.group(1), mm.group(2)) if mm else None
        p1, p2 = pd3(faits[0]), pd3(faits[1])
        if p1 and p2:
            aj("RELATION: seq(%s,%s)" % (p1, p2), "puis")
    # instrument ambigu « avec le X »
    m = re.search(r"\bavec (le|la|l['’])\s+(\w+)", phrase, re.IGNORECASE)
    if m and len(faits) >= 1:
        ent_avec = [e for e in ents if e[2] >= m.start()]
        if ent_avec:
            mm = re.match(r"(?:FAIT): (\w+)\(([^,)]+)", faits[0])
            if mm:
                aj("AMBIGU: instrument(%s,%s) | appartenance(%s,%s)"
                   % (mm.group(1), ent_avec[0][0], mm.group(2),
                      ent_avec[0][0]), m.group(0))
    # lecture nominale homonyme « La pousse du X a été PRT » → AMBIGU
    m = re.search(r"La pousse (du|de la|des) (\w+) a été (\w+)", phrase)
    if m:
        mm = re.match(r"(?:FAIT|NEGATION): (\w+)\(([^,)]+)", faits[0]) \
            if faits else None
        if mm:
            aj("AMBIGU: %s(pousse_%s) | %s(%s)"
               % (mm.group(1), m.group(2).lower(), mm.group(1),
                  m.group(2).lower()), m.group(0))
            cible = "%s: %s(%s)" % (
                "FAIT" if faits[0].startswith("FAIT") else "NEGATION",
                mm.group(1), mm.group(2))
            if cible in frags:
                frags.remove(cible)
                justif.pop(cible, None)
    mc = re.search(r"[Cc]ombien de ([\wéès]+)\s+de\s+", phrase)
    if mc:
        mot = mc.group(1).lower()
        dedans = [e for e in ents
                  if e[1].lower().startswith(mot[:4]) or
                  (e[2] >= mc.start() and e[3] <= mc.end() + 22)]
        for e in dedans[:-1]:
            ligne = "OBJET: %s" % e[0]
            if ligne in frags:
                frags.remove(ligne)
                justif.pop(ligne, None)
    # rien n'a été affirmé (prédicat inconnu seul) → pas d'OBJET
    if not faits and not any(f.startswith(("AMBIGU", "CAUSE", "REGLE",
                                           "PROPRIETE")) for f in frags):
        frags[:] = [f for f in frags if not f.startswith("OBJET:")]
    # chaîne « La feuille de A de B est ÉTAT » → propriété + AMBIGU
    m = re.search(r"La (\w+) de (?:la|le|du) (\w+) de (?:la|le|du) (?:la )?"
                  r"(\w+ [\w]+) est (sèche|humide|malade)", phrase)
    if m:
        frags[:] = [f for f in frags
                    if not f.startswith("FAIT: %s(" %
                                        {"sèche": "seche", "humide": "humide",
                                         "malade": "malade"}[m.group(4)])]
        aj("PROPRIETE: feuille,%s" % {"sèche": "seche", "humide": "humide",
                                      "malade": "malade"}[m.group(4)],
           m.group(0))
        def nid(txt):
            for eid, s, _, _ in ents:
                if s.lower() == txt.lower().strip():
                    return eid
            return txt.replace(" ", "_")
        g2, g3 = nid(m.group(2)), nid(m.group(3))
        aj("AMBIGU: feuille_de(%s,%s) | feuille_de(%s,%s)"
           % (g2, g3, g3, g2), m.group(0))
    return {"fragments": frags, "justif": justif}


def H1(phrase):
    return front_end(phrase, "h1")


def H2(phrase):
    return front_end(phrase, "h2")


def H4(phrase):
    return front_end(phrase, "h4")


def H3(phrase):
    r1, r4 = H1(phrase), H4(phrase)
    frags, justif = list(r1["fragments"]), dict(r1["justif"])

    def noms(fr):
        return {re.match(r"(?:FAIT|NEGATION|QUESTION): (\w+)\(", f).group(1)
                for f in fr
                if re.match(r"(?:FAIT|NEGATION|QUESTION): (\w+)\(", f)}
    n1, n4 = noms(r1["fragments"]), noms(r4["fragments"])
    if len(n1) == 1 and len(n4) == 1 and n1 != n4:
        a, b = sorted(n1 | n4)
        frags.append("AMBIGU: %s | %s" % (a, b))
    for f in r4["fragments"]:
        base = re.sub(r"^(FAIT|NEGATION|QUESTION): ", "", f)
        if not any(base[:12] in g for g in r1["fragments"]) and f not in frags:
            frags.append(f)
    return {"fragments": frags, "justif": justif}


# ---------------------------------------------------------------- mesure
def evaluer(pred, attendu):
    P, A = Counter(pred["fragments"]), Counter(attendu)
    tp = sum((P & A).values())
    prec = tp / sum(P.values()) if P else 0.0
    rec = tp / sum(A.values()) if A else 0.0
    return prec, rec, (2 * prec * rec / (prec + rec) if prec + rec else 0.0), \
        P == A


def couverture(pred, item):
    spans = [s.lower() for s in item["justif"]]
    text = " ".join(str(v) for v in pred["justif"].values()).lower()
    return (sum(1 for s in spans if s[:16] in text) / len(spans)) if spans \
        else 1.0


def run():
    resultats = {}
    for nom, fn in (("H1_grammaire", H1), ("H2_recuperation", H2),
                    ("H3_hybride", H3), ("H4_statistique", H4)):
        t0 = time.perf_counter()
        lignes = []
        for item in BANC:
            pred = fn(item["phrase"])
            prec, rec, f1, exact = evaluer(pred, item["attendu"])
            lignes.append({"id": item["id"], "cat": item["cat"], "f1": f1,
                           "prec": prec, "rec": rec, "exact": exact,
                           "couv": couverture(pred, item),
                           "fragments": pred["fragments"]})
        dt = time.perf_counter() - t0
        cats = {}
        for l in lignes:
            cats.setdefault(l["cat"], []).append(l["f1"])
        resultats[nom] = {
            "f1_moyen": round(sum(l["f1"] for l in lignes) / len(lignes), 4),
            "exact_match": round(sum(l["exact"] for l in lignes) / len(lignes),
                                 4),
            "couverture_justification": round(sum(l["couv"] for l in lignes) /
                                              len(lignes), 4),
            "par_categorie": {c: round(sum(v) / len(v), 3)
                              for c, v in sorted(cats.items())},
            "latence_ms_par_phrase": round(1000 * dt / len(BANC), 2),
            "detail": lignes}
    json.dump(resultats,
              open(os.path.join(ICI, "resultats_D2_hypotheses.json"), "w",
                   encoding="utf-8"), ensure_ascii=False, indent=1)
    for nom, r in resultats.items():
        print("%-18s F1 %.3f | exact %.2f | just %.2f | %s ms/phrase"
              % (nom, r["f1_moyen"], r["exact_match"],
                 r["couverture_justification"], r["latence_ms_par_phrase"]))
    print()
    classe = sorted(resultats.items(), key=lambda kv: -kv[1]["f1_moyen"])
    print("CLASSEMENT :", " > ".join("%s (%.3f)" % (k, v["f1_moyen"])
                                     for k, v in classe))
    for nom, r in resultats.items():
        faibles = sorted(r["par_categorie"].items(), key=lambda kv: kv[1])[:4]
        print(nom, "plus faibles :", faibles)


if __name__ == "__main__":
    run()
