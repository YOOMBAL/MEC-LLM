"""
M09 — mec_revision_connaissances_v56.py
Révision explicite des connaissances lorsqu'une nouvelle preuve arrive,
en conservant systématiquement l'ancienne version.
"""
from __future__ import annotations

from mec_memoire_connaissances_v56 import MemoireConnaissancesV56


def reviser_si_corroboration(memoire: MemoireConnaissancesV56, cle: str, nouvelle_valeur, source: str, corroboree: bool) -> dict:
    if corroboree:
        memoire.ajouter_ou_reviser(cle, nouvelle_valeur, source, statut="REVISE_CORROBORE")
        return {"statut": "REVISE", "cle": cle, "nouvelle_valeur": nouvelle_valeur}
    return {"statut": "CONSERVE_SANS_REVISION", "cle": cle, "motif": "Preuve insuffisamment corroborée"}
