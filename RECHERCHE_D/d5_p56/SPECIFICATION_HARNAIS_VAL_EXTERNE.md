# D5-P56 — Spécification du harnais VAL externe

**Statut : spécification d'implémentation. Aucun résultat expérimental.**
**Dépendance :** `PROTOCOLE_GENERALISATION_GRAMMATICALE.md`.

## 1. But et frontière de confiance

Le harnais reçoit un paquet VAL préparé et conservé par un dépositaire indépendant. Il vérifie l'intégrité du paquet, lance les systèmes gelés selon une interface commune, calcule les métriques et publie un rapport agrégé.

Le harnais ne peut pas prouver à lui seul qu'un jeu est réellement indépendant, qu'il n'a jamais été vu, ni qu'un dépôt n'a pas contenu une fuite. Ces garanties exigent le dépositaire, les journaux de provenance et une revue du code/données avant gel.

Ne jamais intégrer le contenu VAL, ses réponses ou ses exemples dans Git, les journaux publics, les prompts de développement ou les artefacts CI.

## 2. Format de paquet

Le paquet externe est un répertoire fourni hors dépôt :

```text
val_package/
  manifest.json
  cases.jsonl
  references.jsonl
  custodian_attestation.txt
```

- `cases.jsonl` : identifiants et entrées à soumettre, sans réponses attendues.
- `references.jsonl` : réponses attendues, accessibles uniquement au composant de scoring après production des prédictions.
- `manifest.json` : empreintes SHA-256, tailles, nombres d'items, version du schéma, identifiant d'étude et commit gelé.
- `custodian_attestation.txt` : identité/qualité du dépositaire, méthode de constitution, date de scellement et déclaration d'absence de communication des items.

Le manifeste doit contenir au minimum :
- `schema_version` ;
- `study_id` ;
- `frozen_commit` ;
- `sealed_at_utc` ;
- `cases_file` et `references_file` ;
- `sha256` et `byte_size` pour chacun des deux fichiers ;
- `case_count` ;
- `partition_counts` ;
- `custodian_attestation_sha256`.

Les chemins sont relatifs au paquet, normalisés, sans chemin absolu, sans `..` et sans lien symbolique. Le vérificateur refuse les fichiers supplémentaires non déclarés si le mode strict est activé.

## 3. Interface commune des systèmes

Chaque baseline et MEC-LLM doit être lancé comme un processus séparé avec :
- un répertoire de travail temporaire vide ;
- un accès réseau désactivé par l'environnement d'exécution ;
- des entrées transmises par flux JSONL ;
- une sortie JSONL de prédictions ;
- une limite de temps et de mémoire déclarée ;
- une version/empreinte du système enregistrée.

Une ligne d'entrée contient `case_id` et `input`. Une ligne de sortie contient `case_id`, `prediction`, `abstain`, `rule_ids` et `evidence_ids`. L'adaptateur transforme les formats propres au moteur vers ce contrat ; il ne doit pas ajouter de règle linguistique ni corriger une prédiction.

Les sorties sont validées : identifiants uniques, aucune omission ou ligne surnuméraire, types conformes, encodage UTF-8. Une erreur d'exécution ou une sortie invalide est comptée et signalée, jamais silencieusement supprimée.

## 4. Séparation prédiction / scoring

Ordre obligatoire :
1. vérifier le manifeste et les empreintes avant toute lecture par le moteur ;
2. charger uniquement `cases.jsonl` dans le processus de prédiction ;
3. terminer et sceller les sorties de tous les systèmes ;
4. vérifier les empreintes des sorties ;
5. seulement ensuite ouvrir `references.jsonl` dans le processus de scoring ;
6. calculer les résultats et conserver les journaux d'exécution.

Le processus de prédiction ne reçoit jamais le chemin des références. Les prédictions sont écrites dans un répertoire distinct et rendues non modifiables avant scoring. Cette séparation réduit les fuites accidentelles, mais une isolation forte exige un environnement OS/conteneur contrôlé.

## 5. CLI cible

Interface proposée, à adapter à l'arborescence et aux conventions réelles du dépôt avant implémentation :

```bash
python -m recherche_d.d5_p56.evaluer_val   --package /chemin/externe/val_package   --frozen-commit <SHA_COMMIT_GELE>   --systems config/systems.json   --output /chemin/rapports/essai_001   --strict
```

Le programme doit refuser :
- un commit gelé différent du commit déclaré ;
- une empreinte absente ou incorrecte ;
- des nombres d'items incohérents ;
- des identifiants dupliqués ou manquants ;
- une partition inconnue ;
- des fichiers hors paquet ou des chemins dangereux ;
- une sortie de système invalide ;
- une tentative de scoring avant la clôture de toutes les prédictions.

Aucune option ne doit permettre de modifier les seuils après lecture des références. Les seuils et métriques sont versionnés dans la configuration gelée.

## 6. Contrôles et tests du harnais

Les tests synthétiques doivent couvrir au minimum :
- manifeste valide et manifeste altéré ;
- octet modifié dans chaque fichier ;
- fichier absent, taille incorrecte et SHA-256 incorrect ;
- chemin absolu, traversal `..` et lien symbolique ;
- doublon, omission et identifiant inconnu ;
- JSON invalide, UTF-8 invalide et champ de mauvais type ;
- prédicteur en échec, timeout et sortie surnuméraire ;
- abstention correctement comptée ;
- métriques sur un petit exemple dont le résultat exact est calculé à la main ;
- preuve que le processus de prédiction ne reçoit pas les références ;
- reproductibilité du rapport à entrées et versions identiques.

Les fixtures synthétiques servent uniquement à tester le harnais. Elles ne constituent jamais le banc VAL scientifique.

## 7. Rapport reproductible

Le rapport doit inclure :
- identifiant d'étude, commit gelé, empreintes et versions ;
- statut de chaque vérification d'intégrité ;
- identité déclarée du dépositaire et empreinte de son attestation ;
- nombre attendu, reçu, scoré et exclu ;
- résultats séparés par catégorie et par système ;
- précision, rappel, F1, exactitude, abstention et erreurs ;
- matrice de confusion lorsque les labels le permettent ;
- temps, mémoire et erreurs d'exécution ;
- empreintes des prédictions et du rapport ;
- avertissements sur les limites de l'isolation et de l'indépendance.

Ne pas publier de phrases VAL, de références individuelles ou de sorties permettant de reconstruire le jeu sans accord du dépositaire.

## 8. Ordre d'implémentation

A. définir et valider le schéma du manifeste ;
B. implémenter la vérification SHA-256 et les contrôles de chemins ;
C. implémenter le contrat JSONL et les validateurs ;
D. implémenter l'orchestrateur des prédicteurs ;
E. séparer scoring et prédiction ;
F. implémenter métriques et rapport ;
G. tester avec fixtures synthétiques ;
H. revue de sécurité et revue indépendante avant toute vraie VAL.

## 9. Décision de recherche

Le harnais ne doit pas être présenté comme preuve d'apprentissage. Il fournit l'infrastructure de mesure. La preuve éventuelle dépendra d'une VAL indépendante, du gel préalable, de baselines équitables et d'un transfert supérieur aux mécanismes de mémorisation.

**Condition avant code :** vérifier l'arborescence réelle, les versions Python supportées, les conventions de tests et les interfaces des moteurs existants. Ne pas supposer qu'un module ou un chemin décrit ici existe déjà.
