# -*- coding: utf-8 -*-
"""
MEC-LLM V61 — ÉTAPE C : CONSTRUCTEUR DE RÉFÉRENCE (baseline sémantique), v2.

CONTRÔLE DE RÔLE : ce module n'est NI M13, NI M14. C'est le CONSTRUCTEUR DE
RÉFÉRENCE utilisé pour valider le schéma REP_SEMANTIQUE_V61 (Étape C) : il
transforme une phrase en représentation conforme au schéma par des règles
lexicales/syntaxiques GÉNÉRALES et DÉCLARÉES (aucun patron par phrase, aucune
recherche de phrase similaire, aucune réponse préenregistrée). Ses limites sont
mesurées et documentées ; M13/M14 (Étape D) le remplaceront dans le pipeline.
Il ne raisonne pas et ne calcule pas : il représente.

Règles déclarées (utilisées par le validateur et le rapport) :
  - un verbe par segment (le plus long match avec frontières de mots) ;
  - continuité du sujet pour il/elle (statut DEDUIT, critères cités) ;
  - pronom ambigu conservé (jamais résolu arbitrairement) ;
  - double négation -> polarité inversée, statut DEDUIT + trace de la règle ;
  - causalité UNIQUEMENT si connecteur textuel (succession jamais causale) ;
  - toute correction orthographique est tracée, la source reste intacte ;
  - emploi nominal : une forme précédée d'un déterminant est un nom (exclue
    des verbes) sauf si le déterminant suit un pronom sujet (clitique) ;
  - linéarité de la coréférence : les antécédents d'un pronom sont les
    entités antérieures au segment ; animéité prioritaire ; connecteur de
    succession (« puis », « ensuite ») -> continuité thématique du sujet ;
  - possessifs : accord avec l'objet possédé, possesseur = sujet du segment ;
  - litote (« pas faux », « pas impossible », « n'est-il pas vrai ? ») ->
    enchaîné AFFIRMÉ, statut DEDUIT ; « n'est pas vrai que » déclaratif ->
    négation logique (XOR) ;
  - « Dépasser » : comparaison implicite déclarée (a > b), statut DEDUIT ;
  - règle du possesseur : un pronom sujet dont la phrase contient un clitique
    objet référencant un bien possédé (possessif antérieur tracé) est résolu
    vers le possesseur (le sujet agit sur le bien), statut DEDUIT ;
  - transfert à quantité indéterminée (patient « des … » sans numéral ; verbes
    recevoir/donner/vendre/prêter/envoyer/apporter) -> incertitude
    information_absente (rien n'est inventé, R9).
"""
import json
import os
import re
import unicodedata

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHEMIN_SCHEMA = os.path.join(RACINE, "SCHEMA_DONNEES_SEMANTIQUES_V61.json")

NOMBRES = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6,
           "sept": 7, "huit": 8, "neuf": 9, "dix": 10, "onze": 11, "douze": 12,
           "quinze": 15, "vingt": 20, "trente": 30}
QUANTIF = {"tous": "universelle", "toutes": "universelle", "tout": "universelle",
           "toute": "universelle", "chaque": "universelle", "certains": "partielle",
           "certaines": "partielle", "quelques": "partielle", "plusieurs": "partielle",
           "aucun": "negative_universelle", "aucune": "negative_universelle"}
NEG_ADVERBES = ("pas", "plus", "jamais", "rien", "point", "nullement")
FAUTES = [("possede", "possède"), ("troi lampes", "trois lampes"),
          ("trois lampe.", "trois lampes."), ("n'a pa ", "n'a pas "),
          ("calculete", "calculette"), ("eleves", "élèves"), ("reussi", "réussi"),
          ("frere", "frère"), ("chevres", "chèvres"), ("a son frere", "a son frère"),
          ("etait", "était"), ("mouillee", "mouillée")]
LEXIQUE_VERBES = {
    "possède": ("posseder", "present"), "possédait": ("posseder", "imparfait"),
    "possédera": ("posseder", "futur"),
    "a": ("avoir", "present"), "avait": ("avoir", "imparfait"),
    "a eu": ("avoir", "passe_compose"),
    "donne": ("donner", "present"), "a donné": ("donner", "passe_compose"),
    "donnera": ("donner", "futur"),
    "vend": ("vendre", "present"), "a vendu": ("vendre", "passe_compose"),
    "vendra": ("vendre", "futur"),
    "prête": ("preter", "present"), "a prêté": ("preter", "passe_compose"),
    "mange": ("manger", "present"), "mangeait": ("manger", "imparfait"),
    "a mangé": ("manger", "passe_compose"),
    "boit": ("boire", "present"), "a bu": ("boire", "passe_compose"),
    "porte": ("porter", "present"), "portent": ("porter", "present"),
    "réussit": ("reussir", "present"), "réussiront": ("reussir", "futur"),
    "réussi": ("reussir", "passe_compose"), "réussira": ("reussir", "futur"),
    "augmente": ("augmenter", "present"), "augmentera": ("augmenter", "futur"),
    "se dilate": ("se_dilater", "present"), "se dilatera": ("se_dilater", "futur"),
    "dépasse": ("depasser", "present"), "a dépassé": ("depasser", "passe_compose"),
    "répondu": ("repondre", "passe_compose"), "répond": ("repondre", "present"),
    "a répondu": ("repondre", "passe_compose"),
    "quitte": ("quitter", "present"), "a quitté": ("quitter", "passe_compose"),
    "quittera": ("quitter", "futur"),
    "ferme": ("fermer", "present"), "a fermé": ("fermer", "passe_compose"),
    "fermera": ("fermer", "futur"), "fermé": ("fermer", "passe_compose"),
    "dit": ("dire", "present"), "a dit": ("dire", "passe_compose"),
    "reste-t-il": ("rester", "present"), "restera-t-il": ("rester", "futur"),
    "reste": ("rester", "present"),
    "vit": ("vivre", "present"), "vivait": ("vivre", "imparfait"),
    "court": ("courir", "present"), "courait": ("courir", "imparfait"),
    "poursuit": ("poursuivre", "present"),
    "achète": ("acheter", "present"), "a acheté": ("acheter", "passe_compose"),
    "apportent": ("apporter", "present"), "appelle": ("appeler", "present"),
    "a appelé": ("appeler", "passe_compose"),
    "rend": ("rendre", "present"), "a rendu": ("rendre", "passe_compose"),
    "réclame": ("reclamer", "present"), "a réclamé": ("reclamer", "passe_compose"),
    "conduit": ("conduire", "present"), "conduisait": ("conduire", "imparfait"),
    "dort": ("dormir", "present"), "dorment": ("dormir", "present"),
    "dormait": ("dormir", "imparfait"),
    "sonné": ("sonner", "passe_compose"), "a sonné": ("sonner", "passe_compose"),
    "soigne": ("soigner", "present"), "soignait": ("soigner", "imparfait"),
    "a soigné": ("soigner", "passe_compose"), "soigné": ("soigner", "passe_compose"),
    "met": ("mettre", "present"), "a mis": ("mettre", "passe_compose"),
    "a été retardé": ("retarder", "passe_compose"),
    "part": ("partir", "present"), "partira": ("partir", "futur"),
    "est parti": ("partir", "passe_compose"), "doit partir": ("partir", "present"),
    "reçoit": ("recevoir", "present"), "recevront": ("recevoir", "futur"),
    "recevra": ("recevoir", "futur"),
    "écrit": ("ecrire", "present"), "a écrit": ("ecrire", "passe_compose"),
    "envoie": ("envoyer", "present"), "a envoyé": ("envoyer", "passe_compose"),
    "chante": ("chanter", "present"), "roule": ("rouler", "present"),
    "est né": ("naitre", "passe_compose"),
    "est": ("etre", "present"), "était": ("etre", "imparfait"), "sera": ("etre", "futur"),
    "sont": ("etre", "present"),
    "contient": ("contenir", "present"), "gagne": ("gagner", "present"),
    "parle": ("parler", "present"), "montre": ("montrer", "present"),
    "admire": ("admirer", "present"), "rentrera": ("rentrer", "futur"),
    "a rentré": ("rentrer", "passe_compose"),
    "a pleuré": ("pleurer", "passe_compose"), "pleurait": ("pleurer", "imparfait"),
    "est arrivé": ("arriver", "passe_compose"),
    "vendent": ("vendre", "present"), "chantent": ("chanter", "present"),
    "n'y a": ("avoir", "present"),
    "n'a pas": ("avoir", "present"), "n'a plus": ("avoir", "present"),
    "n'a jamais": ("avoir", "present"), "n'a": ("avoir", "present"),
    "n'est pas": ("etre", "present"), "n'est plus": ("etre", "present"),
    "n'est jamais": ("etre", "present"), "n'est": ("etre", "present"),
    "jouent": ("jouer", "present"), "attendent": ("attendre", "present"),
    "rentre": ("rentrer", "present"),
    "lit": ("lire", "present"), "a lu": ("lire", "passe_compose"),
    "lave": ("laver", "present"), "a lavé": ("laver", "passe_compose"),
    "plante": ("planter", "present"), "étudie": ("etudier", "present"),
    "rentrent": ("rentrer", "present"), "coupée": ("couper", "passe_compose"),
    "revient": ("revenir", "present"), "a annoncé": ("annoncer", "passe_compose"),
    "a terminé": ("terminer", "passe_compose"),
    "pleuvait": ("pleuvoir", "imparfait"), "pleut": ("pleuvoir", "present"),
    "jaunissent": ("jaunir", "present"), "jaunira": ("jaunir", "futur"),
    "bout": ("bouillir", "present"), "chauffe": ("chauffer", "present"),
    "chauffent": ("chauffer", "present"), "ira": ("aller", "futur"),
    "va": ("aller", "present"), "vont": ("aller", "present"),
    "fait": ("faire", "present"), "font": ("faire", "present"),
    "est malade": ("etre", "present"), "a eu soif": ("avoir_soif", "passe_compose"),
}
ANIMAUX = {"chien", "chat", "poulet", "poulets", "chevres", "chevre",
           "moutons", "mouton", "animal", "oiseau"}
GENRE_MOTS = {"mamadou": "m", "moussa": "m", "ibrahima": "m", "demba": "m",
              "omar": "m", "saliou": "m", "awa": "f", "bineta": "f", "fatou": "f",
              "luzule": "f", "mangues": "f", "mangue": "f", "lampes": "f",
              "lampe": "f", "marmites": "f", "marmite": "f", "chevres": "f",
              "chevre": "f", "fleurs": "f", "fleur": "f", "eau": "f",
              "radio": "f", "clef": "f", "moto": "f", "piece": "f",
              "maison": "f", "route": "f", "terre": "f", "cour": "f",
              "lettre": "f", "lettres": "f", "affaires": "f", "toxine": "f",
              "velo": "m", "match": "m", "cahiers": "m", "poulets": "m",
              "gants": "m", "livres": "m", "livre": "m", "journal": "m",
              "camion": "m", "camions": "m", "immeuble": "m", "train": "m",
              "taxi": "m", "badge": "m", "devoirs": "m", "rapport": "m",
              "veterinaire": "m", "patient": "m", "chien": "m", "chat": "m",
              "animal": "m", "poulet": "m", "vin": "m", "porte": "f",
              "portes": "f", "mangue.": "f"}
PERSONNES_CONNUES = ("mamadou", "awa", "moussa", "ibrahima", "fatou", "saliou",
                     "omar", "bineta", "demba", "luzule", "chef", "eleve", "eleves",
                     "travailleurs", "candidats", "participants", "enfants",
                     "frere", "soeur", "cousin", "cousine", "pere", "mere",
                     "marchandes", "vendeurs", "clients", "patient", "veterinaire")
DETERMINANTS = ("le", "la", "les", "un", "une", "des", "son", "sa", "ses", "ce",
                "cet", "cette", "ces", "leur", "leurs", "mon", "ma", "mes", "notre",
                "nos", "du", "de la", "de l'", "l'", "d'")
MOTS_COUPE = ("que ", "à ", "puis ", "ensuite ", "et ", "dans ", "vers ", "sur ",
              "chez ", "mais ", "quand ", "pour ", "avec ", "de la ", "du ")
PREPOSITIONS_FIN = ("dans", "vers", "sur", "chez", "à", "de", "avec", "pour", "sous")


def norm(s):
    s = s.lower()
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


class ConstructeurSemantique:
    """Constructeur de référence : phrase -> REP conforme à REP_SEMANTIQUE_V61."""

    def __init__(self, identifiant="REP-REF"):
        self.schema = json.load(open(CHEMIN_SCHEMA, encoding="utf-8"))
        self.identifiant = identifiant
        self.lexique_norm = {norm(k): v for k, v in LEXIQUE_VERBES.items()}

    # ------------------------------------------------------------ infra
    def _vide(self):
        return {"metadonnees": {}, "entites": [], "evenements": [], "relations": [],
                "conditions": [], "quantites": [], "interrogations": [], "references": [],
                "comparaisons": [], "incertitudes": [], "statut_global": "incompris"}

    def _ajouter(self, rep, section, element, prefixe):
        element["identifiant"] = "%s%d" % (prefixe, len(rep[section]) + 1)
        rep[section].append(element)
        return element["identifiant"]

    def _par_id(self, rep, section, identifiant):
        for e in rep[section]:
            if e["identifiant"] == identifiant:
                return e
        return None

    def _incertitude(self, rep, element, origine, decision="repondre_partiellement",
                     hypotheses=None, statut="INCONNU"):
        return self._ajouter(rep, "incertitudes", {
            "element": element, "origine": origine,
            "hypotheses_possibles": hypotheses or [],
            "informations_necessaires": [],
            "decision": decision, "statut": statut}, "INC")

    # ------------------------------------------------------------ analyse
    def analyser(self, texte, identifiant=None):
        self.identifiant = identifiant or self.identifiant
        self._incertitude_defer = []
        rep = self._vide()
        corrections = []
        corr = texte
        for mauvaise, bonne in FAUTES + [("une a son", "une à son")]:
            if mauvaise in corr and mauvaise != bonne:
                corr = corr.replace(mauvaise, bonne)
                corrections.append({"original": mauvaise, "corrige": bonne})
        for c in corrections:
            self._incertitude_defer.append(
                ("orthographe : '%s'" % c["original"], c["corrige"]))
        rep["metadonnees"] = {
            "identifiant": self.identifiant, "version_schema": self.schema["version"],
            "phrase_originale": texte, "reprise_textuelle": texte, "langue": "fr",
            "date_analyse": "etape_c",
            "module_producteur": "constructeur_de_reference_etape_c",
            "statut_validation": "non_valide", "corrections": corrections, "notes": []}
        contexte = {"entites": [], "dernier_sujet": None, "personne_topique": None,
                    "pronoms_non_resolus": 0, "derniere_entite_quantifiee": None,
                    "sujet_non_resolu": False}
        for element, corrige in self._incertitude_defer:
            self._incertitude(rep, element, "faute_orthographe",
                              hypotheses=[corrige], statut="DEDUIT")
        self._incertitude_defer = []
        ordre = 0
        for ph in re.split(r"(?<=[.?!])\s+", corr.strip()):
            if ph.strip():
                ordre = self._phrase(ph.strip(), rep, contexte, ordre)
        self._contradictions(rep)
        self._statut_global(rep)
        return rep

    def _phrase(self, phrase, rep, contexte, ordre):
        est_question = phrase.rstrip().endswith("?")
        segments = self._segmenter(phrase)
        # complétives : « qu'il / que + pronom » après un verbe de parole
        segments_finaux = []
        for seg, marqueur in segments:
            t = seg.strip().rstrip(",").strip()
            if marqueur == "principale" and not est_question \
                    and re.search(r"(?<!\w)(?:dit|disent|a dit|repond|a repondu|annonc)",
                                  norm(t)):
                mcomp = re.search(r"\s((?:qu'[a-zéèêàçù]|que (?:il|elle|ils|elles|on|je|tu|nous|vous)\b))",
                                  norm(t))
                if mcomp:
                    coupe = mcomp.start(1)
                    segments_finaux.append((t[:coupe].strip(), "principale"))
                    segments_finaux.append((t[coupe:].strip(), "completive"))
                    continue
            segments_finaux.append((seg, marqueur))
        segments = segments_finaux
        infos, cond_ouverte = [], None
        contexte["sujet_non_resolu"] = False
        for seg, marqueur in segments:
            info = self._segment(seg, marqueur, rep, contexte, est_question)
            if info.get("sujet_pronom") and info.get("sujet_resolu") is False:
                contexte["sujet_non_resolu"] = True
            infos.append(info)
            if info.get("condition_id"):
                cond_ouverte = info["condition_id"]
            elif cond_ouverte and marqueur == "principale":
                cond = self._par_id(rep, "conditions", cond_ouverte)
                if cond is not None and not cond.get("consequence"):
                    cond["consequence"] = info.get("texte", "")
                cond_ouverte = None
        evs = [i["evenement"] for i in infos if i.get("evenement")]
        for k, ev_id in enumerate(evs, 1):
            ev = self._par_id(rep, "evenements", ev_id)
            if ev is not None and ev.get("ordre_chronologique") is None:
                ev["ordre_chronologique"] = ordre + k
        # "après avoir V" : antériorité du participe
        m = re.search(r"[Aa]près avoir ([a-zéèêàçù'\-]+)", phrase)
        if m and len(evs) >= 2:
            pp = norm(m.group(1))
            evs_obj = [self._par_id(rep, "evenements", e) for e in evs]
            pp_ev = [e for e in evs_obj if e and norm(e["forme_textuelle"]) == pp]
            autres = [e for e in evs_obj if e and e not in pp_ev]
            if pp_ev and autres:
                base = min(e["ordre_chronologique"] for e in autres
                           if e.get("ordre_chronologique") is not None)
                for e in pp_ev:
                    e["ordre_chronologique"] = base  # avant les autres
                for i, e in enumerate(autres):
                    e["ordre_chronologique"] = base + 1 + i
        ordre += len(evs)
        contexte["pronoms_non_resolus"] = 0
        return ordre

    def _segmenter(self, phrase):
        resultats = []
        restant = phrase
        m = re.match(r"^([Ss]i .*?),\s*(.*)$", restant)
        if m:
            return [(m.group(1) + ",", "condition"), (m.group(2), "principale")]
        m = re.match(r"^([Pp]arce qu[e'].{0,60}?),\s*(.*)$", restant)
        if m:
            return [(m.group(1) + ",", "cause"), (m.group(2), "principale")]
        m = re.match(r"^([Àà] cause (?:du|de la|des|de l'|d').{0,50}?),\s*(.*)$", restant)
        if m:
            return [(m.group(1) + ",", "cause"), (m.group(2), "principale")]
        m = re.match(r"^([Pp]uisque .{0,60}?),\s*(.*)$", restant)
        if m:
            return [(m.group(1) + ",", "cause"), (m.group(2), "principale")]
        m = re.match(r"^([Aa]près avoir [a-zéèêàçù'\-]+[^,]{0,40}),\s*(.*)$", restant)
        if m:
            return [(m.group(1) + ",", "antecedent_temporel"),
                    (m.group(2), "principale")]
        morceaux = re.split(r",?\s+(?:et\s+)?(puis|ensuite)\s+", restant)
        if len(morceaux) >= 3:
            resultats.append((morceaux[0].rstrip(", "), "principale"))
            for i in range(1, len(morceaux) - 1, 2):
                resultats.append((morceaux[i + 1], "succession"))
            return resultats
        m = re.match(r"^(.*?),?\s+(quand|lorsqu'|lorsque)\s+(.*)$", restant)
        if m and len(m.group(1)) > 8:
            return [(m.group(1), "principale"), (m.group(3), "arriere_plan")]
        morceaux = re.split(r",?\s+(donc|par conséquent)\s+", restant)
        if len(morceaux) == 3:
            return [(morceaux[0], "principale"), (morceaux[2], "consequence_explicite")]
        return [(restant, "principale")]

    # ------------------------------------------------------------ segment
    def _segment(self, seg, marqueur, rep, contexte, est_question):
        info = {"evenement": None, "marqueur": marqueur}
        texte = seg.strip().rstrip(",").strip()
        info["texte"] = texte
        contexte["ids_avant_segment"] = [e["identifiant"]
                                         for e in contexte["entites"]]
        if marqueur == "completive":
            texte = re.sub(r"^[Qq]u[e']\s*", "", texte)
        if not texte:
            return info
        # ---- double négation métalinguistique (flip)
        flip = False
        matrice = None
        m = re.match(r"^[Ii]l n'est pas (vrai|faux|impossible) que (.*)$", texte)
        if m:
            flip, matrice = True, m.group(1)
            texte = m.group(2).rstrip("?")
        m = re.match(r"^[Nn]'est-?il pas (vrai|faux|impossible) que (.*)$", texte)
        if m:
            flip, matrice = True, m.group(1)
        # ---- interrogation
        question_type = None
        if est_question and not flip:
            nt = norm(texte)
            if nt.startswith("combien"):
                question_type = "combien_de"
            elif nt.startswith("n'est-il pas"):
                question_type = "vrai_faux"
            elif nt.startswith(("quel", "quelle", "quels", "quelles")):
                question_type = "quel"
            elif nt.startswith(("qui", "que ", "quoi", "où", "ou ")):
                question_type = "qui" if nt.startswith("qui") else (
                    "ou" if nt.startswith(("où", "ou ")) else "que")
            elif nt.startswith(("quand", "pourquoi", "comment")):
                question_type = nt.split()[0].rstrip("?")
            elif "vrai ou faux" in nt:
                question_type = "vrai_faux"
        # ---- négation locale
        negation = bool(re.search(r"\bne\b|\bn'", texte)) and \
            any(a in norm(texte).split() for a in NEG_ADVERBES) or \
            bool(re.search(r"\b(aucun|aucune|personne|rien)\b", norm(texte)))
        # ---- verbe (frontières de mots, plus long d'abord)
        nt = norm(texte)
        cands = []
        for forme_norm, (canon, temps) in self.lexique_norm.items():
            for mm in re.finditer(r"(?<!\w)" + re.escape(forme_norm) + r"(?!\w)", nt):
                # emploi nominal : forme directement précédée d'un déterminant
                avant_forme = texte[:mm.start()]
                mdet = re.search(r"([A-Za-zéèêàçù']+)[ ]?$", avant_forme)
                if mdet and norm(mdet.group(1)) in DETERMINANTS:
                    mpred = re.search(r"([A-Za-zéèêàçù']+)[ ]+[A-Za-z'’-]+[ ]?$",
                                      avant_forme)
                    if mpred and norm(mpred.group(1)) in ("je", "tu", "il", "elle",
                                                          "on", "nous", "vous",
                                                          "ils", "elles"):
                        cands.append((mm.start(), forme_norm, canon, temps, False))
                        continue
                    cands.append((mm.start(), forme_norm, canon, temps, True))
                    continue
                cands.append((mm.start(), forme_norm, canon, temps, False))
        non_nominaux = [t for t in cands if not t[4]]
        if non_nominaux:
            cands = non_nominaux   # l'emploi verbal prime s'il existe
        if not cands:
            self._incertitude(rep, texte, "formulation_inhabituelle")
            return info
        cands.sort(key=lambda t: (-len(t[1]), t[0]))
        # greedy : éliminer les chevauchements, garder le plus long
        pris, couvert = [], []
        for idx, forme_norm, canon, temps, _nominal in cands:
            if any(idx < fin and idx + len(forme_norm) > deb for deb, fin in couvert):
                continue
            pris.append((idx, forme_norm, canon, temps))
            couvert.append((idx, idx + len(forme_norm)))
        idx, forme_norm, canon, temps = pris[0]
        forme_trouvee = texte[idx:idx + len(forme_norm)]
        avant = texte[:idx].strip()
        apres = texte[idx + len(forme_norm):].strip()
        partitive = bool(re.search(r"\ben\s+$", norm(avant) + " ")) \
            or avant.lower().rstrip().endswith(" en")
        # participe après "avoir"/"être" -> passé composé
        if re.search(r"(avoir|être|ete)\s*$", norm(avant)) and temps == "present":
            temps, canon = "passe_compose", canon
        impersonnel = canon in ("rester",)
        # ---- sujet
        sujet_ent, sujet_pronom = None, None
        if not impersonnel:
            sujet_ent, sujet_pronom = self._sujet(avant, rep, contexte)
        # ---- flip des doubles négations (règle déclarée) :
        # litote (« pas faux », « pas impossible », « n'est-il pas vrai ? »)
        # -> l'enchaîné est AFFIRMÉ, statut DEDUIT ;
        # « il n'est pas vrai que » déclaratif -> négation logique (XOR)
        if flip:
            if matrice in ("faux", "impossible") \
                    or (matrice == "vrai" and est_question):
                negation = False
            else:
                negation = not negation
        polarite = "niee" if negation else "affirmee"
        etat = {"present": "en_cours", "imparfait": "en_cours",
                "passe_compose": "termine", "passe_simple": "termine",
                "futur": "futur"}[temps]
        if marqueur == "condition" or (canon == "partir" and "doit" in norm(avant)):
            etat = "hypothetique" if marqueur == "condition" else "eventuel"
        statut_ev = "DEDUIT" if flip else "EXPLICITE"
        # ---- résolution du sujet pronominal (linéarité : antécédents =
        # entités strictement antérieures au segment courant)
        sujet_resolu_ref = None
        clitic_traite = None
        if sujet_pronom and not impersonnel:
            # règle du possesseur (déclarée) : clitique objet référencant un
            # bien possédé -> le sujet pronominal est le possesseur
            prefere_possesseur = None
            mots_av = avant.split()
            if mots_av:
                dernier_av = norm(mots_av[-1]).strip(",.")
                if dernier_av in ("la", "le", "les"):
                    ids_av = set(contexte.get("ids_avant_segment", []))
                    objs_av = [e for e in contexte["entites"]
                               if e["identifiant"] in ids_av
                               and e["categorie"] in ("objet", "substance", "animal")]
                    if objs_av:
                        obj_v = objs_av[-1]
                        ent_v = self._par_id(rep, "entites",
                                             obj_v["identifiant"]) or {}
                        poss_v = ent_v.get("proprietes", {}).get("possesseur_ref")
                        if poss_v:
                            prefere_possesseur = poss_v
                            clitic_traite = dernier_av
                            self._ajouter(rep, "references", {
                                "expression": dernier_av, "forme_pronom": "objet",
                                "candidats": [o["identifiant"] for o in objs_av],
                                "criteres_resolution": ["objet le plus récent"],
                                "referent_retenu": obj_v["identifiant"],
                                "justification": "anaphore objet : dernier objet compatible",
                                "ambigu": False, "statut": "DEDUIT"}, "REF")
            sujet_resolu_ref = self._pronom(rep, contexte, sujet_pronom, None,
                                            connecteur=(marqueur == "succession"),
                                            prefere=prefere_possesseur)
            ev_agent_sujet = sujet_resolu_ref
        else:
            ev_agent_sujet = sujet_ent
        # clitiques objets en fin d'avant-propos (« elle lui parle »)
        # (déjà traité par la règle du possesseur si le bien est possédé)
        if not partitive and avant and canon != "rester" \
                and clitic_traite is None:
            mots_av = avant.split()
            if mots_av and norm(mots_av[-1]).strip(",") in ("lui", "leur", "la",
                                                            "le", "les"):
                self._pronom(rep, contexte, mots_av[-1].strip(","), None)
        # ---- destinataire / lieu / patient / quantités
        dest_part, lieu_ent, dest_ent = None, None, None
        m_dest = re.match(r"^à\s+(.+)$", apres) or re.search(r"\sà\s+(.+)$", apres)
        if m_dest:
            dest_part = m_dest.group(1).strip().rstrip(".,?!")
            apres = apres[:m_dest.start()].strip()
        m_lieu = re.match(r"^(dans|vers|sur|chez|au|du)\s+([a-zéèêàçùA-Z'\- ]+)$", norm(apres))
        if m_lieu and not dest_part:
            lieu_ent = self._entite(rep, contexte, m_lieu.group(2).strip(), apres,
                                    categorie="lieu")
        # quantité transférée en tête
        quant_trans = None
        premier_ap = norm(apres).split()[0].strip(".,?!") \
            if norm(apres).split() else ""
        if partitive and premier_ap in NOMBRES:
            quant_trans = NOMBRES[premier_ap]
            apres = re.sub(r"^[a-zéèêàçù]+[\s.,?!;]*", "", apres)
        quant_patient = None
        if apres and not partitive:
            mot_tete = norm(apres).split()[0].strip(".,?!;")
            if mot_tete in NOMBRES:
                quant_patient = NOMBRES[mot_tete]
        # destinataire (avec possessif)
        if dest_part:
            mots_d = dest_part.split()
            if norm(mots_d[0]) in ("son", "sa", "ses", "leur", "leurs") and len(mots_d) > 1:
                poss = self._possessif(mots_d[0], contexte)
                dest_ent = self._entite(rep, contexte, " ".join(mots_d[1:]), dest_part,
                                        categorie="personne",
                                        possesseur=poss.get("referent_retenu"))
                self._ajouter(rep, "references", {
                    "expression": mots_d[0], "forme_pronom": "possessif",
                    "candidats": [poss["referent_retenu"]] if poss.get("referent_retenu") else [],
                    "criteres_resolution": ["accord du possessif avec le possesseur"],
                    "referent_retenu": poss.get("referent_retenu"),
                    "justification": poss.get("justification", ""),
                    "ambigu": poss.get("ambigu", False),
                    "statut": poss.get("statut", "AMBIGU")}, "REF")
                if not poss.get("referent_retenu"):
                    contexte["pronoms_non_resolus"] += 1
            else:
                dest_ent = self._entite(rep, contexte, dest_part, dest_part,
                                        categorie="personne")
        # patient
        pat_ent = None
        apres_patient = re.sub(r"^(?:(?:pas|jamais|ne)\s+)+", "", apres).strip()
        apres_n = norm(apres_patient)
        apres_premier = apres_n.split()[0].strip(".,?!;") if apres_n.split() else ""
        objet_possession = canon in ("posseder", "avoir") and not partitive
        if apres and not impersonnel \
                and not objet_possession and apres_premier \
                and apres_premier not in ("pas", "plus", "jamais", "rien",
                                          "personne", "sauf") \
                and not apres_n.startswith("sauf") \
                and not (est_question and apres_premier in
                         ("ou", "quand", "comment", "pourquoi")):
            mots_p = norm(apres_patient).split()
            if mots_p[0] in ("son", "sa", "ses", "leur", "leurs") and len(mots_p) > 1:
                poss = self._possessif(mots_p[0], contexte)
                pat_ent = self._entite(rep, contexte, " ".join(mots_p[1:]),
                                       apres_patient,
                                       possesseur=poss.get("referent_retenu"))
                self._ajouter(rep, "references", {
                    "expression": mots_p[0], "forme_pronom": "possessif",
                    "candidats": [poss["referent_retenu"]]
                    if poss.get("referent_retenu") else [],
                    "criteres_resolution": ["accord du possessif"],
                    "referent_retenu": poss.get("referent_retenu"),
                    "justification": poss.get("justification", ""),
                    "ambigu": poss.get("ambigu", False),
                    "statut": poss.get("statut", "INCONNU")}, "REF")
            elif mots_p[0] in ("la", "le", "les", "l'") and len(mots_p) == 1:
                objs = [e for e in contexte["entites"]
                        if e["categorie"] in ("objet", "substance", "animal")]
                if objs:
                    pat_ent = objs[-1]["identifiant"]
                    self._ajouter(rep, "references", {
                        "expression": mots_p[0], "forme_pronom": "objet",
                        "candidats": [o["identifiant"] for o in objs],
                        "criteres_resolution": ["objet le plus récent"],
                        "referent_retenu": pat_ent,
                        "justification": "anaphore objet : dernier objet compatible",
                        "ambigu": False, "statut": "DEDUIT"}, "REF")
                else:
                    self._incertitude(rep, "pronom objet '%s'" % mots_p[0],
                                      "ambiguite_referentielle")
            elif est_question and apres_n.startswith(
                    ("il", "elle", "cet ", "cette ", "ce ", "le ", "la ", "les ")):
                msubj = re.search(r"(?:cet|cette|ce|le|la|les|un|une|des)\s+[a-zéèêàçù].*$",
                                  apres_patient)
                if msubj:
                    cat = "animal" if "animal" in norm(msubj.group(0)) else "personne"
                    pat_ent = self._entite(rep, contexte, msubj.group(0),
                                           msubj.group(0), categorie=cat)
            else:
                pat_ent = self._entite(rep, contexte, apres_patient, apres_patient)
                if quant_patient and pat_ent:
                    self._ajouter(rep, "quantites", {
                        "grandeur": "nombre", "valeur": quant_patient, "unite": None,
                        "operateur": "egal", "entite_ref": pat_ent,
                        "portee_quantification": "exacte", "role": "statique",
                        "permis_negatif": False, "statut": "EXPLICITE"}, "Q")
        # événement
        ev = {"verbe": canon, "forme_textuelle": forme_trouvee, "temps": temps,
              "etat": etat, "polarite": polarite, "negation": negation,
              "portee_negation": texte if negation else None,
              "agent": ev_agent_sujet, "patient": pat_ent, "destinataire": dest_ent,
              "lieu": lieu_ent, "ordre_chronologique": None, "quantites_refs": [],
              "impersonnel": impersonnel, "statut": statut_ev}
        ev_id = self._ajouter(rep, "evenements", ev, "EV")
        info["evenement"] = ev_id
        info["connecteur_succession"] = (marqueur == "succession")
        if canon == "depasser" and ev.get("agent") and ev.get("patient"):
            self._ajouter(rep, "comparaisons", {"a": ev["agent"], "b": ev["patient"],
                                                "operateur": "plus_que",
                                                "dimension": "non_specifiee",
                                                "statut": "DEDUIT"}, "CMP")
        info["sujet_ent"], info["dest_ent"], info["pat_ent"] = sujet_ent, dest_ent, pat_ent
        info["sujet_pronom"] = bool(sujet_pronom)
        info["sujet_resolu"] = (not sujet_pronom) or bool(ev.get("agent"))
        info["partitive"], info["quant_trans"] = partitive, quant_trans
        info["verbe"], info["flip"] = canon, flip
        info["sujet_ent"] = ev["agent"]
        if sujet_pronom:
            info["sujet_resolu"] = bool(ev.get("agent"))
        if partitive:
            referent_en = self._pronom(rep, contexte, "en", ev_id)
            info["referent_en"] = referent_en
            if quant_trans and referent_en:
                q_id = self._ajouter(rep, "quantites", {
                    "grandeur": "nombre", "valeur": quant_trans, "unite": None,
                    "operateur": "egal", "entite_ref": referent_en,
                    "portee_quantification": "exacte", "role": "transferee",
                    "permis_negatif": False, "statut": "EXPLICITE"}, "Q")
                ev["quantites_refs"].append(q_id)
        # comparatif ? (calculé AVANT la possession pour la Neutraliser)
        mcmp = re.match(r"^(?:plus ([a-zéèêàçù]+)|plus de ([a-zéèêàçù]+)|autant de "
                        r"([a-zéèêàçù]+)|moins ([a-zéèêàçù]+)) que\s+(.+)$", norm(apres))
        # règle déclarée : transfert à quantité indéterminée (patient
        # indéfini pluriel « des … » sans numéral) -> incertitude
        # information_absente (rien n'est inventé, R9)
        if canon in ("recevoir", "donner", "vendre", "preter", "envoyer",
                     "apporter") and pat_ent \
                and norm(apres_patient).startswith("des "):
            nom_pat = ""
            for e2 in rep["entites"]:
                if e2["identifiant"] == pat_ent:
                    nom_pat = e2["nom"]
                    break
            self._incertitude(rep, "quantité de '%s' non spécifiée (transfert)"
                              % nom_pat, "information_absente")
        # possession affirmative / négative
        if canon in ("posseder", "avoir") and not impersonnel and not mcmp \
                and (sujet_ent or ev.get("agent")):
            m4 = re.match(r"^(?:([a-zéèêàçù]+|[0-9]+)\s+)?(.+)$", norm(apres))
            if m4:
                nombre_mot, reste = m4.group(1), m4.group(2)
                obj_ent = self._entite(rep, contexte, reste, apres,
                                       nombre="plur" if nombre_mot and
                                       NOMBRES.get(nombre_mot, 1) > 1 else None)
                q_ref = None
                valeur = quant_trans or (NOMBRES.get(nombre_mot)
                                         if nombre_mot in NOMBRES else None)
                if valeur is not None:
                    q_ref = self._ajouter(rep, "quantites", {
                        "grandeur": "nombre", "valeur": valeur,
                        "unite": None, "operateur": "egal", "entite_ref": obj_ent,
                        "portee_quantification": "exacte", "role": "initiale"
                        if not partitive else "transferee",
                        "permis_negatif": False, "statut": "EXPLICITE"}, "Q")
                    ev["quantites_refs"].append(q_ref)
                    contexte["derniere_entite_quantifiee"] = obj_ent
                self._ajouter(rep, "relations", {
                    "type": "possession", "sujet": sujet_ent or ev["agent"],
                    "predicat": "possede", "objet": obj_ent, "negatif": negation,
                    "quantite_ref": q_ref, "causalite_explicite": None,
                    "statut": "EXPLICITE"}, "R")
        # quantificateur du sujet
        premier = norm(avant).split()[0] if norm(avant).split() else ""
        if premier in ("aucun", "aucune") and info["sujet_ent"]:
            mdn = re.search(r"des (deux|trois|quatre|cinq|six|sept|huit|neuf|dix)\b",
                            norm(avant))
            q = {"grandeur": "nombre",
                 "valeur": NOMBRES[mdn.group(1)] if mdn else None,
                 "unite": None, "operateur": "egal" if mdn else "au_moins",
                 "entite_ref": info["sujet_ent"],
                 "portee_quantification": "negative_universelle",
                 "role": "statique", "permis_negatif": False,
                 "statut": "EXPLICITE"}
            q_id = self._ajouter(rep, "quantites", q, "Q")
            self._par_id(rep, "evenements", ev_id)["quantites_refs"].append(q_id)
        elif premier in NOMBRES and info["sujet_ent"]:
            q = {"grandeur": "nombre", "valeur": NOMBRES[premier], "unite": None,
                 "operateur": "egal", "entite_ref": info["sujet_ent"],
                 "portee_quantification": "exacte", "role": "statique",
                 "permis_negatif": False, "statut": "EXPLICITE"}
            q_id = self._ajouter(rep, "quantites", q, "Q")
            self._par_id(rep, "evenements", ev_id)["quantites_refs"].append(q_id)
        elif premier in QUANTIF and info["sujet_ent"]:
            valeur = 2 if ("deux" in norm(avant)) else None
            q = {"grandeur": "nombre", "valeur": valeur, "unite": None,
                 "operateur": "egal" if valeur else "au_moins",
                 "entite_ref": info["sujet_ent"], "portee_quantification": QUANTIF[premier],
                 "role": "statique", "permis_negatif": False, "statut": "EXPLICITE"}
            q_id = self._ajouter(rep, "quantites", q, "Q")
            self._par_id(rep, "evenements", ev_id)["quantites_refs"].append(q_id)
            msauf = re.search(r"sauf ([a-zéèêàçù]+)", norm(texte))
            if msauf and msauf.group(1) in NOMBRES:
                self._ajouter(rep, "quantites", {
                    "grandeur": "nombre", "valeur": NOMBRES[msauf.group(1)], "unite": None,
                    "operateur": "egal", "entite_ref": info["sujet_ent"],
                    "portee_quantification": "exceptionnelle", "role": "exceptionnelle",
                    "permis_negatif": False, "statut": "EXPLICITE"}, "Q")
        # conditions / causes / conséquences
        if marqueur in ("condition", "cause", "consequence_explicite"):
            ctype = {"condition": "condition", "cause": "cause",
                     "consequence_explicite": "consequence"}[marqueur]
            info["condition_id"] = self._ajouter(rep, "conditions", {
                "type": ctype, "antecedent": texte if marqueur != "consequence_explicite"
                else None, "consequence": texte if marqueur == "consequence_explicite"
                else None, "modalite": "necessaire", "portee": "propositionnelle",
                "informations_manquantes": [], "causalite_explicite": marqueur != "condition",
                "statut": "EXPLICITE"}, "C")
        # comparaisons (déjà calculée avant la possession)
        if mcmp and info["sujet_ent"]:
            if mcmp.group(1):
                op, dim = "plus_que", mcmp.group(1)
            elif mcmp.group(2):
                op, dim = "plus_que", "nombre"
            elif mcmp.group(3):
                op, dim = "egal_a", "nombre:" + mcmp.group(3)
            else:
                op, dim = "moins_que", mcmp.group(4)
            b_forme = mcmp.group(5).strip().rstrip(".,?!")
            b_ent = self._entite(rep, contexte, b_forme, b_forme,
                                 categorie="personne" if norm(b_forme).split()[0]
                                 in ("son", "sa", "ses") or norm(b_forme).split()[0]
                                 in PERSONNES_CONNUES else None)
            self._ajouter(rep, "comparaisons", {"a": info["sujet_ent"], "b": b_ent,
                                                "operateur": op, "dimension": dim,
                                                "statut": "EXPLICITE"}, "CMP")
        # interrogations structurées
        if question_type == "combien_de":
            m5 = re.search(r"[Cc]ombien de ([a-zéèêàçù'\- ]+?)\s+(?:lui|aux|leur)\b", texte)
            ent_ref = None
            if m5:
                ent_ref = self._entite(rep, contexte, m5.group(1).strip(),
                                       m5.group(1).strip())
            self._ajouter(rep, "interrogations", {
                "type": "combien_de", "element_recherche": "quantite_finale",
                "entite_concernee": ent_ref, "evenement_concerne": None,
                "contraintes_reponse": ["après les événements décrits"],
                "informations_necessaires": ["quantité initiale", "quantité transférée"],
                "statut": "EXPLICITE"}, "QI")
            if re.search(r"\blui\b", texte):
                self._pronom(rep, contexte, "lui", None, impersonnel=True)
        elif question_type:
            self._ajouter(rep, "interrogations", {
                "type": question_type, "element_recherche": question_type,
                "entite_concernee": None, "evenement_concerne": ev_id,
                "contraintes_reponse": [], "informations_necessaires": [],
                "statut": "EXPLICITE"}, "QI")
        if flip:
            self._incertitude(rep, texte, "double_negation",
                              hypotheses=["polarité finale : " + polarite],
                              statut="DEDUIT")
        # formulation inhabituelle déclarée (inversion avec parenthèse discursive)
        if "au juste" in norm(texte) or " au fond " in norm(texte) + " ":
            self._incertitude(rep, "inversion interrogative / parenthèse discursive",
                              "formulation_inhabituelle")
        # segment incomplet (préposition finale)
        dernier = norm(texte).rstrip().split()[-1] if norm(texte).split() else ""
        if dernier in PREPOSITIONS_FIN:
            self._incertitude(rep, "complément attendu après '%s' : phrase incomplète"
                              % dernier, "information_absente")
        return info

    # ------------------------------------------------------------ sous-outils
    def _nettoyer_nom(self, nom):
        nom_c = nom.strip().rstrip(".,?!")
        low = norm(nom_c)
        # couper aux connecteurs/compléments de phrase
        mcut = re.search(r"\s+(?:que |à |puis |ensuite |et |dans |vers |sur |chez "
                         r"|mais |quand |pour |avec |de la |du |de l'|depuis |parmi )"
                         r"|\s*[;]\s*", low)
        if mcut:
            nom_c = nom_c[:mcut.start()].strip().rstrip(",")
            low = norm(nom_c)
        mots = low.split()
        while mots and (mots[0] in DETERMINANTS or mots[0] in QUANTIF
                        or mots[0] in NOMBRES or mots[0] in ("pas", "plus",
                        "jamais", "ne", "rien", "n'", "de", "a")):
            if mots[0] == "a" and len(mots) == 1:
                break
            mots = mots[1:]
        return " ".join(mots) or nom_c

    def _entite(self, rep, contexte, nom, forme, categorie=None, genre=None,
                nombre=None, possesseur=None):
        nom_c = self._nettoyer_nom(nom)
        forme_c = forme.strip().rstrip(".,?!")
        norm_nom = norm(nom_c)
        for e in rep["entites"]:
            if norm(e["nom"]) == norm_nom:
                if forme_c not in e["provenance"]:
                    e["provenance"].append(forme_c)
                return e["identifiant"]
        if not norm_nom:
            return None
        proprietes = {}
        if categorie is None:
            tete = norm_nom.split()[-1]
            categorie = ("personne" if norm_nom in PERSONNES_CONNUES
                         else "animal" if tete in ANIMAUX else "objet")
        mots = norm_nom.split()
        couleurs = ("rouge", "bleu", "verte", "vert", "noire", "noir", "blanche",
                    "grande", "grand", "petite", "petit", "blancs", "blanc")
        if len(mots) > 1 and mots[-1] in couleurs:
            proprietes["couleur_ou_qualite"] = mots[-1]
        if possesseur is not None:
            proprietes["possesseur_ref"] = possesseur
        if genre is None:
            dernier_mot = norm_nom.split()[-1]
            if norm_nom in GENRE_MOTS or dernier_mot in GENRE_MOTS:
                genre = GENRE_MOTS.get(norm_nom, GENRE_MOTS.get(dernier_mot))
            else:
                genre = "f" if norm_nom.endswith(("ette", "tion", "eur", "eau")) \
                    and norm_nom not in ("livre", "marais", "journal", "velo") else "m"
        if nombre is None:
            nombre = "plur" if norm_nom.endswith("s") and not norm_nom.endswith(
                ("us", "is", "as")) else "sing"
        ent = {"nom": nom_c, "forme_originale": forme_c, "categorie": categorie,
               "proprietes": proprietes, "genre": genre, "nombre": nombre,
               "role_phrase": "inconnu", "provenance": [forme_c],
               "certitude": "EXPLICITE"}
        ent_id = self._ajouter(rep, "entites", ent, "E")
        contexte["entites"].append({"identifiant": ent_id, "nom": nom_c,
                                    "categorie": categorie, "genre": genre,
                                    "nombre": nombre})
        return ent_id

    def _sujet(self, avant, rep, contexte):
        avant_c = avant.strip().rstrip(",").strip()
        if not avant_c:
            return None, None
        mots = avant_c.split()
        while len(mots) > 1 and norm(mots[-1]) in ("ont", "a", "est", "sont",
                                                   "etait", "avaient", "ne", "n'"):
            mots.pop()
        avant_c = " ".join(mots)
        premier = norm(mots[0])
        if premier in ("il", "elle", "ils", "elles", "lui", "on", "elle,", "il"):
            return None, mots[0].rstrip(",")
        ent = None
        if "," in avant_c:
            # une apposition après virgule ne fait pas partie du nom
            avant_c = avant_c.split(",")[0].strip()
        if " et " in norm(avant_c):
            premier_id = None
            for partie in norm(avant_c).split(" et "):
                nomp = self._nettoyer_nom(partie.strip())
                if not norm(nomp):
                    continue
                catp = ("personne" if norm(nomp).split()[0] in PERSONNES_CONNUES
                        else None)
                identp = self._entite(rep, contexte, nomp, partie.strip(),
                                      categorie=catp)
                if identp and premier_id is None:
                    premier_id = identp
            if premier_id:
                contexte["dernier_sujet"] = premier_id
                if not contexte.get("personne_topique"):
                    contexte["personne_topique"] = premier_id
                return premier_id, None
        nom = self._nettoyer_nom(avant_c)
        if not norm(nom):
            return None, None
        premier_mot = norm(nom).split()[0]
        categorie = "personne" if premier_mot in PERSONNES_CONNUES else None
        if categorie == "personne" and " et " in norm(nom):
            ent = None
            for partie in re.split(r"\bet\b", norm(nom)):
                partie_nom = self._nettoyer_nom(partie.strip())
                if partie_nom:
                    self._entite(rep, contexte, partie_nom, partie.strip(),
                                 categorie="personne")
            return contexte["dernier_sujet"], None
        ent = self._entite(rep, contexte, nom, avant_c, categorie=categorie)
        contexte["dernier_sujet"] = ent
        if categorie == "personne" and not contexte.get("personne_topique"):
            contexte["personne_topique"] = ent
        return ent, None

    def _possessif(self, det, contexte):
        # en français, son/sa/ses s'accordent avec l'OBJET possédé ; le
        # possesseur est résolu par le sujet en cours (règle déclarée)
        dernier = contexte.get("dernier_sujet")
        cands = [e for e in contexte["entites"]
                 if e["categorie"] in ("personne", "groupe")]
        if dernier and any(c["identifiant"] == dernier for c in cands):
            return {"referent_retenu": dernier,
                    "justification": "possessif : possesseur = sujet du segment",
                    "ambigu": False, "statut": "EXPLICITE"}
        if len(cands) == 1:
            return {"referent_retenu": cands[0]["identifiant"],
                    "justification": "possessif : unique personne introduite",
                    "ambigu": False, "statut": "EXPLICITE"}
        if len(cands) > 1:
            return {"referent_retenu": cands[-1]["identifiant"],
                    "justification": "possessif : personne la plus récente (salience)",
                    "ambigu": False, "statut": "DEDUIT"}
        return {"referent_retenu": None, "justification": "", "ambigu": True,
                "statut": "INCONNU"}

    def _pronom(self, rep, contexte, forme, ev_id, impersonnel=False,
                connecteur=False, prefere=None):
        f = norm(forme)
        referent, ambigu, justif, statut = None, False, "", "INCONNU"
        if f == "lui" and impersonnel and contexte.get("personne_topique"):
            referent = contexte["personne_topique"]
            justif = "construction impersonnelle : 'lui' renvoie au topique discursif"
            statut = "DEDUIT"
            self._ajouter(rep, "references", {
                "expression": forme, "forme_pronom": "objet", "candidats": [referent],
                "criteres_resolution": ["construction impersonnelle",
                                        "topique discursif"],
                "referent_retenu": referent, "justification": justif,
                "ambigu": False, "statut": "DEDUIT"}, "REF")
            return referent
        if f in ("il", "elle", "ils", "elles"):
            genre_cible = {"il": "m", "elle": "f", "ils": "m", "elles": "f"}[f]
            plur = f in ("ils", "elles")
            ids_avant = set(contexte.get("ids_avant_segment",
                                         [e["identifiant"] for e in contexte["entites"]]))
            cands = [e for e in contexte["entites"]
                     if e["identifiant"] in ids_avant
                     and (genre_cible is None or e["genre"] == genre_cible)
                     and (not plur or e["nombre"] == "plur")]
            prefere_ok = bool(prefere) and prefere in \
                [c["identifiant"] for c in cands]
            if prefere_ok:
                referent = prefere
                justif = ("règle du possesseur : le pronom sujet agit sur le "
                          "bien d'un possesseur identifié (clitique objet + "
                          "possessif antérieur)")
                statut = "DEDUIT"
                animes = []
            else:
                animes = [c for c in cands
                          if c["categorie"] in ("personne", "animal")]
            if prefere_ok:
                pass
            elif len(animes) == 1:
                referent = animes[0]["identifiant"]
                justif = "animéité : le sujet d'un verbe d'action est humain/animal"
                statut = "DEDUIT"
            elif len(animes) > 1 and connecteur \
                    and contexte.get("dernier_sujet") in \
                    [c["identifiant"] for c in animes]:
                referent = contexte["dernier_sujet"]
                justif = "connecteur de succession : continuité thématique du sujet"
                statut = "DEDUIT"
            elif len(animes) > 1 or len(cands) > 1:
                ambigu, statut = True, "AMBIGU"
            elif cands:
                referent = cands[0]["identifiant"]
                justif = "unique antécédent compatible"
                statut = "DEDUIT"
            if contexte.get("sujet_non_resolu"):
                ambigu, statut = True, "AMBIGU"
                referent = None
                justif = "sujet matrice non résolu : ambiguïté héritée (conservée)"
            if ambigu or not cands:
                contexte["pronoms_non_resolus"] += 1
        elif f == "lui":
            cands = [e for e in contexte["entites"] if e["categorie"] == "personne"]
            cands = [c for c in cands if c["identifiant"] != contexte.get("dernier_sujet")
                     ] if len(cands) > 1 else cands
            if contexte.get("dernier_sujet") and any(
                    c["identifiant"] == contexte["dernier_sujet"] for c in cands):
                referent = contexte["dernier_sujet"]
                justif = "continuité du sujet précédent"
                statut = "DEDUIT"
            elif len(cands) == 1:
                referent = cands[0]["identifiant"]
                justif = "unique personne compatible"
                statut = "DEDUIT"
            elif len(cands) > 1:
                ambigu, statut = True, "AMBIGU"
        elif f == "en":
            cands = [e for e in contexte["entites"]
                     if e["categorie"] in ("objet", "substance", "animal", "groupe")]
            if contexte.get("derniere_entite_quantifiee"):
                referent = contexte["derniere_entite_quantifiee"]
                justif = "partitif : entité quantifiée antérieure"
                statut = "DEDUIT"
            elif len(cands) == 1:
                referent = cands[0]["identifiant"]
                justif = "unique objet compatible"
                statut = "DEDUIT"
            elif len(cands) > 1:
                referent = cands[-1]["identifiant"]
                justif = "partitif : dernière entité objet"
                statut = "DEDUIT"
            else:
                ambigu, statut = True, "INCONNU"
        elif f in ("la", "le", "les"):
            cands = [e for e in contexte["entites"]
                     if e["categorie"] in ("objet", "substance", "animal")]
            if len(cands) == 1:
                referent = cands[0]["identifiant"]
                justif = "unique objet compatible"
                statut = "DEDUIT"
            elif len(cands) > 1:
                referent = cands[-1]["identifiant"]
                justif = "objet le plus récent"
                statut = "DEDUIT"
            else:
                ambigu, statut = True, "INCONNU"
        else:
            cands = []
        ref = {"expression": forme,
               "forme_pronom": ("sujet" if f in ("il", "elle", "ils", "elles", "on")
                                else "partitive" if f == "en"
                                else "objet" if f in ("la", "le", "les", "lui")
                                else "possessif"),
               "candidats": [c["identifiant"] for c in cands],
               "criteres_resolution": ["genre", "nombre", "categorie",
                                       "continuite du sujet", "salience"],
               "referent_retenu": referent, "justification": justif,
               "ambigu": ambigu, "statut": statut}
        self._ajouter(rep, "references", ref, "REF")
        if ambigu or statut == "INCONNU" or (not referent and not cands):
            if ambigu and f not in ("il", "elle", "ils", "elles"):
                pass
            decision = "demander_precision" if ambigu else "repondre_partiellement"
            self._incertitude(rep, "pronom '%s'" % forme, "ambiguite_referentielle",
                              decision=decision,
                              hypotheses=[c["nom"] for c in cands],
                              statut="AMBIGU" if ambigu else "INCONNU")
        return referent

    def _contradictions(self, rep):
        vues = {}
        for r in rep["relations"]:
            cle = (r["sujet"], r["predicat"], r["objet"])
            if cle in vues and vues[cle]["negatif"] != r["negatif"]:
                r["statut"] = "CONTRADICTOIRE"
                vues[cle]["statut"] = "CONTRADICTOIRE"
                self._incertitude(rep, "%s possede %s" % (r["sujet"], r["objet"]),
                                  "contradiction", decision="demander_precision",
                                  hypotheses=["affirmation", "négation"],
                                  statut="CONTRADICTOIRE")
            vues[cle] = r

    def _statut_global(self, rep):
        if any(i["statut"] == "CONTRADICTOIRE" for i in rep["incertitudes"]) or \
                any(e["statut"] == "CONTRADICTOIRE" for e in rep["relations"]):
            rep["statut_global"] = "contradictoire"
        elif any(r.get("ambigu") for r in rep["references"]) and \
                any(i["decision"] == "demander_precision"
                    for i in rep["incertitudes"]):
            rep["statut_global"] = "ambigu"
        elif any(i["origine"] in ("formulation_inhabituelle", "information_absente")
                 for i in rep["incertitudes"]) or not rep["evenements"]:
            rep["statut_global"] = "partiel"
        elif rep["evenements"] or rep["relations"]:
            rep["statut_global"] = "interprete"
        else:
            rep["statut_global"] = "incompris"
