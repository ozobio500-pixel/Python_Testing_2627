# Rapport de performance — GUDLFT

Date : 04/11/2026

## Scénario Locust

Fichier : `locustfile.py`

Le scénario simule le parcours d'un secrétaire de club :

1. connexion avec un email de club (`POST /showSummary`) ;
2. consultation de la liste des compétitions ;
3. consultation du tableau public des points (`GET /points`) ;
4. réservation d'une place (`GET /book/...` puis `POST /purchasePlaces`).

Paramètres de la campagne :

| Paramètre | Valeur |
| --- | --- |
| Utilisateurs simultanés | 6 |
| Taux d'apparition | 2 utilisateurs/s |
| Durée | 20 s |
| Serveur | Flask, `127.0.0.1:53507` |
| Outil | Locust 2.47.0 |

La campagne a utilisé un port local disponible (53507) afin d'éviter un conflit
avec une instance déjà présente. Le fichier `locustfile.py` conserve le port
5000 par défaut ; le port a été surchargé avec l'option `--host`.

## Commandes

```powershell
# Terminal 1
.\venv\Scripts\python.exe -m flask --app server run --port 53507

# Terminal 2
.\venv\Scripts\locust.exe -f locustfile.py
```

Pour une exécution sans interface web :

```powershell
.\venv\Scripts\locust.exe -f locustfile.py --headless -u 6 -r 2 -t 20s `
  --host http://127.0.0.1:53507 `
  --csv reports\locust --html reports\locust.html
```

## Résultats

| Requête | Requêtes | Échecs | Médiane | Moyenne | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| `POST /showSummary` | 54 | 0 | 8 ms | 10,70 ms | 46,14 ms |
| `GET /book/[competition]/[club]` | 11 | 0 | 6 ms | 6,01 ms | 9,55 ms |
| `POST /purchasePlaces` | 11 | 0 | 6 ms | 5,70 ms | 8,05 ms |
| `GET /points` | 26 | 0 | 7 ms | 8,40 ms | 24,07 ms |
| **Total** | **102** | **0** | **7 ms** | **9,07 ms** | **46,14 ms** |

Débit moyen observé : environ 5,45 requêtes/s.

## Validation des critères

| Critère | Seuil | Résultat | Statut |
| --- | --- | --- | --- |
| Afficher la liste des compétitions | ≤ 5 s | médiane 8 ms, max 46,14 ms | Conforme |
| Mettre à jour les points et confirmer une réservation | ≤ 2 s | médiane 6 ms, max 8,05 ms | Conforme |
| Taux d'échec | 0 % | 0 % | Conforme |

## Artefacts

- `reports/locust.html` : rapport interactif complet ;
- `reports/locust_stats.csv` : statistiques agrégées ;
- `reports/locust_stats_history.csv` : évolution temporelle ;
- `reports/locust_failures.csv` : échecs (aucun) ;
- `reports/locust_exceptions.csv` : exceptions (aucune).
