# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — M02 : Identité et conceptualisation.

Capacités :
  - Identifier chaque concept (identifiant unique C-xxx).
  - Distinguer les concepts proches (propriétés différentes).
  - Construire des définitions, propriétés, catégories, relations.
  - Éviter les confusions d'identité.
  - Gérer les synonymes par table d'alias SANS fusionner abusivement les
    concepts (un alias pointe vers un concept ; deux concepts restent distincts).
"""
import re

import mec_noyau_v59 as noyau


class IdentificateurConcepts:

    def __init__(self):
        self.alias = {}          # variante -> nom canonique
        self.concepts = {}       # nom canonique -> id mémoire (C-xxx)

    def canonicaliser(self, nom):
        nom = nom.strip()
        if nom in self.alias:
            return self.alias[nom]
        if nom.endswith("s") and nom[:-1] in self.concepts:
            return nom[:-1]
        return nom

    def declarer_alias(self, variante, canonique, motif="DECLARATION"):
        """Alias sans fusion : la variante pointe vers le concept canonique.
        Deux concepts différents ne sont JAMAIS fusionnés par alias."""
        if self.canonicaliser(variante) != canonique and \
           variante in self.alias and self.alias[variante] != canonique:
            return {"ok": False, "anomalie": "CONFLIT_ALIAS",
                    "variante": variante, "precedent": self.alias[variante],
                    "nouveau": canonique}
        self.alias[variante] = canonique
        return {"ok": True, "variante": variante, "canonique": canonique, "motif": motif}

    def identifier_concepts(self, items, memoire, session):
        """Identifie les concepts à partir des éléments préparés par M01.
        Crée les CONCEPT en mémoire (M03) avec identifiants uniques."""
        rapports = []
        numero = len(self.concepts) + 1
        # 1) concepts déclarés explicitement
        for item in items:
            if item["genre"] == "CONCEPT" and item.get("payload"):
                nom = self.canonicaliser(item["payload"]["nom"])
                if nom in self.concepts:
                    rapports.append({"nom": nom, "id": self.concepts[nom], "action": "DEJA_IDENTIFIE"})
                    continue
                cid = "C-%03d" % numero
                numero += 1
                con = noyau.creer_connaissance(
                    cid, "CONCEPT", item["source"], session, statut="ACQUIS",
                    sujet=nom, predicat="est_un", objet=item["payload"]["categorie"],
                    contenu=item["payload"]["definition"],
                    categorie=item["payload"]["categorie"],
                    definition=item["payload"]["definition"],
                    date=item["date"])
                memoire.ajouter(con)
                self.concepts[nom] = cid
                for syn in item["payload"].get("synonymes", []):
                    self.declarer_alias(syn, nom, motif="SYNONYME_DECLARE")
                rapports.append({"nom": nom, "id": cid, "action": "IDENTIFIE",
                                 "categorie": item["payload"]["categorie"]})
        # 2) concepts découverts dans les faits (entités non déclarées)
        for item in items:
            payload = item.get("payload") or {}
            for cle in ("sujet", "objet"):
                brut = payload.get(cle)
                if not brut or brut in ("???",):
                    continue
                nom = self.canonicaliser(brut)
                if nom in self.concepts or re.match(r"^\S+ \S+$", nom):
                    continue
                cid = "C-%03d" % numero
                numero += 1
                con = noyau.creer_connaissance(
                    cid, "CONCEPT", item["source"], session, statut="OBSERVATION",
                    sujet=nom, predicat="est_un", objet="INDETERMINE",
                    contenu="%s : concept découvert par acquisition (catégorie indéterminée)" % nom,
                    categorie="INDETERMINE", definition=None, date=item["date"])
                memoire.ajouter(con)
                self.concepts[nom] = cid
                rapports.append({"nom": nom, "id": cid, "action": "DECOUVERT"})
        return rapports

    def propriete(self, nom_concept, memoire):
        """Propriétés = prédicats où le concept est sujet (hors identité)."""
        cid = self.concepts.get(self.canonicaliser(nom_concept))
        if not cid:
            return {"ok": False, "anomalie": "CONCEPT_INCONNU", "nom": nom_concept}
        con = memoire.obtenir(cid)
        props = []
        for c in memoire.chercher(sujet=nom_concept):
            if c["id"] == cid:
                continue
            props.append({"predicat": c["predicat"], "objet": c["objet"],
                          "negatif": c["negatif"], "id": c["id"], "statut": c["statut"]})
        return {"ok": True, "id": cid, "categorie": con["categorie"], "proprietes": props}

    def relations(self, nom_concept, memoire):
        """Relations où le concept apparaît comme sujet ou objet."""
        nom = self.canonicaliser(nom_concept)
        rels = [c for c in memoire.chercher(predicat=None) if False]
        res = []
        for c in memoire.tout()["connaissances"]:
            if c["type"] in ("FAIT", "RELATION") and (c.get("sujet") == nom or c.get("objet") == nom):
                res.append({"id": c["id"], "sujet": c["sujet"], "predicat": c["predicat"],
                            "objet": c["objet"], "negatif": c["negatif"], "statut": c["statut"]})
        return res

    def distinguer(self, nom_a, nom_b):
        """Distingue deux concepts proches : identités différentes + critères."""
        a, b = self.canonicaliser(nom_a), self.canonicaliser(nom_b)
        if a == b:
            return {"meme_concept": True, "nom": a}
        return {"meme_concept": False,
                "identifiants": [self.concepts.get(a), self.concepts.get(b)],
                "regle": "deux noms canoniques distincts = deux identités distinctes "
                         "(pas de fusion abusive par ressemblance)"}

    def rapport_confusions(self):
        """Auto-contrôle : détecte les risques de confusion d'identité."""
        risques = []
        noms = sorted(self.concepts)
        for i, a in enumerate(noms):
            for b in noms[i + 1:]:
                if a.rstrip("s") == b.rstrip("s") or a.lower() == b.lower():
                    risques.append({"a": a, "b": b, "risque": "RESSEMBLANCE_LEXICALE"})
        return {"risques": risques, "nb_concepts": len(self.concepts),
                "nb_alias": len(self.alias)}
