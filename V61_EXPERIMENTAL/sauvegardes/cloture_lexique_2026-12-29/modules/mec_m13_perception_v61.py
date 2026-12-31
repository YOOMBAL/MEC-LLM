# -*- coding: utf-8 -*-
"""
MEC-LLM V61 — ÉTAPE D · M13_perception : perception linguistique (SYNTAXE SEULE).

RÔLE (autorisé) : identifier et structurer les éléments LINGUISTIQUES et
GRAMMATICAUX d'une phrase — segmentation, tokenisation, élisions, morphologie
(temps/personne/nombre probables), accords, formes verbales, structures
interrogatives, négations et leur portée SYNTAXIQUE, et les 11 structures
grammaticales définies dans le cahier des charges D v2.

RÔLE (interdit) : décider du SENS sémantique. M13 ne produit NI rôles
sémantiques (agent/patient/destinataire), NI référents, NI quantités
interprétées : cela appartient à M14. PRINCIPE IMPÉRATIF : position
grammaticale ≠ fonction sémantique (un sujet postverbe dans une inversion
reste un sujet syntaxique ; M14 décidera de sa fonction dans la REP).

Toutes les règles sont GÉNÉRALES et DÉCLARÉES (cf.
ETAPE_D/JOURNAL_REGLES_M13M14M15.md) : aucune n'est motivée par un cas de
banc. Les catégories sont « probables » et les formes irrégulières hors table
restent partiellement analysées avec `elements_inconnus` — jamais d'invention.
"""
import re
import unicodedata

# ------------------------------------------------------------------ tables
ELISIONS = {"l'": "le/la (déterminant)", "d'": "de", "n'": "ne", "qu'": "que",
            "s'": "se/si", "c'": "ce", "j'": "je", "m'": "me", "t'": "te"}
CONTRACTIONS = {"au": "à + le", "aux": "à + les", "du": "de + le", "des": "de + les"}
DETERMINANTS = {"le", "la", "les", "un", "une", "des", "du", "de", "l'", "mon",
                "ma", "mes", "ton", "ta", "tes", "son", "sa", "ses", "notre",
                "nos", "votre", "vos", "leur", "leurs", "ce", "cet", "cette",
                "ces", "chaque", "tout", "toute", "tous", "toutes", "plusieurs",
                "quelques", "certain", "certaine", "aucun", "aucune", "chaque"}
PRONOMS_SUJET = {"je", "tu", "il", "elle", "on", "nous", "vous", "ils", "elles",
                 "ce", "ça", "l'un", "l'une"}
PRONOMS_OBJET = {"le", "la", "les", "lui", "leur", "en", "y", "me", "te", "se",
                 "nous", "vous"}
PRONOMS_TONIQUES = {"moi", "toi", "soi", "eux", "elles"}
PRONOMS_DEM = {"celui", "celle", "ceux", "celles"}   # + suffixes -ci / -là
PREPOSITIONS = {"à", "de", "du", "des", "au", "aux", "en", "dans", "sur", "sous",
                "chez", "vers", "pour", "par", "avec", "sans", "entre", "depuis",
                "avant", "après", "contre", "vers", "selon", "malgré", "grâce"}
CONJ_COORD = {"et", "ou", "mais", "donc", "or", "ni", "car"}
CONJ_SUB = {"que", "qu'", "quand", "lorsque", "si", "parce", "puisque", "dès",
            "avant", "après", "tant", "alors", "comme", "pourvu", "bien",
            "quoique", "afin", "tandis", "pendant", "à"}
PRONOMS_REL = {"qui", "que", "qu'", "dont", "où", "lequel", "laquelle",
               "lesquels", "lesquelles", "auquel", "auxquels"}
MOTS_INTERRO = {"qui", "que", "quoi", "où", "quand", "pourquoi", "comment",
                "combien", "quel", "quelle", "quels", "quelles", "est"}
NEG_NOYAU = {"ne", "n'"}
NEG_SECONDES = {"pas", "plus", "jamais", "rien", "personne", "guère", "point",
                "aucun", "aucune", "ni"}
NOMBRES_MOTS = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5,
                "six": 6, "sept": 7, "huit": 8, "neuf": 9, "dix": 10, "onze": 11,
                "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15,
                "seize": 16, "vingt": 20, "trente": 30, "quarante": 40,
                "cinquante": 50, "soixante": 60, "cent": 100, "mille": 1000}
ETRE_FORMES = {"suis", "es", "est", "sommes", "êtes", "sont", "étais", "était",
               "étions", "étiez", "étaient", "sera", "seront", "serai", "seras",
               "fut", "furent", "soit", "soient", "étant", "été", "étés",
               "étée", "étées"}
AVOIR_FORMES = {"ai", "as", "a", "avons", "avez", "ont", "avais", "avait",
                "avions", "aviez", "avaient", "aura", "auront", "eu", "eue",
                "eus", "eurent"}

IRREGULIERS_PP = {"été": "être", "eu": "avoir", "fait": "faire", "dit": "dire",
                  "pris": "prendre", "mis": "mettre", "ouvert": "ouvrir",
                  "cousu": "coudre", "couvert": "couvrir", "permis": "permettre",
                  "offert": "offrir", "écrit": "écrire", "conduit": "conduire",
                  "bâti": "bâtir", "appris": "apprendre", "compris": "comprendre",
                  "mis": "mettre", "promis": "promettre", "craint": "craindre",
                  "joint": "joindre", "peint": "peindre", "né": "naître",
                  "mort": "mourir", "su": "savoir", "voulu": "vouloir",
                  "pu": "pouvoir", "dû": "devoir", "vu": "voir", "bu": "boire",
                  "lu": "lire", "plu": "pleuvoir", "crû": "croître"}
IRREGULIERS_PRESENT = {"est": ("être", "3s"), "sont": ("être", "3p"),
                       "suis": ("être", "1s"), "es": ("être", "2s"),
                       "sommes": ("être", "1p"), "êtes": ("être", "2p"),
                       "a": ("avoir", "3s"), "ont": ("avoir", "3p"),
                       "ai": ("avoir", "1s"), "as": ("avoir", "2s"),
                       "avons": ("avoir", "1p"), "avez": ("avoir", "2p"),
                       "va": ("aller", "3s"), "vont": ("aller", "3p"),
                       "vas": ("aller", "2s"), "fait": ("faire", "3s"),
                       "font": ("faire", "3p"), "dit": ("dire", "3s"),
                       "disent": ("dire", "3p"), "part": ("partir", "3s"),
                       "dort": ("dormir", "3s"), "sort": ("sortir", "3s"),
                       "voit": ("voir", "3s"), "croit": ("croire", "3s"),
                       "fuit": ("fuir", "3s"), "sait": ("savoir", "3s"),
                       "ment": ("mentir", "3s"), "tient": ("tenir", "3s"),
                       "sert": ("servir", "3s"), "meurt": ("mourir", "3s"),
                       "sent": ("sentir", "3s"), "vaut": ("valoir", "3s"),
                       "vit": ("vivre", "3s"), "meut": ("mouvoir", "3s"),
                       "vient": ("venir", "3s"), "peut": ("pouvoir", "3s"),
                       "veut": ("vouloir", "3s"), "doit": ("devoir", "3s"),
                       "sait": ("savoir", "3s"), "voit": ("voir", "3s"),
                       "prend": ("prendre", "3s"), "prends": ("prendre", "1s"),
                       "comprend": ("comprendre", "3s"),
                       "comprends": ("comprendre", "1s"),
                       "apprend": ("apprendre", "3s"),
                       "remet": ("remettre", "3s"), "met": ("mettre", "3s"),
                       "attend": ("attendre", "3s"), "perd": ("perdre", "3s"),
                       "répond": ("répondre", "3s"), "repond": ("répondre", "3s"),
                       "fais": ("faire", "1s"), "vais": ("aller", "1s"),
                       "peux": ("pouvoir", "1s"), "veux": ("vouloir", "1s"),
                       "dois": ("devoir", "1s"), "sais": ("savoir", "1s"),
                       "lit": ("lire", "3s"), "boit": ("boire", "3s"),
                       "viens": ("venir", "1s"),
                       "respond": ("répondre", "3s"),
                       "écrit": ("écrire", "3s"), "ouvre": ("ouvrir", "3s"),
                       "couvre": ("couvrir", "3s"), "offre": ("offrir", "3s"),
                       "meurt": ("mourir", "3s"), "sert": ("servir", "3s"),
                       "sent": ("sentir", "3s"), "surgit": ("surgir", "3s")}


def norm(m):
    m = m.lower()
    m = unicodedata.normalize("NFD", m)
    return "".join(c for c in m if unicodedata.category(c) != "Mn")


# les tables contenant des accents sont normalisées une fois pour toutes
# (les comparaisons se font sur formes normalisées)
ETRE_FORMES = {norm(x) for x in ETRE_FORMES}
AVOIR_FORMES = {norm(x) for x in AVOIR_FORMES}
# règle déclarée : liste OUVERTE (non exhaustive — limite documentée)
# d'adjectifs qualificatifs en -e/-s non participaux : après un auxiliaire,
# ces formes sont des attributs, pas des participes passés
ADJECTIFS_NON_PARTICIPES = [x for x in (
    "rouge", "bleue", "bleu", "verte", "vert", "grise", "gris", "noire",
    "noir", "jaune", "brune", "brun", "blanche", "blanc", "grande", "grand",
    "petite", "petit", "large", "étroite", "haute", "haut", "basse", "bas",
    "ronde", "rond", "carrée", "douce", "doux", "dure", "dur", "molle",
    "mou", "tendre", "chaude", "chaud", "froide", "froid", "tiède",
    "fraîche", "humide", "sèche", "sec", "calme", "riche", "pauvre",
    "propre", "sale", "neuve", "neuf", "vieille", "vieux", "belle", "beau",
    "jolie", "joli", "mince", "épaisse", "épais", "forte", "fort",
    "faible", "jeune", "aînée", "aîné", "cadette", "cadet", "seule",
    "seul", "même", "telle", "tel", "ancienne", "ancien", "propres",
    "saines", "saine", "certaine", "certain", "plaine", "laine", "haine",
    "peine", "scène", "citadine", "divine", "marine", "mutine", "pause",
    "cause", "chose", "pose", "curieuse", "curieux", "sérieuse", "sérieux",
    "petite", "gris", "poli", "polie", "civil", "exquis", "exquise",
    "sublime", "rapide", "lent", "lente", "profond", "profonde",
    "bruit", "confit", "colis", "lis", "palais", "repas", "corps",
    "unis", "grise", "belle", "haute", "bonne", "bon", "mauvaise",
    "mauvais", "vraie", "vrai", "fausse", "faux", "longue", "long",
    "courte", "court", "brève", "droite", "pareille", "pareil")]
IRREGULIERS_PP = {norm(k): v for k, v in IRREGULIERS_PP.items()}
ADJECTIFS_NON_PARTICIPES = {norm(x) for x in ADJECTIFS_NON_PARTICIPES}
IRREGULIERS_PRESENT = {norm(k): v for k, v in IRREGULIERS_PRESENT.items()}
# PREPOSITIONS reste AVEC accents : la normalisation fusionnerait « à » et « a »
# (avoir) — collision documentée, résolue par comparaison sur la forme brute
PRONOMS_REL = {norm(x) for x in PRONOMS_REL}
MOTS_INTERRO = {norm(x) for x in MOTS_INTERRO}


class PerceptionLinguistique:
    """M13_perception : analyse linguistique de surface (sans sémantique)."""

    def analyser(self, texte, identifiant="PER-REF"):
        self._elements_inconnus = []
        resultat = {"identifiant": identifiant, "module": "M13_perception",
                    "texte_source": texte, "langue": "fr", "phrases": [],
                    "elements_inconnus": [], "notes": []}
        if not isinstance(texte, str):
            resultat["notes"].append("entrée non textuelle refusée")
            return resultat
        phrases = self.segmenter(texte)
        for i, ph in enumerate(phrases, 1):
            resultat["phrases"].append(self._phrase(ph, "P%d" % i))
        # structures transversales
        resultat["elements_inconnus"] = sorted(set(self._elements_inconnus))
        nb_verbes_conj = sum(len(p["formes_verbales_conjuguees"])
                             for p in resultat["phrases"])
        if nb_verbes_conj >= 2:
            resultat["structures_globales"] = ["multi_evenements_ou_multi_phrases"]
        return resultat

    # ------------------------------------------------------------- segments
    def segmenter(self, texte):
        morceaux = re.split(r"(?<=[.!?…])\s+", texte.strip())
        return [m for m in morceaux if m.strip()]

    def tokeniser(self, phrase):
        tokens = []
        for brut in phrase.split():
            courant = brut
            # élisions : l'enfant -> l' + enfant ; n'a -> n' + a
            while courant and len(courant) > 2:
                el = next((e for e in ELISIONS
                           if courant.lower().startswith(e)), None)
                if el is None or "'" not in courant[:len(el)]:
                    break
                tokens.append({"forme": el, "categorie_probable": "elision",
                               "elision": True,
                               "expansion_probable": ELISIONS[el.lower()]})
                courant = courant[len(el):]
            # interrogation inversée : fera-t-il -> fera + -t- + il ;
            # partirons-nous -> partirons + - + nous (règle déclarée)
            m = re.match(r"^([a-zéèêàçùA-Z']+)-(t-)?"
                         r"(je|tu|il|elle|on|ce|ils|elles|nous|vous|moi|toi|"
                         r"en|y|le|la|les|leur|lui)$", courant, re.IGNORECASE)
            if m:
                tokens.append({"forme": m.group(1)})
                if m.group(2):
                    tokens.append({"forme": "-t-", "liaison": True})
                tokens.append({"forme": m.group(3), "pronom_inversé": True})
                continue
            # ponctuation attachée
            morceaux = re.findall(r"[A-Za-zÀ-ÿ0-9'’\-]+|[.,;:!?…«»\"()]", courant)
            tokens.extend({"forme": t} for t in morceaux)
        return tokens

    # --------------------------------------------------------- morphologie
    def analyser_forme_verbale(self, forme):
        n = norm(forme)
        if forme.lower() == "à":
            return None   # règle déclarée : « à » accentué ≠ avoir « a »
        if n in IRREGULIERS_PRESENT:
            lemme, pn = IRREGULIERS_PRESENT[n]
            return {"temps_probable": "present", "personne_nombre_probable": pn,
                    "lemme_probable": lemme, "methode": "table_irreguliers"}
        if n in IRREGULIERS_PP:
            return {"temps_probable": "participe_passe",
                    "personne_nombre_probable": None,
                    "lemme_probable": IRREGULIERS_PP[n],
                    "methode": "table_irreguliers"}
        if n in ETRE_FORMES and n not in ("ete", "etee", "etes", "etees"):
            return {"temps_probable": "present_ou_imparfait",
                    "personne_nombre_probable": None, "lemme_probable": "être",
                    "methode": "table_etre"}
        if n in AVOIR_FORMES:
            temps = "participe_passe" if n in ("eu", "eue", "eus", "eurent") \
                else "present"
            return {"temps_probable": temps,
                    "personne_nombre_probable": None, "lemme_probable": "avoir",
                    "methode": "table_avoir"}
        if (n.endswith("er") or n.endswith("ir")) and len(n) >= 4:
            return {"temps_probable": "infinitif",
                    "personne_nombre_probable": None,
                    "lemme_probable": n, "methode": "suffixe_infinitif"}
        regles = [  # (suffixe, temps, personne_nombre_probable)
            ("aient", "imparfait", "3p"), ("ions", "imparfait", "1p"),
            ("iez", "imparfait", "2p"), ("ait", "imparfait", "3s"),
            ("ais", "imparfait", "1s/2s"),
            ("raient", "conditionnel", "3p"), ("rions", "conditionnel", "1p"),
            ("riez", "conditionnel", "2p"), ("rait", "conditionnel", "3s"),
            ("rais", "conditionnel", "1s/2s"),
            ("ront", "futur", "3p"), ("rons", "futur", "1p"),
            ("rez", "futur", "2p"), ("ra", "futur", "3s"),
            ("ras", "futur", "2s"), ("rai", "futur", "1s"),
            ("eront", "futur", "3p"), ("erons", "futur", "1p"),
            ("erez", "futur", "2p"), ("era", "futur", "3s"),
            ("eras", "futur", "2s"), ("erai", "futur", "1s"),
            ("iront", "futur", "3p"), ("irons", "futur", "1p"),
            ("irez", "futur", "2p"), ("ira", "futur", "3s"),
            ("iras", "futur", "2s"), ("irai", "futur", "1s"),
            ("eraient", "conditionnel", "3p"), ("erait", "conditionnel", "3s"),
            ("iraient", "conditionnel", "3p"), ("irait", "conditionnel", "3s"),
            ("âmes", "passe_simple", "1p"), ("âtes", "passe_simple", "2p"),
            ("èrent", "passe_simple", "3p"), ("îmes", "passe_simple", "1p"),
            ("îtes", "passe_simple", "2p"), ("irent", "passe_simple", "3p"),
            ("ent", "present", "3p"), ("ons", "present", "1p"),
            ("ez", "present", "2p"), ("ends", "present", "2s"),
            ("end", "present", "3s"),
            ("ant", "participe_present", None),
            ("és", "participe_passe", None), ("ées", "participe_passe", None),
            ("ée", "participe_passe", None), ("é", "participe_passe", None),
            ("is", "present_ou_participe_passe", None),
            ("it", "present_ou_participe_passe", None),
            ("us", "participe_passe", None), ("ut", "participe_passe", None),
            ("es", "present_ou_participe_passe", None),
            ("ent", "present", "3p"),
            ("e", "present_ou_participe_passe", None),
        ]
        AMBIGUS = ("e", "es", "ent", "ant", "is", "it")
        brut = forme.lower()
        for suffixe_accentue, temps in (("ées", "participe_passe"),
                                        ("és", "participe_passe"),
                                        ("ée", "participe_passe"),
                                        ("é", "participe_passe")):
            if brut.endswith(suffixe_accentue) and \
                    len(brut) > len(suffixe_accentue) + 1:
                # règle déclarée : ambiguïté conservée — noms en é (bébé,
                # idée, café) vs participes (inauguré, signé) ; l'auxiliaire
                # ou le contexte tranche à la 2e passe
                return {"temps_probable": temps,
                        "personne_nombre_probable": None,
                        "lemme_probable": self._lemme_par_suffixe(
                            brut[:-len(suffixe_accentue)] + "e", "e"),
                        "methode": "suffixe_" + suffixe_accentue,
                        "ambigu": True, "suffixe": suffixe_accentue}
        for suffixe, temps, pn in regles:
            if n.endswith(suffixe) and len(n) > len(suffixe) + 1:
                out = {"temps_probable": temps,
                        "personne_nombre_probable": pn,
                        "lemme_probable": self._lemme_par_suffixe(n, suffixe,
                                                                  temps),
                        "methode": "suffixe_" + suffixe}
                if suffixe in AMBIGUS:
                    out["ambigu"] = True
                    out["suffixe"] = suffixe
                return out
        return None

    def _lemme_par_suffixe(self, n, suffixe, temps=None):
        radical = n[: len(n) - len(suffixe)]
        if temps == "futur":
            return radical + "r"   # règle déclarée : futur → infinitif en r
        if suffixe in ("end", "ends", "endent"):
            return radical + "re"  # attendre, descendre, vendre, perdre…
        if suffixe in ("aient", "ais", "ait", "ions", "iez"):
            return radical + "er"   # convention 1er groupe (déclarée, limitée)
        if suffixe in ("és", "ées", "ée", "é"):
            return radical + "er"
        return radical

    # -------------------------------------------------------- catégorisation
    def categoriser(self, token):
        n = norm(token)
        traits = {}
        if token == "-t-" or (token.startswith("-") and token.endswith("-")
                              and len(token) > 1):
            # règle déclarée : segment de liaison de l'interrogation inversée
            return "liaison", traits
        if n in DETERMINANTS:
            return "determinant", traits
        if n in PRONOMS_SUJET or n in PRONOMS_OBJET or n in PRONOMS_TONIQUES:
            return "pronom", traits
        if n in PRONOMS_DEM:
            return "pronom_demonstratif", traits
        if n in PRONOMS_REL:
            return "pronom_relatif", traits
        if n in CONJ_COORD:
            return "conjonction_coordination", traits
        if n in CONJ_SUB:
            return "conjonction_subordination", traits
        # règle déclarée : la négation prime sur toute lecture morphologique
        # et s'évalue sur la forme BRUTE (« né » ≠ « ne » malgré norm)
        if token.lower() in NEG_NOYAU or token.lower() in NEG_SECONDES:
            return "negation", traits
        # règle déclarée : l'analyse morphologique reçoit la forme BRUTE
        # (les gardes d'accents « à » / « né » exigent la forme originale)
        fv_early = self.analyser_forme_verbale(token)
        if fv_early and fv_early["methode"] in ("table_irreguliers",
                                                "table_etre", "table_avoir"):
            traits["forme_verbale"] = fv_early
            if fv_early["temps_probable"] == "present_ou_participe_passe":
                traits["forme_verbale_ambigue"] = traits.pop("forme_verbale")
                return "forme_verbale_ambigue", traits
            return "forme_verbale", traits
        if n == "entre":
            # règle déclarée : « entre » = préposition OU verbe (entrer) ;
            # le contexte (pronom sujet à gauche) tranche à la 2e passe
            traits["forme_verbale_ambigue"] = {
                "temps_probable": "present_ou_participe_passe",
                "personne_nombre_probable": None,
                "lemme_probable": "entrer",
                "methode": "homographe_preposition_verbale", "ambigu": True,
                "suffixe": "e"}
            return "forme_verbale_ambigue", traits
        if token.lower() in PREPOSITIONS:
            return "preposition", traits
        if n in NOMBRES_MOTS:
            traits["valeur_probable"] = NOMBRES_MOTS[n]
            return "nombre", traits
        if re.fullmatch(r"[0-9]+", n):
            traits["valeur"] = int(n)
            return "nombre_chiffre", traits
        if re.search(r"[0-9]", n) and re.search(r"[a-zà-ÿ]", n):
            return "inconnu", traits
        fv = fv_early or self.analyser_forme_verbale(token)
        if fv and not fv.get("ambigu"):
            traits["forme_verbale"] = fv
            return "forme_verbale", traits
        if fv:   # -e/-es/-ent/-ant ambigus : décision au niveau phrase
            traits["forme_verbale_ambigue"] = fv
            return "forme_verbale_ambigue", traits
        if n.endswith(("s", "x")) and len(n) > 3:
            return "nom_adjectif_probable_pluriel", {"nombre": "pluriel"}
        if n.endswith("e"):
            return "nom_adjectif_probable", {"nombre": "singulier"}
        return "nom_adjectif_probable", {"nombre": "singulier"}

    # ------------------------------------------------------------- phrase
    def _phrase(self, phrase, numero):
        info = {"numero": numero, "texte": phrase}
        tokens_bruts = self.tokeniser(phrase)
        tokens = []
        for t in tokens_bruts:
            f = t["forme"]
            if re.fullmatch(r"[.,;:!?…«»\"()]", f):
                tokens.append({"forme": f, "categorie": "ponctuation",
                               "categorie_probable": "ponctuation"})
                continue
            cat, traits = self.categoriser(f)
            entree = {"forme": f, "categorie_probable": cat}
            entree.update(t)
            entree.update(traits)
            if cat == "inconnu":
                self._elements_inconnus.append(f)
            tokens.append(entree)
        # deuxième passe : résolution des formes ambiguës avec le contexte
        # COMPLET de la phrase (règle déclarée, gauche à droite)
        for idx, entree in enumerate(tokens):
            if entree.get("categorie_probable") != "forme_verbale_ambigue":
                continue
            ResolutionV = self._resoudre_ambigue(tokens, idx)
            if ResolutionV:
                fvA = entree.pop("forme_verbale_ambigue")
                fvA["temps_probable"] = ResolutionV["temps"]
                fvA["resolution"] = ResolutionV["mode"]
                entree["forme_verbale"] = fvA
                entree["categorie_probable"] = "forme_verbale"
            else:
                fvA0 = entree.pop("forme_verbale_ambigue", None) or {}
                if fvA0.get("methode") == "homographe_preposition_verbale":
                    entree["categorie_probable"] = "preposition"
                else:
                    entree["categorie_probable"] = "nom_adjectif_probable"
        info["tokens"] = tokens
        nt = [norm(t["forme"]) for t in tokens
              if t.get("categorie_probable") != "ponctuation"]
        # formes verbales conjuguées (hors infinitifs/participes isolés)
        conjuguees = []
        for ti, t in enumerate(tokens):
            fv = t.get("forme_verbale")
            if fv and norm(t["forme"]) in ETRE_FORMES and \
                    ti + 2 < len(tokens) and \
                    tokens[ti + 1].get("pronom_inversé") and \
                    norm(tokens[ti + 2]["forme"]) == "que":
                # règle déclarée : « est-ce que » = marqueur interrogatif,
                # pas un prédicat indépendant
                t["note"] = "marqueur_interrogatif_est_ce_que"
                continue
            if fv and fv["temps_probable"] not in ("infinitif",
                                                   "participe_present",
                                                   "present_ou_participe_passe",
                                                   "present_ou_imparfait"):
                if fv["temps_probable"] != "participe_passe" or \
                        self._aux_avant(tokens, t):
                    conjuguees.append({"forme": t["forme"],
                                       "temps_probable": fv["temps_probable"],
                                       "lemme_probable": fv["lemme_probable"]})
        info["formes_verbales_conjuguees"] = conjuguees
        info["negations"] = self._negations(tokens)
        info["interrogation"] = self._interrogation(tokens, nt, phrase)
        info["structures"] = self._structures(tokens, nt)
        info["propositions_syntaxiques"] = self._propositions(tokens)
        return info

    def _aux_avant(self, tokens, cible):
        """participe passé considéré conjugué si un auxiliaire (être/avoir)
        conjugué le précède à 1-2 tokens (structure passive/passé composé)."""
        return self._aux_forme_avant(tokens, cible) is not None

    def _aux_forme_avant(self, tokens, cible):
        """renvoie la forme d'auxiliaire précédant cible (1-2 tokens) ou None."""
        idx = tokens.index(cible)
        for j in (idx - 1, idx - 2):
            if 0 <= j < len(tokens):
                # règle déclarée : « à » accentué ≠ auxiliaire avoir « a »
                if tokens[j]["forme"].lower() == "à":
                    continue
                nAux = norm(tokens[j]["forme"])
                if nAux in ETRE_FORMES and nAux not in ("ete", "etee",
                                                        "etes", "etees"):
                    return tokens[j]["forme"]
                if nAux in AVOIR_FORMES:
                    return tokens[j]["forme"]
        return None

    def _resoudre_ambigue(self, tokens, idx):
        # règle déclarée : déterminant à gauche immédiat (hors le/la/les,
        # ambigus déterminant/pronom) → forme nominale
        if idx > 0:
            nG = norm(tokens[idx - 1]["forme"])
            catG = tokens[idx - 1].get("categorie_probable") or ""
            if (catG.startswith("determinant") or nG in DETERMINANTS) \
                    and nG not in PRONOMS_OBJET:
                return None
            # le/la/les/l' : déterminant si le contexte gauche n'indique pas
            # un pronom objet (pronom sujet, verbe fini, négation, sub,
            # préposition, élision avant) — sinon ambiguïté conservée
            if nG in ("le", "la", "les", "l'"):
                det_ok = True
                if idx > 1:
                    nG2 = norm(tokens[idx - 2]["forme"])
                    catG2 = tokens[idx - 2].get("categorie_probable") or ""
                    fvG2 = tokens[idx - 2].get("forme_verbale") or {}
                    if nG2 in PRONOMS_SUJET or nG2 in PRONOMS_OBJET \
                            or fvG2.get("temps_probable") in (
                                "present", "imparfait", "passe_simple",
                                "futur", "conditionnel") \
                            or catG2 in ("negation",
                                         "conjonction_subordination",
                                         "preposition", "elision"):
                        det_ok = False
                if det_ok:
                    return None
        """règle déclarée de résolution des formes ambiguës (-e/-es/-ent/-ant) :
        (a) auxiliaire à 1-2 tokens avant -> participe passé ;
        (b) pronom sujet à 1-3 tokens avant, SANS franchir de virgule -> présent ;
        (c) forme à l'intérieur d'un segment virgulé (incise/apposition) -> nom ;
        (d) sujet nominal à 1-6 tokens avant, en franchissant AU PLUS UNE
        frontière virgulée sans verbe fini, arrêt à préposition/conjonction/
        verbe fini -> présent ;
        (e) sinon : nom/adjectif (déclassée)."""
        aux = self._aux_forme_avant(tokens, tokens[idx])
        if aux is not None:
            # règle déclarée : forme ambiguë après auxiliaire = participe
            # passé, SAUF si elle figure dans la liste ouverte d'adjectifs
            # non participaux (ex. « est rouge ») → attribut, déclassée nom
            if norm(tokens[idx]["forme"]) not in ADJECTIFS_NON_PARTICIPES:
                return {"temps": "participe_passe", "mode": "auxiliaire:" + aux}
        for j in range(idx - 1, max(idx - 4, -1), -1):
            if j < 0:
                break
            if tokens[j]["forme"] == ",":
                break
            nJ = norm(tokens[j]["forme"])
            if nJ in PRONOMS_SUJET:
                return {"temps": "present", "mode": "pronom_sujet:" + nJ}
            if tokens[j].get("categorie_probable") == "ponctuation":
                break
            fvJ2 = tokens[j].get("forme_verbale") or {}
            if fvJ2.get("temps_probable") in ("present", "imparfait",
                                              "passe_simple", "futur",
                                              "conditionnel"):
                break   # un verbe fini sépare : pas de sujet pronominal au-delà
        virgule_avant = any(t["forme"] == "," for t in tokens[:idx])
        virgule_apres = any(t["forme"] == "," for t in tokens[idx + 1:])
        if virgule_avant and virgule_apres:
            return None
        franchies = 0
        for j in range(idx - 1, max(idx - 7, -1), -1):
            if j < 0:
                break
            t = tokens[j]
            if t["forme"] == ",":
                franchies += 1
                if franchies > 1:
                    return None
                continue
            if t.get("categorie_probable") == "ponctuation":
                break
            nJ = norm(t["forme"])
            if t["forme"].lower() in PREPOSITIONS or nJ in PREPOSITIONS \
                    or nJ in CONJ_SUB:
                return None
            if nJ in CONJ_COORD:
                # règle déclarée : une coordination ne masque le sujet que si
                # la forme ambiguë peut prendre un complément (fenêtre 2 tokens)
                apres = [norm(tokens[k]["forme"])
                         for k in range(idx + 1, min(idx + 3, len(tokens)))]
                cats_apres = [(tokens[k].get("categorie_probable") or "")
                              for k in range(idx + 1, min(idx + 3, len(tokens)))]
                complement_possible = any(c.startswith(("determinant", "nom"))
                                          for c in cats_apres)
                if not complement_possible:
                    break
                continue
            fvJ = t.get("forme_verbale") or {}
            tempsJ = fvJ.get("temps_probable")
            if tempsJ and tempsJ not in ("participe_passe",
                                         "present_ou_participe_passe",
                                         "participe_present"):
                break   # verbe fini à gauche : la règle de série décide ensuite
            catJ = t.get("categorie_probable") or ""
            if (catJ.startswith("nom") and catJ not in ("nombre",
                                                        "nombre_chiffre")) \
                    or tempsJ in ("participe_passe",
                                  "present_ou_participe_passe"):
                return {"temps": "present", "mode": "sujet_nominal_probable"}
            if nJ in DETERMINANTS or nJ in NEG_SECONDES:
                continue
        # règle déclarée : série verbale « V1 … et V3 » — forme ambiguë
        # précédée d'une coordination dont la gauche (fenêtre 3 tokens)
        # porte un verbe fini → forme_verbale (mode coordination_verbiale)
        if idx > 0 and norm(tokens[idx - 1]["forme"]) in CONJ_COORD:
            for j in range(idx - 2, max(idx - 5, -1), -1):
                if j < 0:
                    break
                fvJ = tokens[j].get("forme_verbale") or {}
                tempsJ = fvJ.get("temps_probable")
                if tempsJ in ("present", "imparfait", "passe_simple",
                              "futur", "conditionnel"):
                    return {"temps": tempsJ, "mode": "coordination_verbiale"}
                catJ2 = tokens[j].get("categorie_probable") or ""
                if tokens[j]["forme"].lower() in PREPOSITIONS or \
                        norm(tokens[j]["forme"]) in PREPOSITIONS or \
                        catJ2 == "ponctuation":
                    break
        return None

    # ---------------------------------------------------------- négations
    def _negations(self, tokens):
        negs = []
        for i, t in enumerate(tokens):
            if norm(t["forme"]) in NEG_NOYAU:
                porteur, seconde = None, None
                for j in range(i + 1, min(i + 5, len(tokens))):
                    nj = norm(tokens[j]["forme"])
                    if porteur is None and tokens[j].get("forme_verbale"):
                        porteur = tokens[j]["forme"]
                    if nj in NEG_SECONDES:
                        seconde = tokens[j]["forme"]
                        break
                    if nj == "que" and j == min(i + 4, len(tokens) - 1):
                        seconde = "que (restrictif probable)"
                        break
                negs.append({"noyau": t["forme"], "porteur_probable": porteur,
                             "seconde_partie": seconde,
                             "portee": "proposition_verbale"})
        # négations sans « ne » : jamais/rien/personne/aucun seul
        for t in tokens:
            if norm(t["forme"]) in ("jamais", "rien", "personne", "aucun",
                                    "aucune") and \
                    not any(norm(n["seconde_partie"] or "") ==
                            norm(t["forme"]) for n in negs):
                negs.append({"noyau": None, "porteur_probable": None,
                             "seconde_partie": t["forme"],
                             "portee": "proposition_verbale"})
        return negs

    # ------------------------------------------------------ interrogations
    def _interrogation(self, tokens, nt, phrase):
        if not phrase.rstrip().endswith("?"):
            return None
        if nt and nt[0] in ("est",) and len(nt) > 1 and nt[1] == "ce":
            return {"type": "est_ce_que"}
        for t in tokens:
            if t.get("liaison"):
                return {"type": "inversion_pronom"}
        if nt and nt[0] in MOTS_INTERRO and nt[0] != "est":
            return {"type": "mot_interrogatif", "mot": nt[0]}
        return {"type": "oui_non_inversion_ou_intonation"}

    # --------------------------------------------------------- structures
    def _structures(self, tokens, nt):
        structures = []
        n = [norm(t["forme"]) for t in tokens]
        # S1 passive : être conjugué + participe passé à 1-2 tokens ;
        # exclut le tour PRONOMINAL (s'est / me suis / te sont...) : ce n'est
        # pas une voix passive (règle déclarée)
        for i, t in enumerate(tokens):
            if norm(t["forme"]) in ETRE_FORMES:
                reflexif = any(norm(tokens[j]["forme"]).strip("'") in
                               ("se", "s", "me", "m", "te", "t")
                               for j in (i - 1,) if j >= 0) or \
                    (i >= 1 and tokens[i - 1].get("elision"))
                for j in (i + 1, i + 2):
                    if j < len(tokens):
                        fv = tokens[j].get("forme_verbale")
                        if fv and "participe_passe" in fv["temps_probable"]:
                            if not reflexif:
                                structures.append("passive")
                            # complément d'agent probable : « par NP » après
                            for k in range(j + 1, min(j + 5, len(tokens))):
                                if norm(tokens[k]["forme"]) == "par" \
                                        and not reflexif:
                                    structures.append("complement_agent_par")
                                    break
                            break
        # S2 inversion : verbe conjugué en tête (après adverbe optionnel) ;
        # exclut « est-ce que » (règle déclarée)
        est_ce_que = False
        if len(n) >= 2 and n[0] in ETRE_FORMES and n[1] == "ce" and \
                len(n) >= 3 and n[2] == "que":
            est_ce_que = True
        contenus = [t for t in tokens
                    if t.get("categorie_probable") != "ponctuation"]
        if len(contenus) >= 2:
            i0 = 0
            if norm(contenus[0]["forme"]) in ("soudain", "subitement", "soudaine",
                                              "aussi", "ainsi", "alors",
                                              "bientôt", "suddenly"):
                i0 = 1
            premier = contenus[i0]
            fv = premier.get("forme_verbale")
            if fv and not est_ce_que and fv["temps_probable"] in (
                    "present", "passe_simple", "imparfait", "futur") \
                    and norm(premier["forme"]) not in PRONOMS_SUJET:
                suivants = contenus[i0 + 1:i0 + 3]
                sujet_nominal = any(
                    t.get("categorie_probable").startswith(("nom", "determinant"))
                    for t in suivants)
                if sujet_nominal:
                    structures.append("inversion_sujet_verbe")
        # règle déclarée : pronom inversé après verbe fini (va-t-il,
        # partirons-nous) = inversion sujet-verbe pronominale
        if any(t.get("pronom_inversé") for t in tokens) and \
                not est_ce_que and any(
                    (t.get("forme_verbale") or {}).get("temps_probable") in
                    ("present", "imparfait", "passe_simple", "futur",
                     "conditionnel") for t in tokens):
            structures.append("inversion_sujet_verbe")
        # S3 dislocation : NP initial + virgule + pronom de reprise
        for i, t in enumerate(tokens[:-2]):
            if t["forme"] == "," and i >= 1 and \
                    norm(tokens[i + 1]["forme"]) in ("il", "elle", "ils",
                                                     "elles", "ça") \
                    and tokens[i - 1]["categorie_probable"].startswith("nom"):
                structures.append("dislocation_gauche")
        if any(norm(t["forme"]) in PRONOMS_TONIQUES for t in tokens[:-2]) and \
                any(t["forme"] == "," for t in tokens[:3]):
            structures.append("dislocation_incise_tonique")
        # règle déclarée : reprise tonique EN FIN de phrase après virgule
        # (« Il est têtu, lui. », « Il est têtu, mon frère. »)
        contenus_fin = [t for t in tokens
                        if t.get("categorie_probable") != "ponctuation"]
        if len(contenus_fin) >= 2 and \
                any(t["forme"] == "," for t in tokens[-4:]) and \
                (norm(contenus_fin[-1]["forme"]) in PRONOMS_TONIQUES or
                 (norm(contenus_fin[-2]["forme"]) in
                  ("mon", "ma", "mes", "ton", "ta", "tes", "son", "sa", "ses",
                   "notre", "nos", "votre", "vos", "leur", "leurs") and
                  (contenus_fin[-1].get("categorie_probable") or "")
                  .startswith("nom"))):
            structures.append("dislocation_incise_tonique")
        # S4/S8 incise & apposition : segments entre virgules
        segments = self._segments_entre_virgules(tokens)
        for seg in segments:
            a_verbe = any(t.get("forme_verbale") and
                          t["forme_verbale"]["temps_probable"] not in
                          ("participe_passe", "participe_present",
                           "infinitif") for t in seg)
            if not seg:
                continue
            fv0 = seg[0].get("forme_verbale")
            commence_participe = fv0 and "participe_passe" in \
                fv0["temps_probable"]
            if a_verbe:
                continue   # proposition incise : pas une simple incise NP
            if commence_participe or \
                    seg[0]["categorie_probable"].startswith("nom_adjectif"):
                structures.append("apposition")
            elif seg[0]["categorie_probable"] == "determinant":
                structures.append("apposition_groupe_nominal")
            elif seg[0]["categorie_probable"] == "preposition":
                structures.append("incise_disruptive")
        # S5 subordonnée (« que » exclus s'il est comparatif — précédé de
        # plus/moins/aussi/autant — ou restrictif — précédé de ne/n')
        interro = self._interrogation(tokens, nt, " ".join(t["forme"] for t in tokens))
        question_avec_mot_interrogatif = interro and interro.get(
            "type") in ("mot_interrogatif", "inversion_pronom", "est_ce_que")
        sub = False
        for i, t in enumerate(tokens):
            nT = norm(t["forme"])
            if nT not in CONJ_SUB:
                continue
            if question_avec_mot_interrogatif and i == 0:
                continue   # « quand/où » interrogatifs en tête : pas subordonnants
            if i > 0 and tokens[i - 1].get("pronom_inversé"):
                continue   # « que » du marqueur « est-ce que »
            if nT == "que" and i >= 1:
                precedents = [norm(tokens[j]["forme"])
                              for j in range(max(0, i - 3), i)]
                if any(x in ("plus", "moins", "aussi", "autant", "ne", "n'")
                       for x in precedents):
                    continue
            sub = True
            break
        if sub:
            structures.append("subordonnee")
        # S7 relative
        for i, t in enumerate(tokens):
            if norm(t["forme"]) in PRONOMS_REL and i >= 1 and \
                    any(tokens[j].get("categorie_probable").startswith("nom")
                        for j in range(max(0, i - 2), i)):
                structures.append("relative")
                break
        # S6 coordonnée de propositions : conj coord entre deux verbes conjugués
        idx_verbes = [i for i, t in enumerate(tokens)
                      if t.get("forme_verbale") and
                      t.get("note") != "marqueur_interrogatif_est_ce_que" and
                      t["forme_verbale"]["temps_probable"] in
                      ("present", "imparfait", "passe_simple", "futur",
                       "conditionnel")]
        if len(idx_verbes) >= 2:
            for i in idx_verbes:
                for j in idx_verbes:
                    if j > i + 1:
                        entre = [norm(tokens[k]["forme"])
                                 for k in range(i + 1, j)]
                        if any(e in CONJ_COORD for e in entre):
                            structures.append("coordonnees_propositions")
                            break
                else:
                    continue
                break
        # S9 négation à portée complexe
        negs = [norm(t["forme"]) for t in tokens if t.get("categorie_probable") ==
                "negation"]
        tous = [norm(t["forme"]) for t in tokens]
        idx_ne = [i for i, t in enumerate(tokens)
                  if norm(t["forme"]) in NEG_NOYAU]
        idx_que = [i for i, t in enumerate(tokens) if norm(t["forme"]) == "que"]
        restrictif = any(any(j > i for j in idx_que) for i in idx_ne)
        if tous.count("ni") >= 2 or restrictif or \
                len([x for x in negs if x in ("ne", "n'")]) >= 2:
            structures.append("negation_portee_complexe")
        # S10 multi-événements
        if len(idx_verbes) >= 2:
            structures.append("multi_evenements_probable")
        # S11 multi-participants : COD probable + complément « à/au/aux NP »
        cod = False
        for i, t in enumerate(tokens):
            fvT = t.get("forme_verbale") or {}
            if fvT.get("temps_probable") in ("present", "imparfait",
                                             "passe_simple", "futur",
                                             "conditionnel") and i + 1 < len(tokens):
                for k in range(i + 1, min(i + 3, len(tokens))):
                    if (tokens[k].get("categorie_probable") or "").startswith("nom"):
                        cod = True
                        break
                if cod:
                    break
        if cod and any(t["forme"].lower() in ("à", "au", "aux", "pour") or
                       norm(t["forme"]) in ("à", "au", "aux", "pour")
                       for t in tokens):
            structures.append("multi_participants_probable")
        # règle déclarée : coordination de groupes nominaux sujets
        # « det? nom coord det? nom … verbe fini » → multi_participants_probable
        for i in idx_verbes:
            for j in range(max(i - 4, 1), i):
                if norm(tokens[j]["forme"]) in CONJ_COORD:
                    catG = (tokens[j - 1].get("categorie_probable") or "")
                    droite = tokens[j + 1:min(j + 3, len(tokens))]
                    if catG.startswith(("nom", "nombre", "nombre_chiffre")) \
                            and any((d.get("categorie_probable") or "")
                                    .startswith(("determinant", "nom"))
                                    for d in droite):
                        structures.append("multi_participants_probable")
                    break
        return sorted(set(structures))

    def _segments_entre_virgules(self, tokens):
        segments, courant = [], None
        for t in tokens:
            if t["forme"] == ",":
                if courant is not None:
                    segments.append(courant)
                courant = []
            elif courant is not None:
                courant.append(t)
        if courant:
            segments.append(courant)
        return segments

    def _propositions(self, tokens):
        """découpage syntaxique grossier aux conjonctions de subordination."""
        props, courante = [], []
        for t in tokens:
            if norm(t["forme"]) in CONJ_SUB and courante:
                props.append({"tokens": len(courante), "type": "principale_ou_precedente"})
                courante = []
            courante.append(t)
        if courante:
            props.append({"tokens": len(courante),
                          "type": "principale_ou_subordonnee"})
        return props

    # ------------------------------------------------------------- divers
    _elements_inconnus = []

    def rapport_robustesse(self, texte):
        """analyse tolérante : ne lève jamais, rapporte les éléments inconnus."""
        try:
            r = self.analyser(texte, "PER-ROB")
            return {"ok": True, "phrases": len(r["phrases"]),
                    "inconnus": r["elements_inconnus"]}
        except Exception as e:   # pragma: no cover - sécurité
            return {"ok": False, "erreur": "%s: %s" % (type(e).__name__, e)}
