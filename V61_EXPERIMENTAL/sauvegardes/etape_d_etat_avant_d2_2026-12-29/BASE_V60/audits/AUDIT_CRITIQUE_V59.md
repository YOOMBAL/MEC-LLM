# AUDIT CRITIQUE DE V59 (réalisé dans V60)

Re-vérification indépendante depuis les fichiers bruts — le rapport final V59 n'a pas été repris comme vérité.

## 1. Recomptage des aveugles (depuis cas + réponses scellées + vérités)
- Total : 250 cas, conformes : 250 (100.0%), FP=0, FN=0, abstentions correctes : 25
- Le rapport V59 annonçait 250/250, FP=0, FN=0, 25 abstentions correctes → **cohérent**.

## 2. Recomptage des tests internes
- Annonce : 180/180 ; recalcul depuis details : 180/180 → cohérent

## 3. Ablations — distinction fonctionnel / sécurité
- COMPLETE : 50/50 fonctionnels (Δ +0)
- A_sans_memoire_persistante : 46/50 fonctionnels (Δ -4)
- B_sans_consolidation : 46/50 fonctionnels (Δ -4)
- C_sans_revision : 46/50 fonctionnels (Δ -4)
- D_sans_transfert : 46/50 fonctionnels (Δ -4)
- E_sans_raisonnement : 34/50 fonctionnels (Δ -16)
- F_sans_provenance : 50/50 fonctionnels (Δ +0)
- G_sans_auditeur : 50/50 fonctionnels (Δ +0)

**Critique F/G :** les scores fonctionnels 50/50 des conditions F et G ne mesurent PAS la sécurité
- F sans provenance : fonctionnel 50/50 MAIS 50/50 connaissances sans source acceptées (vs 0 avec provenance)
- G sans auditeur : fonctionnel 50/50 MAIS 0/50 falsifications de prédictions scellées détectées (vs 50/50 avec auditeur)
- **Leçon pour V60 :** un résultat fonctionnel ne doit jamais masquer une perte de garantie — V60 sépare systématiquement réussite fonctionnelle et fiabilité scientifique

## 4. Transfert V59 — proximité structurale
- Prédicats du problème Mirova : a_pour_seuil, accumule, contient, en_danger, est_un, mange, possede_filtre, pousse_dans
- Isomorphes aux structures apprises : a_pour_seuil, accumule, contient, en_danger, est_un, mange, possede_filtre (taux 0.88)
- Conclusion : le problème Mirova réutilise le SQUELETTE RELATIONNEL complet du domaine appris (mange/contient/accumule/en_danger) avec de NOUVELLES entités : c'est un transfert analogique légitime mais sa proximité structurale est ÉLEVÉE — il ne prouve pas un transfert entre domaines distants (V60 teste ce dernier cas)

## 5. Indépendance des tests
- Générateur de cas : imports moteur cognitif = ['import mec_construction_cas_v59 as construction']
- Comparateur : imports moteur = aucun
- Fuite de vérités dans le moteur : aucune
- **Verdict :** générateur et comparateur indépendants du MOTEUR par construction ; MAIS conçus par le même concepteur que le moteur → tests à classer INTERNES (V59), pas évaluation externe indépendante

## 6. Chronologie sceaux < vérités
- groupe_1 : True
- groupe_2 : True
- groupe_3 : True
- groupe_4 : True
- groupe_5 : True
- transfert : True

## 7. Procédures (anomalies non masquées)
- **EMPREINTES_FINALES_V59.txt : 5 divergences** — sonde de statistiques (session AUD, 01:21:57) ouverte APRÈS la capture des empreintes (01:21:30) → événements de journal ajoutés ; +2 artefacts d'auto-référence (fichiers de manifestes qui se contiennent)
  - Gravité : faible (contenu cohérent, DB↔manifeste vérifié, 43 connaissances intactes)
  - Leçon V60 : les empreintes finales doivent être la DERNIÈRE opération, jamais suivies d'une ouverture de mémoire ; exclure l'auto-référence des manifestes

## 8. Incohérences rapport ↔ données

- Aucune incohérence détectée.

## 9. Conclusion

Les chiffres V59 sont REPRODUCTIBLES depuis les fichiers bruts (250/250, 180/180, chronologie respectée, aucune fuite de vérités). Trois réserves critiques sont documentées : (1) ablations F/G — succès fonctionnel sans garantie de sécurité ; (2) indépendance — tests construits par le concepteur du moteur, donc INTERNES ; (3) transfert — proximité structurale élevée du problème Mirova (isomorphisme de prédicats), pas un transfert inter-domaines. V60 traite ces trois points.
