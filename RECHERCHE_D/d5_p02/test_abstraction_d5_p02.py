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

    def test_counterexample_with_invalid_status_still_blocks(self):
        r = proposer_transfert(
            regle(),
            [fait(statut="validee"),
             fait(pred="OBSTRUE", statut="refusee")],
            "irrigation", ["vanne_ouverte"]
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("contre_exemple_actif:OBSTRUE", r.raisons)

    def test_counterexample_without_source_still_blocks(self):
        r = proposer_transfert(
            regle(),
            [fait(statut="validee"),
             fait(pred="OBSTRUE", source="")],
            "irrigation", ["vanne_ouverte"]
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIn("contre_exemple_actif:OBSTRUE", r.raisons)

    def test_unbound_conclusion_variable_rejected(self):
        with self.assertRaisesRegex(ErreurContrat, "conclusion_variable_non_liee"):
            regle(
                variables=(
                    Variable("x", "installation"),
                    Variable("y", "fluide"),
                    Variable("z", "pompe"),
                ),
                conclusion=Atome("ACTIVE", ("z",)),
            )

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

    def test_counterexample_for_another_binding_does_not_block_candidate(self):
        rule = regle(premisses=(
            Atome("CONTIENT", ("x", "y")),
            Atome("ALIMENTE", ("x", "y")),
        ), contre_exemples=(Atome("OBSTRUE", ("x", "y")),))
        facts = [
            fait(x="cuve-1", statut="validee"),
            fait(pred="ALIMENTE", x="cuve-1", statut="validee"),
            fait(pred="OBSTRUE", x="cuve-2", statut="validee"),
        ]
        r = proposer_transfert(rule, facts, "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.correspondance["x"], "cuve-1")

    def test_repeated_variable_requires_same_entity(self):
        rule = regle(
            variables=(Variable("x", "installation"),),
            premisses=(Atome("IDENTIQUE", ("x", "x")),),
            conclusion=Atome("STABLE", ("x",)),
            contre_exemples=(),
        )
        mismatch = Fait(Atome("IDENTIQUE", ("cuve-1", "cuve-2")),
                        {"cuve-1": "installation", "cuve-2": "installation"},
                        "doc-01", "irrigation", "validee")
        r = proposer_transfert(rule, [mismatch], "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "REFUS")

    def test_repeated_variable_accepts_same_entity(self):
        rule = regle(
            variables=(Variable("x", "installation"),),
            premisses=(Atome("IDENTIQUE", ("x", "x")),),
            conclusion=Atome("STABLE", ("x",)),
            contre_exemples=(),
        )
        matching = Fait(Atome("IDENTIQUE", ("cuve-1", "cuve-1")),
                        {"cuve-1": "installation"},
                        "doc-01", "irrigation", "validee")
        r = proposer_transfert(rule, [matching], "irrigation", ["vanne_ouverte"])
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")

    def test_duplicate_variable_declaration_rejected(self):
        with self.assertRaises(ErreurContrat):
            regle(variables=(Variable("x", "installation"),
                             Variable("x", "fluide")))

    def test_candidate_is_never_promoted_to_fact(self):
        for status in ("hypothese", "validee"):
            r = proposer_transfert(regle(), [fait(statut=status)],
                                   "irrigation", ["vanne_ouverte"])
            self.assertNotEqual(r.statut, "FAIT_VALIDE")
            self.assertEqual(r.statut_epistemique, "hypothese")

    def test_adversarial_domain_matrix_never_bypasses_domain_guard(self):
        for domain_index in range(40):
            target = "irrigation" if domain_index % 2 == 0 else f"domaine-{domain_index}"
            r = proposer_transfert(regle(), [fait()], target, ["vanne_ouverte"])
            if target != "irrigation":
                self.assertEqual(r.statut, "REFUS")
                self.assertIn("domaine_hors_validite", r.raisons)

    def test_adversarial_type_matrix_never_bypasses_type_guard(self):
        for type_index in range(40):
            wrong_type = f"type-inconnu-{type_index}"
            r = proposer_transfert(
                regle(), [fait(tx=wrong_type, ty="fluide")],
                "irrigation", ["vanne_ouverte"]
            )
            self.assertEqual(r.statut, "REFUS")

    def test_120_case_domain_type_status_sweep(self):
        domains = ("irrigation", "agriculture", "pisciculture",
                   "sanitation", "unknown-domain")
        type_pairs = (
            ("installation", "fluide"),
            ("animal", "fluide"),
            ("installation", "solide"),
            ("animal", "solide"),
            ("installation", "installation"),
            ("fluide", "installation"),
        )
        statuses = ("hypothese", "validee", "refusee", "inconnu")
        total = 0
        for domain in domains:
            for tx, ty in type_pairs:
                for status in statuses:
                    fact = fait(tx=tx, ty=ty, statut=status, domaine=domain)
                    result = proposer_transfert(
                        regle(), [fact], "irrigation", ["vanne_ouverte"]
                    )
                    expected_candidate = (
                        domain == "irrigation"
                        and (tx, ty) == ("installation", "fluide")
                        and status in ("hypothese", "validee")
                    )
                    if expected_candidate:
                        self.assertEqual(result.statut, "CANDIDAT_A_VERIFIER")
                        self.assertEqual(result.statut_epistemique, "hypothese")
                    else:
                        self.assertEqual(result.statut, "REFUS")
                    total += 1
        self.assertEqual(total, 120)


if __name__ == "__main__":
    unittest.main(verbosity=2)
