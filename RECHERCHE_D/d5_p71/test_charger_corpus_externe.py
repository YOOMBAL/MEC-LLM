# -*- coding: utf-8 -*-
import json
import tempfile
import unittest
from pathlib import Path

from charger_corpus_externe import (
    ErreurCorpusExterne,
    charger_et_partitionner,
    lire_manifeste_jsonl,
    partitionner_documents,
)


def documents_demo():
    return [
        {"document_id":"doc-a","titre":"Document démonstration A","createur":"Équipe de test","source_url":"https://example.org/a","licence":"CC0-1.0 (déclarée pour le fixture synthétique)","attribution":"Fixture artificiel de test","droits_verifies":True,"texte":"Le chat mange ici. Le chat dort dehors."},
        {"document_id":"doc-b","titre":"Document démonstration B","createur":"Équipe de test","source_url":"https://example.org/b","licence":"CC0-1.0 (déclarée pour le fixture synthétique)","attribution":"Fixture artificiel de test","droits_verifies":True,"texte":"Le chien mange dehors. Le chien dort ici."},
        {"document_id":"doc-c","titre":"Document démonstration C","createur":"Équipe de test","source_url":"https://example.org/c","licence":"CC0-1.0 (déclarée pour le fixture synthétique)","attribution":"Fixture artificiel de test","droits_verifies":True,"texte":"La femme marche rapidement. La femme travaille dehors."},
        {"document_id":"doc-d","titre":"Document démonstration D","createur":"Équipe de test","source_url":"https://example.org/d","licence":"CC0-1.0 (déclarée pour le fixture synthétique)","attribution":"Fixture artificiel de test","droits_verifies":True,"texte":"Un homme travaille lentement. Un homme marche ici."},
    ]


class TestCorpusExterne(unittest.TestCase):
    def _ecrire(self, objets):
        temp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".jsonl", delete=False)
        with temp:
            for obj in objets:
                temp.write(json.dumps(obj, ensure_ascii=False) + "\n")
        self.addCleanup(lambda: Path(temp.name).unlink(missing_ok=True))
        return temp.name

    def test_charge_et_separe_par_document(self):
        resultat = charger_et_partitionner(self._ecrire(documents_demo()))
        self.assertEqual(len(resultat.documents_train), 2)
        self.assertEqual(len(resultat.documents_test), 2)
        self.assertFalse(set(resultat.documents_train) & set(resultat.documents_test))
        self.assertGreaterEqual(len(resultat.train), 2)
        self.assertGreaterEqual(len(resultat.test), 2)

    def test_partition_reproductible(self):
        chemin = self._ecrire(documents_demo())
        a = charger_et_partitionner(chemin, graine="fixe")
        b = charger_et_partitionner(chemin, graine="fixe")
        self.assertEqual(a.documents_train, b.documents_train)
        self.assertEqual(a.documents_test, b.documents_test)
        self.assertEqual(a.empreinte_manifeste, b.empreinte_manifeste)

    def test_graine_differente_peut_changer_partition(self):
        docs, empreinte = lire_manifeste_jsonl(self._ecrire(documents_demo()))
        a = partitionner_documents(docs, empreinte, graine="alpha")
        b = partitionner_documents(docs, empreinte, graine="beta")
        self.assertNotEqual(a.documents_test, b.documents_test)

    def test_document_id_duplique_refuse(self):
        objets = documents_demo()
        objets[1]["document_id"] = objets[0]["document_id"]
        with self.assertRaises(ErreurCorpusExterne):
            charger_et_partitionner(self._ecrire(objets))

    def test_droits_non_confirmes_refuses(self):
        objets = documents_demo()
        objets[0]["droits_verifies"] = False
        with self.assertRaises(ErreurCorpusExterne):
            charger_et_partitionner(self._ecrire(objets))

    def test_url_invalide_refusee(self):
        objets = documents_demo()
        objets[0]["source_url"] = "fichier-local-sans-source"
        with self.assertRaises(ErreurCorpusExterne):
            charger_et_partitionner(self._ecrire(objets))

    def test_licence_manquante_refusee(self):
        objets = documents_demo()
        del objets[0]["licence"]
        with self.assertRaises(ErreurCorpusExterne):
            charger_et_partitionner(self._ecrire(objets))

    def test_phrase_dupliquee_entre_documents_refusee(self):
        objets = documents_demo()
        objets[2]["texte"] = "Le chat mange ici. Une phrase différente."
        objets[3]["texte"] = "Le chat mange ici. Une autre phrase distincte."
        with self.assertRaises(ErreurCorpusExterne):
            charger_et_partitionner(self._ecrire(objets))

    def test_nombre_de_documents_insuffisant_refuse(self):
        with self.assertRaises(ErreurCorpusExterne):
            charger_et_partitionner(self._ecrire(documents_demo()[:3]))

    def test_manifeste_json_invalide_refuse(self):
        temp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".jsonl", delete=False)
        with temp:
            temp.write("{json invalide}\n")
        self.addCleanup(lambda: Path(temp.name).unlink(missing_ok=True))
        with self.assertRaises(ErreurCorpusExterne):
            charger_et_partitionner(temp.name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
