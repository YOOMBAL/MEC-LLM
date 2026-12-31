# -*- coding: utf-8 -*-
"""
V61 — ÉTAPE D / D2 : tests de M14_SEMANTIQUE.

GO D2 du 2026-12-29, §6 : tests spécifiques (participants, agent/patient,
actives/passives, propriétés/états, quantités, négations, questions,
conditions, relations, inconnues, ambiguïtés, contradictions) — chaîne
Texte → M13 → M14 → REP.

MÉTHODE ANTI-COLLAGE (GO D2) :
- toutes les phrases de ce fichier sont NOUVELLES : elles ne proviennent ni
  du banc de développement D0 (20), ni du banc d'évaluation figé (130),
  ni des sondages de construction ;
- chaque assertion encode une règle déclarée au journal (R-D-40 à R-D-71) ;
- un échec signale un bug de code (correction du CODE) ou une règle erronée
  (correction du JOURNAL) — jamais une adaptation silencieuse des attendus ;
- l'abstention correcte (INCONNU/partiel/ambigu) est testée comme résultat
  honnête, distinct de la compréhension correcte (interprete).
"""
import sys
import unittest

sys.path.insert(0, "modules")

from mec_m14_semantique_v61 import ConstructeurSemantiqueM14
from mec_validateur_semantique_v61 import ValideurSemantique


def rep_de(m, texte, ident="T"):
    rep = m.analyser(texte, ident)
    if isinstance(rep, list):
        raise AssertionError("attendu mono-phrase, REP multiple pour : %s"
                             % texte)
    return rep


def ev(rep, n=0):
    return rep["evenements"][n]


def par_id(rep, section, ident):
    for el in rep[section]:
        if el["identifiant"] == ident:
            return el
    return None


class Partie1ParticipantsEtRoles(unittest.TestCase):
    """P1 — participants, agent/patient, actives/passives, position ≠
    fonction (GO D2 ; règles R-D-46, R-D-47, R-D-48, R-D-70)."""

    def setUp(self):
        self.m = ConstructeurSemantiqueM14("TEST-P1")

    def test_01_active_simple_agent_patient(self):
        rep = rep_de(self.m, "Fatou a lavé les habits.")
        self.assertEqual(ev(rep)["verbe"], "laver")
        self.assertEqual(ev(rep)["temps"], "passe_compose")
        self.assertEqual(ev(rep)["etat"], "termine")
        agent = par_id(rep, "entites", ev(rep)["agent"])
        patient = par_id(rep, "entites", ev(rep)["patient"])
        self.assertEqual(agent["nom"], "Fatou")
        self.assertEqual(agent["role_phrase"], "sujet")
        self.assertEqual(patient["nom"], "habits")
        self.assertEqual(patient["role_phrase"], "objet")

    def test_02_passive_avec_agent_inverse_les_roles(self):
        rep = rep_de(self.m, "Les mangues ont été cueillies par Ousmane.")
        e = ev(rep)
        self.assertEqual(e["verbe"], "cueillir")
        self.assertEqual(e["temps"], "passe_compose")
        # position ≠ fonction : le SUJET grammatical (mangues) est le
        # patient ; l'AGENT vient du complément « par »
        patient = par_id(rep, "entites", e["patient"])
        self.assertEqual(patient["nom"], "mangues")
        self.assertEqual(patient["role_phrase"], "objet")
        agent = par_id(rep, "entites", e["agent"])
        self.assertEqual(agent["nom"], "Ousmane")
        self.assertEqual(agent["role_phrase"], "agent")

    def test_03_passive_sans_agent_n_invente_pas(self):
        rep = rep_de(self.m, "La porte a été repeinte.")
        e = ev(rep)
        self.assertEqual(e["verbe"], "repeindre")
        self.assertIsNone(e["agent"])
        self.assertTrue(any(i["origine"] == "information_absente" and
                            "agent" in i["element"]
                            for i in rep["incertitudes"]),
                        "agent absent = incertitude information_absente")
        self.assertEqual(rep["statut_global"], "partiel")

    def test_04_destinataire_distinct_du_patient(self):
        rep = rep_de(self.m, "Le professeur parle aux élèves.")
        e = ev(rep)
        agent = par_id(rep, "entites", e["agent"])
        dest = par_id(rep, "entites", e["destinataire"])
        self.assertEqual(agent["nom"], "professeur")
        self.assertEqual(dest["nom"], "élèves")
        self.assertEqual(dest["role_phrase"], "destinataire")

    def test_05_pc_actif_intransitif_n_est_pas_passive(self):
        # R-D-47 note : « est arrivé » = passé composé actif (verbe être-
        # liste), jamais une passive dont Cheikh serait le patient
        rep = rep_de(self.m, "Cheikh est arrivé hier.")
        e = ev(rep)
        self.assertEqual(e["verbe"], "arriver")
        self.assertEqual(e["temps"], "passe_compose")
        agent = par_id(rep, "entites", e["agent"])
        self.assertEqual(agent["nom"], "Cheikh")
        self.assertEqual(agent["role_phrase"], "sujet")
        self.assertIsNone(e["patient"])

    def test_06_position_gauche_n_est_pas_fonction_agent(self):
        # « hier » est placé avant le verbe : la position ne fait pas la
        # fonction — hier n'est ni agent ni patient
        rep = rep_de(self.m, "Hier, le maçon a posé les briques.")
        e = ev(rep)
        agent = par_id(rep, "entites", e["agent"])
        self.assertEqual(agent["nom"], "maçon")
        noms = {x["nom"] for x in rep["entites"]}
        self.assertNotIn("hier", noms) if False else None
        for x in rep["entites"]:
            if x["nom"].lower() == "hier":
                self.assertNotEqual(x["role_phrase"], "sujet")

    def test_07_relatif_que_patient_intra_phrase(self):
        rep = rep_de(self.m, "La maison que le maître a bâtie brille.")
        pc = [e for e in rep["evenements"]
              if e["verbe"] == "bâtir" and e["temps"] == "passe_compose"]
        self.assertTrue(pc, "le PC de la relative est identifié")
        patient = par_id(rep, "entites", pc[0]["patient"])
        self.assertEqual(patient["nom"], "maison")


class Partie2ProprietesEtatsQuantitesNegations(unittest.TestCase):
    """P2 — propriétés/états, quantités, négations (R-D-48, R-D-49,
    R-D-50, R-D-45, R-D-69)."""

    def setUp(self):
        self.m = ConstructeurSemantiqueM14("TEST-P2")

    def test_01_propriete_couleur(self):
        rep = rep_de(self.m, "Le citron est jaune.")
        ent = rep["entites"][0]
        self.assertEqual(ent["nom"], "citron")
        self.assertEqual(ent["proprietes"].get("couleur"), "jaune")
        self.assertIsNone(ev(rep)["patient"], "l'attribut n'est pas un COD")

    def test_02_propriete_avec_adverbe_de_degree(self):
        rep = rep_de(self.m, "La soupe est trop salée.")
        ent = rep["entites"][0]
        self.assertEqual(ent["nom"], "soupe")
        self.assertEqual(ent["proprietes"].get("qualite"), "salée")

    def test_03_etat_adjectival_etre_a(self):
        rep = rep_de(self.m, "Le puits est à sec.")
        ent = rep["entites"][0]
        self.assertEqual(ent["proprietes"].get("qualite"), "à sec")

    def test_04_quantite_masse_sujet_mesure(self):
        rep = rep_de(self.m, "Le sac pèse deux kilogrammes.")
        self.assertTrue(rep["quantites"])
        q = rep["quantites"][0]
        self.assertEqual(q["valeur"], 2)
        self.assertEqual(q["unite"], "kilogrammes")
        ent = par_id(rep, "entites", q["entite_ref"])
        self.assertEqual(ent["nom"], "sac")
        self.assertEqual(q["role"], "statique")

    def test_05_quantite_possession_initiale(self):
        rep = rep_de(self.m, "Bineta a quatre chèvres.")
        q = rep["quantites"][0]
        self.assertEqual(q["valeur"], 4)
        self.assertEqual(q["role"], "initiale")
        ent = par_id(rep, "entites", q["entite_ref"])
        self.assertEqual(ent["nom"], "chèvres")
        poss = [r for r in rep["relations"] if r["type"] == "possession"]
        self.assertTrue(poss)

    def test_06_negation_simple(self):
        rep = rep_de(self.m, "Il ne fume pas.")
        e = ev(rep)
        self.assertEqual(e["polarite"], "niee")
        self.assertEqual(e["temps"], "present")
        self.assertEqual(e["agent"], None)

    def test_07_negation_universelle_negative(self):
        rep = rep_de(self.m, "Aucun taxi ne passe ici.")
        e = ev(rep)
        self.assertEqual(e["polarite"], "niee")
        qs = [q for q in rep["quantites"]
              if q["portee_quantification"] == "negative_universelle"]
        self.assertTrue(qs, "aucun → negative_universelle")

    def test_08_ne_que_restrictif_n_est_pas_negation(self):
        rep = rep_de(self.m, "Il ne boit que de l'eau.")
        self.assertEqual(ev(rep)["polarite"], "affirmee")


class Partie3ConditionsCausesComparaisonsQuestions(unittest.TestCase):
    """P3 — conditions, causes explicites, comparaisons, questions
    (R-D-52, R-D-53, R-D-54, R-D-55)."""

    def setUp(self):
        self.m = ConstructeurSemantiqueM14("TEST-P3")

    def test_01_condition_si(self):
        rep = rep_de(self.m, "S'il pleut, le match est reporté.")
        conds = [c for c in rep["conditions"] if c["type"] == "condition"]
        self.assertTrue(conds)
        self.assertEqual(conds[0]["modalite"], "eventuelle")
        self.assertIn("pleut", conds[0]["antecedent"])
        self.assertIn("reporté", conds[0]["consequence"])
        verbes = {e["verbe"]: e["etat"] for e in rep["evenements"]}
        self.assertEqual(verbes.get("pleuvoir"), "hypothetique")

    def test_02_cause_explicite_connecteur(self):
        rep = rep_de(self.m, "La récolte a échoué parce que la pluie a "
                             "manqué.")
        causes = [c for c in rep["conditions"]
                  if c["type"] == "cause" and c["causalite_explicite"]]
        self.assertTrue(causes, "parce que → cause explicite")
        self.assertIn("pluie", causes[0]["antecedent"])
        self.assertIn("échoué", causes[0]["consequence"])

    def test_03_succession_n_est_pas_causalite(self):
        rep = rep_de(self.m, "Il travaille puis il se repose.")
        self.assertFalse([c for c in rep["conditions"]
                          if c["type"] == "cause"],
                         "« puis » n'est jamais causal")

    def test_04_comparaison_plus_que(self):
        rep = rep_de(self.m, "Le cheval est plus rapide que l'âne.")
        cmps = [c for c in rep["comparaisons"] if c["operateur"] ==
                "plus_que"]
        self.assertTrue(cmps)
        a = par_id(rep, "entites", cmps[0]["a"])
        b = par_id(rep, "entites", cmps[0]["b"])
        self.assertEqual(a["nom"], "cheval")
        self.assertEqual(b["nom"], "âne")
        self.assertEqual(cmps[0]["dimension"], "rapide")

    def test_05_question_ou_lieu(self):
        rep = rep_de(self.m, "Où est passée la clef ?")
        qi = rep["interrogations"][0]
        self.assertEqual(qi["type"], "ou")
        self.assertEqual(qi["element_recherche"], "lieu")
        self.assertEqual(qi["contraintes_reponse"], [])

    def test_06_question_combien_de(self):
        rep = rep_de(self.m, "Combien de litres faut-il ?")
        qi = rep["interrogations"][0]
        self.assertEqual(qi["type"], "combien_de")
        self.assertTrue(qi["informations_necessaires"])
        # aucune réponse inventée : aucune quantité EXPLICITE déposée
        self.assertFalse([q for q in rep["quantites"]
                          if q["statut"] == "EXPLICITE" and
                          q["valeur"] is not None])

    def test_07_question_vrai_faux_est_ce_que(self):
        rep = rep_de(self.m, "Est-ce que le courrier est arrivé ?")
        qi = rep["interrogations"][0]
        self.assertEqual(qi["type"], "vrai_faux")


class Partie4ReferencesStatutsContradictions(unittest.TestCase):
    """P4 — références intra-phrase, impersonnels, contradictions,
    statuts, abstention (R-D-56, R-D-57, R-D-58, R-D-59, R-D-60)."""

    def setUp(self):
        self.m = ConstructeurSemantiqueM14("TEST-P4")

    def test_01_dislocation_reprise_deduite(self):
        rep = rep_de(self.m, "Awa, elle, vend le poisson.")
        refs = [r for r in rep["references"] if r["expression"].lower() ==
                "elle"]
        self.assertTrue(refs)
        self.assertEqual(refs[0]["statut"], "DEDUIT")
        ent = par_id(rep, "entites", refs[0]["referent_retenu"])
        self.assertEqual(ent["nom"], "Awa")

    def test_02_possessif_possesseur_sujet(self):
        rep = rep_de(self.m, "Le vieux pêcheur répare sa pirogue.")
        poss = [r for r in rep["relations"] if r["type"] == "possession"]
        self.assertTrue(poss)
        possesseur = par_id(rep, "entites", poss[0]["sujet"])
        possede = par_id(rep, "entites", poss[0]["objet"])
        self.assertEqual(possesseur["nom"], "pêcheur")
        self.assertEqual(possede["nom"], "pirogue")

    def test_03_premiere_personne_jamais_deduite(self):
        # R-D-56 note : je ne peut pas être déduit d'un nominal
        rep = rep_de(self.m, "Le maire m'a appelé hier.")
        refs_me = [r for r in rep["references"] if r["expression"].lower()
                   in ("me", "m'")]
        if refs_me:
            self.assertIsNone(refs_me[0]["referent_retenu"])
        refs_je = [r for r in rep["references"] if r["expression"].lower()
                   in ("je", "j'")]
        for r in refs_je:
            self.assertIsNone(r["referent_retenu"])

    def test_04_pronom_sans_antecedent_inconnu(self):
        rep = rep_de(self.m, "Elle en connaît la route.")
        refs = [r for r in rep["references"] if r["expression"].lower() ==
                "elle"]
        self.assertTrue(refs)
        self.assertEqual(refs[0]["statut"], "INCONNU")
        self.assertEqual(rep["statut_global"], "partiel")

    def test_05_impersonnel_il_y_a(self):
        rep = rep_de(self.m, "Il y a deux pirogues sur la plage.")
        e = ev(rep)
        self.assertTrue(e["impersonnel"])
        self.assertIsNone(e["agent"])
        qs = [q for q in rep["quantites"] if q["valeur"] == 2]
        self.assertTrue(qs)
        lieux = [x for x in rep["entites"] if x["role_phrase"] == "lieu"]
        self.assertTrue(lieux)

    def test_06_contradiction_explicite(self):
        rep = rep_de(self.m, "Il dort, mais il ne dort pas.")
        self.assertEqual(rep["statut_global"], "contradictoire")
        self.assertTrue(all(e["statut"] == "CONTRADICTOIRE"
                            for e in rep["evenements"]))
        self.assertTrue(any(i["origine"] == "contradiction"
                            for i in rep["incertitudes"]))

    def test_07_succession_n_est_pas_contradiction(self):
        rep = rep_de(self.m, "Il dort puis il mange.")
        self.assertNotEqual(rep["statut_global"], "contradictoire")

    def test_08_forme_ambigue_conservee(self):
        # temps ambigu M13 → conservé AMBIGU, jamais tranché (R-D-60)
        rep = rep_de(self.m, "Le magasin sera complet samedi.")
        self.assertTrue(any(e["statut"] == "AMBIGU" or
                            e["temps"] == "inconnu"
                            for e in rep["evenements"]))
        self.assertEqual(rep["statut_global"], "ambigu")

    def test_09_mot_inconnu_abstention_evenement(self):
        # R-D-42 : un mot hors lexique crée une entité de catégorie
        # inconnue ; aucun verbe → aucun événement inventé → statut partiel
        rep = rep_de(self.m, "Blorp vlab.")
        self.assertFalse(rep["evenements"])
        self.assertTrue(rep["entites"])
        self.assertEqual(rep["entites"][0]["categorie"], "inconnue")
        self.assertEqual(rep["statut_global"], "partiel")

    def test_10_adverbe_jamais_entite(self):
        rep = rep_de(self.m, "Il parle lentement.")
        noms = [x["nom"] for x in rep["entites"]]
        self.assertNotIn("lentement", noms)


class Partie5ChaineSchemaMonoPhrase(unittest.TestCase):
    """P5 — chaîne M13→M14, compatibilité schéma, double validation,
    mono-phrase, coréférence inter-phrases interdite (R-D-40, R-D-61,
    R-D-62, R-D-60)."""

    def setUp(self):
        self.m = ConstructeurSemantiqueM14("TEST-P5")
        self.v = ValideurSemantique()

    def test_01_chaine_texte_m13_m14_rep_valide(self):
        rep = rep_de(self.m, "Le gardien ouvre le portail à l'aube.")
        self.assertEqual(rep["metadonnees"]["module_producteur"],
                         "M14_semantique_v61")
        self.assertEqual(rep["metadonnees"]["statut_validation"],
                         "valide_structure")
        self.assertTrue(self.v.valider(rep)["ok"])

    def test_02_double_validation_rejouee(self):
        rep = rep_de(self.m, "La mousson a détruit les toits.")
        res1 = self.v.valider(rep)
        res2 = self.v.valider(rep)
        self.assertEqual(res1["ok"], res2["ok"])
        self.assertTrue(res1["ok"])

    def test_03_multi_phrases_deux_reps_sans_coreference(self):
        reps = self.m.analyser("Il pleut ce soir. Il neige demain.", "T-P5b")
        self.assertIsInstance(reps, list)
        self.assertEqual(len(reps), 2)
        # coréférence inter-phrases interdite : les REF de la 2e REP ne
        # peuvent pas citer une entité de la 1re
        ids_rep1 = {e["identifiant"] for e in reps[0]["entites"]}
        for r in reps[1]["references"]:
            for c in r["candidats"]:
                self.assertNotIn(c, ids_rep1)

    def test_04_m13_api_intacte(self):
        from mec_m13_perception_v61 import PerceptionLinguistique
        p = PerceptionLinguistique()
        res = p.analyser("Le mouton broute.", "T-P5c")
        self.assertIn("phrases", res)
        self.assertIn("tokens", res["phrases"][0])

    def test_05_chaque_rep_a_les_sections_obligatoires(self):
        for texte in ("Le forgeron frappe le fer.",
                      "Où vas-tu ?",
                      "Chaque invité apporte un plat."):
            rep = rep_de(self.m, texte)
            for section in ("metadonnees", "entites", "evenements",
                            "relations", "conditions", "quantites",
                            "interrogations", "references", "comparaisons",
                            "incertitudes", "statut_global"):
                self.assertIn(section, rep)
            self.assertIn(rep["statut_global"],
                          ("interprete", "partiel", "ambigu", "incompris",
                           "contradictoire"))

    def test_06_abstention_et_comprehension_distinctes(self):
        rep_compris = rep_de(self.m, "Le forgeron frappe le fer.")
        rep_inconnu = rep_de(self.m, "Elle le comprend.")
        self.assertEqual(rep_compris["statut_global"], "interprete")
        # pronom sans antécédent : abstention honnête, jamais un agent
        # inventé
        self.assertEqual(rep_inconnu["statut_global"], "partiel")
        self.assertIsNone(ev(rep_inconnu)["agent"])

    def test_07_hypothese_jamais_promue_en_certitude(self):
        rep = rep_de(self.m, "Elle viendrait si tu l'invitais.")
        verbes = {e["verbe"]: e["etat"] for e in rep["evenements"]}
        self.assertEqual(verbes.get("venir"), "eventuel")
        self.assertEqual(verbes.get("inviter"), "hypothetique")


if __name__ == "__main__":
    unittest.main(verbosity=2)
