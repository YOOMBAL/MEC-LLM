# PROTOCOLE EXPÉRIMENTAL — MEC-LLM V27

1. **Paraphrases** : paires équivalentes (`possède` ≡ `appartient à` ≡ `est celle de`), paires distinctes et phrases non reconnues (`INSUFFISANT`).
2. **Coréférence** : pronom unique masculin (`il`), anaphore proche (`celle-ci`), cas ambigu (2 antécédents masculins → `AMBIGU`), genre absent (`INCONNU`).
3. **Polysémie contextuelle** : `avocat` (métier vs fruit vs sans indice → `AMBIGU`), `souris` (informatique).
4. **Texte inédit scellé** : traitement de 4 phrases multi-phrases, scellement SHA-256 des prédictions dans `RESULTATS_V27.json` avant comparaison aux vérités attendues, puis cas négatif d'ambiguïté de coréférence.
5. **Non-régression** : exécution complète de V26 (`17/17`) et V25.1 (`27/27`) sur 3 cycles finaux indépendants.
