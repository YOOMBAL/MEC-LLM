# PROTOCOLE EXPÉRIMENTAL — MEC-LLM V28

1. **Deux domaines distincts** : vie quotidienne / atelier mécanique (`DOC1`) et sciences naturelles / station météo (`DOC2`).
2. **Séparation des axes** : segmentation (A), syntaxe/temps/conditions (B/E/F), coréférence longue distance (C), cohérence globale (D), questions multi-passages scellées SHA-256 (G/H).
3. **Invariance** : vérification de l'ordre des passages sur les réponses multi-passages.
4. **Non-régression** : exécution complète de V27 (`14/14`), V26 (`17/17`) et V25.1 (`27/27`) sur 3 cycles finaux indépendants.
