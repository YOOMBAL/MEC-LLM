# -*- coding: utf-8 -*-
import copy
import unittest
from prioriser_experiences import prioriser_experiences, ErreurP106

def diag(statut="NON_ETABLIE", partition="VALIDATION", hid="H1", groupes=None, refs=None):
    return {"hypothese_id": hid, "partition": partition, "statut": statut,
            "groupes_pour_deja_utilises": groupes or [],
            "groupes_contre_deja_utilises": [], "references_deja_utilisees": refs or []}

def plan(pid="E1", action="CHERCHER_CONTRE_EXEMPLE", partition="VALIDATION",
         cibles=None, **extra):
    p = {"id": pid, "action": action, "partition": partition,
         "hypotheses_cibles": cibles or ["H1"], "forme_proposee": "les élèves arrivent"}
    p.update(extra)
    return p

class TestP106(unittest.TestCase):
    def test_priorite_critique_avant_normale(self):
        ds = [diag("NON_ETABLIE", hid="H1"), diag("CONTRADICTOIRE", hid="H2")]
        ps = [plan("z", cibles=["H1"]), plan("a", cibles=["H2"], action="RESOUDRE_DESACCORD")]
        r = prioriser_experiences(ds, ps)
        self.assertEqual([x["id"] for x in r["experiences_classees"]], ["a", "z"])
        self.assertEqual(r["experiences_classees"][0]["niveau_priorite"], "CRITIQUE")

    def test_tri_stable_par_identifiant(self):
        ds = [diag(), diag(hid="H2")]
        ps = [plan("z"), plan("a", cibles=["H2"])]
        self.assertEqual([x["id"] for x in prioriser_experiences(ds, ps)["experiences_classees"]], ["a", "z"])

    def test_predictions_distinctes_discriminent_potentiellement(self):
        ds = [diag(hid="H1"), diag(hid="H2")]
        p = plan(action="DISCRIMINER_HYPOTHESES", cibles=["H1", "H2"],
                 predictions=[{"hypothese_id":"H1","resultat_attendu":"A"},
                              {"hypothese_id":"H2","resultat_attendu":"B"}])
        r = prioriser_experiences(ds, [p])
        self.assertTrue(r["experiences_classees"][0]["potentiel_discriminant"])

    def test_predictions_identiques_refusees(self):
        ds = [diag(hid="H1"), diag(hid="H2")]
        p = plan(action="DISCRIMINER_HYPOTHESES", cibles=["H1", "H2"],
                 predictions=[{"hypothese_id":"H1","resultat_attendu":"A"},
                              {"hypothese_id":"H2","resultat_attendu":"A"}])
        with self.assertRaises(ErreurP106):
            prioriser_experiences(ds, [p])

    def test_groupe_independant_nouveau_accepte(self):
        r = prioriser_experiences([diag(groupes=["G1"])],
             [plan(action="OBTENIR_TEMOIN_INDEPENDANT", groupe_source_a_obtenir="G2")])
        self.assertEqual(len(r["experiences_classees"]), 1)

    def test_groupe_deja_utilise_refuse(self):
        with self.assertRaises(ErreurP106):
            prioriser_experiences([diag(groupes=["G1"])],
                [plan(action="OBTENIR_TEMOIN_INDEPENDANT", groupe_source_a_obtenir="G1")])

    def test_reference_deja_utilisee_refusee(self):
        with self.assertRaises(ErreurP106):
            prioriser_experiences([diag(refs=["DOC-1"])],
                [plan(references_prevues=["DOC-1"])])

    def test_test_reste_evaluation_sans_induction(self):
        r = prioriser_experiences([diag(partition="TEST")],
                                  [plan(partition="TEST")])
        x = r["experiences_classees"][0]
        self.assertTrue(x["test_reste_evaluation_seulement"])
        self.assertFalse(x["alimente_induction"])

    def test_induction_depuis_test_refusee(self):
        with self.assertRaises(ErreurP106):
            prioriser_experiences([diag(partition="TEST")],
                                  [plan(partition="TEST", alimente_induction=True)])

    def test_entrees_non_modifiees(self):
        ds, ps = [diag()], [plan()]
        avant = copy.deepcopy((ds, ps))
        prioriser_experiences(ds, ps)
        self.assertEqual((ds, ps), avant)

    def test_statut_inconnu_refuse(self):
        with self.assertRaises(ErreurP106):
            prioriser_experiences([diag("INVENTE")], [plan()])

    def test_diagnostic_duplique_refuse(self):
        with self.assertRaises(ErreurP106):
            prioriser_experiences([diag(), diag()], [plan()])

    def test_plan_sans_diagnostic_cible_refuse(self):
        with self.assertRaises(ErreurP106):
            prioriser_experiences([diag()], [plan(cibles=["H2"])])

    def test_identifiant_experience_duplique_refuse(self):
        with self.assertRaises(ErreurP106):
            prioriser_experiences([diag()], [plan("E"), plan("E")])

    def test_forme_absente_refusee(self):
        p = plan()
        p["forme_proposee"] = ""
        with self.assertRaises(ErreurP106):
            prioriser_experiences([diag()], [p])

    def test_sortie_ne_revendiqe_aucune_decouverte(self):
        r = prioriser_experiences([diag("ETAYEE_SANS_CONTRE_EXEMPLE_OBSERVE")], [plan()])
        self.assertFalse(r["probabilite_ou_gain_informationnel_calcules"])
        self.assertFalse(r["promotion_automatique_hypothese"])
        self.assertTrue(r["experiences_classees"][0]["resultat_non_garanti"])

if __name__ == "__main__":
    unittest.main()
