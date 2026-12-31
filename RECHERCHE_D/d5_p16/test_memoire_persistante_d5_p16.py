# -*- coding: utf-8 -*-
import hashlib
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "d5_p15"))

from apprentissage_contrastif_d5_p15 import (
    JugementContrastif, MemoireContrastive, ObservationRelation,
)
from memoire_persistante_d5_p16 import (
    ErreurJournal, PaireCandidate, JournalMemoireContrastive,
    classer_paire_symetrique, selectionner_questions_humaines,
)


def obs(ident, definition, contexte=("instrument de mesure", "grandeur physique"),
        types=(("agent", "instrument"), ("patient", "grandeur"))):
    extrait = "Preuve source " + ident
    return ObservationRelation(
        ident, "domaine-" + ident, "PRED-" + ident, definition,
        ("agent", "patient"), types, "positive", contexte,
        "PREUVE-" + ident, extrait, "doc:" + ident,
        hashlib.sha256(extrait.encode("utf-8")).hexdigest(),
    )


def jugement(ident, a, b, decision, remplace=None):
    return JugementContrastif(
        ident, a, b, decision, "expert-01", "motif documenté",
        "registre-01", remplace,
    )


class TestsD5P16(unittest.TestCase):
    def setUp(self):
        self.a = obs("a", "le capteur mesure la pression")
        self.b = obs("b", "le détecteur évalue la pression",
                     types=(("agent", "detecteur"), ("patient", "grandeur")))
        self.c = obs("c", "la banque évalue une charge financière",
                     ("analyse crédit", "risque financier"),
                     (("agent", "organisation"), ("patient", "montant")))
        self.memoire = MemoireContrastive((
            jugement("J1", self.a, self.b, "EQUIVALENT"),
            jugement("J2", self.a, self.c, "DISTINCT"),
        ))

    def test_journalisation_et_rechargement_integral(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = JournalMemoireContrastive(Path(tmp) / "memoire.jsonl")
            journal.initialiser(self.memoire)
            rechargee = journal.charger()
            self.assertEqual(rechargee.empreinte, self.memoire.empreinte)
            self.assertEqual(len(rechargee.jugements), 2)
            self.assertEqual(len((Path(tmp) / "memoire.jsonl").read_text().splitlines()), 3)

    def test_ajout_append_only_et_chaine_verifiable(self):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = Path(tmp) / "memoire.jsonl"
            journal = JournalMemoireContrastive(chemin)
            journal.initialiser(MemoireContrastive())
            avant = journal.empreinte_journal
            nouveau = jugement("J1", self.a, self.b, "EQUIVALENT")
            rechargee = journal.ajouter_jugement(nouveau, avant)
            self.assertEqual(len(rechargee.jugements), 1)
            self.assertNotEqual(journal.empreinte_journal, avant)
            self.assertEqual(len(chemin.read_text().splitlines()), 2)

    def test_correction_est_persistante_sans_effacer_l_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = JournalMemoireContrastive(Path(tmp) / "memoire.jsonl")
            journal.initialiser(MemoireContrastive((jugement("J1", self.a, self.b, "EQUIVALENT"),)))
            journal.ajouter_jugement(jugement("J2", self.a, self.b, "DISTINCT", "J1"))
            relue = journal.charger()
            self.assertEqual(len(relue.jugements), 2)
            self.assertEqual(relue.jugements_actifs[0].identifiant, "J2")

    def test_journal_existant_ne_peut_pas_etre_ecrase(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = JournalMemoireContrastive(Path(tmp) / "memoire.jsonl")
            journal.initialiser()
            with self.assertRaises(ErreurJournal):
                journal.initialiser()

    def test_altération_du_payload_detectee(self):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = Path(tmp) / "memoire.jsonl"
            journal = JournalMemoireContrastive(chemin)
            journal.initialiser()
            contenu = chemin.read_text()
            chemin.write_text(contenu.replace('"seuil":0.62', '"seuil":0.63'))
            with self.assertRaises(ErreurJournal):
                journal.charger()

    def test_derniere_ligne_tronquee_refusee(self):
        with tempfile.TemporaryDirectory() as tmp:
            chemin = Path(tmp) / "memoire.jsonl"
            journal = JournalMemoireContrastive(chemin)
            journal.initialiser()
            with chemin.open("ab") as fichier:
                fichier.write(b'{"seq":')
            with self.assertRaises(ErreurJournal):
                journal.charger()

    def test_conflit_etat_perime_refuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = JournalMemoireContrastive(Path(tmp) / "memoire.jsonl")
            journal.initialiser()
            ancien = journal.empreinte_journal
            journal.ajouter_jugement(jugement("J1", self.a, self.b, "EQUIVALENT"))
            with self.assertRaises(ErreurJournal):
                journal.ajouter_jugement(
                    jugement("J2", self.a, self.c, "DISTINCT"), ancien
                )

    def test_paire_inverse_conserve_la_meme_decision(self):
        memoire = MemoireContrastive((jugement("J1", self.a, self.b, "EQUIVALENT"),))
        direct = classer_paire_symetrique(memoire, self.a, self.b)
        inverse = classer_paire_symetrique(memoire, self.b, self.a)
        self.assertEqual(direct.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(inverse.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(direct.decision_candidate, inverse.decision_candidate)

    def test_paire_deja_jugée_ignoree_meme_si_ordre_inverse(self):
        memoire = MemoireContrastive((jugement("J1", self.a, self.b, "EQUIVALENT"),))
        questions = selectionner_questions_humaines(
            memoire, (PaireCandidate("déjà-vu", self.b, self.a),)
        )
        self.assertEqual(questions, ())

    def test_selection_priorise_un_cas_contradictoire(self):
        x = obs("x", self.a.definition_fr, self.a.contexte, self.a.types_par_role)
        y = obs("y", self.b.definition_fr, self.b.contexte, self.b.types_par_role)
        m = self.memoire
        candidats = (
            PaireCandidate("conflit", x, y),
            PaireCandidate("nouveau", obs("n1", "le moteur développe une chaleur"), 
                           obs("n2", "la banque facture une dette",
                               ("fiscalité", "finance"), 
                               (("agent", "organisation"), ("patient", "montant")))),
        )
        questions = selectionner_questions_humaines(m, candidats, limite=2)
        self.assertGreaterEqual(len(questions), 1)
        self.assertEqual(questions[0].identifiant, "conflit")

    def test_memoire_vide_ne_propose_pas_de_fausses_questions(self):
        questions = selectionner_questions_humaines(
            MemoireContrastive(), (PaireCandidate("p", self.a, self.b),)
        )
        self.assertEqual(questions, ())

    def test_limite_invalide_refusee(self):
        with self.assertRaises(ValueError):
            selectionner_questions_humaines(self.memoire, (), limite=0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
