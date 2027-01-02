# NOTE EXPÉRIMENTALE P114 — Porte de préparation d'une VAL indépendante

**Statut :** audit de prérequis implémenté ; aucune VAL réelle reçue ou ouverte.

P114 regroupe les exigences du protocole P56, les métadonnées de provenance et
la porte documentaire P82. Il vérifie les quatre strates de 60 cas minimum,
les attestations de nouveauté, les contre-exemples minimaux, les cas exigeant
l'abstention, les références séparées, les empreintes, les droits déclarés,
l'annotation indépendante, l'isolation réseau/processus et le gel des systèmes.

La liste obligatoire B0/B1/B2/M/A rend visible une limite importante :
l'adaptateur M de MEC-LLM et les ablations doivent être gelés avec leurs propres
empreintes avant la VAL. P112 seul ne remplace pas le harnais isolé spécifié en
P56.

P114 ne reçoit aucune phrase ni référence VAL. Il ne peut certifier
l'indépendance réelle du dépositaire ni l'authenticité juridique des attestations.
Même en cas d'absence de blocage, il recommande uniquement une revue humaine
indépendante ; il n'autorise jamais l'ouverture automatique de VAL.

Tous les tests utilisent des métadonnées fictives. Aucune preuve de
généralisation linguistique n'est produite par cette étape.
