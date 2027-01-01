# D5-P73 — Note expérimentale

Date : 2027-01-01

## Changement

Ajout d'un registre JSON de provenance pour les partitions créées par D5-P71. Le registre associe à chaque document sa partition, ses métadonnées de source et de licence, l'attestation humaine des droits, le nombre de phrases et l'empreinte SHA-256 du texte.

Le texte source n'est pas recopié dans le registre. Le registre est lui-même protégé par une empreinte SHA-256 calculée sur une sérialisation JSON canonique. La lecture recalcule cette empreinte et contrôle la cohérence du résumé.

## Garde-fous ajoutés

- Couverture exacte des documents par TRAIN et TEST.
- Refus des identifiants en double, des affectations croisées et des identifiants inconnus.
- Vérification du comptage des phrases à partir des documents.
- Refus des phrases normalisées communes entre les partitions.
- Conservation de la licence, de l'attribution et de l'URL de chaque document.
- Refus d'écraser un registre existant, sauf autorisation explicite.
- Vérification cryptographique à la lecture.

## Portée

P73 améliore la traçabilité et la détection d'altérations accidentelles. Il ne rend pas les sources authentiques, ne vérifie pas juridiquement les licences, ne garantit pas l'indépendance thématique du TEST et ne démontre aucune compréhension du français.

Aucun corpus réel n'a été téléchargé ou ajouté. Les tests utilisent uniquement quatre documents fictifs.
