# NOUVEAU PROTOCOLE DE DÉVELOPPEMENT ET D'ÉVALUATION (GO D3-R §6 et §7.6)

## 1. Leçon méthodologique constatée

1. **D2** : banc de développement de 20 phrases, vocabulaire proche des tables développées → 20/20 au dev, 20/101 en évaluation : **ajustement implicite au banc**.
2. **D3** : banc historique devenu non-aveugle après lecture des attendus → il ne mesure plus une progression, seulement une régression.
3. Correctif structurel : DEUX bancs nouveaux, inédits, à rôles séparés, et une règle d'hygiène (H-13) : aucun mot de banc n'entre dans une table sans règle générale.

## 2. B-DEV — banc de développement élargi

- **Rôle** : développement itératif (visible à l'auteur), mesure par dimension à chaque itération.
- **Composition cible** : **~120 phrases mono-énoncées inédites**, couverture par chantier : lemmatisation (tous groupes, toutes formes : 30), participants/rôles/inversions/dislocations/GN complexes (18), négations doubles/ni…ni (10), quantités (transferts, partitif, proportions, fractions, opérateurs : 20), connecteurs (12), comparaisons (superlatif, coordonnées, multiplicateur : 15), références/noms propres/homographes (15). Vocabulaire délibérément HORS des tables actuelles et hors du banc 130 (nouveaux verbes par paradigme, œ, hyphènes, toponymes, prénoms variés).
- **Attendus** : rédigés par l'auteur du moteur (pour le développement), puis **revus ligne à ligne par le contrôleur indépendant** avant le gel (les corrections du contrôleur prévalent).
- **Format** : mêmes clés que le banc historique ({id, dimension, phrase, structures, attendu, justification}) + champ `attendu_version` ; gel + empreintes avant première itération.
- **Exemple de pool proposé** (60 des ~120, phrases inédites — proposition à figer en début de campagne) :
  1. Le charpentier a raboté la planche ce matin.
  2. Khady cueillera les œufs de la basse-cour à l'aube.
  3. Les inspecteurs ont permis le passage du cortège.
  4. N'Diaye remettra son rapport avant vendredi.
  5. Les manifestants attendaient devant l'hôtel de ville depuis l'aube.
  6. La casserole bouillait quand la coupure d'électricité est survenue.
  7. Il a tenu sa parole malgré les moqueries.
  8. La courge pourrit depuis les dernières pluies.
  9. Elle n'est pas insensible à vos arguments. (double négation)
  10. Ni le directeur ni le trésorier n'ont signé le protocole. (ni…ni)
  11. Il ne cesse de réclamer son dû. (négation lexicale)
  12. À peine rentré, Modou ralluma la lampe.
  13. Dès que la marée baissera, les pirogues sortiront.
  14. Tant que la queue débordera, le guichet restera fermé.
  15. À moins d'un miracle, la récolte sera perdue.
  16. Grâce aux réserves, le village a survécu à la soudure.
  17. Le marché a fermé plus tôt à cause de la tempête.
  18. Avant d'embarquer, Fatou salue sa grand-mère.
  19. Il a vendu la moitié de son bétail et donné le tiers au fermier.
  20. Sur quarante inscrits, trente et un ont été retenus.
  21. Au moins vingt-cinq paniers de poisson ont été vendus ce matin.
  22. Le fût contient moins de quarante litres.
  23. Chaque comptable garde ses registres à jour.
  24. La moitié des oranges étaient pourries.
  25. Elle prête sa machine à coudre à sa voisine.
  26. Le bulletin a été distribué aux électeurs par le président.
  27. Senghor est cité par les professeurs.
  28. La pirogue s'est brisée sur les récifs.
  29. Les œufs ont été cassés par le chat. (œ + passive)
  30. Le sous-sol a été inondé.
  31. Soudain jaillit une fontaine au milieu de la cour. (inversion)
  32. Voici venir les temps du revenant. (formulation inhabituelle)
  33. La porte du hangar, elle grince dès que le vent se lève. (dislocation GN complexe)
  34. Le toit de l'église, il fuit à chaque saison des pluies.
  35. Aliénor, épuisée par le voyage, s'endormit. (apposition + passe simple)
  36. Je m'occupe de mon sœur cadette. (œ)
  37. Le gérant convoqua les intéressés puis quitta la salle. (passe simple + puis)
  38. La conférence durera une heure et quart.
  39. Le sac coûte trois fois plus cher que le panier.
  40. Cissé gagne deux fois moins que son associé.
  41. La lagune est aussi large que le chenal.
  42. Le plus lent des trois ânes porte le plus de charges.
  43. Contrairement au riz, le mil supporte la sécheresse.
  44. La vie à Thiès est moins chère qu'à Dakar.
  45. Le rouge-gorge chante plus tôt que le corbeau.
  46. Qui a renversé le seau de charbon ?
  47. Où sont passées les clefs du hangar ?
  48. Combien de litres de lait reste-t-il ?
  49. Est-ce que la boulangerie ouvre tôt ?
  50. Quelle est la hauteur du château d'eau ?
  51. Awa ne mange ni beurre ni confiture.
  52. Il n'est pas exclu que la réunion soit reportée. (litote)
  53. Personne n'avait prévu la panne. (PQP impersonnel)
  54. Le boulanger pétrit sa pâte avant le lever du soleil.
  55. Le maire a inauguré la médiathèque de Bignona.
  56. Les hameaux sont raccordés au réseau depuis janvier.
  57. Elle ne répond plus depuis son déménagement à Guédiawaye.
  58. Les aperçus générés par l'outil semblaient inexacts. (vocabulaire hors banc)
  59. Le grondement du tonnerre épouvanta les agneaux. (passe simple)
  60. La tisserande rebobine les fils de coton chaque soir.

  (Les ~60 autres phrases sont à rédiger en début de campagne sur le même principe ; AUCUN attendu n'est joint ici : ils seront écrits puis contrôlés.)

## 3. B-VAL — banc de validation indépendant

- **Rôle** : mesure finale AVEUGLE de la campagne. L'auteur du moteur N'A PAS accès aux attendus avant le run scellé.
- **Composition** : **~60 phrases mono inédites** (pas de chevauchement B-DEV), même couverture par chantier, + **5 cas ambigus mono** (temps ambigu, rôle ambigu, coréférence ambiguë intra-phrase) + 5 cas d'inconnu (mots inexistants, phrase tronquée) — corrige AN-03/AN-05.
- **Règle de contrôle** : les attendus sont rédigés par le contrôleur indépendant (personne autre que l'auteur du moteur et du banc — GO §6) ou rédigés par l'auteur PUIS contrôlés/modifiés/signés par le contrôleur ; la signature précède le gel. En l'état de l'organisation actuelle, c'est le décideur (l'utilisateur) qui désigne ce contrôleur.
- **Protocole de run** : gel B-VAL (phrases + attendus signés) → exécution M14 → scellé des sorties → comparaison par le comparateur publié → rapport. L'auteur ne voit les attendus qu'après le scellé.

## 4. Usage des bancs historiques (protégés)

- **Banc 130 / D3** : NON-aveugle → régression uniquement : une exécution en fin de campagne, comparée aux traces scellées D3 (`TRACES_D3_M14_SORTIES.json`) ; tout usage itératif interdit ; aucune modification d'attendus.
- **Banc D0 (20) + régression 46 + tests unitaires** : continuent d'être utilisés pendant le développement (déjà connus, donc non-mesure de progrès, uniquement garde-fou anti-régression).
- **Bancs de développement D2** : remplacés par B-DEV (les anciens restent en régression).

## 5. Hygiène des tables (H-13 appliqué)

Chaque table déclarée (irréguliers, connecteurs, grandeurs, quantificateurs, adverbes fermés) publie : contenu, date, justification paradigmatique, historique d'ajouts. Vérification automatique simple : aucun token d'aucun banc ne doit apparaître dans un ajout de table sans justification générale ; contrôle en fin de campagne par diff des tables vs listes de phrases des bancs.

## 6. Flux de campagne (détail dans `CAMPAGNE_D3R.md`)

Autorisation → déclaration des règles (section H du journal) → implémentation P0→P3 avec mesure B-DEV par itération → gel des tables et du code → B-DEV final contrôlé → B-VAL run scellé → comparaison publiée → régression bancs historiques (une fois) → RAPPORT_D3R GO/NO-GO → gel D3-R.

## 7. Reproductibilité

Chaque itération archive : empreintes du code, de B-DEV courant, sorties B-DEV horodatées, journal des règles actives. Le rapport final permet de rejouer chaque mesure à partir des empreintes (réserve permanente : relecture humaine indépendante requise pour confirmation).
