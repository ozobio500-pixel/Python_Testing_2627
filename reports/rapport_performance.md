# Rapport de performance — GUDLFT

Date : 05/11/2026

## Scénario Locust

Fichier : `locustfile.py`. Le scénario exécute la connexion, la consultation du
tableau public et le parcours de réservation (`GET /book/...` puis
`POST /purchasePlaces`).

| Paramètre | Valeur |
| --- | --- |
| Utilisateurs simultanés | 10 |
| Taux d'apparition | 2 utilisateurs/s |
| Durée | 30 s |
| Serveur | Flask local, port libre |
| Outil | Locust 2.47.0 |

## Résultats

| Requête | Requêtes | Échecs | Médiane | Moyenne | p95 | Max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `POST /showSummary` | 142 | 0 | 11 ms | 11,70 ms | 22 ms | 40,27 ms |
| `GET /book/[competition]/[club]` | 30 | 0 | 9 ms | 9,65 ms | 16 ms | 27,67 ms |
| `POST /purchasePlaces` | 30 | 0 | 8 ms | 8,77 ms | 15 ms | 17,18 ms |
| `GET /points` | 52 | 0 | 8 ms | 8,24 ms | 16 ms | 19,82 ms |
| **Total** | **254** | **0** | **9 ms** | **10,40 ms** | **20 ms** | **40,27 ms** |

Débit moyen : **8,69 requêtes/s**. Taux d'échec HTTP Locust : **0 %**.

Le résumé HTML/console compte 256 requêtes, soit deux `POST /showSummary` de
plus que l'agrégat CSV (254), enregistrées après le dernier relevé périodique.
Les chiffres du tableau reprennent l'agrégat CSV ; aucun des deux relevés
tardifs n'a échoué.

## Analyse et limites

Les temps observés sont inférieurs aux seuils de plusieurs secondes indiqués
dans les spécifications. La campagne utilise le serveur Flask de développement
sur une seule machine ; elle ne prédit pas la capacité en production. Les
caractéristiques CPU/RAM n'ont pas été relevées.

Les résultats bruts sont conservés dans `reports/locust_stats.csv` et
`reports/locust_stats_history.csv`. Le rapport HTML est dans
`reports/locust.html`. Aucun échec ni exception Locust n'a été enregistré.

## Recommandations

- Utiliser un serveur WSGI de production avant tout déploiement réel.
- Persister les réservations si elles doivent survivre au redémarrage du
  processus.
- Refaire la campagne dans un environnement représentatif de la production
  avant d'établir une capacité cible.
