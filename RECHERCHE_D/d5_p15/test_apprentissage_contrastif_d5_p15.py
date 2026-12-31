# -*- coding: utf-8 -*-
import hashlib
import unittest

from apprentissage_contrastif_d5_p15 import (
    ErreurMemoire, JugementContrastif, MemoireContrastive,
    ObservationRelation, apprendre_et_proposer,
)


def obs(ident, domaine, predicat, definition, preuve=None, contexte=(),
        roles=("agent", "patient"), types=(("agent", "instrument"), ("patient", "grandeur")),
        polarite="positive"):
    extrait = preuve or ("Extrait vérifiable " + ident)
    return ObservationRelation(
        ident, domaine, predicat, definition, roles, types, polarite,
        tuple(contexte), "PREUVE-" + ident, extrait, "doc:" + ident,
        hashlib.sha256(extrait.encode("utf-8")).hexdigest(),
    )


def jugement(ident, gauche, droite, decision, remplace=None):
    return JugementContrastif(
        ident, gauche, droite, decision, "relecteur-humain",
        "Décision contrastive motivée", "registre-validation-01", remplace,
    )


class TestsD5P15(unittest.TestCase):
    def setUp(self):
        self.a = obs("a", "mesure", "MESURER", "le capteur mesure la pression",
                     contexte=("instrument de mesure", "grandeur physique"))
        self.b = obs("b", "contrôle", "EVALUER", "le détecteur évalue la pression",
                     contexte=("instrument de mesure", "grandeur physique"),
                     types=(("agent", "detecteur"), ("patient", "grandeur")))
        self.memoire = MemoireContrastive((jugement("J1", self.a, self.b, "EQUIVALENT"),))

    def test_apprentissage_supervise_propose_sans_valider(self):
        r = apprendre_et_proposer(self.memoire, self.a, self.b)
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.decision_candidate, "EQUIVALENT")
        self.assertIn("sortie_non_validante", r.raisons)

    def test_memorise_un_contre_exemple(self):
        c = obs("c", "finance", "EVALUER", "la banque évalue la charge financière",
                contexte=("analyse de crédit", "risque financier"),
                types=(("agent", "organisation"), ("patient", "montant")))
        distinct = jugement("J2", self.a, c, "DISTINCT")
        m = self.memoire.ajouter_jugement(distinct)
        r = apprendre_et_proposer(m, self.a, c)
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.decision_candidate, "DISTINCT")

    def test_abstient_sur_un_cas_inconnu(self):
        x = obs("x", "botanique", "CROITRE", "la plante développe une racine",
                contexte=("sol", "végétal"),
                types=(("agent", "plante"), ("patient", "organe")))
        y = obs("y", "fiscalite", "IMPOSER", "le fisc applique un impôt",
                contexte=("taxe", "administration"),
                types=(("agent", "administration"), ("patient", "montant")))
        r = apprendre_et_proposer(self.memoire, x, y)
        self.assertEqual(r.statut, "INDETERMINE")

    def test_generalise_a_un_lexique_nouveau_par_contexte_et_types(self):
        # Le vocabulaire et les prédicats sont différents des exemples appris.
        x = obs("x-nouveau", "thermique", "INDIQUER", "thermometre indique temperature",
                contexte=("instrument de mesure", "grandeur physique"))
        y = obs("y-nouveau", "climat", "RELEVER", "appareil releve chaleur",
                contexte=("instrument de mesure", "grandeur physique"),
                types=(("agent", "detecteur"), ("patient", "grandeur")))
        m = MemoireContrastive(self.memoire.jugements, seuil=0.50)
        r = apprendre_et_proposer(m, x, y)
        self.assertEqual(r.statut, "CANDIDAT_A_VERIFIER")
        self.assertEqual(r.decision_candidate, "EQUIVALENT")
        self.assertIn("generalisation_par_exemples_supervises", r.raisons)

    def test_exemples_positif_et_negatif_equivalents_en_score_declenchent_ambiguite(self):
        c = obs("c-clone", "autre-domaine", "PREDICAT-C",
                self.a.definition_fr, contexte=self.a.contexte)
        d = obs("d-clone", "autre-domaine", "PREDICAT-D",
                self.b.definition_fr, contexte=self.b.contexte, types=self.b.types_par_role)
        m = MemoireContrastive((
            jugement("J1", self.a, self.b, "EQUIVALENT"),
            jugement("J2", c, d, "DISTINCT"),
        ))
        x = obs("x-clone", "inconnu", "PREDICAT-X",
                self.a.definition_fr, contexte=self.a.contexte)
        y = obs("y-clone", "inconnu", "PREDICAT-Y",
                self.b.definition_fr, contexte=self.b.contexte, types=self.b.types_par_role)
        r = apprendre_et_proposer(m, x, y)
        self.assertEqual(r.statut, "AMBIGUE")
        self.assertIn("exemples_positifs_et_negatifs_concurrents", r.raisons)

    def test_roles_incompatibles_refuses(self):
        mauvais = obs("bad", "mesure", "MESURER", "le capteur mesure la pression",
                      roles=("instrument", "patient"),
                      types=(("instrument", "instrument"), ("patient", "grandeur")))
        self.assertEqual(apprendre_et_proposer(self.memoire, self.a, mauvais).statut, "REFUS")

    def test_polarites_contradictoires_refusees(self):
        negatif = obs("neg", "mesure", "MESURER", "le capteur ne mesure pas la pression",
                      polarite="negative")
        self.assertEqual(apprendre_et_proposer(self.memoire, self.a, negatif).statut, "REFUS")

    def test_correction_append_only_et_tracee(self):
        correction = jugement("J2", self.a, self.b, "DISTINCT", remplace="J1")
        corrigee = self.memoire.ajouter_jugement(correction)
        self.assertEqual(len(self.memoire.jugements), 1)
        self.assertEqual(len(corrigee.jugements), 2)
        self.assertEqual(tuple(j.identifiant for j in corrigee.jugements_actifs), ("J2",))
        self.assertNotEqual(self.memoire.empreinte, corrigee.empreinte)
        r = apprendre_et_proposer(corrigee, self.a, self.b)
        self.assertEqual(r.decision_candidate, "DISTINCT")

    def test_contradiction_sans_correction_est_interdite(self):
        with self.assertRaises(ErreurMemoire):
            self.memoire.ajouter_jugement(jugement("J2", self.a, self.b, "DISTINCT"))

    def test_correction_sur_une_autre_paire_interdite(self):
        c = obs("c", "finance", "EVALUER", "la banque évalue une dette")
        with self.assertRaises(ErreurMemoire):
            self.memoire.ajouter_jugement(jugement("J2", self.a, c, "DISTINCT", remplace="J1"))

    def test_preuve_alteree_rejetee(self):
        extrait = "preuve falsifiée"
        with self.assertRaises(ErreurMemoire):
            ObservationRelation("z", "d", "P", "définition", ("agent",),
                (("agent", "objet"),), "positive", (), "PZ", extrait, "doc:z", "0" * 64)

    def test_observation_identique_ne_peut_pas_changer_silencieusement(self):
        changed = obs("a", "mesure", "MESURER", "autre définition")
        with self.assertRaises(ErreurMemoire):
            self.memoire.ajouter_jugement(jugement("J2", changed, self.b, "EQUIVALENT"))

    def test_jugement_sans_decideur_refuse(self):
        with self.assertRaises(ErreurMemoire):
            JugementContrastif("JX", self.a, self.b, "EQUIVALENT", "",
                 "motif", "ref")

    def test_memoire_vide_s_abstient(self):
        self.assertEqual(apprendre_et_proposer(MemoireContrastive(), self.a, self.b).statut,
                         "INDETERMINE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
