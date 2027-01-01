# D5-P81 — Orchestrateur local de campagne D5

**Statut : orchestrateur de recherche préparé ; testé uniquement sur fixtures synthétiques.**

## Objectif

P81 relie les étapes existantes dans une exécution locale unique : ingestion P71, registre P73, induction P74, stabilité P75, transfert P76, audit P78, jackknife P79 et paquet d'annotation P80.

Le lanceur ne télécharge aucune donnée. Il lit un manifeste JSONL local dont les sources, licences et droits doivent avoir été vérifiés au préalable.

## Exécution depuis la racine du dépôt

    python RECHERCHE_D/d5_p81/executer_campagne_d5.py --manifeste chemin/vers/manifeste.jsonl --sortie rapports/campagne_d5.json

Options :
- \`--graine\` : graine de séparation reproductible.
- \`--proportion-test\` : proportion de documents réservés au TEST.
- \`--remplacer\` : autorise explicitement l'écrasement du rapport existant.

## Sortie

Le rapport contient :
- empreinte du manifeste et affectation des documents TRAIN/TEST ;
- registre de provenance P73 ;
- induction P74 sur TRAIN ;
- stabilité P75 et transfert gelé P76 sur TEST ;
- audit contextuel P78 et sensibilité P79 sur TRAIN ;
- paquet P80 prêt pour des évaluateurs indépendants, ou raison explicite d'absence de paquet ;
- empreinte SHA-256 du rapport complet.

Les textes complets des phrases ne sont pas recopiés dans le rapport. Le paquet P80 ne contient que des fenêtres de contexte gauche/droite.

## Limites

L'orchestrateur ne garantit pas la légalité des sources ; il conserve les attestations humaines du manifeste. Les résultats des fixtures synthétiques ne sont pas des résultats sur corpus naturel. Les jugements humains ne sont pas encore recueillis. Aucun rapport ne doit être présenté comme validation externe avant cette étape.
