# D5-P76 — Note expérimentale

Date : 2027-01-01

## Question

Une classe distributionnelle apprise sur TRAIN conserve-t-elle ses ressemblances contextuelles dans TEST, sans réinduction ni ajustement sur TEST ?

## Changement essentiel

P76 n'appelle P74 qu'une seule fois, sur TRAIN. Les paires internes aux classes résultantes sont gelées. Le TEST fournit uniquement les contextes et fréquences nécessaires au calcul des similarités de ces paires. Il ne crée, ne fusionne et ne supprime aucune classe apprise.

Un contrôle permute les tokens dans les phrases TEST, en conservant les sacs de mots et les longueurs. Il mesure si l'ordre contextuel est nécessaire au transfert observé.

## Mesures

Pour chaque paire apprise : couverture des deux formes dans TEST, Jaccard des profils TEST, nombre de contextes communs et décision de transfert selon les seuils. Les paires absentes de TEST sont rapportées séparément et ne sont pas artificiellement comptées comme des échecs de similarité.

## Portée

Une réussite sur fixtures signifie que le mécanisme conserve une relation distributionnelle sur des phrases artificielles séparées. Ce n'est pas une preuve de grammaire acquise, de compréhension ni de généralisation à une source externe indépendante.
