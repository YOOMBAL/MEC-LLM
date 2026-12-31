"""
mec_lecteur_textes_v41.py — MEC-LLM V41 : Moteur de lecture de textes suivis
=============================================================================
Segmente un texte en paragraphes/phrases et applique l'analyse compositionnelle V40.
"""
from __future__ import annotations

import os
import re
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE_V40 = os.path.join(DOSSIER, "BASE_V40")
if BASE_V40 not in sys.path:
    sys.path.insert(0, BASE_V40)

from mec_semantique_compositionnelle_v40 import construire_sens  # noqa: E402
from mec_representation_document_v41 import DocumentV41, PhraseDoc  # noqa: E402


def lire_document(doc_id: str, texte: str, titre: str = "", origine: str = "texte", date: str = "") -> DocumentV41:
    doc = DocumentV41(doc_id=doc_id, titre=titre, origine=origine, date=date)
    paragraphes = [p.strip() for p in re.split(r"\n\s*\n", texte.strip()) if p.strip()]
    for pi, para in enumerate(paragraphes, start=1):
        phrases = [s.strip() for s in re.split(r"(?<=[.!?])\s+", para) if s.strip()]
        for si, s in enumerate(phrases, start=1):
            doc.phrases.append(PhraseDoc(doc_id=doc_id, para_idx=pi, phrase_idx=si, texte=s, analyse=construire_sens(s)))
    return doc
