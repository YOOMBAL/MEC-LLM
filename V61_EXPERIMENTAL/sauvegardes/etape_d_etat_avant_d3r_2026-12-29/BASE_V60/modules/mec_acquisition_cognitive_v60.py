# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M01 : Acquisition cognitive.

Capacités :
  - Recevoir des informations (corpus textuel structuré par lignes).
  - Identifier les éléments importants (sujet, prédicat, objet, source, date,
    quantités, contexte).
  - Distinguer explicite / implicite.
  - Détecter les informations manquantes.
  - Identifier les ambiguïtés (variantes de nom, alias, contradictions de source).
  - Préparer les informations pour leur structuration (M02 / mémoire M03).
"""
import re

import mec_noyau_v60 as noyau

# Motifs de dérivation implicite (règles d'acquisition déclarées, auditable)
IMPLICITES = [
    ("QUANTITE", re.compile(r"contient (\S+(?: \S+?)?) dose="),
     "l'entité porte une substance mesurable (porteur de substance)"),
    ("FAIT", re.compile(r"^(\S+) mange (\S+)"),
     "le sujet est consommateur et l'objet est une ressource consommable"),
    ("FAIT", re.compile(r"^(\S+) vit dans (.+)$"),
     "le sujet et son milieu coexistent dans le même biotop"),
    ("REGLE", re.compile(r"ALORS"),
     "la règle énonce un mécanisme hypothétique : la causalité reste à démontrer"),
    ("EXCEPTION", re.compile(r"filtre"),
     "une capacité de filtrage biologique est attribuée à une espèce"),
]


class AcquisitionCognitive:

    def analyser_corpus(self, texte, source_defaut="INCONNUE"):
        """Analyse le corpus. Retourne enregistrements + explicites/implicites/
        manquants/ambigus + statistiques."""
        enregistrements = []
        for ligne in texte.splitlines():
            ligne = ligne.strip()
            if not ligne or ligne.startswith("#"):
                continue
            parties = [p.strip() for p in ligne.split("|")]
            if len(parties) < 4:
                enregistrements.append({"id": "?", "erreur": "LIGNE_MAL_FORMEE",
                                        "brut": ligne, "type": "ERREUR", "statut": "INSUFFISANT"})
                continue
            oid, typec, contenu, source = parties[0], parties[1], parties[2], parties[3]
            date = parties[4] if len(parties) > 4 and parties[4] else None
            extras = {}
            if len(parties) > 5 and parties[5]:
                for couple in parties[5].split(";"):
                    if "=" in couple:
                        k, v = couple.split("=", 1)
                        extras[k.strip()] = v.strip()
            enregistrements.append({"id": oid, "type": typec, "contenu": contenu,
                                    "source": source, "date": date, "extras": extras,
                                    "statut": "OBSERVATION"})

        explicites, implicites, manquants, ambigus = [], [], [], []
        noms_vus = {}
        for e in enregistrements:
            if e["type"] == "ERREUR":
                manquants.append({"id": e["id"], "manquant": "enregistrement mal formé"})
                continue
            explicites.append({"id": e["id"], "contenu": e["contenu"], "source": e["source"]})
            # Implicites
            for ttype, motif, consequence in IMPLICITES:
                if e["type"] == ttype and motif.search(e["contenu"]):
                    implicites.append({"id": e["id"], "implicite": consequence})
            # Manquants
            if e["type"] == "QUANTITE" and "dose=" in e["contenu"]:
                m = re.search(r"dose=([\d.]+)\s*(\S+)", e["contenu"])
                if not m or not m.group(2):
                    manquants.append({"id": e["id"], "manquant": "unité de la quantité"})
            if e["type"] == "QUANTITE" and "dose=" not in e["contenu"]:
                manquants.append({"id": e["id"], "manquant": "valeur de la quantité"})
            if e["type"] in ("FAIT", "RELATION") and "???" in e["contenu"]:
                # les entrées INCOMPLET sont déjà couvertes par la règle dédiée
                # ci-dessous (champ précisé dans extras) : pas de double comptage
                manquants.append({"id": e["id"], "manquant": "champ ??? non renseigné"})
            if e["type"] == "FAIT" and not e["date"]:
                manquants.append({"id": e["id"], "manquant": "date d'observation"})
            if e["type"] == "INCOMPLET":
                manquants.append({"id": e["id"],
                                  "manquant": e["extras"].get("manquant", "champ non précisé")})
            # Ambiguïtés : variantes de dénomination (pluriel, alias, article)
            for nom in re.findall(r"\b[A-ZÉÈÀ][a-zéèàêûôî]+\b", e["contenu"]):
                noms_vus.setdefault(nom, set()).add(e["id"])
        # variantes pluriel/singulier -> synonymes candidats
        vus = sorted(noms_vus)
        for nom in vus:
            if nom.endswith("s") and nom[:-1] in noms_vus:
                ambigus.append({"genre": "VARIANTE_PLURIEL", "variante": nom,
                                "canonique": nom[:-1],
                                "occurrences": sorted(noms_vus[nom] & noms_vus[nom[:-1]])})
        # alias de substance "toxine L3" vs "L3"
        contenus = " ".join(e["contenu"] for e in enregistrements if e["type"] != "ERREUR")
        for m in set(re.findall(r"toxine ([A-Z]\d+)", contenus)):
            if re.search(r"(?<!toxine )%s\b" % m, contenus):
                ambigus.append({"genre": "ALIAS_SUBSTANCE", "variante": m, "canonique": "toxine " + m})
        # contradictions déclarées dans le corpus
        for e in enregistrements:
            if e["type"] == "CONTRADICTION":
                ambigus.append({"genre": "CONTRADICTION_SOURCES", "id": e["id"],
                                "contenu": e["contenu"], "sources": e["source"]})
        return {"enregistrements": enregistrements, "explicites": explicites,
                "implicites": implicites, "manquants": manquants, "ambigus": ambigus,
                "statistiques": {"total": len(enregistrements),
                                 "par_type": {t: sum(1 for e in enregistrements if e["type"] == t)
                                              for t in sorted({e["type"] for e in enregistrements})}}}

    def preparer_structuration(self, analyse):
        """Prépare les éléments structurés pour M02 (concepts) et la mémoire (M03).
        Chaque élément porte : genre, payload, statut initial (OBSERVATION),
        explicité/implicite et champs manquants."""
        items = []
        compteur = 0
        for e in analyse["enregistrements"]:
            if e["type"] == "ERREUR":
                continue
            compteur += 1
            item = {"ref": e["id"], "genre": e["type"], "contenu": e["contenu"],
                    "source": e["source"], "date": e["date"], "extras": e["extras"],
                    "statut_initial": "OBSERVATION", "implicites": [], "manquants": []}
            for imp in analyse["implicites"]:
                if imp["id"] == e["id"]:
                    item["implicites"].append(imp["implicite"])
            for man in analyse["manquants"]:
                if man["id"] == e["id"]:
                    item["manquants"].append(man["manquant"])
            if e["type"] == "CONCEPT":
                m = re.match(r"^(\S+) est (?:un |une )(\S+)", e["contenu"])
                if m:
                    item["payload"] = {"nom": m.group(1), "categorie": m.group(2),
                                       "definition": e["contenu"],
                                       "synonymes": [s.strip() for s in
                                                     e["extras"].get("synonymes", "").split(",") if s.strip()]}
            elif e["type"] in ("FAIT", "INCOMPLET"):
                item["payload"] = self._analyser_fait(e["contenu"])
                if e["extras"].get("condition"):
                    item["payload"]["condition"] = e["extras"]["condition"]
                if "???" in e["contenu"] or item["payload"].get("objet") in (None, "???"):
                    item["manquants"].append("valeur de l'objet du fait")
            elif e["type"] == "QUANTITE":
                m = re.match(r"^(.+?) contient (.+?) dose=([\d.]+) (\S+)", e["contenu"])
                if m:
                    objet = m.group(2).strip()
                    if not objet.startswith("toxine"):
                        objet = "toxine " + objet
                    item["payload"] = {"sujet": m.group(1).strip(), "predicat": "contient",
                                       "objet": objet,
                                       "quantites": {"dose": {"valeur": float(m.group(3)),
                                                              "unite": m.group(4)}}}
                else:
                    item["manquants"].append("format de quantité non reconnu")
            elif e["type"] == "REGLE":
                item["payload"] = self._analyser_regle(e["contenu"], e["extras"])
            elif e["type"] == "EXCEPTION":
                m = re.match(r"^(.+?) possede filtre pour (.+)$", e["contenu"])
                item["payload"] = {"sujet": m.group(1).strip() if m else None,
                                    "predicat": "possede_filtre",
                                    "objet": ("toxine " + m.group(2).strip().replace("toxine ", ""))
                                    if m else None,
                                    "exception_de": e["extras"].get("exception_de")}
            elif e["type"] == "SEUIL":
                m = re.match(r"^seuil (.+?) = ([\d.]+) (\S+)", e["contenu"])
                item["payload"] = {"sujet": ("toxine " + m.group(1).strip().replace("toxine ", "")) if m else None,
                                   "predicat": "a_pour_seuil",
                                   "quantites": {"seuil": {"valeur": float(m.group(2)),
                                                           "unite": m.group(3)}} if m else {}}
            elif e["type"] == "RELATION":
                m = re.match(r"^(\S+) (\S+) (\S+)", e["contenu"])
                # un objet littéral "???" n'est PAS une valeur : champ manquant
                objet = m.group(3) if m else None
                if objet == "???":
                    objet = None
                item["payload"] = {"sujet": m.group(1), "predicat": m.group(2),
                                   "objet": objet} if m else None
            elif e["type"] == "CONTRADICTION":
                item["payload"] = {"description": e["contenu"], "sources": e["source"]}
            elif e["type"] == "HYPOTHESE_CORPUS":
                item["payload"] = {"description": e["contenu"]}
            item["statut_initial"] = "CONTREDIT" if e["type"] == "CONTRADICTION" else "OBSERVATION"
            items.append(item)
        return items

    # ------------------------------------------------------------------ parseurs
    def _analyser_fait(self, contenu):
        # Négations d'abord (sujet/objet multi-mots)
        m = re.match(r"^(.+?) ne (mange|contient|vit dans|pousse dans|possede|expose|accumule) pas (.+)$", contenu)
        if m:
            return {"sujet": m.group(1).strip(), "predicat": m.group(2).replace(" ", "_"),
                    "objet": m.group(3).strip(), "negatif": True}
        m = re.match(r"^(.+?) (mange|contient|vit dans|pousse dans|possede|expose|accumule) (.+)$", contenu)
        if m:
            objet = m.group(3).strip()
            if "???" in objet:
                objet = None
            return {"sujet": m.group(1).strip(), "predicat": m.group(2).replace(" ", "_"),
                    "objet": objet, "negatif": False}
        if "???" in contenu:
            m2 = re.match(r"^(.+?) (mange|contient|vit dans|pousse dans|possede)", contenu)
            if m2:
                return {"sujet": m2.group(1).strip(),
                        "predicat": m2.group(2).replace(" ", "_"),
                        "objet": None, "negatif": False}
        # Fallback générique : prédicat hors vocabulaire connu — on conserve
        # quand même l'IDENTITÉ du sujet (un fait incomplet ne doit pas perdre
        # son entité, sinon elle devient "inconnue" à tort).
        m3 = re.match(r"^(\S+) (\S+) (.+)$", contenu)
        if m3 and "???" in contenu:
            return {"sujet": m3.group(1), "predicat": m3.group(2),
                    "objet": None, "negatif": False}
        return {"sujet": None, "predicat": "inconnu", "objet": None,
                "negatif": False, "non_interprete": contenu}

    def _analyser_regle(self, contenu, extras):
        m = re.match(r"^SI (.+?) ALORS (.+?)(?: SAUF (.+))?$", contenu)
        if not m:
            return {"non_interprete": contenu}
        def conditions(texte):
            res = []
            for c in texte.split(" ET "):
                parties = [p.strip() for p in c.strip().split(" ", 2)]
                # prédicats multi-mots : "X vit dans M" -> ["X", "vit_dans", "M"]
                if len(parties) == 3 and parties[1] == "vit" and parties[2].startswith("dans"):
                    objet = parties[2][5:].strip()
                    res.append([parties[0], "vit_dans", objet])
                else:
                    res.append(parties)
            return res
        si = conditions(m.group(1))
        alors = m.group(2).strip().split(" ", 2)
        sauf = conditions(m.group(3)) if m.group(3) else []
        structure = {"si": si, "alors": alors, "sauf": sauf}
        q = extras.get("quantitatif")
        if q:
            structure["quantitatif"] = q
        return {"structure": structure, "nom": extras.get("nom", ""),
                "type_regle": extras.get("type", "generique")}
