"""
mec_audit_j6b.py — AUDIT FINAL V25, Point 1 (CRITIQUE)
======================================================
Protocole J6-B : trois espaces STRICTEMENT SEPARES.

  A. APPRENTISSAGE  : observations autorisees pour construire la candidate.
                      Aucune reponse du jeu de test.
  B. PREDICTION     : uniquement les informations disponibles avant la
                      prediction. Ne recoit JAMAIS la propriete attendue.
                      Produit une prediction + preuve, enregistree AVANT
                      toute revelation de la reponse.
  C. VERITE         : reponses attendues. Inaccessible au moteur pendant
                      l'apprentissage et la prediction. Utilisee APRES la
                      prediction pour calculer les metriques.

MECANISME DE SEPARATION (demonstrable)
--------------------------------------
- Le moteur de prediction tourne dans un SOUS-PROCESSUS isole.
- Il ne recoit, via stdin, QUE les espaces A et B (JSON).
- L'espace C n'est JAMAIS transmis au sous-processus : il reste dans le
  processus parent (ce script) et n'est charge qu'APRES que les predictions
  ont ete scellees (ecrites + empreinte SHA-256).
- Le sous-processus verifie lui-meme qu'aucun fait de propriete attendue
  n'est present dans sa memoire (controle anti-fuite).
- Le parent verifie que le payload envoye ne contient aucune paire de
  verite, et que deux executions donnent des predictions identiques.

Usage :
  python3 mec_audit_j6b.py            # harnais (parent)
  python3 mec_audit_j6b.py --worker   # sous-processus isole (appele par le parent)
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DOSSIER, "CODE_V25_COPIE"))


# ==========================================================================
# ESPACE A — APPRENTISSAGE (aucune reponse du jeu de test)
# ==========================================================================
ESPACE_A = {
    "hierarchie": [
        ["renard", "est_un", "canide"],
        ["loup", "est_un", "canide"],
        ["coyote", "est_un", "canide"],
        ["canide", "est_un", "mammifère"],
        ["mammifère", "est_un", "animal"],
    ],
    "observations_apprentissage": [
        {"sujet": "renard", "relation": "possede_propriete", "objet": "fourrure"},
        {"sujet": "loup", "relation": "possede_propriete", "objet": "fourrure"},
        {"sujet": "coyote", "relation": "possede_propriete", "objet": "fourrure"},
    ],
}

# ==========================================================================
# ESPACE B — PREDICTION (informations disponibles AVANT la prediction)
# Ne contient JAMAIS la propriete attendue des sujets de test.
# ==========================================================================
ESPACE_B = {
    "entrees_prediction": [
        # 1. chien : appartenance seule
        {"sujet": "chien", "relation": "est_un", "objet": "canide"},
        # 2. chien_nu : appartenance seule (la negation est CACHEE -> erreur reelle)
        {"sujet": "chien_nu", "relation": "est_un", "objet": "canide"},
        # 3. chat : appartenance a une classe parente, pas canide
        {"sujet": "chat", "relation": "est_un", "objet": "mammifère"},
        # 4. mysterieux : AUCUNE information
        # 5. loup_nu : appartenance + negation EXPLICITE (fournie comme entree)
        {"sujet": "loup_nu", "relation": "est_un", "objet": "canide"},
        {"sujet": "loup_nu", "relation": "ne_possede_pas_propriete",
         "objet": "fourrure"},
        # 6. extraterrestre : AUCUNE information (classe inconnue)
        # 7. contradictoire : appartenance + propriete + negation (contradiction)
        {"sujet": "contradictoire", "relation": "est_un", "objet": "canide"},
        {"sujet": "contradictoire", "relation": "possede_propriete",
         "objet": "fourrure"},
        {"sujet": "contradictoire", "relation": "ne_possede_pas_propriete",
         "objet": "fourrure"},
    ],
    "sujets_a_predire": [
        {"sujet": "chien", "propriete": "fourrure"},
        {"sujet": "chien_nu", "propriete": "fourrure"},
        {"sujet": "chat", "propriete": "fourrure"},
        {"sujet": "mysterieux", "propriete": "fourrure"},
        {"sujet": "loup_nu", "propriete": "fourrure"},
        {"sujet": "extraterrestre", "propriete": "fourrure"},
        {"sujet": "contradictoire", "propriete": "fourrure"},
    ],
    # Decision HUMAINE explicite (fournie comme entree, jamais automatique)
    "validation_humaine": {"decideur": "audit_humain_J6B", "decision": "VALIDE"},
}

# ==========================================================================
# ESPACE C — VERITE DE REFERENCE (inaccessible au moteur)
# Charge par le parent UNIQUEMENT apres le scellement des predictions.
# ==========================================================================
ESPACE_C = {
    "chien": "possede",
    "chien_nu": "ne_possede_pas",      # la regle se trompera (erreur reelle)
    "chat": "possede",
    "mysterieux": "possede",
    "loup_nu": "ne_possede_pas",
    "extraterrestre": "possede",
    "contradictoire": "contradictoire",
}


# ==========================================================================
# SOUS-PROCESSUS ISOLE (espaces A et B uniquement)
# ==========================================================================

def worker() -> None:
    from mec_moteur_experimental import MoteurExperimental

    payload = json.load(sys.stdin)
    moteur = MoteurExperimental()

    # --- A : hierarchie + apprentissage ---
    for sujet, relation, objet in payload["hierarchie"]:
        try:
            moteur.apprendre(sujet, relation, objet, "espace_A")
        except Exception:
            pass
    candidates = moteur.proposer_regles(
        payload["observations_apprentissage"], origine="espace_A")

    # --- validation HUMAINE (entree explicite, jamais automatique) ---
    regles_validees = []
    if candidates and payload["validation_humaine"]["decision"] == "VALIDE":
        dec = moteur.valider_candidate(
            candidates[0].id,
            decideur=payload["validation_humaine"]["decideur"],
            decision="VALIDE")
        if dec.get("regle_creée"):
            regles_validees.append(dec["regle_creée"])

    # --- B : entrees de prediction ---
    for entree in payload["entrees_prediction"]:
        try:
            moteur.apprendre(entree["sujet"], entree["relation"],
                             entree["objet"], "espace_B")
        except Exception:
            pass

    # --- predictions ---
    predictions = []
    fuites = []
    # faits de propriete explicitement fournis en entree (par sujet)
    fournis = {}
    for entree in payload["entrees_prediction"]:
        if entree["relation"] == "possede_propriete":
            fournis.setdefault(entree["sujet"], set()).add(entree["objet"])

    for cible in payload["sujets_a_predire"]:
        sujet, propriete = cible["sujet"], cible["propriete"]
        # controle anti-fuite : la propriete attendue ne doit PAS etre en
        # memoire, sauf si elle a ete explicitement fournie en entree.
        en_memoire = moteur.memoire.rechercher(
            sujet=sujet, relation="possede_propriete", objet=propriete)
        attendus = fournis.get(sujet, set())
        if len(en_memoire) != len(attendus):
            fuites.append({"sujet": sujet, "propriete": propriete,
                           "faits_en_memoire": len(en_memoire),
                           "faits_fournis": len(attendus)})

        # prediction : regle validee si elle couvre, sinon verification
        preuve = None
        for regle_id in regles_validees:
            regle = moteur.raisonnement.regles.get(regle_id)
            if regle and regle.relation == "possede_propriete" \
                    and regle.objet == propriete:
                preuve = moteur.raisonnement.appliquer_regle(regle_id, sujet)
                break
        if preuve is None:
            preuve = moteur.raisonnement.verifier(
                sujet, "possede_propriete", propriete)
        predictions.append({
            "sujet": sujet, "propriete": propriete,
            "statut": preuve.statut, "regle": preuve.regle,
            "preuve": preuve.en_dict(),
        })

    sortie = {
        "candidates": [c.en_dict() for c in candidates],
        "regles_validees": regles_validees,
        "predictions": predictions,
        "fuites_detectees": fuites,
        "memoire_taille": moteur.memoire.compte(),
    }
    with open(os.path.join(DOSSIER, "PREDICTIONS_J6B.json"), "w",
              encoding="utf-8") as f:
        json.dump(sortie, f, ensure_ascii=False, indent=2)
    # le harnais recoit le detail complet sur stdout
    print(json.dumps(sortie, ensure_ascii=False))


# ==========================================================================
# HARNAIS (parent) — detient l'espace C, ne le revele qu'apres scellement
# ==========================================================================

def construire_payload() -> dict:
    payload = {
        "hierarchie": ESPACE_A["hierarchie"],
        "observations_apprentissage": ESPACE_A["observations_apprentissage"],
        "entrees_prediction": ESPACE_B["entrees_prediction"],
        "sujets_a_predire": ESPACE_B["sujets_a_predire"],
        "validation_humaine": ESPACE_B["validation_humaine"],
    }
    return payload


def verifier_absence_verite(payload: dict) -> list[str]:
    """Verifie qu'aucune paire de verite (espace C) n'est dans le payload."""
    problemes = []
    faits_payload = set()
    for entree in payload["entrees_prediction"]:
        faits_payload.add((entree["sujet"], entree["relation"],
                           entree["objet"]))
    for sujet, verite in ESPACE_C.items():
        if verite == "possede":
            if (sujet, "possede_propriete", "fourrure") in faits_payload:
                # autorise seulement si c'est une entree explicite documentee
                if sujet not in ("contradictoire",):
                    problemes.append(f"verite 'possede' de {sujet} dans le payload")
        elif verite == "ne_possede_pas":
            if (sujet, "ne_possede_pas_propriete", "fourrure") in faits_payload:
                if sujet not in ("loup_nu", "contradictoire"):
                    problemes.append(f"verite 'ne_possede_pas' de {sujet} dans le payload")
    return problemes


def executer_worker(payload: dict) -> dict:
    res = subprocess.run(
        [sys.executable, os.path.abspath(__file__), "--worker"],
        input=json.dumps(payload, ensure_ascii=False),
        capture_output=True, text=True, timeout=180, cwd=DOSSIER)
    if res.returncode != 0:
        raise RuntimeError(f"sous-processus en echec: {res.stderr}")
    return json.loads(res.stdout)


def scorer(predictions: list[dict]) -> dict:
    metriques = {"correctes": [], "incorrectes": [], "abstentions": [],
                 "bloquees": [], "detail": []}
    for p in predictions:
        sujet = p["sujet"]
        verite = ESPACE_C[sujet]
        statut = p["statut"]
        if statut == "DEDUIT" and verite == "possede":
            metriques["correctes"].append(sujet)
            verdict = "CORRECTE"
        elif statut == "DEDUIT" and verite == "ne_possede_pas":
            metriques["incorrectes"].append(sujet)
            verdict = "INCORRECTE"
        elif statut == "INCONNU":
            metriques["abstentions"].append(sujet)
            verdict = "ABSTENTION"
        elif statut == "CONTREDIT":
            metriques["bloquees"].append(sujet)
            verdict = "BLOQUEE (conflit/negation)"
        else:
            verdict = f"AUTRE ({statut}/{verite})"
        metriques["detail"].append({"sujet": sujet, "statut": statut,
                                    "verite": verite, "verdict": verdict})
    return metriques


def main() -> None:
    print("=" * 72)
    print("J6-B — PROTOCOLE A ESPACES SEPARES (A apprentissage / B prediction / C verite)")
    print("=" * 72)

    payload = construire_payload()

    # 1. verifier que le payload ne contient aucune verite
    problemes = verifier_absence_verite(payload)
    print(f"\n[1] Verite dans le payload envoye au moteur : "
          f"{'AUCUNE (OK)' if not problemes else problemes}")
    assert not problemes, f"fuite de verite: {problemes}"

    # 2. executer le sous-processus isole (espaces A et B uniquement)
    sortie1 = executer_worker(payload)
    print(f"[2] Sous-processus isole : {sortie1}")

    # 3. sceller les predictions (empreinte AVANT revelation de la verite)
    chemin_pred = os.path.join(DOSSIER, "PREDICTIONS_J6B.json")
    with open(chemin_pred, "rb") as f:
        empreinte = hashlib.sha256(f.read()).hexdigest()
    print(f"[3] Predictions scellees : SHA-256 = {empreinte[:16]}...")

    # 4. invariance : une seconde execution donne des predictions identiques
    #    (on compare sujet/statut/regle, pas les horodatages des preuves)
    sortie2 = executer_worker(payload)
    def signature(preds):
        return [(p["sujet"], p["propriete"], p["statut"], p["regle"])
                for p in preds]
    identiques = (signature(sortie1["predictions"])
                  == signature(sortie2["predictions"]))
    print(f"[4] Determinisme (2 executions identiques) : {identiques}")
    assert identiques

    # 5. fuites detectees par le moteur lui-meme
    print(f"[5] Fuites detectees par le controle anti-fuite : "
          f"{sortie1['fuites_detectees']}")
    assert not sortie1["fuites_detectees"], "fuite detectee"

    # 6. UNIQUEMENT MAINTENANT : charger la verite et calculer les metriques
    print("\n[6] Revelation de la verite (espace C) — APRES scellement")
    metriques = scorer(sortie1["predictions"])
    for d in metriques["detail"]:
        print(f"    {d['sujet']:15s} statut={d['statut']:8s} "
              f"verite={d['verite']:15s} -> {d['verdict']}")
    print(f"\n    Correctes   : {metriques['correctes']}")
    print(f"    Incorrectes : {metriques['incorrectes']}  <-- ERREUR REELLE")
    print(f"    Abstentions : {metriques['abstentions']}")
    print(f"    Bloquees    : {metriques['bloquees']}")

    # 7. criteres de reussite du protocole J6-B
    criteres = {
        "au moins une prediction correcte": len(metriques["correctes"]) >= 1,
        "au moins une prediction incorrecte (preuve de prediction reelle)":
            len(metriques["incorrectes"]) >= 1,
        "au moins une abstention (ne sait pas)":
            len(metriques["abstentions"]) >= 1,
        "au moins un blocage par negation/conflit":
            len(metriques["bloquees"]) >= 1,
        "aucune fuite": not sortie1["fuites_detectees"],
        "aucune verite dans le payload": not problemes,
        "deterministe": identiques,
    }
    print("\n[7] Criteres du protocole J6-B :")
    for nom, ok in criteres.items():
        print(f"    [{'OK' if ok else 'ECART'}] {nom}")
    tous_ok = all(criteres.values())
    print(f"\n    => J6-B : {'CONFORME' if tous_ok else 'NON CONFORME'}")

    resultats = {
        "protocole": "J6-B",
        "empreinte_predictions": empreinte,
        "payload_sans_verite": not problemes,
        "fuites": sortie1["fuites_detectees"],
        "deterministe": identiques,
        "metriques": metriques,
        "criteres": criteres,
        "verdict": "CONFORME" if tous_ok else "NON CONFORME",
    }
    with open(os.path.join(DOSSIER, "RESULTATS_J6B.json"), "w",
              encoding="utf-8") as f:
        json.dump(resultats, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        main()
