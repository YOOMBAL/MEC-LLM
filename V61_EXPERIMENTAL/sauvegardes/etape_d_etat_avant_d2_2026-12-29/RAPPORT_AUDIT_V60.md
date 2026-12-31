# RAPPORT AUDIT V60 (ÉTAPE A de V61 — synthèse consolidée)

**Rôle** : état exact de V60 au démarrage de V61 — résultats, limites, corrections imposées
(PARTIE 4). Ce rapport CONSOLIDE les audits déjà produits (il ne les remplace pas, ne les
modifie pas) ; tous les chiffres proviennent des artefacts du workspace.

## 1. État de protection (vérifié au démarrage V61)

- Patrimoine V24–V59 : `ok=True, modifiés=0, manquants=0` (garde V60, dernière vérification
  pendant l'audit étape 9).
- V60_EXPERIMENTAL : **637 fichiers hashés** dans
  `V61_EXPERIMENTAL/INVENTAIRE_SHA256_V60_COMPLET.json` (SHA-256 + tailles).
- Référence de travail : `V61_EXPERIMENTAL/BASE_V60/` — **363 fichiers copiés et vérifiés
  conformes** (`VERIF_BASE_V60.json`, ok=True) ; exclusions documentées : `BASE_V59/`
  (déjà préservé à l'identique dans V60_EXPERIMENTAL et MEC-LLM/V59_EXPERIMENTAL) et les
  copies internes de l'audit étape 9 (régénérables). **BASE_V60 ne sera jamais réécrite.**
- L'audit destructif de l'étape 9 a laissé les originaux intacts (empreintes avant = après).

## 2. Résultats V60 (artefacts réels)

| Domaine | Résultat | Source |
|---|---|---|
| Campagne 500 cas aveugles internes (run officiel 02:08:01Z) | **419/500 (83,8 %)**, FP=0, FN=0, 0 erreur | `V60_EXPERIMENTAL/rapports/RESULTATS_500_V60.json` |
| GEN / DOC / MUL / TRA | 100/100 chacun (toutes difficultés) | idem |
| **LNG** | **19/100** (13 correctes, 64 demandes de précision, 23 abstentions, 0 confusion/fabrication) | idem |
| Gradient difficulté 1/2/3 | 192/199, 191/232, 36/69 — les 81 échecs = 100 % LNG | idem (`par_difficulte` + jointure) |
| Tests de compatibilité | 180/180 (après chaque correction moteur) | `tests/mec_tests_v60_compat.py` |
| Persistance (étape 9) | 12 cycles ; rappel 136 contrôles cumulatifs trouvés (124 hors cycle 6 + 12 post-restauration) ; réutilisation 66 instances (61+5) ; SIGKILL/corruptions/rewind/doublons détectés et résolus ; doublons 37/37 ; 19 faits+2 règles uniques ; 11/11 dérivations correctes sans valeur préenregistrée | `rapports/RESULTATS_PERSISTANCE_V60.{json,md}` |
| Audit indépendant étape 9 | rappel/réutilisation/intégrité/détection/restauration : VÉRIFIÉS ; **sources disparues et traçabilité : PARTIELLEMENT VÉRIFIÉS** (2 sous-échecs explicites) ; pas de verdict global positif | `V60_AUDIT_ETAPE9_EXPERIMENTAL/RAPPORT_AUDIT_PERSISTANCE_V60.md` |

Classification de la campagne : **tests INTERNES** (cas créés par Arena AI) — aucune valeur
d'évaluation externe ne peut en être déduite (paquet externe non réalisé à ce jour).

## 3. Limites documentées (faisant foi pour V61)

1. **Linguistique (principale)** : M11 = patrons lexicaux ; 10/82 sur formulations claires ;
   énumérations « quels » non acquises ; doubles négations et coréférences non traitées.
2. **Sources** : aucun statut SOURCE_ACCESSIBLE/ABSENTE/MODIFIÉE/NON_VÉRIFIABLE ; aucune
   empreinte du contenu source à l'acquisition.
3. **Journal** : SQLite journal ramené en arrière par restauration physique (traces anciennes
   uniquement dans les sauvegardes) ; table `historique` = modifications seulement.
4. **Reprises** : ré-apprentissage à identifiants identiques (distinction par horodatage).
5. **Restauration** : manifeste non régénéré par `restaurer_sauvegarde` (état mixte détecté,
   puis resynchronisation manuelle documentée) ; restauration non transactionnelle.
6. **Composition** : réponses gabarit ; aucune construction libre de phrases.
7. **Aucun niveau sémantique/ctxe/neuronal** (cf. ARCHITECTURE_EXISTANTE_V60.md §3 et §6).
8. Évaluation : comparateurs internes (audités en interne) ; **comparateurs non audités par un
   évaluateur extérieur** — exigence PARTIE 11 à traiter dans le protocole V61.

## 4. Corrections PARTIE 4 — intégrées au plan V61 (démonstration = audit étape 9)

| Correction | Intégration V61 | Justification démontrée |
|---|---|---|
| **A. Provenance des sources** | `M03v61` : enregistrement enrichi à l'acquisition (id connaissance, id source, emplacement, type de source, date, **empreinte SHA-256 du contenu original**, méthode, statut de vérification, historique des contrôles) + 4 statuts de source + reléation à la demande (rappel du statut, jamais de confusion connaissance conservée ↔ source accessible) | audit étape 9 C2 + scénarios C7 « source_supprimée » et « source_modifiée » ÉCHOUÉS (mécanisme absent) |
| **B. Journal indépendant** | journal cumulatif HORS SQLite, append-only, chaîne d'empreintes (chaque entrée contient l'empreinte de la précédente), couvrant acquisition/modification/validation/refus/suppression/perte/restauration/reprise/changement de statut/intégrité ; détection de troncature ou réécriture | audit étape 9 C5 : « les lignes originales ont été retirées de la db finale par remplacement physique » |
| **C. Identifiants de reprise** | ré-apprentissage = **nouvel id suffixé `@R<n>`** + référence à l'id d'origine + distinction acquisition/reprise + dates et sessions conservées + pas de doublon de contenu + événement de perte conservé au journal | audit étape 9 C5 : ids identiques, distinction par horodatage seulement |
| **D. Restauration cohérente** | restauration transactionnelle (staging + bascule atomique), vérification de cohérence générationnelle (db↔export↔manifeste↔journal), régénération contrôlée du manifeste après restauration, détection d'interruption à chaque étape | audit étape 9 C3 : état mixte détecté après coup ; sauvegarde ancienne exacte mais manifeste périmé jusqu'à resync |

## 5. Décision d'architecture dérivée

- V60 est **conservable comme référence** (verdicts VÉRIFIÉS sur les mécanismes de base) ;
  ses limites sont toutes **frontières** (linguistique, contexte, composition, provenance,
  journal) — aucune ne touche au cœur de déduction M06 ni à l'intégrité M03.
- V61 réutilise donc le cœur (M00, M01, M02, M04–M12 **inchangés**) et crée les niveaux
  manquants (M13–M19) + une **extension par héritage** de M03 (corrections A–D) —
  aucune suppression, aucun remplacement non démontré.
