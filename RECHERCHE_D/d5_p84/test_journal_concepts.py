# -*- coding: utf-8 -*-
import tempfile
import unittest
from pathlib import Path

from journal_concepts import (
    ErreurJournalConceptuel, ajouter_evenement, construire_evenement,
    lire_journal, projeter_statuts, verifier_journal,
)


def proposition():
    return construire_evenement(
        event_id="e1", concept_id="c1", type_evenement="PROPOSITION",
        horodatage="2027-01-01T12:00:00Z", acteur="mec-llm",
        donnees={"formes": ["chat", "chien"], "empreinte_evidence": "a" * 64},
    )


class TestJournalConceptuel(unittest.TestCase):
    def test_append_et_verification(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "journal.jsonl"
            ajouter_evenement(p, proposition())
            self.assertEqual(verifier_journal(lire_journal(p))["integrite"], "VALIDE")

    def test_decision_humaine_modifie_projection(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "j.jsonl"
            ajouter_evenement(p, proposition())
            decision = construire_evenement(
                event_id="e2", concept_id="c1", type_evenement="DECISION_HUMAINE",
                horodatage="2027-01-01T12:05:00Z", acteur="evaluateur-1",
                donnees={"statut": "VALIDE_PAR_HUMAIN", "justification": "Validation documentée"},
            )
            ajouter_evenement(p, decision)
            self.assertEqual(projeter_statuts(lire_journal(p))["c1"]["statut"], "VALIDE_PAR_HUMAIN")

    def test_refuse_decision_automatique(self):
        with self.assertRaises(ErreurJournalConceptuel):
            construire_evenement(
                event_id="e2", concept_id="c1", type_evenement="DECISION_HUMAINE",
                horodatage="2027-01-01T12:05:00Z", acteur="mec-llm",
                donnees={"statut": "VALIDE_PAR_HUMAIN", "justification": "Auto"},
            )

    def test_refuse_decision_sans_justification(self):
        with self.assertRaises(ErreurJournalConceptuel):
            construire_evenement(
                event_id="e2", concept_id="c1", type_evenement="DECISION_HUMAINE",
                horodatage="2027-01-01T12:05:00Z", acteur="evaluateur",
                donnees={"statut": "VALIDE_PAR_HUMAIN", "justification": " "},
            )

    def test_refuse_identifiant_evenement_duplique(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "j.jsonl"
            ajouter_evenement(p, proposition())
            with self.assertRaises(ErreurJournalConceptuel):
                ajouter_evenement(p, proposition())

    def test_detecte_modification_hors_journal(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "j.jsonl"
            ajouter_evenement(p, proposition())
            lignes = lire_journal(p)
            lignes[0]["evenement"]["formes"] = ["autre", "chose"]
            with self.assertRaises(ErreurJournalConceptuel):
                verifier_journal(lignes)

    def test_contre_exemple_conserve(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "j.jsonl"
            ajouter_evenement(p, proposition())
            e = construire_evenement(
                event_id="e2", concept_id="c1", type_evenement="CONTRE_EXEMPLE",
                horodatage="2027-01-01T12:10:00Z", acteur="chercheur",
                donnees={"description": "Contexte incompatible observé"},
            )
            ajouter_evenement(p, e)
            self.assertEqual(projeter_statuts(lire_journal(p))["c1"]["nombre_contre_exemples"], 1)

    def test_detecte_chaine_rompue(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "j.jsonl"
            ajouter_evenement(p, proposition())
            lignes = lire_journal(p)
            lignes[0]["empreinte_precedente"] = "f" * 64
            with self.assertRaises(ErreurJournalConceptuel):
                verifier_journal(lignes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
