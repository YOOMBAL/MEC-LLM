# -*- coding: utf-8 -*-
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
import sys

_P71_DIR = Path(__file__).resolve().parent.parent / "d5_p71"
if str(_P71_DIR) not in sys.path:
    sys.path.insert(0, str(_P71_DIR))

from charger_corpus_externe import CorpusPartitionne, DocumentSource
from registre_provenance import (
    ErreurRegistreProvenance,
    construire_registre,
    ecrire_registre,
    lire_registre,
    verifier_registre,
)


def fixture_documents():
    base = [
        ("doc-a", "Le chat mange. Le chat dort.", "https://example.org/a"),
        ("doc-b", "Le chien court. Le chien dort.", "https://example.org/b"),
        ("doc-c", "La femme lit. La femme écrit.", "https://example.org/c"),
        ("doc-d", "Un homme marche. Un homme parle.", "https://example.org/d"),
    ]
    return [
        DocumentSource(
            document_id=identifiant,
            titre=f"Titre {identifiant}",
            createur="Auteur de test",
            source_url=url,
            licence="CC0-1.0 (fixture synthétique)",
            attribution="Fixture artificiel de test",
            droits_verifies=True,
            texte=texte,
        )
        for identifiant, texte, url in base
    ]


def fixture_partition():
    return CorpusPartitionne(
        train=(
            "Le chat mange.",
            "Le chat dort.",
            "Le chien court.",
            "Le chien dort.",
        ),
        test=(
            "La femme lit.",
            "La femme écrit.",
            "Un homme marche.",
            "Un homme parle.",
        ),
        documents_train=("doc-a", "doc-b"),
        documents_test=("doc-c", "doc-d"),
        empreinte_manifeste="a" * 64,
        graine="graine-fixture",
    )


class TestRegistreProvenance(unittest.TestCase):
    def test_construit_registre_et_conserve_provenance(self):
        registre = construire_registre(fixture_documents(), fixture_partition())
        premier = registre["documents"][0]
        self.assertEqual(premier["document_id"], "doc-a")
        self.assertEqual(premier["partition"], "TRAIN")
        self.assertEqual(premier["licence"], "CC0-1.0 (fixture synthétique)")
        self.assertEqual(premier["attribution"], "Fixture artificiel de test")
        self.assertTrue(premier["droits_verifies"])
        self.assertTrue(verifier_registre(registre))

    def test_aucun_texte_brut_dans_registre(self):
        registre = construire_registre(fixture_documents(), fixture_partition())
        self.assertIs(registre["texte_source_inclus"], False)
        self.assertNotIn("texte", registre)
        for document in registre["documents"]:
            self.assertNotIn("texte", document)
            self.assertIn("empreinte_texte_sha256", document)

    def test_registre_deterministe_independamment_ordre_entree(self):
        docs = fixture_documents()
        a = construire_registre(docs, fixture_partition())
        b = construire_registre(list(reversed(docs)), fixture_partition())
        self.assertEqual(a, b)

    def test_refuse_partition_incomplete(self):
        partition = replace(fixture_partition(), documents_test=("doc-c",))
        with self.assertRaises(ErreurRegistreProvenance):
            construire_registre(fixture_documents(), partition)

    def test_refuse_document_dans_deux_partitions(self):
        partition = replace(
            fixture_partition(),
            documents_test=("doc-b", "doc-c", "doc-d"),
        )
        with self.assertRaises(ErreurRegistreProvenance):
            construire_registre(fixture_documents(), partition)

    def test_refuse_document_id_inconnu(self):
        partition = replace(
            fixture_partition(),
            documents_test=("doc-c", "doc-d", "doc-inconnu"),
        )
        with self.assertRaises(ErreurRegistreProvenance):
            construire_registre(fixture_documents(), partition)

    def test_refuse_comptage_de_phrases_incoherent(self):
        partition = replace(fixture_partition(), train=("Une seule phrase.",))
        with self.assertRaises(ErreurRegistreProvenance):
            construire_registre(fixture_documents(), partition)

    def test_refuse_phrase_identique_entre_partitions(self):
        partition = replace(
            fixture_partition(),
            test=("Le chat mange.", "La femme écrit.", "Un homme marche.", "Un homme parle."),
        )
        with self.assertRaises(ErreurRegistreProvenance):
            construire_registre(fixture_documents(), partition)

    def test_refuse_droits_non_confirmes(self):
        docs = fixture_documents()
        docs[0] = replace(docs[0], droits_verifies=False)
        with self.assertRaises(ErreurRegistreProvenance):
            construire_registre(docs, fixture_partition())

    def test_refuse_empreinte_manifeste_invalide(self):
        partition = replace(fixture_partition(), empreinte_manifeste="pas-une-empreinte")
        with self.assertRaises(ErreurRegistreProvenance):
            construire_registre(fixture_documents(), partition)

    def test_detecte_alteration_metadonnees(self):
        registre = construire_registre(fixture_documents(), fixture_partition())
        registre["documents"][0]["licence"] = "licence modifiée"
        with self.assertRaises(ErreurRegistreProvenance):
            verifier_registre(registre)

    def test_ecriture_lecture_et_refus_ecrasement(self):
        registre = construire_registre(fixture_documents(), fixture_partition())
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "registre.json"
            ecrire_registre(registre, chemin)
            self.assertEqual(lire_registre(chemin), registre)
            with self.assertRaises(FileExistsError):
                ecrire_registre(registre, chemin)
            registre_remplace = construire_registre(
                [replace(d, titre=d.titre + " révisé") for d in fixture_documents()],
                fixture_partition(),
            )
            ecrire_registre(registre_remplace, chemin, autoriser_remplacement=True)
            self.assertEqual(lire_registre(chemin), registre_remplace)

    def test_empreinte_texte_change_si_document_change(self):
        docs = fixture_documents()
        a = construire_registre(docs, fixture_partition())
        docs[0] = replace(docs[0], texte="Le chat mange. Le chat rêve.")
        b = construire_registre(docs, fixture_partition())
        hash_a = next(d["empreinte_texte_sha256"] for d in a["documents"] if d["document_id"] == "doc-a")
        hash_b = next(d["empreinte_texte_sha256"] for d in b["documents"] if d["document_id"] == "doc-a")
        self.assertNotEqual(hash_a, hash_b)


if __name__ == "__main__":
    unittest.main(verbosity=2)
