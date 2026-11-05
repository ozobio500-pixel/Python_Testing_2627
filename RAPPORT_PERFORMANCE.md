# Rapport de performance — GUDLFT

Date d'exécution : 5 novembre 2026

## 1. Objectif

Mesurer les temps de réponse du parcours de connexion, du classement public et
de réservation sous une charge légère sur le serveur de développement Flask.

## 2. Environnement et paramètres

- Windows, Python 3.14.8
- Flask 3.1.3 (serveur de développement)
- Locust 2.47.0
- 10 utilisateurs, taux d'apparition de 2 utilisateurs/seconde, durée de 30 s
- Hôte local : `127.0.0.1`, port libre attribué au lancement

## 3. Scénario

Le scénario choisit aléatoirement un email de club et pondère les tâches pour
la consultation des compétitions, du classement public et la réservation d'une
place. Les utilisateurs consultent `GET /book/...` puis envoient le formulaire
à `POST /purchasePlaces`.

## 4. Résultats

| Route | Requêtes | Échecs | Médiane | Moyenne | p95 | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| `POST /showSummary` | 142 | 0 | 11 ms | 11,70 ms | 22 ms | 40,27 ms |
| `GET /book/[competition]/[club]` | 30 | 0 | 9 ms | 9,65 ms | 16 ms | 27,67 ms |
| `POST /purchasePlaces` | 30 | 0 | 8 ms | 8,77 ms | 15 ms | 17,18 ms |
| `GET /points` | 52 | 0 | 8 ms | 8,24 ms | 16 ms | 19,82 ms |
| **Total** | **254** | **0** | **9 ms** | **10,40 ms** | **20 ms** | **40,27 ms** |

- Débit moyen : **8,69 requêtes/s**.
- Taux d'échec HTTP Locust : **0 %**.
- Le rapport HTML, le fichier d'historique et les CSV sont produits par la même
  campagne de 30 secondes.
- Le résumé HTML/console compte 256 requêtes, soit deux `POST /showSummary`
  de plus que l'agrégat CSV (254), enregistrées après le dernier relevé
  périodique. Le tableau ci-dessus reprend l'agrégat CSV ; aucun de ces deux
  relevés tardifs n'a échoué.

Les résultats bruts sont conservés dans `reports/locust_stats.csv` et
`reports/locust_stats_history.csv`. Le rapport Locust HTML est dans
`reports/locust.html` ; les fichiers d'échecs et d'exceptions ne signalent
aucun incident.

## 5. Analyse et limites

Les temps mesurés pour les routes testées sont très inférieurs aux seuils de
plusieurs secondes du guide fonctionnel. Les résultats proviennent du serveur
Flask de développement sur une seule machine ; ils ne constituent pas une
mesure de capacité de production. Les caractéristiques CPU/RAM n'ont pas été
relevées.

## 6. Recommandations

- Utiliser un serveur WSGI de production avant tout déploiement réel.
- Persister les réservations, actuellement conservées en mémoire, si elles
  doivent survivre au redémarrage du processus.
- Refaire une campagne incluant le parcours de réservation et un environnement
  représentatif de la production avant de fixer une capacité cible.
