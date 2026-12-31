# -*- coding: utf-8 -*-
"""
V61 — ÉTAPE D / D2 : M14_SEMANTIQUE — construction sémantique mono-phrase.

GO D2 du 2026-12-29 (autorisation EXCLUSIVE D2 ; ni D3, ni D4, ni D5 ; M15
interdit). Chaîne obligatoire :

    Texte → M13 perception linguistique → M14 construction sémantique → REP

Règles déclarées R-D-40 à R-D-62 (ETAPE_D/JOURNAL_REGLES_M13M14M15.md),
formulées AVANT implémentation et avant tout test (méthode anti-collage).
Le banc d'évaluation figé (130) n'a ni été consulté ni exécuté.

Principes impératifs (GO D2) :
- position grammaticale ≠ fonction sémantique ; sujet grammatical ≠ agent ;
- information absente = INCONNU, jamais inventée (R9) ;
- ambiguïté réelle = AMBIGU conservée, jamais résolue arbitrairement ;
- HYPOTHÈSE jamais promue (R10) ;
- causalité seulement si connecteur textuel (R12) ;
- schéma REP_SEMANTIQUE_V61 v1.0.0 NON modifié ; validateur Étape C conservé ;
- coréférence INTER-PHRASES interdite ici (M15) ;
- le constructeur de référence C (mec_semantique_v61.py) reste la baseline à
  égaler ou dépasser — il n'est ni M13 ni M14.
"""
import datetime

from mec_m13_perception_v61 import (PerceptionLinguistique,
                                    ADJECTIFS_NON_PARTICIPES)
from mec_validateur_semantique_v61 import ValideurSemantique

# ------------------------------------------------------------------ tables
PRENOMS = {"awa", "mamadou", "fatou", "marie", "ali", "moussa", "bineta",
           "cheikh", "adama", "sokhna", "ibrahima", "astou", "lamine",
           "khady", "amadou", "mariama", "omar", "aida"}
VILLES = {"paris", "dakar", "pikine", "thiès", "saint-louis", "kaolack",
          "touba", "lyon", "marseille", "rufisque"}
COULEURS = {"rouge", "bleu", "bleue", "vert", "verte", "gris", "grise",
            "noir", "noire", "blanc", "blanche", "jaune", "orange", "brun",
            "brune", "rose", "violet", "violette"}
UNITES_FAMILLES = [
    ("taille", {"mètres", "mètre", "km", "kilomètres", "centimètres", "cm"}),
    ("duree", {"heures", "heure", "minutes", "minute", "secondes", "seconde",
               "jours", "jour", "mois", "ans", "années", "semaines"}),
    ("vitesse", {"km/h"}),
    ("temperature", {"degrés", "degré"}),
    ("autre", {"kilogrammes", "kilogramme", "kg", "grammes", "gramme",
               "litres", "litre", "tonnes", "tonne", "francs", "euros"}),
]
ADJECTIFS_M14 = set(ADJECTIFS_NON_PARTICIPES) | {
    "content", "contente", "contents", "contentes", "fatigué", "fatiguée",
    "prêt", "prête", "malade", "riche", "pauvre", "heureux", "heureuse",
    "triste", "fier", "fière", "capable", "libre", "occupé", "occupée",
    "salé", "salée", "sucré", "sucrée", "vide", "plein", "pleine",
    "sèche", "sec", "chaud", "chaude", "froid", "froide", "propre",
    "sale", "mouillé", "mouillée", "cassé", "cassée", "ouvert",
    "ouverte", "fermé", "fermée", "neuf", "neuve", "vieux", "vieille",
    "lavé", "lavée", "cuit", "cuite", "doré", "dorée", "trié", "triée"}
VERBES_MESURE = {"peser", "mesurer", "coûter", "durer", "valoir"}
VERBES_IMPERSONNELS = {"pleuvoir", "neiger", "falloir", "rester", "exister"}
VERBES_INTRANSITIFS_ETRE = {"naître", "naitre", "aller", "venir", "partir",
                            "mourir", "rester", "sortir", "tomber",
                            "arriver", "décéder"}
PREPOSITIONS_LIEU = {"dans", "sur", "sous", "chez", "devant", "derrière"}
TEMPS_COMPLEMENTS = {"aube", "matin", "matinée", "midi", "soir", "soirée",
                     "journée", "nuit", "minuit", "demain", "vie",
                     "lundis", "mardis", "mercredis", "jeudis", "vendredis",
                     "samedis", "dimanches", "mois", "ans", "années",
                     "semaines", "enfance", "jeunesse", "janvier",
                     "février", "mars", "avril", "mai", "juin", "juillet",
                     "août", "septembre", "octobre", "novembre",
                     "décembre", "printemps", "été_hiver", "hiver",
                     "automne", "week-end", "lendemain", "veille",
                     "lundi", "mardi", "mercredi", "jeudi", "vendredi",
                     "samedi", "dimanche", "hier", "aujourd'hui", "demain"}
CONNECTEURS_CAUSE = {"parce", "car", "puisque"}
CONNECTEURS_CONSEQUENCE = {"donc"}
CONNECTEURS_TEMP = {"quand", "lorsque"}
QUANTIF_UNIVERSAL = {"tous", "tout", "toute", "toutes", "chaque"}
QUANTIF_NEG_UNIV = {"aucun", "aucune"}
QUANTIF_PARTIEL = {"certains", "certaines", "quelques", "plusieurs", "des"}
DET = {"le", "la", "les", "un", "une", "des", "du", "de", "l'", "mon", "ma",
       "mes", "ton", "ta", "tes", "son", "sa", "ses", "notre", "nos",
       "votre", "vos", "leur", "leurs", "ce", "cet", "cette", "ces",
       "chaque", "tout", "toute", "tous", "toutes", "plusieurs", "quelques",
       "certain", "certaine", "aucun", "aucune"}
DET_POSSESSIFS = {"mon", "ma", "mes", "ton", "ta", "tes", "son", "sa",
                  "ses", "notre", "nos", "votre", "vos", "leur", "leurs"}
PRONOMS_SUJET = {"je", "tu", "il", "elle", "on", "nous", "vous", "ils",
                 "elles", "ce", "ça"}
PRONOMS_OBJET = {"le", "la", "les", "lui", "leur", "en", "y", "me", "te",
                 "se"}
PONCT = {".", ",", ";", ":", "!", "?", "…"}
PREPOSITIONS_INCISE = {"après", "dans", "pendant", "avec", "sans", "sous",
                       "entre", "vers", "avant", "depuis", "malgré",
                       "selon", "en", "faute", "grâce"}
CHAINE_SAUTS = {"pas", "plus", "jamais", "ne", "n'", "guère", "point",
                "rien", "déjà", "bien", "encore", "toujours", "souvent",
                "enfin", "bientôt", "mal", "très", "beaucoup", "longtemps",
                "rarement", "aussi", "alors", "ensemble", "également",
                "trop", "assez", "vraiment", "tellement", "tout", "toute",
                "tous", "toutes", "vite", "lentement", "partout"}
AUX_FORMES = {"est", "sont", "suis", "es", "sommes", "êtes", "étais",
              "étaient", "sera", "seront", "serait", "seraient", "serais",
              "seriez", "serions", "était", "a", "ont", "ai", "as",
              "avons", "avez", "avait", "avaient", "avais", "avions",
              "aviez", "aura", "auront", "aurait", "auraient", "aurais",
              "auriez", "aurions", "eut", "fut", "furent", "fût",
              "étions", "étiez", "eus", "eûmes", "eûtes", "sois",
              "soyons", "soyez", "fusses", "fussiez", "fussent"}
LIEU_ADVERBES = {"dehors", "dedans", "ailleurs", "partout", "là", "ici"}
AUX_TEMPS_CORRECTION = {"avaient": "imparfait", "avais": "imparfait",
                        "avait": "imparfait", "avions": "imparfait",
                        "aviez": "imparfait", "étais": "imparfait",
                        "était": "imparfait", "étions": "imparfait",
                        "étiez": "imparfait", "fût": "passe_simple",
                        "fut": "passe_simple", "furent": "passe_simple"}
ADVERBES_GRADUATION = {"trop", "très", "bien", "assez", "vraiment",
                       "tellement", "rarement", "souvent", "toujours",
                       "jamais", "parfois", "brièvement", "longuement",
                       "ensemble", "lentement", "rapidement", "seulement",
                       "déjà", "encore", "enfin", "bientôt", "autant",
                       "également", "maintenant", "précisément"}
INTERROGATIFS = {"qui", "que", "quoi", "où", "quand", "comment",
                 "pourquoi", "combien", "quel", "quels", "quelle",
                 "quelles"}
AUX_ETRE_PRESENT = {"est", "sont", "suis", "es", "sommes", "êtes", "étais",
                    "étaient"}
AUX_AVOIR = {"a", "ont", "ai", "as", "avons", "avez", "avait", "avaient"}
AUX_PP_ETRE_AVOIR = {"été", "été", "etee", "etees", "etes", "eu", "eue",
                     "eus", "eues"}
PP_ETRE_AUX = "été"

# lemme : réparation déclarée (limites documentées) — 3e groupe + 1er groupe
FORMES_NON_VERBES = {"plus", "moins", "aussi", "bien", "très", "ainsi",
                     "alors", "toujours", "encore", "souvent", "ensemble",
                     "autour", "tant", "tantôt", "autant", "également",
                     "enfin", "déjà", "bientôt", "sitôt", "aussitôt"}
RADICAUX_IRREGULIERS = {"viendr": "venir", "restr": "rester", "lir": "lire",
                        "courr": "courir", "mourr": "mourir",
                        "pourr": "pouvoir", "saur": "savoir", "aur": "avoir",
                        "ser": "être", "irr": "aller", "verr": "voir",
                        "tiendr": "tenir", "fermr": "fermer",
                        "donnr": "donner", "rest": "rester",
                        "pleur": "pleurer", "donn": "donner",
                        "commenc": "commencer", "allum": "allumer",
                        "ouvr": "ouvrir", "travail": "travailler",
                        "mang": "manger", "chant": "chanter",
                        "dans": "danser", "jou": "jouer", "parl": "parler",
                        "pens": "penser", "ferm": "fermer",
                        "gard": "garder", "mont": "monter",
                        "envoi": "envoyer", "arriv": "arriver",
                        "ouv": "ouvrir", "offr": "offrir", "vit": "vivre",
                        "mang": "manger", "pes": "peser", "mesur": "mesurer",
                        "cout": "coûter", "publi": "publier",
                        "perdu": "perdre", "arrêt": "arrêter",
                        "remis": "remettre", "pris": "prendre",
                        "mis": "mettre", "bâti": "bâtir", "ouvert": "ouvrir",
                        "écrit": "écrire", "offert": "offrir",
                        "cass": "casser", "inond": "inonder",
                        "vot": "voter", "inaugur": "inaugurer",
                        "sign": "signer", "envoy": "envoyer",
                        "ple": "pleuvoir", "pleuver": "pleuvoir",
                        "viendrer": "venir", "travaill": "travailler",
                        "enfil": "enfiler", "fini": "finir",
                        "connaiss": "connaître", "fer": "faire",
                        "neig": "neiger", "neige": "neiger",
                        "verse": "verser", "rends": "rendre",
                        "tar": "tarir", "hésit": "hésiter",
                        "préfér": "préférer", "déménag": "déménager",
                        "tail": "tailler", "lav": "laver",
                        "connaisser": "connaître", "connait": "connaître",
                        "creus": "creuser", "déménag": "déménager",
                        "taill": "tailler", "préfér": "préférer",
                        "plant": "planter", "march": "marcher",
                        "pleut": "pleuvoir", "pleuvait": "pleuvoir",
                        "report": "reporter",
                        "cueilli": "cueillir", "cueill": "cueillir",
                        "repeint": "repeindre", "bati": "bâtir",
                        "bâti": "bâtir", "invit": "inviter",
                        "vend": "vendre", "perd": "perdre",
                        "broy": "broyer", "vign": "vigner",
                        "cri": "crier", "saute": "sauter",
                        "ferme": "fermer", "pousse": "pousser",
                        "mange": "manger", "garde": "garder"}
INVERSION_VERBES = {"rest": "rester", "part": "partir", "vien": "venir",
                    "arriv": "arriver", "donn": "donner", "ferm": "fermer",
                    "all": "aller", "fait": "faire", "va": "aller"}


def _est_nominal(tok):
    cat = (tok.get("categorie_probable") or "")
    return cat.startswith("nom") and cat not in ("nombre", "nombre_chiffre")


def _min(tok):
    return tok["forme"].lower()


def _est_proprie(tok):
    f = tok["forme"]
    return bool(f) and f[0].isupper() and _est_nominal(tok) and \
        f.lower() not in INTERROGATIFS


class ConstructeurSemantiqueM14(object):
    """M14 : M13 → REP_SEMANTIQUE_V61 (mono-phrase, R-D-40 à R-D-62)."""

    def __init__(self, identifiant="REP-M14"):
        self.m13 = PerceptionLinguistique()
        self.valideur = ValideurSemantique()
        self.identifiant_base = identifiant

    # ------------------------------------------------------------- API
    def analyser(self, texte, identifiant=None):
        """Confort : M13(texte) puis construction. 1 phrase → REP ; N → [REP]."""
        res = self.m13.analyser(texte, identifiant or "M14-SRC")
        return self.construire(res, identifiant=identifiant)

    def construire(self, res_m13, identifiant=None):
        """Construit les REP depuis un résultat M13 (aucune re-tokenisation)."""
        base = identifiant or res_m13.get("identifiant") or self.identifiant_base
        reps = []
        for i, ph in enumerate(res_m13.get("phrases", []), 1):
            rep = self._phrase_vers_rep(ph, base + "-" + str(i))
            self._valider_et_marquer(rep)
            reps.append(rep)
        return reps[0] if len(reps) == 1 else reps

    # --------------------------------------------------------- REP vide
    def _rep_vide(self, identifiant, phrase):
        return {
            "metadonnees": {
                "identifiant": identifiant,
                "version_schema": "1.0.0",
                "phrase_originale": phrase,
                "reprise_textuelle": phrase,
                "langue": "fr",
                "date_analyse": datetime.datetime.now(
                    datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "module_producteur": "M14_semantique_v61",
                "statut_validation": "non_valide",
                "corrections": [],
                "notes": [],
            },
            "entites": [], "evenements": [], "relations": [],
            "conditions": [], "quantites": [], "interrogations": [],
            "references": [], "comparaisons": [], "incertitudes": [],
            "statut_global": "incompris",
        }

    def _ajouter(self, rep, section, element, prefixe):
        element["identifiant"] = prefixe + str(len(rep[section]) + 1)
        rep[section].append(element)
        return element["identifiant"]

    def _par_id(self, rep, section, identifiant):
        for el in rep[section]:
            if el["identifiant"] == identifiant:
                return el
        return None

    # ---------------------------------------------------------- clauses
    def _clauses(self, tokens):
        bords = [0]
        for i, t in enumerate(tokens):
            n = _min(t)
            if t["forme"] == "," or n in {"si", "parce", "puisque", "car",
                                          "quand", "lorsque", "donc"}:
                if i > bords[-1]:
                    bords.append(i)
        bords.append(len(tokens))
        clauses = []
        for k in range(len(bords) - 1):
            debut, fin = bords[k], bords[k + 1]
            if fin > debut:
                clauses.append({"debut": debut, "fin": fin,
                                "texte": self._texte(tokens[debut:fin])})
        return clauses

    def _texte(self, toks):
        morceaux = []
        for t in toks:
            f = t["forme"]
            if f in PONCT:
                if morceaux:
                    morceaux[-1] = morceaux[-1] + f
                continue
            if f.endswith("'"):
                morceaux.append(f)
            elif morceaux and morceaux[-1].endswith("'"):
                morceaux[-1] = morceaux[-1] + f
            else:
                morceaux.append(f)
        return " ".join(morceaux)

    def _clause_de(self, clauses, idx):
        for c in clauses:
            if c["debut"] <= idx < c["fin"]:
                return c
        return {"debut": 0, "fin": 10 ** 6, "texte": ""}

    # ------------------------------------------------------- primitives
    def _reference(self, rep, expression, forme_pronom, candidats,
                   referent=None, justification=""):
        amb = referent is None and len(candidats) > 1
        statut = ("DEDUIT" if referent is not None else
                  "AMBIGU" if amb else "INCONNU")
        ref = {
            "expression": expression,
            "forme_pronom": forme_pronom,
            "candidats": candidats,
            "criteres_resolution": ["position", "categorie", "nombre",
                                    "reprise disloquee", "possesseur"],
            "referent_retenu": referent,
            "justification": justification,
            "ambigu": amb,
            "statut": statut,
        }
        return self._ajouter(rep, "references", ref, "REF")

    def _incertitude(self, rep, element, origine,
                     decision="repondre_partiellement", necessaires=None):
        inc = {
            "element": element,
            "origine": origine,
            "hypotheses_possibles": [],
            "informations_necessaires": necessaires or [],
            "decision": decision,
            "statut": "INCONNU" if origine == "information_absente"
            else "AMBIGU",
        }
        return self._ajouter(rep, "incertitudes", inc, "INC")

    def _quantite(self, rep, grandeur, valeur, unite, entite_ref, portee,
                  role, statut="EXPLICITE", operateur="egal"):
        if entite_ref is None:
            return None
        q = {
            "grandeur": grandeur,
            "valeur": valeur,
            "unite": unite,
            "operateur": operateur,
            "entite_ref": entite_ref,
            "portee_quantification": portee,
            "role": role,
            "permis_negatif": False,
            "statut": statut,
        }
        return self._ajouter(rep, "quantites", q, "Q")

    def _relation(self, rep, type_rel, sujet, predicat, objet,
                  negatif=False, quantite_ref=None, causalite=None):
        if sujet is None or objet is None:
            return None
        r = {
            "type": type_rel,
            "sujet": sujet,
            "predicat": predicat,
            "objet": objet,
            "negatif": negatif,
            "quantite_ref": quantite_ref,
            "causalite_explicite": causalite,
            "statut": "EXPLICITE",
        }
        return self._ajouter(rep, "relations", r, "R")

    # ------------------------------------------------- GN / entités
    def _gn_info(self, tokens, j_nom):
        t = tokens[j_nom]
        det = None
        forme = t["forme"]
        genre, nombre = "inconnu", "sing"
        if (t.get("categorie_probable") or "").endswith("pluriel"):
            nombre = "plur"
        if j_nom - 1 >= 0 and \
                (tokens[j_nom - 1].get("categorie_probable") in
                 ("determinant", "elision") or
                 _min(tokens[j_nom - 1]) in DET) and \
                _min(tokens[j_nom - 1]) not in ("de", "d'"):
            det = tokens[j_nom - 1]
            f = _min(det)
            forme = det["forme"] + " " + forme
            if f in ("la", "une", "cette", "ma", "ta", "sa", "notre",
                     "votre", "leur"):
                genre = "f"
            elif f in ("le", "un", "ce", "cet", "l'"):
                genre = "m"
            if f in ("les", "des", "ces", "mes", "tes", "ses", "nos", "vos",
                     "leurs", "tous", "plusieurs", "quelques"):
                nombre = "plur"
        categorie = None
        if _est_proprie(t):
            nf = t["forme"].lower()
            categorie = ("personne" if nf in PRENOMS else
                         "lieu" if nf in VILLES else "inconnue")
        return {"nom": t["forme"], "forme": forme, "categorie": categorie,
                "genre": genre, "nombre": nombre}

    def _entite_de(self, rep, ctx, tokens, j_nom, role=None):
        info = self._gn_info(tokens, j_nom)
        cle = info["forme"].lower()
        if cle in ctx["entite_par_gn"]:
            ent_id = ctx["entite_par_gn"][cle]
            ent = self._par_id(rep, "entites", ent_id)
        else:
            ent_id = self._ajouter(rep, "entites", {
                "nom": info["nom"],
                "forme_originale": info["forme"],
                "categorie": info["categorie"] or "objet",
                "proprietes": {},
                "genre": info["genre"],
                "nombre": info["nombre"],
                "role_phrase": "inconnu",
                "provenance": [info["forme"]],
                "certitude": "EXPLICITE",
            }, "E")
            ctx["entite_par_gn"][cle] = ent_id
            ent = self._par_id(rep, "entites", ent_id)
        if role:
            ent["role_phrase"] = {"agent": "sujet", "objet": "objet",
                                  "destinataire": "destinataire",
                                  "lieu": "lieu",
                                  "agent_passive": "agent",
                                  "possesseur": "possesseur",
                                  "possede": "possede"}.get(role,
                                                            role or "inconnu")
        ctx["entite_par_idx"][j_nom] = ent_id
        return ent_id

    def _gn_droite(self, rep, ctx, tokens, i, role=None):
        n = len(tokens)
        if i >= n:
            return None
        if (tokens[i].get("categorie_probable") in
                ("determinant", "elision")) and i + 1 < n and \
                self._nominal_m14(tokens, i + 1):
            return self._entite_de(rep, ctx, tokens, i + 1, role=role)
        if _est_nominal(tokens[i]):
            return self._entite_de(rep, ctx, tokens, i, role=role)
        return None

    def _candidats_gauche(self, ctx, j, fen=8):
        cands = []
        for k in sorted(ctx["entite_par_idx"].keys()):
            if k < j and j - k <= fen:
                cands.append(ctx["entite_par_idx"][k])
        return cands

    def _ref_sujet(self, rep, ctx, tokens, j_pron):
        f = tokens[j_pron]["forme"]
        cands = self._candidats_gauche(ctx, j_pron)
        referent, justif = None, ""
        if j_pron >= 1 and tokens[j_pron - 1]["forme"] == "," and cands:
            deb_seg = next((k for k in range(j_pron - 2, -1, -1)
                            if tokens[k]["forme"] == ","), -1) + 1
            if not any(v in ctx.get("idx_verbes", set())
                       for v in range(deb_seg, j_pron - 1)) and \
                    not (deb_seg < j_pron - 1 and
                         _min(tokens[deb_seg]) in PREPOSITIONS_INCISE):
                referent = cands[-1]
                justif = ("reprise disloquée à gauche (M13 : "
                          "dislocation_gauche) — entité antérieure "
                          "immédiate")
        elif len(cands) == 1 and f not in ("je", "j'", "tu", "te", "t'",
                                           "nous", "vous", "me", "m'"):
            # R-D-56 note : 1re/2e personne jamais déduites d'un nominal ;
            # une virgule entre candidat et pronom bloque la déduction
            idx_c = max(k for k in ctx["entite_par_idx"]
                        if k < j_pron)
            if not any(tokens[k]["forme"] == ","
                       for k in range(idx_c + 1, j_pron)):
                referent = cands[0]
                justif = ("unique candidat antérieur compatible "
                          "(intra-phrase)")
        self._reference(rep, f, "sujet", cands, referent=referent,
                        justification=justif)
        if referent is None:
            self._incertitude(
                rep, "référent du pronom sujet « %s »" % f,
                "information_absente",
                necessaires=["antécédent exprimé dans la phrase"])
        ctx["ref_sujet_par_idx"][j_pron] = referent
        return referent

    def _ref_objet(self, rep, ctx, tokens, j_pron):
        f = tokens[j_pron]["forme"]
        cands = self._candidats_gauche(ctx, j_pron)
        referent, justif = None, ""
        if len(cands) == 1 and f not in ("me", "m'", "te", "t'", "nous",
                                         "vous"):
            # R-D-56 note : 1re/2e personne jamais déduites d'un nominal ;
            # une virgule entre candidat et pronom bloque la déduction
            idx_c = max(k for k in ctx["entite_par_idx"]
                        if k < j_pron)
            if not any(tokens[k]["forme"] == ","
                       for k in range(idx_c + 1, j_pron)):
                referent = cands[0]
                justif = ("unique candidat antérieur compatible "
                          "(intra-phrase)")
        self._reference(rep, f, "objet", cands, referent=referent,
                        justification=justif)
        if referent is None:
            self._incertitude(
                rep, "référent du pronom objet « %s »" % f,
                "information_absente",
                necessaires=["antécédent exprimé dans la phrase"])
        return referent

    def _nominal_m14(self, tokens, j):
        """R-D-41 note : après un déterminant, une forme sans trait temporel
        est relue nominale (le déterminant exige un nom comptable)."""
        tok = tokens[j]
        if _est_nominal(tok):
            return True
        cat = tok.get("categorie_probable")
        if cat in ("forme_verbale", "forme_verbale_ambigue"):
            fv = tok.get("forme_verbale") or {}
            temps = fv.get("temps_probable")
            prec = tokens[j - 1] if j >= 1 else None
            if prec is not None and \
                    prec.get("categorie_probable") == "elision" and \
                    _min(prec) in ("j'", "m'", "t'", "s'", "n'", "l'"):
                # R-D-41 note bis : élision pronominale + forme conjuguée
                # = pronom + verbe (« l'invite » ≠ « l'eau »)
                return False
            # R-D-41 note : un déterminant plein exige un nom — toute
            # forme verbale non présente est relue nominale (« les
            # fondations ») ; au présent c'est le pronom objet (« le
            # comprend ») ; « n' » n'est PAS un déterminant
            if prec is not None and (
                    prec.get("categorie_probable") == "determinant" or
                    (prec.get("categorie_probable") == "elision" and
                     _min(prec) == "d'") or
                    _min(prec) in DET):
                return temps != "present"
        return False

    def _nominal_flexible(self, tokens, j):
        """R-D-49 : un numéral exige un nom comptable — une forme résolue
        participe par auxiliaire est relue nominale après numéral."""
        tok = tokens[j]
        if _est_nominal(tok):
            return True
        fv = tok.get("forme_verbale") or {}
        prev_num = j >= 1 and tokens[j - 1].get("categorie_probable") in (
            "nombre", "nombre_chiffre")
        return fv.get("temps_probable") == "participe_passe" and prev_num

    def _quantif_portee(self, tok):
        n = _min(tok)
        if n in QUANTIF_UNIVERSAL:
            return "universelle"
        if n in QUANTIF_NEG_UNIV:
            return "negative_universelle"
        if n in QUANTIF_PARTIEL:
            return "partielle"
        return None

    # ------------------------------------------------- clusters verbaux
    def _clusters_verbaux(self, tokens):
        """Événements candidats : auxiliaire + participe fusionnés (R-D-43)."""
        n = len(tokens)
        idx_pp = {i for i, t in enumerate(tokens)
                  if (t.get("forme_verbale") or {}).get("temps_probable") ==
                  "participe_passe"}
        # secours inversion interrogative (calculé avant les clusters)
        idx_verbes_inv = set()
        for j, t in enumerate(tokens[:-1]):
            inv = tokens[j + 1].get("pronom_inversé") or \
                (j + 2 < n and tokens[j + 2].get("pronom_inversé"))
            if inv and _est_nominal(t) and _min(t) not in FORMES_NON_VERBES:
                idx_verbes_inv.add(j)
        clusters = []
        i = 0
        while i < n:
            t = tokens[i]
            fv = t.get("forme_verbale") or {}
            if t.get("note") == "marqueur_interrogatif_est_ce_que":
                i += 1
                continue
            temps = fv.get("temps_probable")
            f = _min(t)
            # adverbe en -ment : jamais un verbe ni une entité (R-D-43 note)
            if f.endswith("ment") and f not in ("comment", "longtemps",
                                                "néanmoins", "pourtant",
                                                "cependant", "avant"):
                i += 1
                continue
            # complément du nominal (d'argent, de travail) : lecture nominale
            if i >= 1 and _min(tokens[i - 1]) in ("de", "d'") and \
                    temps in ("present", "imparfait", "passe_simple",
                              "futur", "conditionnel"):
                i += 1
                continue
            # la forme est reprise par le secours d'inversion interrogative
            if i in idx_verbes_inv:
                i += 1
                continue
            # auxiliaire avoir/être présent + participe lexical → UN cluster
            if f in AUX_FORMES and \
                    not self._est_il_y_a(tokens, i):
                j = i + 1
                trouve = None
                while j < min(i + 5, n):
                    nj = _min(tokens[j])
                    if nj in CHAINE_SAUTS:
                        j += 1   # adverbe/négation intercalée : chaîne continue
                        continue
                    refl = i >= 1 and _min(tokens[i - 1]) in ("se", "s'",
                                                             "me", "m'",
                                                             "te", "t'")
                    if nj in {x.lower() for x in ADJECTIFS_M14} and \
                            not refl and \
                            f in ("est", "sont", "suis", "es", "sommes",
                                  "êtes", "étais", "étaient", "était",
                                  "sera", "seront", "serait", "seraient"):
                        break   # attribut adjectif après être non
                                # réfléchi, pas un participe (« s'est
                                # lavée » = vrai participe)
                    if _est_nominal(tokens[j]) and \
                            nj.endswith(("é", "ée", "és", "ées", "i", "is",
                                         "it", "ie", "ies", "u", "us",
                                         "ut", "ue", "ues")) and \
                            (j == i + 1 or all(
                                _min(tokens[k]) in CHAINE_SAUTS
                                for k in range(i + 1, j))) and \
                            (j == 0 or (
                                tokens[j - 1].get("categorie_probable")
                                != "determinant" and
                                _min(tokens[j - 1]) not in DET)):
                        # R-D-44 note : nominal participial après
                        # auxiliaire (n'a pas fini) → participe relu
                        trouve = j
                        break
                    if j in idx_pp and nj in ("été", "eu", "eue", "eus",
                                              "eues", "etee", "etees",
                                              "etes"):
                        j += 1   # auxiliaire-participe : chaîne continue
                        continue
                    if j in idx_pp:
                        trouve = j
                        break
                    break
                if trouve is not None:
                    chaine = [tokens[k]["forme"]
                              for k in range(i, trouve + 1)]
                    fvj = tokens[trouve].get("forme_verbale") or {}
                    clusters.append({
                        "verbe_idx": trouve, "aux_idx": i,
                        "participe": True,
                        "chaine": chaine,
                        "temps_aux": AUX_TEMPS_CORRECTION.get(
                            f, temps or "present"),
                        "aux_etre": f in AUX_ETRE_PRESENT or
                        any(x.lower() == "été" for x in chaine),
                        "lemme": fvj.get("lemme_probable"),
                        "forme": tokens[trouve]["forme"]})
                    i = trouve + 1
                    continue
            if temps == "present" and f in AUX_AVOIR and \
                    self._est_il_y_a(tokens, i):
                clusters.append({"verbe_idx": i, "aux_idx": None,
                                 "participe": False, "chaine": [t["forme"]],
                                 "aux_etre": False,
                                 "lemme": fv.get("lemme_probable"),
                                 "forme": t["forme"]})
                i += 1
                continue
            if f in FORMES_NON_VERBES:
                i += 1
                continue
            if temps and temps != "participe_passe" and \
                    f not in {x.lower() for x in ADJECTIFS_M14} and \
                    f not in TEMPS_COMPLEMENTS and \
                    not self._nominal_m14(tokens, i) and \
                    not (i >= 1 and _min(tokens[i - 1]) in ("de", "d'",
                                                            "en") and
                         self._nominal_m14(tokens, i)):
                clusters.append({"verbe_idx": i, "aux_idx": None,
                                 "participe": False,
                                 "chaine": [t["forme"]],
                                 "aux_etre": False,
                                 "lemme": fv.get("lemme_probable"),
                                 "forme": t["forme"],
                                 "temps_ambigu": temps not in (
                                     "present", "imparfait", "passe_simple",
                                     "futur", "conditionnel")})
                i += 1
                continue
            if temps == "participe_passe" and i not in idx_pp:
                i += 1
                continue
            # participe isolé sans auxiliaire (pleut/fait…)
            # R-D-44 note : pronom sujet (≤2) avant → présent probable
            pp_sujet = any(_min(tokens[k]) in PRONOMS_SUJET
                           for k in (i - 1, i - 2) if k >= 0)
            if temps == "participe_passe" and i in idx_pp and \
                    _min(t) not in {x.lower() for x in ADJECTIFS_M14} and \
                    not any(_min(tokens[k]) in AUX_FORMES
                            for k in (i - 1, i - 2) if k >= 0):
                clusters.append({"verbe_idx": i, "aux_idx": None,
                                 "participe": False,
                                 "chaine": [t["forme"]],
                                 "aux_etre": False,
                                 "lemme": fv.get("lemme_probable"),
                                 "forme": t["forme"],
                                 "participe_isole": True,
                                 "pp_present_probable": pp_sujet})
                i += 1
                continue
            i += 1
        return clusters

    def _est_il_y_a(self, tokens, i):
        return (i >= 2 and _min(tokens[i - 1]) == "y" and
                _min(tokens[i - 2]) == "il")

    def _reparer_lemme(self, lemme, forme):
        """R-D-43 : lemme réparé par tables déclarées (limites documentées).
        Sans lemme M13, repli sur la forme (table des radicaux)."""
        if not lemme:
            lemme = (forme or "").lower()
        if not lemme:
            return lemme
        if lemme in RADICAUX_IRREGULIERS:
            return RADICAUX_IRREGULIERS[lemme]
        l = lemme.lower()
        if l in RADICAUX_IRREGULIERS:
            return RADICAUX_IRREGULIERS[l]
        if l.endswith(("er", "ir", "re")) or l in ("être", "avoir", "aller",
                                                   "faire", "dire"):
            return lemme
        # futur 1er groupe : radical + r → radical + er
        if l.endswith("r") and not l.endswith("er"):
            return lemme[:-1] + "er"
        return lemme

    # ------------------------------------------------------------- quantités
    def _quantite_num(self, rep, ctx, tokens, i_num, entite_ref, verbe,
                      ev=None):
        tnum = tokens[i_num]
        valeur = tnum.get("valeur") if tnum.get("categorie_probable") == \
            "nombre_chiffre" else tnum.get("valeur_probable")
        if valeur is None:
            return None, i_num
        n = len(tokens)
        unite, grandeur, portee, role = None, "nombre", "exacte", "statique"
        j = i_num + 1
        if j < n:
            f = _min(tokens[j])
            fam = None
            for g, us in UNITES_FAMILLES:
                if f in us:
                    fam, unite = g, tokens[j]["forme"]
                    break
            if fam:
                grandeur = fam
            elif self._nominal_flexible(tokens, j) and \
                    verbe not in VERBES_MESURE:
                ent = self._entite_de(rep, ctx, tokens, j, role="objet")
                entite_ref = ent
        if verbe in VERBES_MESURE:
            grandeur = "autre" if unite else "nombre"
        if ev is not None and ev.get("impersonnel"):
            role = "statique"
        elif verbe in ("avoir", "posséder", "recevoir") and unite is None:
            role = "initiale"
        q = self._quantite(rep, grandeur, valeur, unite, entite_ref, portee,
                           role)
        if ev is not None and q:
            ev["quantites_refs"].append(q)
        return q, (j if (unite or (j < n and
                                   (self._nominal_flexible(tokens, j) or
                                    _est_nominal(tokens[j])))) else i_num)

    # ------------------------------------------------------------- principale
    def _phrase_vers_rep(self, ph, identifiant):
        tokens = ph["tokens"]
        phrase = ph["texte"]
        rep = self._rep_vide(identifiant, phrase)
        ctx = {"entite_par_gn": {}, "entite_par_idx": {},
               "ref_sujet_par_idx": {}, "sujet_global": None,
               "q_derniere": None, "idx_verbes": set()}
        clauses = self._clauses(tokens)
        negations = ph.get("negations") or []
        interrogation = ph.get("interrogation")
        n = len(tokens)

        # verbes dans une proposition « si » → hypothetique (R-D-44)
        # R-D-52 note : « s' » + « il » = si élidé (« S'il pleut »)
        idx_si = [i for i, t in enumerate(tokens)
                  if _min(t) == "si" or
                  (_min(t) == "s'" and i + 1 < n and
                   _min(tokens[i + 1]) == "il")]
        zones_si = []
        for si in idx_si:
            fin_si = next((k for k in range(si + 1, len(tokens))
                           if tokens[k]["forme"] == ","), len(tokens))
            zones_si.append((si, fin_si))

        # secours inversion interrogative : forme nominale + pronom inversé
        idx_verbes_inv = set()
        for j, t in enumerate(tokens[:-1]):
            inv = tokens[j + 1].get("pronom_inversé") or \
                (j + 2 < n and tokens[j + 2].get("pronom_inversé"))
            if inv and _est_nominal(t) and _min(t) not in FORMES_NON_VERBES:
                idx_verbes_inv.add(j)

        evs_ctx = []
        consomme = set()
        tous_clusters = self._clusters_verbaux(tokens)
        ctx["idx_verbes"] = ({c["verbe_idx"] for c in tous_clusters} |
                             {c["aux_idx"] for c in tous_clusters
                              if c["aux_idx"] is not None} |
                             idx_verbes_inv)
        i = 0
        while i < n:
            t = tokens[i]
            f = _min(t)
            cat = t.get("categorie_probable")

            # cluster verbal (aux+participe fusionnés ou verbe simple)
            cluster = next((c for c in tous_clusters
                            if c["aux_idx"] == i or
                            (c["verbe_idx"] == i and not c["participe"])),
                           None)
            if i in consomme:
                i += 1
                continue
            if cluster and (cluster["aux_idx"] == i or
                            cluster["verbe_idx"] == i):
                ev_id, saut = self._evenement(rep, ctx, tokens, cluster,
                                              clauses, negations, zones_si,
                                              interrogation, consomme,
                                              evs_ctx,
                                              clusters_liste=tous_clusters)
                evs_ctx.append((cluster, ev_id))
                i = saut
                continue

            # inversion interrogative (reste-t-il) : forme nominale re-lue
            if i in idx_verbes_inv:
                ev_id, saut = self._evenement_inversion(rep, ctx, tokens, i,
                                                        clauses, interrogation,
                                                        consomme, evs_ctx)
                evs_ctx.append((None, ev_id))
                i = saut
                continue

            if f in PRONOMS_SUJET and cat == "pronom" and \
                    not t.get("pronom_inversé"):
                # R-D-57 : sujet impersonnel (il pleut / il y a) → pas de REF
                impersonnel_devant = False
                for k in range(i + 1, min(i + 5, n)):
                    fk2 = _min(tokens[k])
                    if fk2 in ("y", "ne", "n'", "pas", "plus", "jamais"):
                        continue
                    fv2 = tokens[k].get("forme_verbale") or {}
                    l2 = (fv2.get("lemme_probable") or "").lower()
                    l2 = RADICAUX_IRREGULIERS.get(l2, l2)
                    if l2 in ("pleuvoir", "neiger", "falloir"):
                        impersonnel_devant = True
                    if fk2 == "a" and _min(tokens[i]) == "il" and \
                            k >= 2 and _min(tokens[k - 1]) == "y":
                        impersonnel_devant = True
                    break
                if not impersonnel_devant:
                    self._ref_sujet(rep, ctx, tokens, i)
                i += 1
                continue
            if f in PRONOMS_OBJET and cat == "pronom" and \
                    not t.get("pronom_inversé"):
                # R-D-57 : « y » de « il y a » → pas de REF
                # R-D-51 note : « en » + nominal = préposition, pas pronom
                if not (f == "y" and i + 1 < n and
                        _min(tokens[i + 1]) == "a") and \
                        not (f == "en" and i + 1 < n and
                             (self._nominal_m14(tokens, i + 1) or
                              _min(tokens[i + 1]) in TEMPS_COMPLEMENTS)):
                    self._ref_objet(rep, ctx, tokens, i)
                i += 1
                continue

            # déterminant possessif + nom → possession (R-D-51)
            if f in DET_POSSESSIFS and i + 1 < n and \
                    _est_nominal(tokens[i + 1]):
                ent_id = self._entite_de(rep, ctx, tokens, i + 1,
                                         role="possede")
                possesseur = ctx["sujet_global"]
                self._reference(rep, t["forme"], "possessif",
                                [ent_id] if ent_id else [],
                                referent=possesseur,
                                justification=("possesseur = sujet du segment "
                                               "(R-D-51)") if possesseur
                                else "")
                if possesseur:
                    self._relation(rep, "possession", possesseur, "possede",
                                   ent_id)
                i += 2
                continue

            # quantificateur + nom (R-D-50)
            portee = self._quantif_portee(t)
            if portee and i + 1 < n and _est_nominal(tokens[i + 1]):
                ent_id = self._entite_de(rep, ctx, tokens, i + 1)
                self._quantite(rep, "nombre", None, None, ent_id, portee,
                               "statique", operateur="au_moins")
                i += 2
                continue

            # R-D-41 note bis : « le/la/les » devant une forme au présent
            # est le pronom objet (« Elle le comprend »)
            if f in ("le", "la", "les") and cat == "determinant" and \
                    i + 1 < n and \
                    ((tokens[i + 1].get("forme_verbale") or {}).get(
                        "temps_probable") == "present"):
                self._ref_objet(rep, ctx, tokens, i)
                i += 1
                continue

            # élision pronom + verbe (l' invite, j' arrive) → REF (R-D-56)
            if cat == "elision" and f in ("l'", "j'", "m'", "t'") and \
                    i + 1 < n and (tokens[i + 1].get("forme_verbale") or
                                   tokens[i + 1].get("forme_verbale_ambigue")):
                if f == "l'":
                    self._ref_objet(rep, ctx, tokens, i)
                else:
                    self._ref_sujet(rep, ctx, tokens, i)
                i += 1
                continue

            # GN (déterminant + nom) hors verbe
            if cat in ("determinant", "elision") and i + 1 < n and \
                    self._nominal_m14(tokens, i + 1) and \
                    f not in ("de", "d'"):
                role_gn = ("inconnu" if f.startswith("quel") else None)
                ent_id = self._entite_de(rep, ctx, tokens, i + 1,
                                         role=role_gn)
                if role_gn:
                    ctx["entite_par_idx"].pop(i + 1, None)   # non sujet
                i += 2
                continue
            if f in ("de", "d'") and i >= 1 and _est_nominal(tokens[i - 1]) \
                    and i + 1 < n and _est_nominal(tokens[i + 1]):
                # « N de M » traité après la marche (possessions_de)
                i += 1
                continue

            if f in INTERROGATIFS:
                i += 1   # mot interrogatif : jamais une entité (R-D-55)
                continue
            if (f.endswith("ment") and f != "comment") or \
                    f in LIEU_ADVERBES or f in ADVERBES_GRADUATION:
                i += 1   # adverbe : jamais une entité
                continue
            if len(t["forme"]) <= 2 and cat.startswith("nom") and \
                    f not in ("an", "as", "os", "ut", "or", "ah", "oh",
                              "he", "ha", "eh", "île"):
                i += 1   # fragment de tokenisation (c/ur) : non-entité
                continue
            if cat in ("nombre", "nombre_chiffre") and i + 1 < n and \
                    self._nominal_m14(tokens, i + 1):
                ent_id = self._entite_de(rep, ctx, tokens, i + 1)
                self._quantite_num(rep, ctx, tokens, i, ent_id, None)
                i += 2
                continue
            if _est_nominal(t) and i not in ctx["entite_par_idx"]:
                self._entite_de(rep, ctx, tokens, i)
                i += 1
                continue
            i += 1

        # sujet global = sujet du 1er événement (pour possessifs précoces)
        if evs_ctx:
            ev0 = self._par_id(rep, "evenements", evs_ctx[0][1])
            if ev0:
                ctx["sujet_global"] = ev0["agent"]

        # possessifs antérieurs au 1er sujet : seconde passe (rare)
        for ref in rep["references"]:
            if ref["forme_pronom"] == "possessif" and \
                    ref["referent_retenu"] is None and ctx["sujet_global"]:
                ref["referent_retenu"] = ctx["sujet_global"]
                ref["statut"] = "DEDUIT"
                ref["justification"] = ("possesseur = sujet de la phrase "
                                        "(R-D-51)")
                possede_id = ref["candidats"][0] if ref["candidats"] else None
                if possede_id:
                    self._relation(rep, "possession", ctx["sujet_global"],
                                   "possede", possede_id)

        # R-D-43 note : porteur de négation sans événement → impératif lu
        if not evs_ctx and negations:
            for neg in negations:
                port = neg.get("porteur_probable")
                idx_p = next((k for k, tk in enumerate(tokens)
                              if tk["forme"] == port), None) \
                    if port else None
                if idx_p is None and neg.get("noyau") and \
                        neg.get("seconde_partie"):
                    # R-D-43 note : porteur absent → le token entre le
                    # noyau (ne) et la seconde partie (pas) est le porteur
                    idx_ne = next((k for k, tk in enumerate(tokens)
                                   if tk["forme"] == neg["noyau"]), None)
                    idx_sp = next((k for k, tk in enumerate(tokens)
                                   if tk["forme"] ==
                                   neg["seconde_partie"]), None)
                    if idx_ne is not None and idx_sp is not None and \
                            idx_sp - idx_ne == 2:
                        idx_p = idx_ne + 1
                if idx_p is None or idx_p in consomme or \
                        idx_p in ctx["idx_verbes"]:
                    continue
                port = tokens[idx_p]["forme"]
                lemme_p = RADICAUX_IRREGULIERS.get(port.lower(),
                                                   port.lower())
                cluster_p = {"verbe_idx": idx_p, "aux_idx": None,
                             "participe": False, "chaine": [port],
                             "aux_etre": False, "lemme": lemme_p,
                             "forme": port}
                ev_id, saut = self._evenement(rep, ctx, tokens, cluster_p,
                                              clauses, negations, zones_si,
                                              interrogation, consomme,
                                              evs_ctx,
                                              clusters_liste=tous_clusters)
                evs_ctx.append((cluster_p, ev_id))
                ev_imp = self._par_id(rep, "evenements", ev_id)
                if ev_imp:
                    ev_imp["statut"] = "DEDUIT"
                break

        # interrogations (R-D-55) — aucune réponse inventée
        self._interrogation(rep, interrogation, tokens, evs_ctx)
        # possessions « N de M » (R-D-51)
        self._possessions_de(rep, ctx, tokens)
        # conditions / causes / conséquences (R-D-52/53)
        self._conditions_causes(rep, tokens, clauses)
        # comparaisons (R-D-54)
        self._comparaisons(rep, ctx, tokens)
        # contradictions (R-D-58)
        self._contradictions(rep, tokens)
        # statut global (R-D-59)
        self._statut_global(rep)
        return rep

    def _sujet_gauche(self, rep, ctx, tokens, vi, clause, interrogation,
                      clusters=None):
        sujet_id = None
        forme_sujet = None
        franchies = 0
        idx_verbes = {c["verbe_idx"] for c in (clusters or [])} | \
            {c["aux_idx"] for c in (clusters or []) if c["aux_idx"]}
        j = vi - 1
        borne = max(0, vi - 14)   # clause.debut ne borne pas (incises)
        while j >= borne:
            if tokens[j]["forme"] == ",":
                deb_seg = next((k for k in range(j - 1, -1, -1)
                                if tokens[k]["forme"] == ","), -1) + 1
                if any(v in idx_verbes for v in range(deb_seg, j)):
                    break
                if deb_seg < j and _min(tokens[deb_seg]) in \
                        PREPOSITIONS_INCISE:
                    j = deb_seg - 1
                    continue   # complément prépositionnel : franchissable
                ent_seg = [k for k in range(deb_seg, j)
                           if k in ctx["entite_par_idx"]]
                if ent_seg:
                    ke = ent_seg[-1]
                    if ke >= 1 and _min(tokens[ke - 1]) in ("de", "d'"):
                        poss = [k for k in ent_seg if k < ke - 1]
                        if poss:
                            forme_sujet = ("ent", poss[-1])
                            break
                        j = deb_seg - 1
                        continue
                    forme_sujet = ("ent", ke)
                    break   # GN initial : dernier candidat = sujet
                franchies += 1
                if franchies > 2:
                    break
                j = deb_seg - 1
                continue   # incise vide : franchissable (déclaré)
            if tokens[j]["forme"] in PONCT:
                break
            fj = _min(tokens[j])
            if j in ctx["entite_par_idx"]:
                if j >= 1 and _min(tokens[j - 1]) in ("de", "d'"):
                    j -= 2   # possesseur « N de M » + son « de » : sautés
                    continue
                forme_sujet = ("ent", j)
                break
            if fj in PRONOMS_SUJET:
                forme_sujet = ("pron", j)
                break
            if fj in ("qui",):
                forme_sujet = ("qui", j)
                break
            if fj in ("par", "de", "d'") or \
                    tokens[j].get("categorie_probable") in (
                        "preposition", "conjonction_subordination",
                        "conjonction_coordination"):
                break
            j -= 1
        if forme_sujet:
            genre, j = forme_sujet
            if genre == "ent":
                sujet_id = ctx["entite_par_idx"][j]
                self._par_id(rep, "entites", sujet_id)["role_phrase"] = \
                    "sujet"
            elif genre == "pron":
                if j in ctx["ref_sujet_par_idx"]:
                    sujet_id = ctx["ref_sujet_par_idx"][j]
                elif tokens[j].get("pronom_inversé"):
                    sujet_id = None   # pronom inversé : pas de REF (déclaré)
                else:
                    sujet_id = self._ref_sujet(rep, ctx, tokens, j)
            else:
                sujet_id = None   # « qui » interrogatif : agent demandé
        return sujet_id

    def _evenement(self, rep, ctx, tokens, cluster, clauses, negations,
                   zones_si, interrogation, consomme, evs_ctx,
                   clusters_liste=None):
        tous_clusters_local = clusters_liste or []
        vi = cluster["verbe_idx"]
        fv = tokens[vi].get("forme_verbale") or {}
        temps = fv.get("temps_probable")
        clause = self._clause_de(clauses, vi)
        n_tokens = len(tokens)

        lemme = self._reparer_lemme(cluster["lemme"], cluster["forme"])
        # R-D-44 note : M13 classe parfois un conditionnel en imparfait
        # (suffixe -rait avant -erait) — réparation déclarée sur la forme
        if cluster["forme"].lower().endswith(
                ("rait", "raient", "rais", "riez", "rions")) and \
                temps == "imparfait":
            temps = "conditionnel"
        if cluster.get("participe_isole"):
            if cluster.get("pp_present_probable"):
                temps_rep, etat = "present", "en_cours"   # R-D-44 note
            else:
                temps_rep, etat = "inconnu", "inconnu"
        elif cluster["participe"]:
            t_aux = cluster.get("temps_aux") or "present"
            temps_rep = {"present": "passe_compose",
                         "imparfait": "imparfait",   # plus-que-parfait conv.
                         "passe_simple": "passe_simple",
                         "futur": "futur",
                         "conditionnel": "inconnu"}.get(t_aux,
                                                        "passe_compose")
            etat = "termine"
        elif temps == "present":
            temps_rep, etat = "present", "en_cours"
        elif temps == "imparfait":
            temps_rep, etat = "imparfait", "en_cours"
        elif temps == "passe_simple":
            temps_rep, etat = "passe_simple", "termine"
        elif temps == "futur":
            temps_rep, etat = "futur", "futur"
        elif temps == "conditionnel":
            temps_rep, etat = "inconnu", "eventuel"
        elif cluster.get("temps_ambigu"):
            # R-D-44 note : temps ambigu M13 (ex. present_ou_imparfait)
            # → conservé ambigu, jamais tranché arbitrairement
            temps_rep, etat = "inconnu", "inconnu"
        else:
            temps_rep, etat = "inconnu", "inconnu"
        for (si, fin_si) in zones_si:
            if si < vi < fin_si and temps_rep != "inconnu":
                etat = "hypothetique"

        # pronominal : se/s' ADJACENT au verbe (R-D-43) — « s' » de la
        # si-élision (« S'il pleut ») n'est pas un réfléchi
        prefixe_refl = ""
        debut = cluster["aux_idx"] if cluster["aux_idx"] is not None else vi
        if debut >= 1 and _min(tokens[debut - 1]) in ("se", "s'", "me",
                                                      "m'", "te", "t'"):
            prefixe_refl = "s'"

        # polarité : « ne » avant le verbe, même proposition (R-D-45)
        polarite, portee = "affirmee", None
        for neg in negations:
            if (neg.get("seconde_partie") or "") == "que":
                continue   # « ne...que » = restrictif (R-D-45 note)
            idx_ne = next((k for k, tk in enumerate(tokens)
                           if tk["forme"] == neg["noyau"]), None)
            idx_port = next((k for k, tk in enumerate(tokens)
                             if tk["forme"] == neg.get("porteur_probable")),
                            None)
            if idx_port is not None and any(
                    _min(tokens[k]) in ("que", "qu'")
                    for k in range(idx_port + 1, min(idx_port + 4, n_tokens))
                    if k < n_tokens):
                continue   # « ne V que » = restrictif (R-D-45 note)
            if idx_ne is not None and idx_ne < debut and \
                    self._clause_de(clauses, idx_ne)["debut"] == \
                    clause["debut"]:
                polarite = "niee"
                portee = clause["texte"] or phrase_globale(tokens)
                break

        ev = {
            "verbe": (prefixe_refl + lemme) if prefixe_refl else lemme,
            "forme_textuelle": cluster["forme"],
            "temps": temps_rep,
            "etat": etat,
            "polarite": polarite,
            "negation": polarite == "niee",
            "portee_negation": portee,
            "agent": None, "patient": None, "destinataire": None,
            "lieu": None,
            "ordre_chronologique": len(evs_ctx) + 1,
            "quantites_refs": [],
            "impersonnel": False,
            "statut": "AMBIGU" if cluster.get("temps_ambigu")
            else "EXPLICITE",
        }
        ev_id = self._ajouter(rep, "evenements", ev, "EV")

        # impersonnel (R-D-57) — avant la recherche de sujet
        impersonnel = False
        if lemme in ("pleuvoir", "neiger", "falloir") or \
                self._est_il_y_a(tokens, cluster["aux_idx"] or vi):
            impersonnel = True
        elif lemme in ("rester", "exister") and any(
                _min(tokens[k]) in ("il", "ce") and
                tokens[k].get("pronom_inversé")
                for k in list(range(debut - 2, debut + 3))
                if 0 <= k < n_tokens):
            impersonnel = True   # « reste-t-il » inversé (R-D-57)
        elif lemme in ("rester", "exister") and any(
                _min(tokens[k]) in ("il", "ce")
                for k in (debut - 1, debut - 2) if k >= 0):
            impersonnel = True
        ev["impersonnel"] = impersonnel
        sujet_id = None if impersonnel else self._sujet_gauche(
            rep, ctx, tokens, debut, clause, interrogation,
            clusters=tous_clusters_local)

        consomme.update(range(debut, vi + 1))

        # passive ? (R-D-47)
        reflexif = bool(prefixe_refl)
        passive = False
        if cluster["participe"] and not reflexif:
            if cluster.get("aux_etre") or \
                    any(x.lower() == "été" for x in cluster["chaine"]):
                passive = True
        if passive and lemme.lower() in VERBES_INTRANSITIFS_ETRE:
            passive = False   # « est né » = passé composé actif (R-D-47 note)
        if passive:
            ev["patient"] = sujet_id
            if sujet_id:
                ent = self._par_id(rep, "entites", sujet_id)
                ent["role_phrase"] = "objet"
            agent_trouve = None
            for j in range(vi, min(vi + 6, len(tokens))):
                if _min(tokens[j]) == "par":
                    agent_trouve = self._gn_droite(rep, ctx, tokens, j + 1,
                                                   role="agent_passive")
                    consomme.update((j, j + 1))
                    break
            ev["agent"] = agent_trouve
            for j in range(vi, min(vi + 6, len(tokens))):
                if _min(tokens[j]) == "en" and \
                        self._nominal_m14(tokens, j + 1):
                    ent_id = self._gn_droite(rep, ctx, tokens, j + 1)
                    if ent_id:
                        ent = self._par_id(rep, "entites", ent_id)
                        if ent:
                            ent["role_phrase"] = "inconnu"
                    consomme.update((j, j + 1))
                    break
            if agent_trouve is None and not interrogation:
                self._incertitude(
                    rep, "agent de la passive (aucun complément « par »)",
                    "information_absente",
                    necessaires=["complément d'agent exprimé"])
            consomme.update(range(debut, vi + 1))
            return ev_id, vi + 1

        # pronom inversé après le verbe → sujet grammatical non résolu
        if sujet_id is not None and any(
                tokens[k].get("pronom_inversé")
                for k in (vi + 1, vi + 2) if k < len(tokens)):
            ent_r = self._par_id(rep, "entites", sujet_id)
            if ent_r:
                ent_r["role_phrase"] = "inconnu"   # non sujet
            sujet_id = None
            ev["agent"] = None
            self._incertitude(rep, "sujet inversé (forme interrogative)",
                              "information_absente",
                              necessaires=["sujet exprimé hors inversion"])
        # relatif « que » dans la clause → patient intra-phrase (R-D-56)
        idx_que = next((k for k in range(clause.get("debut", 0), debut)
                        if _min(tokens[k]) in ("que", "qu'")), None)
        if ev["patient"] is None and cluster["participe"] and \
                not prefixe_refl and idx_que is not None:
            ref_q = self._ref_objet(rep, ctx, tokens, idx_que)
            if ref_q:
                ev["patient"] = ref_q
        ev["agent"] = sujet_id
        if sujet_id:
            ent_s = self._par_id(rep, "entites", sujet_id)
            if ent_s and ent_s["role_phrase"] in ("inconnu", "possede",
                                                  "possesseur"):
                ent_s["role_phrase"] = "sujet"

        # compléments à droite (R-D-46/R-D-49/R-D-51) — après le verbe
        lim = min(vi + 6, len(tokens))
        i = vi + 1
        avoir_poss = (lemme in ("avoir", "posséder")) and not cluster[
            "participe"] and not impersonnel
        while i < lim:
            tk = tokens[i]
            fk = _min(tk)
            if tk["forme"] in PONCT or fk in ("et", "puis", "mais", "que",
                                              "parce", "car", "si", "donc",
                                              "quand"):
                break
            if (fk.endswith("ment") and fk != "comment") or \
                    fk in LIEU_ADVERBES or fk in ADVERBES_GRADUATION:
                consomme.add(i)   # adverbe : ni entité ni participant
                i += 1
                continue
            if tk.get("categorie_probable") == "preposition" or \
                    fk in ("au", "aux"):
                if fk in ("à", "au", "aux") and lemme == "être" and \
                        i + 1 < len(tokens) and \
                        self._nominal_m14(tokens, i + 1) and \
                        (_min(tokens[i + 1]) in ADJECTIFS_M14 or
                         _min(tokens[i + 1]) in COULEURS):
                    # « être à sec » : état adjectival, pas destinataire
                    if sujet_id:
                        ent = self._par_id(rep, "entites", sujet_id)
                        ent["proprietes"]["qualite"] = \
                            "à " + tokens[i + 1]["forme"]
                    consomme.update((i, i + 1))
                    break
                if fk in ("à", "au", "aux"):
                    ent_id = self._gn_droite(rep, ctx, tokens, i + 1,
                                             role="destinataire")
                    if ent_id:
                        ent = self._par_id(rep, "entites", ent_id)
                        if ent["nom"].lower() in TEMPS_COMPLEMENTS:
                            ent["role_phrase"] = "inconnu"
                        else:
                            ev["destinataire"] = ent_id
                        consomme.update((i, i + 1))
                elif fk in PREPOSITIONS_LIEU:
                    ent_id = self._gn_droite(rep, ctx, tokens, i + 1,
                                             role="lieu")
                    if ent_id:
                        ev["lieu"] = ent_id
                        consomme.update((i, i + 1))
                break
            if tk.get("categorie_probable") in ("nombre", "nombre_chiffre"):
                ent_ref = sujet_id
                q, dernier = self._quantite_num(rep, ctx, tokens, i, ent_ref,
                                                lemme, ev=ev)
                consomme.add(i)
                if dernier != i:
                    consomme.add(dernier)
                    # R-D-49/51 : numéral + comptable → patient + possession
                    ent_obj = ctx["entite_par_idx"].get(dernier)
                    if ent_obj and not ev["patient"] and \
                            lemme not in VERBES_MESURE:
                        ev["patient"] = ent_obj
                        if avoir_poss and sujet_id:
                            self._relation(rep, "possession", sujet_id,
                                           "possede", ent_obj,
                                           quantite_ref=q)
                    i = dernier + 1
                else:
                    i += 1
                continue
            if lemme == "être" and self._nominal_m14(tokens, i) and \
                    not prefixe_refl:
                break   # être : nominal = attribut (géré après, R-D-48)
            if self._nominal_m14(tokens, i) and _min(tk) in \
                    TEMPS_COMPLEMENTS:
                ent_id = self._entite_de(rep, ctx, tokens, i)
                if ent_id:
                    ent = self._par_id(rep, "entites", ent_id)
                    ent["role_phrase"] = "inconnu"   # complément de temps
                consomme.add(i)
                break
            if self._nominal_m14(tokens, i):
                preceded_by_num = (i - 1 >= 0 and
                                   tokens[i - 1].get("categorie_probable")
                                   in ("nombre", "nombre_chiffre"))
                if lemme in VERBES_MESURE and preceded_by_num:
                    consomme.add(i)
                    break
                det_gauche = i >= 1 and \
                    (tokens[i - 1].get("categorie_probable") in
                     ("determinant", "elision") or
                     _min(tokens[i - 1]) in DET)
                if prefixe_refl and not det_gauche:
                    consomme.add(i)   # R-D-43 : pas de COD ni d'entité
                    break
                ent_id = self._entite_de(rep, ctx, tokens, i, role="objet")
                ent = self._par_id(rep, "entites", ent_id)
                if avoir_poss and ent["nom"].lower() == "besoin" and \
                        i + 1 < len(tokens) and _min(tokens[i + 1]) in \
                        ("de", "d'"):
                    obj = self._gn_droite(rep, ctx, tokens, i + 2)
                    if obj and sujet_id:
                        self._relation(rep, "dependance", sujet_id,
                                       "a_besoin_de", obj)
                        consomme.update((i, i + 1, i + 2))
                    elif obj and not sujet_id:
                        self._incertitude(rep, "sujet du besoin",
                                          "information_absente",
                                          necessaires=["sujet exprimé"])
                    elif not obj:
                        self._incertitude(rep, "objet du besoin",
                                          "information_absente",
                                          necessaires=["complément « de » "
                                                       "exprimé"])
                    break
                ev["patient"] = ent_id
                consomme.add(i)
                if avoir_poss and sujet_id:
                    self._relation(rep, "possession", sujet_id, "possede",
                                   ent_id, quantite_ref=ctx["q_derniere"])
                k = i + 1
                if k < lim and _min(tokens[k]) in ("à", "au", "aux"):
                    d_id = self._gn_droite(rep, ctx, tokens, k + 1,
                                           role="destinataire")
                    if d_id:
                        ev["destinataire"] = d_id
                        consomme.update((k, k + 1))
                elif k < lim and _min(tokens[k]) == "en":
                    l_id = self._gn_droite(rep, ctx, tokens, k + 1)
                    if l_id:
                        ent2 = self._par_id(rep, "entites", l_id)
                        if ent2:
                            ent2["role_phrase"] = "inconnu"
                        consomme.update((k, k + 1))
                elif k < lim and _min(tokens[k]) in PREPOSITIONS_LIEU:
                    l_id = self._gn_droite(rep, ctx, tokens, k + 1,
                                           role="lieu")
                    if l_id:
                        ev["lieu"] = l_id
                        consomme.update((k, k + 1))
                break
            i += 1

        # attribut : être + adjectif (R-D-48) — pas de COD avec être
        if lemme == "être" and not cluster["participe"] and not impersonnel:
            k = debut + 1
            while k < lim and \
                    tokens[k].get("categorie_probable") == "ponctuation":
                k += 1
            plus_skip = False
            while k < lim and (_min(tokens[k]) in ("plus", "moins", "aussi")
                               or _min(tokens[k]) in ADVERBES_GRADUATION):
                plus_skip = True
                consomme.add(k)
                k += 1
            if k < lim and (self._nominal_m14(tokens, k) or
                            _min(tokens[k]) in ADJECTIFS_M14 or
                            _min(tokens[k]) in COULEURS):
                nf = _min(tokens[k])
                prev_num = k >= 1 and tokens[k - 1].get(
                    "categorie_probable") in ("nombre", "nombre_chiffre")
                if prev_num and nf not in ADJECTIFS_M14 and \
                        nf not in COULEURS:
                    consomme.update((k - 1, k))
                elif nf in ADJECTIFS_M14 or nf in COULEURS or plus_skip:
                    # R-D-48 : attribut adjectif — jamais un COD ; ce qui
                    # suit (comparatif « que ») est protégé de la marche
                    cle = ("couleur" if nf in COULEURS else "qualite")
                    if sujet_id:
                        ent = self._par_id(rep, "entites", sujet_id)
                        ent["proprietes"][cle] = tokens[k]["forme"]
                    ev["patient"] = None
                    consomme.add(k)
                    consomme.add(k + 1)
                else:
                    ent_id = self._entite_de(rep, ctx, tokens, k,
                                             role="objet")
                    ev["patient"] = ent_id
                    consomme.add(k)
        consomme.update(range(debut, vi + 1))
        return ev_id, vi + 1

    def _evenement_inversion(self, rep, ctx, tokens, i, clauses,
                             interrogation, consomme, evs_ctx):
        """R-D-55/R-D-57 : forme nominale suivie d'un pronom inversé
        (« reste-t-il ») re-lue comme verbe (inversion interrogative)."""
        t = tokens[i]
        fv = t.get("forme_verbale") or {}
        lemme = fv.get("lemme_probable") or t["forme"].lower()
        if lemme in INVERSION_VERBES:
            lemme = INVERSION_VERBES[lemme]
        elif not lemme.endswith(("er", "ir", "re")):
            lemme = lemme + "er"
        clause = self._clause_de(clauses, i)
        ev = {
            "verbe": lemme,
            "forme_textuelle": t["forme"],
            "temps": "inconnu", "etat": "inconnu",
            "polarite": "affirmee", "negation": False,
            "portee_negation": None,
            "agent": None, "patient": None, "destinataire": None,
            "lieu": None,
            "ordre_chronologique": len(evs_ctx) + 1,
            "quantites_refs": [],
            "impersonnel": lemme in VERBES_IMPERSONNELS,
            "statut": "DEDUIT",
        }
        if ev["impersonnel"]:
            pass   # sujet inversé « il » non référentiel (R-D-57)
        ev_id = self._ajouter(rep, "evenements", ev, "EV")
        # « combien de X » avant le verbe → entité
        for k, tk in enumerate(tokens[:i]):
            if _min(tk) == "combien" and k + 2 < i and \
                    _min(tokens[k + 1]) == "de" and _est_nominal(tokens[k + 2]):
                self._entite_de(rep, ctx, tokens, k + 2)
        consomme.add(i)
        return ev_id, i + 1


def phrase_globale(tokens):
    morceaux = []
    for t in tokens:
        f = t["forme"]
        if f in PONCT:
            if morceaux:
                morceaux[-1] = morceaux[-1] + f
            continue
        if f.endswith("'"):
            morceaux.append(f)
        elif morceaux and morceaux[-1].endswith("'"):
            morceaux[-1] = morceaux[-1] + f
        else:
            morceaux.append(f)
    return " ".join(morceaux)


# ------------------------------------------------- conditions / causes
def _conditions_causes(self, rep, tokens, clauses):
    n = len(tokens)
    for i, t in enumerate(tokens):
        f = _min(t)
        type_c, causalite = None, None
        if f == "si" or (f == "s'" and i + 1 < n and
                         _min(tokens[i + 1]) == "il"):
            type_c = "condition"
        elif f in CONNECTEURS_CAUSE:
            type_c, causalite = "cause", True
        elif f in CONNECTEURS_CONSEQUENCE:
            type_c, causalite = "consequence", True
        elif f in CONNECTEURS_TEMP:
            type_c = "temporelle"
        if type_c is None:
            continue
        debut_texte = i + 1
        if debut_texte < n and _min(tokens[debut_texte]) in ("qu'", "d'",
                                                             "l'", "s'"):
            debut_texte += 1   # élision qu'/d' après le connecteur
        fin = next((k for k in range(debut_texte, n)
                    if tokens[k]["forme"] == ","), n)
        subordonnee = self._texte(tokens[debut_texte:fin])
        avant = self._texte(tokens[:i])
        apres = self._texte(tokens[fin + 1:]) if fin < n else ""
        if type_c in ("condition", "temporelle"):
            antecedent = subordonnee
            consequent = apres if i == 0 else avant
        elif type_c == "cause":
            antecedent = subordonnee
            consequent = avant
        else:   # conséquence (donc)
            antecedent = avant
            consequent = self._texte(tokens[i + 1:])
        c = {
            "type": type_c,
            "antecedent": antecedent or "(proposition introduite par %s)"
            % t["forme"],
            "consequence": consequent or "(non exprimée)",
            "modalite": "eventuelle",
            "portee": "globale",
            "informations_manquantes": [],
            "causalite_explicite": causalite,
            "statut": "EXPLICITE",
        }
        self._ajouter(rep, "conditions", c, "C")


def _interrogation(self, rep, interrogation, tokens, evs_ctx):
    if not interrogation:
        return
    type_m13 = interrogation.get("type")
    # R-D-55 : le mot interrogatif EST l'indice premier (même en inversion)
    mot = ""
    debut_scan = 0
    if interrogation.get("type") == "est_ce_que":
        # R-D-55 note : sauter le marqueur « est-ce que » (≤3 tokens initiaux)
        debut_scan = 1
        while debut_scan < len(tokens) and _min(tokens[debut_scan]) in (
                "est", "ce", "que", "qu'", "est-ce", "-"):
            debut_scan += 1
    for tk in tokens[debut_scan:]:
        tf = _min(tk)
        if tf in INTERROGATIFS:
            mot = tf
            break
    if not mot:
        mot = (interrogation.get("mot") or "").lower()
    ev_ids = [e for _, e in evs_ctx]
    ev_cible = ev_ids[0] if ev_ids else None
    qi = {"type": None, "element_recherche": None,
          "entite_concernee": None, "evenement_concerne": ev_cible,
          "contraintes_reponse": [], "informations_necessaires": [],
          "statut": "EXPLICITE"}
    if mot == "combien":
        qi["type"] = "combien_de"
        qi["element_recherche"] = ("quantite_finale" if
                                   any(e["verbe"] == "rester"
                                       for e in rep["evenements"])
                                   else "quantite")
        qi["informations_necessaires"] = ["quantité demandée par la phrase"]
    elif mot.startswith("quel"):
        qi["type"] = "quel"
        qi["element_recherche"] = "identite"
    elif mot in ("qui", "que", "quoi", "où", "quand", "pourquoi",
                 "comment"):
        qi["type"] = {"qui": "qui", "que": "que", "quoi": "que",
                      "où": "ou", "quand": "quand",
                      "pourquoi": "pourquoi",
                      "comment": "comment"}[mot]
        qi["element_recherche"] = {"qui": "agent", "que": "objet",
                                   "ou": "lieu", "quand": "moment",
                                   "pourquoi": "cause",
                                   "comment": "maniere"}.get(qi["type"],
                                                             "information")
    elif type_m13 in ("est_ce_que", "inversion_pronom"):
        qi["type"] = "vrai_faux"
        qi["element_recherche"] = "confirmation_ou_infirmation"
        qi["informations_necessaires"] = ["vrai ou faux sur l'événement"]
    elif type_m13 == "oui_non_inversion_ou_intonation":
        qi["type"] = "oui_non"
        qi["element_recherche"] = "confirmation_ou_infirmation"
    else:
        qi["type"] = {"qui": "qui", "que": "que", "quoi": "que",
                      "ou": "ou", "quand": "quand", "pourquoi": "pourquoi",
                      "comment": "comment"}.get(mot, "que")
        qi["element_recherche"] = {"qui": "agent", "que": "objet",
                                   "ou": "lieu", "quand": "moment",
                                   "pourquoi": "cause",
                                   "comment": "maniere"}.get(qi["type"],
                                                             "information")
    for k, tk in enumerate(tokens):
        if _min(tk) == "combien" and k + 2 < len(tokens) and                 _min(tokens[k + 1]) == "de" and _est_nominal(tokens[k + 2]):
            ent_id = self._entite_de(rep, ctx_fictif(rep), tokens, k + 2)
            qi["entite_concernee"] = ent_id
    self._ajouter(rep, "interrogations", qi, "QI")


def ctx_fictif(rep):
    return {"entite_par_gn": {}, "entite_par_idx": {},
            "ref_sujet_par_idx": {}, "sujet_global": None,
            "q_derniere": None}


def _comparaisons(self, rep, ctx, tokens):
    n = len(tokens)
    for i, t in enumerate(tokens):
        f = _min(t)
        if f in ("plus", "moins", "aussi") and i + 2 < n and \
                _min(tokens[i + 2]) == "que":
            dimension = tokens[i + 1]["forme"]
            a = None
            for k in range(i - 1, max(i - 9, -1), -1):
                if tokens[k]["forme"] in PONCT:
                    break
                if k in ctx["entite_par_idx"]:
                    if k >= 1 and _min(tokens[k - 1]) in ("de", "d'"):
                        continue   # possesseur : pas le comparant
                    a = ctx["entite_par_idx"][k]
                    break
            b = self._gn_droite(rep, ctx, tokens, i + 3)
            op = {"plus": "plus_que", "moins": "moins_que",
                  "aussi": "egal_a"}[f]
            if a and b:
                self._comparaison(rep, a, b, op, dimension, "EXPLICITE")


def _entite_gauche_depuis(self, rep, ctx, tokens, i):
    for k in range(i - 1, max(i - 8, -1), -1):
        if tokens[k]["forme"] in PONCT:
            break
        if k in ctx["entite_par_idx"]:
            return ctx["entite_par_idx"][k]
    return None


def _comparaison(self, rep, a, b, op, dimension, statut):
    self._ajouter(rep, "comparaisons", {
        "a": a, "b": b, "operateur": op, "dimension": dimension,
        "statut": statut}, "CMP")


def _possessions_de(self, rep, ctx, tokens):
    n = len(tokens)
    for i, t in enumerate(tokens):
        f = _min(t)
        if f in ("de", "d'") and i >= 1 and _est_nominal(tokens[i - 1]) \
                and i + 1 < n and _est_nominal(tokens[i + 1]) and \
                _min(tokens[i - 1]) not in ("besoin", "peur", "envie",
                                            "crainte"):
            poss = self._entite_de(rep, ctx, tokens, i + 1,
                                   role="possesseur")
            possede = ctx["entite_par_idx"].get(i - 1) or \
                self._entite_de(rep, ctx, tokens, i - 1, role="possede")
            self._relation(rep, "possession", poss, "possede", possede)


def _contradictions(self, rep, tokens):
    has_mais = any(_min(t) == "mais" for t in tokens)
    evs = rep["evenements"]
    for a in evs:
        for b in evs:
            if a["identifiant"] >= b["identifiant"]:
                continue
            if a["verbe"] == b["verbe"] and a["polarite"] != b["polarite"] \
                    and (has_mais or (a["agent"] == b["agent"] and
                                      a["agent"] is not None)):
                a["statut"] = "CONTRADICTOIRE"
                b["statut"] = "CONTRADICTOIRE"
                self._incertitude(
                    rep, "polarités opposées sur le même verbe (%s / %s)" %
                    (a["forme_textuelle"], b["forme_textuelle"]),
                    "contradiction", decision="abstention")
                return


def _statut_global(self, rep):
    if any(i["origine"] == "contradiction" for i in rep["incertitudes"]):
        rep["statut_global"] = "contradictoire"
        return
    if not rep["evenements"] and not rep["interrogations"]:
        rep["statut_global"] = ("partiel" if rep["entites"] or
                                rep["quantites"] else "incompris")
        return
    if any(r["statut"] == "AMBIGU" for r in rep["references"]) or \
            any(e["statut"] == "AMBIGU" for e in rep["evenements"]):
        rep["statut_global"] = "ambigu"
        return
    if rep["incertitudes"]:
        rep["statut_global"] = "partiel"
        return
    rep["statut_global"] = "interprete"


def _valider_et_marquer(self, rep):
    res = self.valideur.valider(rep)
    if res.get("ok"):
        rep["metadonnees"]["statut_validation"] = "valide_structure"
        res2 = self.valideur.valider(rep)
        if not res2.get("ok"):
            rep["metadonnees"]["statut_validation"] = "non_valide"
            rep["metadonnees"]["notes"].append("re-validation: %s" %
                                               res2["erreurs"])
    else:
        rep["metadonnees"]["statut_validation"] = "non_valide"
        rep["metadonnees"]["notes"].append("validation: %s" % res["erreurs"])
    return res


ConstructeurSemantiqueM14._conditions_causes = _conditions_causes
ConstructeurSemantiqueM14._interrogation = _interrogation
ConstructeurSemantiqueM14._comparaisons = _comparaisons
ConstructeurSemantiqueM14._entite_gauche_depuis = _entite_gauche_depuis
ConstructeurSemantiqueM14._comparaison = _comparaison
ConstructeurSemantiqueM14._possessions_de = _possessions_de
ConstructeurSemantiqueM14._contradictions = _contradictions
ConstructeurSemantiqueM14._statut_global = _statut_global
ConstructeurSemantiqueM14._valider_et_marquer = _valider_et_marquer
