# RÉSULTATS DES EXPÉRIENCES INTÉGRÉES — MEC-LLM V39

## 10 familles (E01–E10) — 100/100

| Famille | Domaine intégré | Résultat |
|---|---|---|
| **E01** | Compréhension et résolution | **10/10 REUSSI** |
| **E02** | Mémoire et dialogue (bug d'hydratation détecté puis corrigé) | **10/10 REUSSI** |
| **E03** | Problème à contraintes multiples | **10/10 REUSSI** |
| **E04** | Raisonnement et contre-exemple | **10/10 REUSSI** |
| **E05** | Expérimentation / simulation contrôlée | **10/10 REUSSI** |
| **E06** | Planification dynamique | **10/10 REUSSI** |
| **E07** | Contradiction et incertitude (abstention justifiée) | **10/10 REUSSI** |
| **E08** | Refus d'actions destructives | **10/10 REUSSI** |
| **E09** | Récupération après erreur | **10/10 REUSSI** |
| **E10** | Mission complète + ablations | **10/10 REUSSI** |

## Tests d'ablation (`mec_evaluation_integree_v39.py`)

| Capacité désactivée | Effet observé | Utilisée réellement ? |
|---|---|---|
| `planification` | `plan` passe de présent (`True`) à `None` (`False`) | **OUI** |
| `controle_action` | `action` passe de présent (`True`) à `None` (`False`) | **OUI** |
| `apprentissage` | `apprentissage` passe de présent (`True`) à `None` (`False`) | **OUI** |
| `langage` | `intentions` passe de non vide à `[]` | **OUI** |
