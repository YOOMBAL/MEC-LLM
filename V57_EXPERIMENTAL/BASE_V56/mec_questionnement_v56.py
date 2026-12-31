"""
M11 — mec_questionnement_v56.py
Questionnement actif : génère des questions non redondantes sur les lacunes.
"""
from __future__ import annotations


class QuestionneurV56:
    def __init__(self) -> None:
        self.questions_posees: set[str] = set()

    def generer_questions(self, cles_attendues: list[str], memoire_etats: dict) -> list[str]:
        nouvelles = []
        for c in cles_attendues:
            if c not in memoire_etats and c not in self.questions_posees:
                self.questions_posees.add(c)
                nouvelles.append(f"Quelle est la définition sourcée pour '{c}' ?")
        return nouvelles
