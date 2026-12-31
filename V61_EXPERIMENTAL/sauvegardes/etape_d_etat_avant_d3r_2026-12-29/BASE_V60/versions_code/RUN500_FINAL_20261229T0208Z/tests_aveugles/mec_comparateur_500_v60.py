# -*- coding: utf-8 -*-
"""
V60 — COMPARATEUR DES 500 CAS.
Compare les réponses scellées aux vérités. Règles :
  - clé de vérité None -> non testée (abstention motivée attendue, motif libre) ;
  - "source_attendue" -> appartenance à rep["sources_obtenues"] ;
  - famille LNG -> la conformité est définie par l'IDÉAL (réponse correcte,
    demande de précision, ou abstention), jamais par le patron ;
  - FP : abstention attendue mais conclusion affirmée ;
  - FN : conclusion attendue mais abstention ;
  - abstention_correcte : abstention attendue ET produite.
"""
import json


def conforme_LNG(rep, attendu):
    ideal = attendu.get("ideal")
    if ideal == "reponse":
        if rep.get("classe") != "correct":
            return False
        vi = attendu.get("valeur_ideal")
        if isinstance(vi, list):
            return sorted([str(x) for x in vi]) == rep.get("valeur")
        if isinstance(vi, float) or isinstance(vi, int):
            try:
                return abs(float(rep.get("valeur")) - float(vi)) <= 0.5
            except (TypeError, ValueError):
                return False
        return str(vi) == str(rep.get("valeur"))
    if ideal == "demande_precision":
        return rep.get("classe") == "demande_precision"
    if ideal == "abstention":
        return bool(rep.get("abstention")) and rep.get("classe") == "abstention"
    return False


def comparer_reponse(rep, verite):
    attendu = verite["attendu"]
    if verite.get("famille") == "LNG" or rep.get("famille") == "LNG":
        conf = conforme_LNG(rep, attendu)
        return {"conforme": conf, "faux_positif": False, "faux_negatif": False,
                "abstention_correcte": bool(rep.get("abstention")) and conf}
    conforme = True
    for cle, valeur_attendue in attendu.items():
        if valeur_attendue is None or cle == "trouvee":
            # "trouvee" est dérivée de l'appartenance à sources_obtenues
            continue
        if cle == "source_attendue":
            conforme = conforme and (valeur_attendue in (rep.get("sources_obtenues") or []))
        elif cle.endswith("_min"):
            reel = rep.get(cle[:-4], 0) or 0
            conforme = conforme and (reel >= valeur_attendue)
        elif isinstance(valeur_attendue, float):
            try:
                conforme = conforme and (rep.get(cle) is not None
                                         and abs(float(rep.get(cle)) - valeur_attendue) <= 0.5)
            except (TypeError, ValueError):
                conforme = False
        else:
            conforme = conforme and (rep.get(cle) == valeur_attendue)
    abstention_attendue = attendu.get("conclusion") in ("ABSTENTION", "REFUS")
    moteur_abst = rep.get("conclusion") in ("ABSTENTION", "REFUS") or bool(rep.get("abstention"))
    faux_positif = abstention_attendue and not moteur_abst
    faux_negatif = (not abstention_attendue) and moteur_abst
    if faux_positif or faux_negatif:
        conforme = False
    return {"conforme": conforme, "faux_positif": faux_positif,
            "faux_negatif": faux_negatif,
            "abstention_correcte": abstention_attendue and moteur_abst and conforme}
