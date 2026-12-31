import unittest

from abstraction_d5_p02 import (
    Atome, ErreurContrat, Fait, Regle, Variable, proposer_transfert
)


def regle(**modifs):
    data = dict(
        identifiant="R-P02",
        variables=(Variable("x", "installation"), Variable("y", "fluide")),
        premisses=(Atome("CONTIENT", ("x", "y")),),
        conclusion=Atome("PEUT_CIRCULER", ("y", "x")),
        domaines_valides=("irrigation",),
        provenance=("source:doc-01",),
        preconditions=("vanne_ouverte",),
        exceptions=("fuite",),
        contre_exemples=(Atome("OBSTRUE", ("x", "y")),),
        confiance_declarative=0.9,
    )
    data.update(modifs)
    return Regle(**data)


def fait(pred="CONTIENT", x="cuve-1", y="eau", tx="installation",
         ty="fluide", statut="hypothese", domaine="irrigation",
         source="doc-01"):
    return Fait(Atome(pred, (x, y)), {x: tx, y: ty}, source, domaine, statut)


class TestsD5P02(unittest.TestCase):
    def test_candidate_remains_hypothesis(self):
        r = proposer_transfert(regle(), [fait(statut="validee")],
                               "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.statut_epistemique, "hypothese")

    def test_hypothesis_premise_is_flagged(self):
        r = proposer_transfert(regle(), [fait()], "irrigation", ["vanne_ouverte"])
        self.assertIn("au_moins_une_premisse_non_validee", r.raisons)

    def test_unknown_domain_refused(self):
        r = proposer_transfert(regle(), [fait()], "pisciculture", ["vanne_ouverte"])
        self.assertEqual(r.statut, "REFUS")

    def test_missing_precondition_refused(self):
        r = proposer_transfert(regle(), [fait()], "irrigation")
        self.assertTrue(any(x.startswith("preconditions_manquantes") for x in r.raisons))

    def test_active_exception_refused(self):
        r = proposer_transfert(regle(), [fait()], "irrigation",
                               ["vanne_ouverte"], ["fuite"])
        self.assertTrue(any(x.startswith("exception_active") for x in r.raisons))

    def test_wrong_type_refused(self):
        r = proposer_transfert(regle(), [fait(tx="animal", ty="fluide")],
                               "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "REFUS")

    def test_wrong_domain_fact_refused(self):
        r = proposer_transfert(regle(), [fait(domaine="agriculture")],
                               "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "REFUS")

    def test_unvalidated_status_refused(self):
        r = proposer_transfert(regle(), [fait(statut="refusee")],
                               "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "REFUS")

    def test_exact_counterexample_blocks(self):
        r = proposer_transfert(regle(),
            [fait(statut="validee"),
             fait(pred="OBSTRUE", statut="validee")],
            "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "REFUS")
        self.assertTrue(any(x.startswith("contre_exemple_actif") for x in r.raisons))

    def test_lexical_or_predicate_near_match_not_enough(self):
        r = proposer_transfert(regle(), [fait(pred="ABRITE")],
                               "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "REFUS")

    def test_two_premises_require_consistent_binding(self):
        rule = regle(premisses=(
            Atome("CONTIENT", ("x", "y")),
            Atome("ALIMENTE", ("x", "y")),
        ), contre_exemples=())
        second = fait(pred="ALIMENTE", x="cuve-2")
        r = proposer_transfert(rule, [fait(statut="validee"), second],
                               "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "REFUS")

    def test_backtracking_finds_later_consistent_match(self):
        rule = regle(premisses=(
            Atome("CONTIENT", ("x", "y")),
            Atome("ALIMENTE", ("x", "y")),
        ), contre_exemples=())
        facts = [
            fait(x="cuve-1", statut="validee"),
            fait(x="cuve-2", statut="validee"),
            fait(pred="ALIMENTE", x="cuve-2", statut="validee"),
        ]
        r = proposer_transfert(rule, facts, "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.correspondance["x"], "cuve-2")

    def test_missing_source_rejected(self):
        r = proposer_transfert(regle(), [fait(source="")],
                               "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "REFUS")

    def test_empty_provenance_rejected(self):
        with self.assertRaises(ErreurContrat):
            regle(provenance=())

    def test_conclusion_only_when_premises_match(self):
        r = proposer_transfert(regle(), [fait()], "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.conclusion_candidate["predicat"], "PEUT_CIRCULER")


if __name__ == "__main__":
    unittest.main(verbosity=2)
