# Rapport de tests — GUDLFT

Date : 04/11/2026

## Environnement

| Élément | Version |
| --- | --- |
| Python | 3.14.8 |
| Flask | 3.1.3 |
| pytest | 9.1.1 |
| pytest-cov | 7.1.0 |
| coverage | 7.16.2 |
| flake8 | 7.4.1 |

## Résultat global

```
45 passed in 0.52s
```

- Tests exécutés : 45
- Échecs : 0
- Couverture de `server.py` : **100 %** (96 instructions, 0 non couverte)
- Objectif demandé : au moins 60 %

Le rapport HTML de couverture est disponible dans `htmlcov/index.html`.

## Organisation des tests

```text
tests/
├── conftest.py
├── unit/
│   ├── test_data_loading.py
│   └── test_clubs.py
├── integration/
│   ├── test_login.py
│   ├── test_booking.py
│   └── test_points_display.py
└── functional/
    └── test_user_journey.py
```

Les fixtures de `conftest.py` rechargent les données JSON et réinitialisent les
réservations avant chaque test, ce qui garantit l'isolation des tests.

## Couverture des anomalies

| Réf. | Scénario testé | Résultat |
| --- | --- | --- |
| BUG-01 | Email inconnu ou absent : redirection vers l'accueil avec message flash, pas d'erreur 500 | Validé |
| BUG-02 | Réservation valide : déduction des points du club et des places de la compétition | Validé |
| BUG-03 | Réservation supérieure aux places disponibles : refusée | Validé |
| BUG-04 | Réservation supérieure au solde de points : refusée | Validé |
| BUG-05 | Plus de 12 places sur une réservation ou en cumulé : refusée ; 12 exactement : accepté | Validé |
| BUG-06 | Accès direct ou réservation sur une compétition passée : bloqué, lien masqué | Validé |
| Cas supplémentaire | Accès direct à une compétition complète : formulaire de réservation bloqué | Validé |

Cas limites supplémentaires couverts : nombre de places vide, non numérique,
nul ou négatif, club inconnu, compétition inconnue, compétition complète.

## Fonctionnalité — tableau public des points

La route `GET /points` est accessible sans authentification. Elle affiche tous
les clubs triés par points décroissants, sans exposer les adresses email, avec
un lien de retour vers l'accueil. Elle est également liée depuis la page de
connexion et la page d'accueil après connexion.

## Commandes de validation

```powershell
# Tests
.\venv\Scripts\python.exe -m pytest

# Tests et couverture HTML
.\venv\Scripts\python.exe -m pytest --cov=. --cov-report=term-missing --cov-report=html

# Qualité PEP 8
.\venv\Scripts\python.exe -m flake8 --exclude=venv .
```

## Qualité du code

`flake8 --exclude=venv .` ne remonte aucune erreur sur les fichiers Python du
projet.
