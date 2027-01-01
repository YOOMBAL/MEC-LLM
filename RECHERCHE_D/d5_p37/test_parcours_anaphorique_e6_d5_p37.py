# -*- coding: utf-8 -*-
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
for dossier in (
    "ESPACE_EXP_E", "C12_EXPERIMENTAL", "d5_p15", "d5_p16", "d5_p17",
    "d5_p18", "d5_p19", "d5_p22", "d5_p35", "d5_p36", "d5_p37", "d5_p38", "d5_p40", "d5_p42", "d5_p43", "d5_p45", "d5_p46", "d5_p47", "d5_p48", "d5_p49", "d5_p50", "d5_p51", "d5_p52", "d5_p53", "d5_p54", "d5_p55",
):
    chemin = ROOT / "RECHERCHE_D" / dossier if dossier.startswith("d5_") else ROOT / dossier
    if str(chemin) not in sys.path:
        sys.path.insert(0, str(chemin))

from memoire_connaissances_e1 import MemoireConnaissances
from relations_typees_e2 import MemoireRelations
from decisions_e6 import RegistreDecisions
from memoire_longue_e7 import MemoireLongue
from integration_cognitive_c12 import MoteurCognitif
from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from resolution_pronom_compose_p40 import EntreeParticipePasseP40
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from passe_compose_pronom_indirect_p47 import EntreeParticipeDativeP47
from accords_cod_pluriel_double_clitique_p52 import EntreeAccordDoubleP52
from complement_datif_nominal_p54 import ResultatDativeExpliciteP54
from accords_cod_pluriel_double_clitique_p52 import (
    EntreeAccordDoubleP52, compiler_lexiques_accord_double_p52,
)
from double_clitique_cod_coi_p48 import ResultatDoublePronomP48
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, MentionAntecedentP35
from parcours_anaphorique_e6_d5_p37 import (
    ErreurParcoursAnaphoriqueP37, RequeteParcoursP37,
    lancer_parcours_anaphorique_vers_e6,
)


def mention(texte, surface, ident, type_, genre, nombre, preuve, localisateur):
    debut = texte.index(surface)
    return MentionAntecedentP35(
        ident, type_, genre, nombre, surface, debut, debut + len(surface),
        preuve, localisateur,
    )


def lexiques():
    entites = {
        "capteur": EntreeEntiteP22("CAPTEUR-01", "instrument", "masculin", "singulier"),
        "détecteur": EntreeEntiteP22("DETECTEUR-01", "instrument", "masculin", "singulier"),
        "pression": EntreeEntiteP22("PRESSION-01", "grandeur", "feminin", "singulier"),
        "niveau": EntreeEntiteP22("NIVEAU-01", "grandeur", "masculin", "singulier"),
        "température": EntreeEntiteP22("TEMPERATURE-01", "grandeur", "feminin", "singulier"),
        "débit": EntreeEntiteP22("DEBIT-01", "grandeur", "masculin", "singulier"),
        "technicien": EntreeEntiteP22("TECH-01", "personne", "masculin", "singulier"),
        "techniciens": EntreeEntiteP22("TECHS-01", "personne", "masculin", "pluriel"),
        "client": EntreeEntiteP22("CLIENT-01", "personne", "masculin", "singulier"),
        "opérateurs": EntreeEntiteP22("OPERATEURS-01", "personne", "masculin", "pluriel"),
        "formateur": EntreeEntiteP22("FORM-01", "personne", "masculin", "singulier"),
        "document": EntreeEntiteP22("DOC-01", "objet", "masculin", "singulier"),
        "dossier": EntreeEntiteP22("DOS-01", "objet", "masculin", "singulier"),
        "cliente": EntreeEntiteP22("CLI-01", "personne", "feminin", "singulier"),
        "conductrice": EntreeEntiteP22("COND-01", "personne", "feminin", "singulier"),
    }
    verbes = (
        EntreeVerbeP22(("mesure",), "mesurer", "MESURER"),
        EntreeVerbeP22(("contrôle",), "contrôler", "CONTROLER"),
        EntreeVerbeP22(("analyse",), "analyser", "ANALYSER"),
        EntreeVerbeP22(("évalue",), "évaluer", "EVALUER"),
        EntreeVerbeP22(("mesurait",), "mesurer", "MESURER", temps_grammatical="imparfait"),
        EntreeVerbeP22(("contrôlait",), "contrôler", "CONTROLER", temps_grammatical="imparfait"),
        EntreeVerbeP22(("mesurera",), "mesurer", "MESURER", temps_grammatical="futur_simple"),
        EntreeVerbeP22(("contrôlera",), "contrôler", "CONTROLER", temps_grammatical="futur_simple"),
    )
    return entites, verbes


def request(**kwargs):
    ctx_s = "La pression est stable."
    ctx_t = "Le niveau reste normal."
    d = dict(
        situation_id="P37-S1",
        phrase_source="Le capteur la mesure.",
        phrase_cible="Le détecteur le contrôle.",
        contexte_source=ContexteAnaphoriqueP35(
            ctx_s, (mention(ctx_s, "pression", "PRESSION-01", "grandeur",
                            "feminin", "singulier", "DOC-ANT-S", "doc:source:1"),)
        ),
        contexte_cible=ContexteAnaphoriqueP35(
            ctx_t, (mention(ctx_t, "niveau", "NIVEAU-01", "grandeur",
                            "masculin", "singulier", "DOC-ANT-T", "doc:cible:1"),)
        ),
        domaine_source="mesure",
        domaine_cible="contrôle",
        observation_source_id="P37-OBS-S",
        observation_cible_id="P37-OBS-T",
        preuve_source_id="DOC-P37-S",
        preuve_cible_id="DOC-P37-T",
        localisateur_source="doc:phrase:source",
        localisateur_cible="doc:phrase:cible",
        justification_ancrage="Les deux fragments sont construits à partir de relations pronominales résolues et d'antécédents sourcés.",
        contexte_observation_source=("contexte mesure",),
        contexte_observation_cible=("contexte contrôle",),
    )
    d.update(kwargs)
    return RequeteParcoursP37(**d)


def environment():
    e1 = MemoireConnaissances()
    e2 = MemoireRelations(e1)
    e6 = RegistreDecisions(e1)
    e7 = MemoireLongue(e1, relations=e2, decisions=e6)
    c12 = MoteurCognitif(e1, e2, decisions=e6, memoire_longue=e7)
    return e1, e2, e6, e7, c12


class TestsD5P37(unittest.TestCase):
    def test_deux_pronoms_creent_une_proposition_e6_humaine(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, request(), entities, verbs
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE")
        self.assertEqual(r.observation_source.observation.predicat, "MESURER")
        self.assertEqual(r.observation_cible.observation.predicat, "CONTROLER")
        self.assertIn("antecedent_preuve_id:DOC-ANT-S",
                      r.observation_source.observation.contexte)
        self.assertIn("antecedent_preuve_id:DOC-ANT-T",
                      r.observation_cible.observation.contexte)
        self.assertEqual(r.ancrage_p19.statut_ancrage, "OK")
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_antecedent_source_absent_bloque_e6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        req = request(contexte_source=ContexteAnaphoriqueP35(
            "La pression est stable.", ()
        ))
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs
        )
        self.assertEqual(r.statut, "INDETERMINE")
        self.assertIsNone(r.proposition_e6_id)
        self.assertEqual(e6.nb(), 0)
        self.assertEqual(e1.nb(), 0)

    def test_antecedent_cible_ambigu_bloque_e6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        ctx = "Le niveau est normal. Le débit reste stable."
        m1 = mention(ctx, "niveau", "NIVEAU-01", "grandeur",
                     "masculin", "singulier", "DOC-1", "doc:1")
        m2 = mention(ctx, "débit", "DEBIT-01", "grandeur",
                     "masculin", "singulier", "DOC-2", "doc:2")
        req = request(contexte_cible=ContexteAnaphoriqueP35(ctx, (m1, m2)))
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs
        )
        self.assertEqual(r.statut, "AMBIGU")
        self.assertEqual(e6.nb(), 0)

    def test_identites_de_domaines_identiques_refusees(self):
        with self.assertRaises(ErreurParcoursAnaphoriqueP37):
            request(domaine_cible="mesure")

    def test_memoires_non_partagees_refusees(self):
        e1, e2, e6, e7, c12 = environment()
        autre1 = MemoireConnaissances()
        autre2 = MemoireRelations(autre1)
        autre6 = RegistreDecisions(autre1)
        autre7 = MemoireLongue(autre1, relations=autre2, decisions=autre6)
        autre_c12 = MoteurCognitif(
            autre1, autre2, decisions=autre6, memoire_longue=autre7
        )
        entities, verbs = lexiques()
        with self.assertRaises(ErreurParcoursAnaphoriqueP37):
            lancer_parcours_anaphorique_vers_e6(
                e1, e6, e7, autre_c12, request(), entities, verbs
            )

    def test_parcours_repeté_reutilise_la_proposition_e6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        req = request()
        first = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs
        )
        second = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs
        )
        self.assertEqual(first.proposition_e6_id, second.proposition_e6_id)
        self.assertTrue(second.ancrage_p19.orchestration_p18.deja_proposee)
        self.assertEqual(e6.nb(), 1)

    def test_phrase_originale_avec_espaces_est_preservee(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        req = request(phrase_source="  Le capteur la mesure. ")
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE")
        self.assertEqual(
            r.observation_source.observation.extrait_preuve,
            "  Le capteur la mesure. ",
        )


    def test_deux_elisions_traversent_P17_C12_P19_vers_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        ctx_s = "La pression est stable."
        ctx_t = "Le niveau reste normal."
        req = request(
            phrase_source="Le capteur l'analyse.",
            phrase_cible="Le détecteur l'évalue.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "pression", "PRESSION-01", "grandeur",
                                "feminin", "singulier", "DOC-ANT-EL-S", "doc:elision:source"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "niveau", "NIVEAU-01", "grandeur",
                                "masculin", "singulier", "DOC-ANT-EL-T", "doc:elision:cible"),)
            ),
            domaine_source="analyse",
            domaine_cible="evaluation",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE")
        self.assertEqual(r.observation_source.observation.predicat, "ANALYSER")
        self.assertEqual(r.observation_cible.observation.predicat, "EVALUER")
        self.assertEqual(r.observation_source.observation.extrait_preuve, "Le capteur l'analyse.")
        self.assertEqual(r.observation_cible.observation.extrait_preuve, "Le détecteur l'évalue.")
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_elision_avec_deux_antecedents_singuliers_bloque_avant_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        ctx_s = "La pression est stable. La température augmente."
        m1 = mention(ctx_s, "pression", "PRESSION-01", "grandeur",
                     "feminin", "singulier", "DOC-EL-1", "doc:el:1")
        m2 = mention(ctx_s, "température", "TEMPERATURE-01", "grandeur",
                     "feminin", "singulier", "DOC-EL-2", "doc:el:2")
        req = request(
            phrase_source="Le capteur l'analyse.",
            contexte_source=ContexteAnaphoriqueP35(ctx_s, (m1, m2)),
            phrase_cible="Le détecteur le contrôle.",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs
        )
        self.assertEqual(r.statut, "AMBIGU")
        self.assertIsNone(r.proposition_e6_id)
        self.assertEqual(e6.nb(), 0)
        self.assertEqual(e1.nb(), 0)


    def test_deux_phrases_passe_compose_atteignent_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        participes = (
            EntreeParticipePasseP40(
                "mesurée", "mesurer", "MESURER", "mesure", "feminin", "singulier"
            ),
            EntreeParticipePasseP40(
                "contrôlé", "contrôler", "CONTROLER", "contrôle", "masculin", "singulier"
            ),
        )
        ctx_s = "La pression est stable."
        ctx_t = "Le niveau reste normal."
        req = request(
            phrase_source="Le capteur l'a mesurée.",
            phrase_cible="Le détecteur l'a contrôlé.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "pression", "PRESSION-01", "grandeur",
                                "feminin", "singulier", "DOC-PC-S", "doc:pc:source"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "niveau", "NIVEAU-01", "grandeur",
                                "masculin", "singulier", "DOC-PC-T", "doc:pc:cible"),)
            ),
            domaine_source="mesure_composee",
            domaine_cible="controle_compose",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_participes_passe_compose=participes,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE")
        self.assertEqual(r.observation_source.observation.predicat, "MESURER")
        self.assertEqual(r.observation_cible.observation.predicat, "CONTROLER")
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_cible.observation.contexte)
        self.assertEqual(
            r.observation_source.observation.extrait_preuve,
            "Le capteur l'a mesurée.",
        )
        self.assertEqual(
            r.observation_cible.observation.extrait_preuve,
            "Le détecteur l'a contrôlé.",
        )
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_mauvais_accord_passe_compose_bloque_avant_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        participes = (
            EntreeParticipePasseP40(
                "mesuré", "mesurer", "MESURER", "mesure", "masculin", "singulier"
            ),
            EntreeParticipePasseP40(
                "contrôlé", "contrôler", "CONTROLER", "contrôle", "masculin", "singulier"
            ),
        )
        ctx_s = "La pression est stable."
        ctx_t = "Le niveau reste normal."
        req = request(
            phrase_source="Le capteur l'a mesuré.",
            phrase_cible="Le détecteur l'a contrôlé.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "pression", "PRESSION-01", "grandeur",
                                "feminin", "singulier", "DOC-PC-BAD", "doc:pc:bad"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "niveau", "NIVEAU-01", "grandeur",
                                "masculin", "singulier", "DOC-PC-GOOD", "doc:pc:good"),)
            ),
            domaine_source="mesure_composee",
            domaine_cible="controle_compose",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_participes_passe_compose=participes,
        )
        self.assertEqual(r.statut, "REFUS")
        self.assertIsNone(r.proposition_e6_id)
        self.assertEqual(e6.nb(), 0)
        self.assertEqual(e1.nb(), 0)



    def test_deux_phrases_negatives_passe_compose_atteignent_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        participes = (
            EntreeParticipePasseP40(
                "mesurée", "mesurer", "MESURER", "mesure", "feminin", "singulier"
            ),
            EntreeParticipePasseP40(
                "contrôlé", "contrôler", "CONTROLER", "contrôle", "masculin", "singulier"
            ),
        )
        ctx_s = "La pression est stable."
        ctx_t = "Le niveau reste normal."
        req = request(
            phrase_source="Le capteur ne l'a pas mesurée.",
            phrase_cible="Le détecteur ne l'a pas contrôlé.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "pression", "PRESSION-01", "grandeur",
                                "feminin", "singulier", "DOC-NEG-S", "doc:neg:source"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "niveau", "NIVEAU-01", "grandeur",
                                "masculin", "singulier", "DOC-NEG-T", "doc:neg:cible"),)
            ),
            domaine_source="mesure_negative",
            domaine_cible="controle_negatif",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_participes_passe_compose=participes,
        )
        self.assertEqual(
            r.statut, "PROPOSITION_E6_CREEE",
            msg=(
                f"source={r.resolution_source.raisons}; "
                f"cible={r.resolution_cible.raisons}; "
                f"source_obs={getattr(r.observation_source, 'raisons', None)}; "
                f"cible_obs={getattr(r.observation_cible, 'raisons', None)}"
            ),
        )
        self.assertEqual(r.observation_source.observation.polarite, "negative")
        self.assertEqual(r.observation_cible.observation.polarite, "negative")
        proprietes = [p["contenu"] for p in r.situation_c12.proprietes]
        self.assertIn("polarite_source=negative", proprietes)
        self.assertIn("polarite_cible=negative", proprietes)
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_cible.observation.contexte)
        self.assertEqual(
            r.observation_source.observation.extrait_preuve,
            "Le capteur ne l'a pas mesurée.",
        )
        self.assertEqual(
            r.observation_cible.observation.extrait_preuve,
            "Le détecteur ne l'a pas contrôlé.",
        )
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)



    def test_complements_datifs_contractes_au_aux_traversent_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        entities.update({
            "client": EntreeEntiteP22("CLIENT-01", "personne", "masculin", "singulier"),
            "documents": EntreeEntiteP22("DOCS-01", "objet", "masculin", "pluriel"),
        })
        verbs = verbs + (
            EntreeVerbeP22(("donne",), "donner", "DONNER", accord_sujet_nombre="singulier"),
            EntreeVerbeP22(("donnent",), "donner", "DONNER", accord_sujet_nombre="pluriel"),
        )
        verbes_datifs = (
            EntreeVerbeDativeP45(("donne",), "donner", "DONNER", "present", "singulier"),
            EntreeVerbeDativeP45(("donnent",), "donner", "DONNER", "present", "pluriel"),
        )
        phrase_s = "Le technicien donne le document au client."
        phrase_t = "Les techniciens donnent les documents aux opérateurs."
        req = request(
            phrase_source=phrase_s,
            phrase_cible=phrase_t,
            contexte_source=ContexteAnaphoriqueP35(phrase_s, ()),
            contexte_cible=ContexteAnaphoriqueP35(phrase_t, ()),
            domaine_source="distribution_au",
            domaine_cible="distribution_aux",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_verbes_datifs_p45=verbes_datifs,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_source.proposition.arguments),
            ("TECH-01", "DOC-01", "CLIENT-01"),
        )
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_cible.proposition.arguments),
            ("TECHS-01", "DOCS-01", "OPERATEURS-01"),
        )
        self.assertEqual(r.resolution_source.proposition.arguments[2].surface, "au client")
        self.assertEqual(r.resolution_cible.proposition.arguments[2].surface, "aux opérateurs")
        self.assertEqual(r.observation_source.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_source.observation.extrait_preuve, phrase_s)
        self.assertEqual(r.observation_cible.observation.extrait_preuve, phrase_t)
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_complements_a_nominal_trois_roles_traversent_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        verbs = verbs + (
            EntreeVerbeP22(("donne",), "donner", "DONNER", accord_sujet_nombre="singulier"),
        )
        verbes_datifs = (
            EntreeVerbeDativeP45(("donne",), "donner", "DONNER", "present", "singulier"),
        )
        phrase_s = "Le technicien donne le document à la cliente."
        phrase_t = "Le formateur donne le dossier à la conductrice."
        req = request(
            phrase_source=phrase_s,
            phrase_cible=phrase_t,
            contexte_source=ContexteAnaphoriqueP35(phrase_s, ()),
            contexte_cible=ContexteAnaphoriqueP35(phrase_t, ()),
            domaine_source="distribution_documents",
            domaine_cible="transmission_dossiers",
            justification_ancrage=(
                "Les groupes agent, patient et destinataire sont présents et "
                "résolus par les lexiques explicites de chaque phrase."
            ),
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_verbes_datifs_p45=verbes_datifs,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertIsInstance(r.resolution_source, ResultatDativeExpliciteP54)
        self.assertIsInstance(r.resolution_cible, ResultatDativeExpliciteP54)
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_source.proposition.arguments),
            ("TECH-01", "DOC-01", "CLI-01"),
        )
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_cible.proposition.arguments),
            ("FORM-01", "DOS-01", "COND-01"),
        )
        self.assertEqual(r.observation_source.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(
            r.observation_source.observation.extrait_preuve, phrase_s
        )
        self.assertEqual(
            r.observation_cible.observation.extrait_preuve, phrase_t
        )
        self.assertEqual(r.ancrage_p19.statut_ancrage, "OK")
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_double_clitique_COD_pluriel_deux_genres_deux_nombres_sujet_traverse_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        entities.update({
            "techniciens": EntreeEntiteP22("TECHS-01", "personne", "masculin", "pluriel"),
            "documents": EntreeEntiteP22("DOCS-01", "objet", "masculin", "pluriel"),
            "lettres": EntreeEntiteP22("LETS-01", "objet", "feminin", "pluriel"),
            "clients": EntreeEntiteP22("CLIENTS-01", "personne", "masculin", "pluriel"),
        })
        verbs = verbs + (EntreeVerbeP22(("donne",), "donner", "DONNER"),)
        verbes_datifs = (
            EntreeVerbeDativeP45(("donne",), "donner", "DONNER", "present", "singulier"),
            EntreeVerbeDativeP45(("donnent",), "donner", "DONNER", "present", "pluriel"),
        )
        declarations = (
            EntreeAccordDoubleP52(
                "donné", "donner", "DONNER", "masculin", "singulier",
                "donne", "donne", "donnent",
            ),
            EntreeAccordDoubleP52(
                "donnée", "donner", "DONNER", "feminin", "singulier",
                "donne", "donne", "donnent",
            ),
            EntreeAccordDoubleP52(
                "donnés", "donner", "DONNER", "masculin", "pluriel",
                "donne", "donne", "donnent",
            ),
            EntreeAccordDoubleP52(
                "données", "donner", "DONNER", "feminin", "pluriel",
                "donne", "donne", "donnent",
            ),
        )
        cod_supports = (EntreeVerbeP22(("donne",), "donner", "DONNER"),)
        lexiques_compiles = compiler_lexiques_accord_double_p52(
            declarations, cod_supports, verbes_datifs,
        )
        patient_source_text = "Les documents sont prêts."
        destinataire_source_text = "Les clients attendent."
        patient_cible_text = "Les lettres sont prêtes."
        destinataire_cible_text = "Les opérateurs attendent."
        contexte_patient_source = ContexteAnaphoriqueP35(
            patient_source_text, (
                mention(patient_source_text, "documents", "DOCS-01", "objet",
                        "masculin", "pluriel", "DOC-P52-PAT-S",
                        "doc:patient:plural:source"),
            )
        )
        contexte_destinataire_source = ContexteAnaphoriqueP35(
            destinataire_source_text, (
                mention(destinataire_source_text, "clients", "CLIENTS-01",
                        "personne", "masculin", "pluriel", "DOC-P52-REC-S",
                        "doc:recipient:plural:source"),
            )
        )
        contexte_patient_cible = ContexteAnaphoriqueP35(
            patient_cible_text, (
                mention(patient_cible_text, "lettres", "LETS-01", "objet",
                        "feminin", "pluriel", "DOC-P52-PAT-T",
                        "doc:patient:plural:target"),
            )
        )
        contexte_destinataire_cible = ContexteAnaphoriqueP35(
            destinataire_cible_text, (
                mention(destinataire_cible_text, "opérateurs", "OPERATEURS-01",
                        "personne", "masculin", "pluriel", "DOC-P52-REC-T",
                        "doc:recipient:plural:target"),
            )
        )
        req = request(
            phrase_source="Le technicien les leur a donnés.",
            phrase_cible="Les techniciens les leur ont données.",
            contexte_patient_source=contexte_patient_source,
            contexte_destinataire_source=contexte_destinataire_source,
            contexte_patient_cible=contexte_patient_cible,
            contexte_destinataire_cible=contexte_destinataire_cible,
            domaine_source="distribution_cod_masculin_pluriel",
            domaine_cible="transmission_cod_feminin_pluriel",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_participes_passe_compose=lexiques_compiles.participes_cod_p40,
            lexique_verbes_datifs_p45=verbes_datifs,
            lexique_participes_datifs_p47=lexiques_compiles.participes_datifs_p47,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_source.proposition.arguments),
            ("TECH-01", "DOCS-01", "CLIENTS-01"),
        )
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_cible.proposition.arguments),
            ("TECHS-01", "LETS-01", "OPERATEURS-01"),
        )
        self.assertEqual(r.observation_source.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_cible.observation.contexte)
        self.assertEqual(r.observation_source.observation.extrait_preuve,
                         "Le technicien les leur a donnés.")
        self.assertEqual(r.observation_cible.observation.extrait_preuve,
                         "Les techniciens les leur ont données.")
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_double_clitique_negatif_COD_pluriel_et_sujet_singulier_pluriel_traverse_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        entities.update({
            "documents": EntreeEntiteP22("DOCS-01", "objet", "masculin", "pluriel"),
            "lettres": EntreeEntiteP22("LETS-01", "objet", "feminin", "pluriel"),
            "clients": EntreeEntiteP22("CLIENTS-01", "personne", "masculin", "pluriel"),
        })
        verbs = verbs + (EntreeVerbeP22(("donne",), "donner", "DONNER"),)
        verbes_datifs = (
            EntreeVerbeDativeP45(("donne",), "donner", "DONNER", "present", "singulier"),
            EntreeVerbeDativeP45(("donnent",), "donner", "DONNER", "present", "pluriel"),
        )
        declarations = (
            EntreeAccordDoubleP52("donné", "donner", "DONNER", "masculin", "singulier",
                                  "donne", "donne", "donnent"),
            EntreeAccordDoubleP52("donnée", "donner", "DONNER", "feminin", "singulier",
                                  "donne", "donne", "donnent"),
            EntreeAccordDoubleP52("donnés", "donner", "DONNER", "masculin", "pluriel",
                                  "donne", "donne", "donnent"),
            EntreeAccordDoubleP52("données", "donner", "DONNER", "feminin", "pluriel",
                                  "donne", "donne", "donnent"),
        )
        patient_source_text = "Les documents sont prêts."
        destinataire_source_text = "Les clients attendent."
        patient_cible_text = "Les lettres sont prêtes."
        destinataire_cible_text = "Les opérateurs attendent."
        contexte_patient_source = ContexteAnaphoriqueP35(
            patient_source_text, (
                mention(patient_source_text, "documents", "DOCS-01", "objet",
                        "masculin", "pluriel", "DOC-P53-PAT-S",
                        "doc:patient:negative:plural:source"),
            )
        )
        contexte_destinataire_source = ContexteAnaphoriqueP35(
            destinataire_source_text, (
                mention(destinataire_source_text, "clients", "CLIENTS-01",
                        "personne", "masculin", "pluriel", "DOC-P53-REC-S",
                        "doc:recipient:negative:plural:source"),
            )
        )
        contexte_patient_cible = ContexteAnaphoriqueP35(
            patient_cible_text, (
                mention(patient_cible_text, "lettres", "LETS-01", "objet",
                        "feminin", "pluriel", "DOC-P53-PAT-T",
                        "doc:patient:negative:plural:target"),
            )
        )
        contexte_destinataire_cible = ContexteAnaphoriqueP35(
            destinataire_cible_text, (
                mention(destinataire_cible_text, "opérateurs", "OPERATEURS-01",
                        "personne", "masculin", "pluriel", "DOC-P53-REC-T",
                        "doc:recipient:negative:plural:target"),
            )
        )
        req = request(
            phrase_source="Les techniciens ne les leur ont jamais donnés.",
            phrase_cible="Le technicien ne les leur a plus données.",
            contexte_patient_source=contexte_patient_source,
            contexte_destinataire_source=contexte_destinataire_source,
            contexte_patient_cible=contexte_patient_cible,
            contexte_destinataire_cible=contexte_destinataire_cible,
            domaine_source="distribution_cod_masculin_pluriel_negatif",
            domaine_cible="transmission_cod_feminin_pluriel_negative",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_verbes_datifs_p45=verbes_datifs,
            declarations_accord_double_p52=declarations,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_source.proposition.arguments),
            ("TECHS-01", "DOCS-01", "CLIENTS-01"),
        )
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_cible.proposition.arguments),
            ("TECH-01", "LETS-01", "OPERATEURS-01"),
        )
        self.assertEqual(r.observation_source.observation.polarite, "negative")
        self.assertEqual(r.observation_cible.observation.polarite, "negative")
        self.assertEqual(r.observation_source.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_cible.observation.contexte)
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_double_clitique_negatif_passe_compose_trois_roles_traverse_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        entities.update({
            "formateur": EntreeEntiteP22("FORM-01", "personne", "masculin", "singulier"),
            "document": EntreeEntiteP22("DOC-01", "objet", "masculin", "singulier"),
            "cliente": EntreeEntiteP22("CLI-01", "personne", "feminin", "singulier"),
            "lettre": EntreeEntiteP22("LET-01", "objet", "feminin", "singulier"),
        })
        verbs = verbs + (EntreeVerbeP22(("donne",), "donner", "DONNER"),)
        participes_cod = (
            EntreeParticipePasseP40("donné", "donner", "DONNER", "donne", "masculin", "singulier"),
            EntreeParticipePasseP40("donnée", "donner", "DONNER", "donne", "feminin", "singulier"),
        )
        verbes_datifs = (
            EntreeVerbeDativeP45(("donne",), "donner", "DONNER", "present", "singulier"),
        )
        participes_datifs = (
            EntreeParticipeDativeP47("donné", "donner", "DONNER", "donne", "singulier"),
            EntreeParticipeDativeP47("donnée", "donner", "DONNER", "donne", "singulier"),
        )
        patient_source_text = "Le document est prêt."
        destinataire_source_text = "La cliente attend."
        patient_cible_text = "La lettre est prête."
        destinataire_cible_text = "Les opérateurs attendent."
        contexte_patient_source = ContexteAnaphoriqueP35(
            patient_source_text, (
                mention(patient_source_text, "document", "DOC-01", "objet",
                        "masculin", "singulier", "DOC-NEG-PC-PAT-S",
                        "doc:patient:negative:compound:source"),
            )
        )
        contexte_destinataire_source = ContexteAnaphoriqueP35(
            destinataire_source_text, (
                mention(destinataire_source_text, "cliente", "CLI-01", "personne",
                        "feminin", "singulier", "DOC-NEG-PC-REC-S",
                        "doc:recipient:negative:compound:source"),
            )
        )
        contexte_patient_cible = ContexteAnaphoriqueP35(
            patient_cible_text, (
                mention(patient_cible_text, "lettre", "LET-01", "objet",
                        "feminin", "singulier", "DOC-NEG-PC-PAT-T",
                        "doc:patient:negative:compound:target"),
            )
        )
        contexte_destinataire_cible = ContexteAnaphoriqueP35(
            destinataire_cible_text, (
                mention(destinataire_cible_text, "opérateurs", "OPERATEURS-01",
                        "personne", "masculin", "pluriel", "DOC-NEG-PC-REC-T",
                        "doc:recipient:negative:compound:target"),
            )
        )
        req = request(
            phrase_source="Le technicien ne le lui a jamais donné.",
            phrase_cible="Le formateur ne la leur a plus donnée.",
            contexte_patient_source=contexte_patient_source,
            contexte_destinataire_source=contexte_destinataire_source,
            contexte_patient_cible=contexte_patient_cible,
            contexte_destinataire_cible=contexte_destinataire_cible,
            domaine_source="distribution_composee_negative",
            domaine_cible="transmission_composee_negative",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_participes_passe_compose=participes_cod,
            lexique_verbes_datifs_p45=verbes_datifs,
            lexique_participes_datifs_p47=participes_datifs,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(r.observation_source.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_source.observation.polarite, "negative")
        self.assertEqual(r.observation_cible.observation.polarite, "negative")
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_cible.observation.contexte)
        self.assertEqual(r.observation_source.observation.extrait_preuve,
                         "Le technicien ne le lui a jamais donné.")
        self.assertEqual(r.observation_cible.observation.extrait_preuve,
                         "Le formateur ne la leur a plus donnée.")
        proprietes = [x["contenu"] for x in r.situation_c12.proprietes]
        self.assertIn("polarite_source=negative", proprietes)
        self.assertIn("polarite_cible=negative", proprietes)
        self.assertEqual(
            [len(x["predicat"][1]) for x in r.situation_c12.predicats_situes],
            [3, 3],
        )
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_double_clitique_passe_compose_COD_accord_COI_neutre_traverse_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        entities.update({
            "formateur": EntreeEntiteP22("FORM-01", "personne", "masculin", "singulier"),
            "document": EntreeEntiteP22("DOC-01", "objet", "masculin", "singulier"),
            "cliente": EntreeEntiteP22("CLI-01", "personne", "feminin", "singulier"),
            "lettre": EntreeEntiteP22("LET-01", "objet", "feminin", "singulier"),
        })
        verbs = verbs + (EntreeVerbeP22(("donne",), "donner", "DONNER"),)
        participes_cod = (
            EntreeParticipePasseP40("donné", "donner", "DONNER", "donne", "masculin", "singulier"),
            EntreeParticipePasseP40("donnée", "donner", "DONNER", "donne", "feminin", "singulier"),
        )
        verbes_datifs = (
            EntreeVerbeDativeP45(("donne",), "donner", "DONNER", "present", "singulier"),
        )
        participes_datifs = (
            EntreeParticipeDativeP47("donné", "donner", "DONNER", "donne", "singulier"),
            EntreeParticipeDativeP47("donnée", "donner", "DONNER", "donne", "singulier"),
        )
        patient_source_text = "Le document est prêt."
        destinataire_source_text = "La cliente attend."
        patient_cible_text = "La lettre est prête."
        destinataire_cible_text = "Les opérateurs attendent."
        contexte_patient_source = ContexteAnaphoriqueP35(
            patient_source_text, (
                mention(patient_source_text, "document", "DOC-01", "objet",
                        "masculin", "singulier", "DOC-PC-PAT-S", "doc:patient:compound:source"),
            )
        )
        contexte_destinataire_source = ContexteAnaphoriqueP35(
            destinataire_source_text, (
                mention(destinataire_source_text, "cliente", "CLI-01", "personne",
                        "feminin", "singulier", "DOC-PC-REC-S", "doc:recipient:compound:source"),
            )
        )
        contexte_patient_cible = ContexteAnaphoriqueP35(
            patient_cible_text, (
                mention(patient_cible_text, "lettre", "LET-01", "objet",
                        "feminin", "singulier", "DOC-PC-PAT-T", "doc:patient:compound:target"),
            )
        )
        contexte_destinataire_cible = ContexteAnaphoriqueP35(
            destinataire_cible_text, (
                mention(destinataire_cible_text, "opérateurs", "OPERATEURS-01",
                        "personne", "masculin", "pluriel", "DOC-PC-REC-T",
                        "doc:recipient:compound:target"),
            )
        )
        req = request(
            phrase_source="Le technicien le lui a donné.",
            phrase_cible="Le formateur la leur a donnée.",
            contexte_patient_source=contexte_patient_source,
            contexte_destinataire_source=contexte_destinataire_source,
            contexte_patient_cible=contexte_patient_cible,
            contexte_destinataire_cible=contexte_destinataire_cible,
            domaine_source="distribution_composee",
            domaine_cible="transmission_composee",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_participes_passe_compose=participes_cod,
            lexique_verbes_datifs_p45=verbes_datifs,
            lexique_participes_datifs_p47=participes_datifs,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(r.observation_source.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_cible.observation.contexte)
        self.assertEqual(r.observation_source.observation.extrait_preuve,
                         "Le technicien le lui a donné.")
        self.assertEqual(r.observation_cible.observation.extrait_preuve,
                         "Le formateur la leur a donnée.")
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_source.proposition.arguments),
            ("TECH-01", "DOC-01", "CLI-01"),
        )
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_cible.proposition.arguments),
            ("FORM-01", "LET-01", "OPERATEURS-01"),
        )
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_double_clitique_negatif_trois_roles_traverse_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        entities.update({
            "formateur": EntreeEntiteP22("FORM-01", "personne", "masculin", "singulier"),
            "document": EntreeEntiteP22("DOC-01", "objet", "masculin", "singulier"),
            "cliente": EntreeEntiteP22("CLI-01", "personne", "feminin", "singulier"),
            "lettre": EntreeEntiteP22("LET-01", "objet", "feminin", "singulier"),
        })
        verbs = verbs + (EntreeVerbeP22(("donne",), "donner", "DONNER"),)
        verbes_datifs = (
            EntreeVerbeDativeP45(("donne",), "donner", "DONNER", "present", "singulier"),
        )
        patient_source_text = "Le document est prêt."
        destinataire_source_text = "La cliente attend."
        patient_cible_text = "La lettre est prête."
        destinataire_cible_text = "Les opérateurs attendent."
        contexte_patient_source = ContexteAnaphoriqueP35(
            patient_source_text, (
                mention(patient_source_text, "document", "DOC-01", "objet",
                        "masculin", "singulier", "DOC-PAT-NEG-S", "doc:patient:negative:source"),
            )
        )
        contexte_destinataire_source = ContexteAnaphoriqueP35(
            destinataire_source_text, (
                mention(destinataire_source_text, "cliente", "CLI-01", "personne",
                        "feminin", "singulier", "DOC-REC-NEG-S", "doc:recipient:negative:source"),
            )
        )
        contexte_patient_cible = ContexteAnaphoriqueP35(
            patient_cible_text, (
                mention(patient_cible_text, "lettre", "LET-01", "objet",
                        "feminin", "singulier", "DOC-PAT-NEG-T", "doc:patient:negative:target"),
            )
        )
        contexte_destinataire_cible = ContexteAnaphoriqueP35(
            destinataire_cible_text, (
                mention(destinataire_cible_text, "opérateurs", "OPERATEURS-01",
                        "personne", "masculin", "pluriel", "DOC-REC-NEG-T",
                        "doc:recipient:negative:target"),
            )
        )
        req = request(
            phrase_source="Le technicien ne le lui donne jamais.",
            phrase_cible="Le formateur ne la leur donne plus.",
            contexte_patient_source=contexte_patient_source,
            contexte_destinataire_source=contexte_destinataire_source,
            contexte_patient_cible=contexte_patient_cible,
            contexte_destinataire_cible=contexte_destinataire_cible,
            domaine_source="distribution_documents_negative",
            domaine_cible="transmission_correspondance_negative",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_verbes_datifs_p45=verbes_datifs,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(r.observation_source.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles,
                         ("agent", "patient", "destinataire"))
        self.assertEqual(r.observation_source.observation.polarite, "negative")
        self.assertEqual(r.observation_cible.observation.polarite, "negative")
        self.assertEqual(
            r.observation_source.observation.extrait_preuve,
            "Le technicien ne le lui donne jamais.",
        )
        self.assertEqual(
            r.observation_cible.observation.extrait_preuve,
            "Le formateur ne la leur donne plus.",
        )
        proprietes = [x["contenu"] for x in r.situation_c12.proprietes]
        self.assertIn("polarite_source=negative", proprietes)
        self.assertIn("polarite_cible=negative", proprietes)
        self.assertEqual(
            [len(x["predicat"][1]) for x in r.situation_c12.predicats_situes],
            [3, 3],
        )
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_double_clitique_COD_COI_trois_roles_traverse_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        entities.update({
            "formateur": EntreeEntiteP22("FORM-01", "personne", "masculin", "singulier"),
            "document": EntreeEntiteP22("DOC-01", "objet", "masculin", "singulier"),
            "cliente": EntreeEntiteP22("CLI-01", "personne", "feminin", "singulier"),
            "lettre": EntreeEntiteP22("LET-01", "objet", "feminin", "singulier"),
        })
        verbs = verbs + (EntreeVerbeP22(("donne",), "donner", "DONNER"),)
        verbes_datifs = (
            EntreeVerbeDativeP45(("donne",), "donner", "DONNER", "present", "singulier"),
        )
        patient_source_text = "Le document est prêt."
        destinataire_source_text = "La cliente attend."
        patient_cible_text = "La lettre est prête."
        destinataire_cible_text = "Les opérateurs attendent."
        contexte_patient_source = ContexteAnaphoriqueP35(
            patient_source_text, (
                mention(patient_source_text, "document", "DOC-01", "objet",
                        "masculin", "singulier", "DOC-PAT-S", "doc:patient:source"),
            )
        )
        contexte_destinataire_source = ContexteAnaphoriqueP35(
            destinataire_source_text, (
                mention(destinataire_source_text, "cliente", "CLI-01", "personne",
                        "feminin", "singulier", "DOC-REC-S", "doc:recipient:source"),
            )
        )
        contexte_patient_cible = ContexteAnaphoriqueP35(
            patient_cible_text, (
                mention(patient_cible_text, "lettre", "LET-01", "objet",
                        "feminin", "singulier", "DOC-PAT-T", "doc:patient:target"),
            )
        )
        contexte_destinataire_cible = ContexteAnaphoriqueP35(
            destinataire_cible_text, (
                mention(destinataire_cible_text, "opérateurs", "OPERATEURS-01",
                        "personne", "masculin", "pluriel", "DOC-REC-T",
                        "doc:recipient:target"),
            )
        )
        req = request(
            phrase_source="Le technicien le lui donne.",
            phrase_cible="Le formateur la leur donne.",
            contexte_patient_source=contexte_patient_source,
            contexte_destinataire_source=contexte_destinataire_source,
            contexte_patient_cible=contexte_patient_cible,
            contexte_destinataire_cible=contexte_destinataire_cible,
            domaine_source="distribution_documents",
            domaine_cible="transmission_correspondance",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_verbes_datifs_p45=verbes_datifs,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertIsInstance(r.resolution_source, ResultatDoublePronomP48)
        self.assertIsInstance(r.resolution_cible, ResultatDoublePronomP48)
        self.assertEqual(
            tuple(a.role for a in r.resolution_source.proposition.arguments),
            ("agent", "patient", "destinataire"),
        )
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_source.proposition.arguments),
            ("TECH-01", "DOC-01", "CLI-01"),
        )
        self.assertEqual(
            tuple(a.identifiant for a in r.resolution_cible.proposition.arguments),
            ("FORM-01", "LET-01", "OPERATEURS-01"),
        )
        self.assertEqual(
            r.observation_source.observation.roles,
            ("agent", "patient", "destinataire"),
        )
        self.assertEqual(
            r.observation_cible.observation.roles,
            ("agent", "patient", "destinataire"),
        )
        self.assertEqual(
            [len(x["predicat"][1]) for x in r.situation_c12.predicats_situes],
            [3, 3],
        )
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_datifs_passe_compose_lui_a_et_leur_ont_atteignent_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        verbes_datifs = (
            EntreeVerbeDativeP45(("parle",), "parler", "PARLER", "present", "singulier"),
            EntreeVerbeDativeP45(("répondent",), "répondre", "REPONDRE", "present", "pluriel"),
        )
        participes = (
            EntreeParticipeDativeP47("parlé", "parler", "PARLER", "parle", "singulier"),
            EntreeParticipeDativeP47("répondu", "répondre", "REPONDRE", "répondent", "pluriel"),
        )
        ctx_s = "Le client arrive."
        ctx_t = "Les opérateurs attendent."
        req = request(
            phrase_source="Le technicien lui a parlé.",
            phrase_cible="Les techniciens leur ont répondu.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "client", "CLIENT-01", "personne",
                                "masculin", "singulier", "DOC-DAT-PC-S", "doc:dative:pc:source"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "opérateurs", "OPERATEURS-01", "personne",
                                "masculin", "pluriel", "DOC-DAT-PC-T", "doc:dative:pc:cible"),)
            ),
            domaine_source="communication_passe",
            domaine_cible="reponse_passe",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_verbes_datifs_p45=verbes_datifs,
            lexique_participes_datifs_p47=participes,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(r.observation_source.observation.roles, ("agent", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles, ("agent", "destinataire"))
        self.assertIn("temps_grammatical:passe_compose", r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:passe_compose", r.observation_cible.observation.contexte)
        self.assertEqual(r.observation_source.observation.extrait_preuve, "Le technicien lui a parlé.")
        self.assertEqual(r.observation_cible.observation.extrait_preuve, "Les techniciens leur ont répondu.")
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_datifs_negatifs_passe_compose_lui_leur_atteignent_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        verbes_datifs = (
            EntreeVerbeDativeP45(("parle",), "parler", "PARLER", "present", "singulier"),
            EntreeVerbeDativeP45(("répondent",), "répondre", "REPONDRE", "present", "pluriel"),
        )
        participes = (
            EntreeParticipeDativeP47("parlé", "parler", "PARLER", "parle", "singulier"),
            EntreeParticipeDativeP47("répondu", "répondre", "REPONDRE", "répondent", "pluriel"),
        )
        ctx_s = "Le client arrive."
        ctx_t = "Les opérateurs attendent."
        req = request(
            phrase_source="Le technicien ne lui a jamais parlé.",
            phrase_cible="Les techniciens ne leur ont plus répondu.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "client", "CLIENT-01", "personne",
                                "masculin", "singulier", "DOC-DAT-PC-NEG-S", "doc:dative:pc:negative:source"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "opérateurs", "OPERATEURS-01", "personne",
                                "masculin", "pluriel", "DOC-DAT-PC-NEG-T", "doc:dative:pc:negative:cible"),)
            ),
            domaine_source="communication_passe_negative",
            domaine_cible="reponse_passe_negative",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_verbes_datifs_p45=verbes_datifs,
            lexique_participes_datifs_p47=participes,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(r.observation_source.observation.roles, ("agent", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles, ("agent", "destinataire"))
        self.assertEqual(r.observation_source.observation.polarite, "negative")
        self.assertEqual(r.observation_cible.observation.polarite, "negative")
        self.assertIn("temps_grammatical:passe_compose", r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:passe_compose", r.observation_cible.observation.contexte)
        self.assertEqual(r.observation_source.observation.extrait_preuve, "Le technicien ne lui a jamais parlé.")
        self.assertEqual(r.observation_cible.observation.extrait_preuve, "Les techniciens ne leur ont plus répondu.")
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_pronoms_indirects_negatifs_lui_leur_atteignent_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        verbes_datifs = (
            EntreeVerbeDativeP45(("parle",), "parler", "PARLER", "present", "singulier"),
            EntreeVerbeDativeP45(("répond",), "répondre", "REPONDRE", "present", "singulier"),
        )
        ctx_s = "Le client arrive."
        ctx_t = "Les opérateurs attendent."
        req = request(
            phrase_source="Le technicien ne lui parle jamais.",
            phrase_cible="Le capteur ne leur répond plus.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "client", "CLIENT-01", "personne",
                                "masculin", "singulier", "DOC-DAT-NEG-S", "doc:dative:negative:source"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "opérateurs", "OPERATEURS-01", "personne",
                                "masculin", "pluriel", "DOC-DAT-NEG-T", "doc:dative:negative:cible"),)
            ),
            domaine_source="communication_negative",
            domaine_cible="reponse_negative",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_verbes_datifs_p45=verbes_datifs,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; "
            f"cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(r.observation_source.observation.roles, ("agent", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles, ("agent", "destinataire"))
        self.assertEqual(r.observation_source.observation.polarite, "negative")
        self.assertEqual(r.observation_cible.observation.polarite, "negative")
        self.assertEqual(
            r.observation_source.observation.extrait_preuve,
            "Le technicien ne lui parle jamais.",
        )
        self.assertEqual(
            r.observation_cible.observation.extrait_preuve,
            "Le capteur ne leur répond plus.",
        )
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_pronoms_lui_leur_traversent_P17_C12_E6_sans_confondre_patient(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        verbes_datifs = (
            EntreeVerbeDativeP45(("parle",), "parler", "PARLER", "present", "singulier"),
            EntreeVerbeDativeP45(("répond",), "répondre", "REPONDRE", "present", "singulier"),
        )
        ctx_s = "Le client arrive."
        ctx_t = "Les opérateurs attendent."
        req = request(
            phrase_source="Le technicien lui parle.",
            phrase_cible="Le capteur leur répond.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "client", "CLIENT-01", "personne",
                                "masculin", "singulier", "DOC-DAT-S", "doc:dative:source"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "opérateurs", "OPERATEURS-01", "personne",
                                "masculin", "pluriel", "DOC-DAT-T", "doc:dative:cible"),)
            ),
            domaine_source="communication",
            domaine_cible="reponse",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_verbes_datifs_p45=verbes_datifs,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; "
            f"cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(
            tuple(a.role for a in r.resolution_source.proposition.arguments),
            ("agent", "destinataire"),
        )
        self.assertEqual(
            tuple(a.role for a in r.resolution_cible.proposition.arguments),
            ("agent", "destinataire"),
        )
        self.assertEqual(r.observation_source.observation.roles, ("agent", "destinataire"))
        self.assertEqual(r.observation_cible.observation.roles, ("agent", "destinataire"))
        self.assertEqual(r.observation_source.observation.extrait_preuve, "Le technicien lui parle.")
        self.assertEqual(r.observation_cible.observation.extrait_preuve, "Le capteur leur répond.")
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_negations_jamais_plus_traversent_P17_C12_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        participes = (
            EntreeParticipePasseP40(
                "mesurée", "mesurer", "MESURER", "mesure", "feminin", "singulier"
            ),
        )
        ctx_s = "La pression est stable."
        ctx_t = "Le niveau reste normal."
        req = request(
            phrase_source="Le capteur ne l'a jamais mesurée.",
            phrase_cible="Le détecteur ne le contrôle plus.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "pression", "PRESSION-01", "grandeur",
                                "feminin", "singulier", "DOC-JAMAIS-S", "doc:jamais:source"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "niveau", "NIVEAU-01", "grandeur",
                                "masculin", "singulier", "DOC-PLUS-T", "doc:plus:cible"),)
            ),
            domaine_source="mesure_jamais",
            domaine_cible="controle_plus",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
            lexique_participes_passe_compose=participes,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE")
        self.assertEqual(r.observation_source.observation.polarite, "negative")
        self.assertEqual(r.observation_cible.observation.polarite, "negative")
        self.assertEqual(
            r.observation_source.observation.extrait_preuve,
            "Le capteur ne l'a jamais mesurée.",
        )
        self.assertEqual(
            r.observation_cible.observation.extrait_preuve,
            "Le détecteur ne le contrôle plus.",
        )
        self.assertIn("temps_grammatical:passe_compose",
                      r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:present",
                      r.observation_cible.observation.contexte)
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)

    def test_deux_phrases_negatives_aux_temps_simples_atteignent_E6(self):
        e1, e2, e6, e7, c12 = environment()
        entities, verbs = lexiques()
        ctx_s = "La pression est stable."
        ctx_t = "Le niveau reste normal."
        req = request(
            phrase_source="Le capteur ne la mesurait pas.",
            phrase_cible="Le détecteur ne le contrôlera pas.",
            contexte_source=ContexteAnaphoriqueP35(
                ctx_s, (mention(ctx_s, "pression", "PRESSION-01", "grandeur",
                                "feminin", "singulier", "DOC-NEG-SIMPLE-S", "doc:neg:simple:source"),)
            ),
            contexte_cible=ContexteAnaphoriqueP35(
                ctx_t, (mention(ctx_t, "niveau", "NIVEAU-01", "grandeur",
                                "masculin", "singulier", "DOC-NEG-SIMPLE-T", "doc:neg:simple:cible"),)
            ),
            domaine_source="mesure_imparfait_negative",
            domaine_cible="controle_futur_negatif",
        )
        r = lancer_parcours_anaphorique_vers_e6(
            e1, e6, e7, c12, req, entities, verbs,
        )
        self.assertEqual(r.statut, "PROPOSITION_E6_CREEE", msg=(
            f"source={r.resolution_source.raisons}; "
            f"cible={r.resolution_cible.raisons}"
        ))
        self.assertEqual(r.observation_source.observation.polarite, "negative")
        self.assertEqual(r.observation_cible.observation.polarite, "negative")
        self.assertIn("temps_grammatical:imparfait",
                      r.observation_source.observation.contexte)
        self.assertIn("temps_grammatical:futur_simple",
                      r.observation_cible.observation.contexte)
        proprietes = [x["contenu"] for x in r.situation_c12.proprietes]
        self.assertIn("polarite_source=negative", proprietes)
        self.assertIn("polarite_cible=negative", proprietes)
        self.assertEqual(
            r.observation_source.observation.extrait_preuve,
            "Le capteur ne la mesurait pas.",
        )
        self.assertEqual(
            r.observation_cible.observation.extrait_preuve,
            "Le détecteur ne le contrôlera pas.",
        )
        decision = e6.consulter(r.proposition_e6_id)
        self.assertEqual(decision["statut"], "proposee")
        self.assertIsNone(decision["option_retenue"])
        self.assertEqual(e1.nb(), 1)



if __name__ == "__main__":
    unittest.main(verbosity=2)
