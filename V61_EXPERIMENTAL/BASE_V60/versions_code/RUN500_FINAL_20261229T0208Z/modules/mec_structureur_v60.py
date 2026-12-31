# -*- coding: utf-8 -*-
"""
MEC-LLM V59 — Pont de structuration M01→M03.

Transforme les éléments préparés par M01 en connaissances normalisées dans la
mémoire persistante (M03), avec canonicalisation des noms par M02.
Chaque connaissance conserve l'identifiant de son enregistrement source
(OBS-xxx / CMP-xxx) : la traçabilité observation → connaissance est totale.
"""
import re

import mec_noyau_v60 as noyau


def ajouter_items(memoire, items, ident, session, cfg=None):
    """Ajoute les éléments préparés (hors CONCEPT, traité par M02) à la mémoire.
    Retourne un rapport d'acquisition détaillé."""
    cfg = cfg or noyau.configuration()
    rapport = {"ajoutees": [], "refusees": [], "doublons": [], "sans_source": []}
    for item in items:
        genre = item["genre"]
        payload = item.get("payload") or {}
        ref = item["ref"]
        sources = [item["source"]] if item["source"] else []
        if cfg.get("provenance", True) and not sources:
            rapport["sans_source"].append(ref)
            continue
        if genre == "CONCEPT":
            continue  # traité par M02
        if genre in ("FAIT", "RELATION", "QUANTITE", "SEUIL", "EXCEPTION", "INCOMPLET"):
            sujet = ident.canonicaliser(payload["sujet"]) if payload.get("sujet") else None
            objet = ident.canonicaliser(payload["objet"]) if payload.get("objet") else None
            negatif = bool(payload.get("negatif"))
            quantites = payload.get("quantites") or {}
            predicat = payload.get("predicat") or "inconnu"
            limites = list(item["manquants"]) or []
            if genre == "EXCEPTION":
                limites.append("EXCEPTION declarée pour la règle %s" % payload.get("exception_de"))
            if genre == "INCOMPLET":
                statut = "OBSERVATION"
            else:
                statut = "ACQUIS"
            # La méthodologie déclarée dans les extras fait partie de la preuve :
            # elle est conservée dans le contenu (auditable par M12).
            extras = item.get("extras") or {}
            contenu = item["contenu"]
            annotations = []
            for cle in ("methodologie", "resultat", "trace", "complete", "corrobore"):
                if extras.get(cle):
                    annotations.append("%s=%s" % (cle, extras[cle]))
            if annotations:
                contenu = contenu + " [" + "; ".join(annotations) + "]"
            con = noyau.creer_connaissance(
                ref, "FAIT", sources, session, statut=statut,
                sujet=sujet, predicat=predicat, objet=objet, negatif=negatif,
                contenu=contenu, quantites=quantites,
                conditions=[payload["condition"]] if payload.get("condition") else [],
                confiance=0.75, limites=limites, date=item["date"])
            if genre == "RELATION":
                con["type"] = "RELATION"
            doublon, existant = memoire.ajouter(con)
            if doublon:
                rapport["doublons"].append({"ref": ref, "existant": existant})
            else:
                rapport["ajoutees"].append({"ref": ref, "type": con["type"],
                                            "contenu": con["contenu"],
                                            "statut": con["statut"]})
        elif genre == "REGLE":
            structure = payload.get("structure") or {}
            con = noyau.creer_connaissance(
                ref, "REGLE", sources, session, statut="ACQUIS",
                contenu=item["contenu"], conditions=structure,
                exceptions=[c for c in structure.get("sauf", [])],
                confiance=0.8, date=item["date"],
                limites=["règle fournie par source %s : mécanisme déclaré, "
                         "causalité à confirmer expérimentalement" % item["source"]])
            memoire.ajouter(con)
            rapport["ajoutees"].append({"ref": ref, "type": "REGLE",
                                        "contenu": con["contenu"], "statut": "ACQUIS"})
        elif genre == "CONTRADICTION":
            # Documentée ; la détection des conflits réels est faite par M08
            # sur les faits opposés (pas par l'étiquette du corpus).
            rapport["ajoutees"].append({"ref": ref, "type": "CONTRADICTION_DECLAREE",
                                        "contenu": item["contenu"]})
        else:
            rapport["refusees"].append({"ref": ref, "genre": genre,
                                        "motif": "GENRE_NON_TRAITE"})
    return rapport


def canonicaliser_faits(memoire, ident):
    """Re-canonise les sujets/objets des faits déjà en mémoire (au cas où des
    alias ont été déclarés après l'acquisition). Conserve l'historique."""
    modifs = 0
    for c in memoire.chercher():
        if c["type"] not in ("FAIT", "RELATION"):
            continue
        chang = {}
        if c.get("sujet"):
            canon = ident.canonicaliser(c["sujet"])
            if canon != c["sujet"]:
                chang["sujet"] = canon
        if c.get("objet"):
            canon = ident.canonicaliser(c["objet"])
            if canon != c["objet"]:
                chang["objet"] = canon
        if chang:
            memoire.modifier(c["id"], chang, "CANONICALISATION_ALIAS (M02)",
                             "structuration")
            modifs += 1
    return modifs
