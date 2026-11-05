# Rapport de performance — GUDLFT

Date d'exécution : 5 novembre 2026

## 1. Objectif

Mesurer les temps de réponse des routes d'accueil, de connexion et du tableau
public des points sous une charge légère sur le serveur de développement Flask.

## 2. Environnement et paramètres

- Windows, Python 3.14.8
- Flask 3.1.3 (serveur de développement)
- Locust 2.47.0
- 10 utilisateurs, taux d'apparition de 2 utilisateurs/seconde, durée de 30 s
- Hôte local : `127.0.0.1`, port libre attribué au lancement

## 3. Scénario

Le scénario Locust pondère les tâches avec les poids 3:1:1 : accueil, connexion
avec `john@simplylift.co` et consultation du classement. Cela vise une
répartition respective de 60 %, 20 % et 20 % ; la répartition réellement
observée dépend de la durée et des temps d'attente des utilisateurs.

## 4. Résultats

| Route | Requêtes | Échecs | Médiane | Moyenne | p95 | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| `GET /` | 89 | 0 | 7 ms | 8,30 ms | 13 ms | 20,94 ms |
| `POST /showSummary` | 20 | 0 | 8 ms | 9,66 ms | 23 ms | 22,80 ms |
| `GET /points` | 30 | 0 | 9 ms | 10,21 ms | 15 ms | 42,97 ms |
| **Total** | **139** | **0** | **8 ms** | **8,91 ms** | **15 ms** | **42,97 ms** |

- Débit moyen : **4,76 requêtes/s**.
- Taux d'échec HTTP Locust : **0 %**.
- Répartition observée : accueil 64,0 %, connexion 14,4 %, classement 21,6 %.

Les résultats bruts sont conservés dans `reports/locust_stats.csv` et
`reports/locust_stats_history.csv`. Le rapport Locust HTML est dans
`reports/locust.html` ; les fichiers d'échecs et d'exceptions ne signalent
aucun incident.

## 5. Analyse et limites

Les temps mesurés pour les trois routes sont très inférieurs aux seuils de
plusieurs secondes du guide fonctionnel. Cette campagne ne teste pas le POST de
réservation : elle ne permet donc pas de conclure sur le temps de mise à jour
des points et des places. Les résultats proviennent du serveur Flask de
développement sur une seule machine ; ils ne constituent pas une mesure de
capacité de production. Les caractéristiques CPU/RAM n'ont pas été relevées.

## 6. Recommandations

- Utiliser un serveur WSGI de production avant tout déploiement réel.
- Persister les réservations, actuellement conservées en mémoire, si elles
  doivent survivre au redémarrage du processus.
- Refaire une campagne incluant le parcours de réservation et un environnement
  représentatif de la production avant de fixer une capacité cible.
