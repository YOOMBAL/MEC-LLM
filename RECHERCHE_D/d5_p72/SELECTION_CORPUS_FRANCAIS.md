# D5-P72 — Qualification des sources de corpus français

Date d'examen : 2027-01-01

**Statut : sélection documentaire préliminaire ; aucune donnée de corpus téléchargée ou intégrée.**

## Objectif

Choisir une source réellement réutilisable pour tester la généralisation des mécanismes P63 à P71 sur du français naturel, sans confondre disponibilité publique, droit de téléchargement et droit de réutilisation.

## Candidats documentés

### A. CEFC-ORFEO — meilleur candidat linguistique pour une campagne de recherche non commerciale

- Source de référence : https://www.ortolang.fr/market/corpora/cefc-orfeo/
- Fiche dataset : https://huggingface.co/datasets/datasets-CNRS/CEFC-ORFEO
- La fiche décrit environ 10 millions de mots : 4 millions dans le corpus oral et 6 millions dans le corpus écrit, provenant de plusieurs genres et sources.
- La fiche dataset déclare la licence CC-BY-NC-SA-4.0.
- La ressource est annoncée comme téléchargeable et exploitable avec des outils personnels.
- Le sous-corpus écrit contient littérature, presse, textes scientifiques et écrits non professionnels.

**Avantages :** variété de genres, français contemporain, présence de textes écrits et de transcriptions orales, provenance structurée.

**Restrictions :** la clause NC interdit de supposer une réutilisation commerciale ; la clause SA impose des obligations en cas de partage d'adaptations. Il faut lire les conditions ORTOLANG et les métadonnées de chaque composant avant toute extraction. Les transcriptions orales peuvent impliquer des enjeux de données personnelles : elles sont exclues du premier essai.

**Décision conditionnelle :** utiliser d'abord le seul sous-corpus écrit, uniquement si l'usage MEC-LLM visé est compatible avec CC-BY-NC-SA-4.0 et avec les conditions ORTOLANG.

### B. Wikipédia en français — candidat de repli si la réutilisation commerciale future doit rester possible

- Conditions générales Wikimedia : https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use
- Dumps officiels : https://dumps.wikimedia.org/frwiki/
- La plupart des textes Wikipédia sont sous CC-BY-SA-4.0 ; des contenus importés peuvent relever de conditions compatibles différentes. Les médias sont exclus de l'expérience.
- La réutilisation impose notamment attribution et partage dans les mêmes conditions. La licence permet l'usage commercial sous réserve du respect de ses obligations.
- Le corpus est principalement encyclopédique : il ne représente pas à lui seul le français conversationnel, littéraire ou administratif.

**Avantages :** grand volume, accès aux dumps, textes structurés par article, possibilité de conserver les identifiants et URLs des pages.

**Restrictions :** vérifier les métadonnées de chaque page et les éventuelles notices d'importation ; préserver l'attribution et la version du dump. Ne pas supposer que chaque texte du dump a exactement la même licence sans examen.

**Décision conditionnelle :** candidat préférable si l'objectif comprend une exploitation commerciale ultérieure, sous réserve d'une extraction limitée aux textes dont la provenance et les conditions sont vérifiables.

### C. French Treebank — référence linguistique, mais non retenue comme corpus brut libre

- Présentation institutionnelle : https://fr.u-paris.fr/node/6804
- Le corpus contient environ 21 500 phrases de presse annotées manuellement.
- La présentation indique une distribution gratuite pour la recherche et une licence commerciale séparée.

**Décision :** ne pas l'utiliser comme corpus libre général. Il peut servir ultérieurement de banc d'évaluation linguistique si l'accès et les droits sont obtenus explicitement.

## Décision technique provisoire

1. Ne télécharger aucun corpus tant que le choix d'usage/licence n'est pas fixé.
2. Si recherche non commerciale confirmée : demander/consulter les conditions exactes du CEFC-ORFEO et démarrer par son corpus écrit.
3. Si une commercialisation future doit rester possible : étudier d'abord le dump Wikipédia français avec traçabilité page par page et contrôle des notices de licence.
4. Ne jamais mélanger les sources ou les licences dans un même manifeste sans métadonnées distinctes.
5. Garder le jeu de test externe scellé, séparé par document et identifié par empreinte.
6. Conserver les citations, attributions, versions, conditions d'accès et scripts de transformation.

## Portée scientifique

Cette qualification documentaire n'est pas une expérience linguistique et ne constitue pas une validation externe. P71 reste une infrastructure testée sur des documents fictifs. Aucune performance sur CEFC-ORFEO, Wikipédia ou French Treebank n'est revendiquée.
