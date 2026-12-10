# Plan de test — GUDLFT

**Version :** 1.0  
**Date :** 26 novembre 2026  
**Application :** plateforme de réservation de compétitions GUDLFT

## 1. Objectif

Définir les vérifications permettant de confirmer que les fonctions principales
de GUDLFT fonctionnent correctement, y compris les cas d'erreur et les limites
de réservation, avant livraison.

## 2. Périmètre

Le plan couvre :

- le chargement des clubs et des compétitions depuis les fichiers JSON ;
- la recherche des clubs et des compétitions ;
- la détermination des compétitions passées et réservables ;
- la connexion, les réservations et le tableau public des points ;
- le parcours complet d'un utilisateur qui effectue une réservation.

Les tests de charge Locust sont suivis séparément dans le rapport de
performance.

## 3. Stratégie

| Niveau | But | Fichiers concernés | Cas prévus |
| --- | --- | --- | ---: |
| P1 — Unitaire | Vérifier les fonctions de données et les règles métier isolément | `tests/unit/test_data_loading.py`, `tests/unit/test_clubs.py` | 14 |
| P2 — Fonctionnel | Vérifier un parcours utilisateur complet | `tests/functional/test_user_journey.py` | 1 |
| P3 — Intégration | Vérifier les routes Flask et leurs interactions avec les données | `tests/integration/` | 30 |

Les tests sont automatisés avec `pytest`. Les fixtures de `tests/conftest.py`
réinitialisent les données et les réservations pour limiter les effets entre
tests.

## 4. Cas de tests unitaires

| ID | Vérification | Résultat attendu |
| --- | --- | --- |
| UT-01 | Charger les clubs | La liste contient les clubs attendus et les champs requis. |
| UT-02 | Charger les compétitions | La liste contient des compétitions et les champs requis. |
| UT-03 | Vérifier l'indépendance des données chargées | Modifier le résultat d'un chargement ne modifie pas le suivant. |
| UT-04 | Charger les données depuis un autre répertoire courant | Les deux listes sont chargées sans dépendre du répertoire courant. |
| UT-05 | Vérifier le fichier JSON des clubs | Le JSON est lisible et contient la clé `clubs`. |
| UT-06 | Rechercher un club par e-mail connu | Le club correspondant est retourné. |
| UT-07 | Rechercher un club par e-mail inconnu | La fonction retourne `None`. |
| UT-08 | Rechercher un club par nom connu | Le club correspondant est retourné. |
| UT-09 | Rechercher un club par nom inconnu | La fonction retourne `None`. |
| UT-10 | Rechercher une compétition connue | La compétition correspondante est retournée. |
| UT-11 | Rechercher une compétition inconnue | La fonction retourne `None`. |
| UT-12 | Déterminer si une compétition est passée | Une date antérieure à la date courante est considérée passée. |
| UT-13 | Déterminer si une compétition future est passée | Une date future n'est pas considérée passée. |
| UT-14 | Vérifier les conditions de réservation | Une compétition future avec des places est réservable ; une compétition passée ou complète ne l'est pas. |

## 5. Autres scénarios couverts

Les tests d'intégration et fonctionnels vérifient notamment :

- e-mail valide, inconnu ou manquant, ainsi que la déconnexion ;
- réservation valide et mise à jour des points et des places ;
- limite de 12 places, y compris les réservations cumulées ;
- solde insuffisant, places insuffisantes, entrée invalide et compétition passée ;
- compétition complète, club ou compétition inconnus ;
- accès public au classement des points et tri décroissant ;
- enchaînement connexion → consultation → réservation → vérification du solde.

## 6. Environnement et exécution

- Système : Windows / PowerShell
- Python : 3.14.8
- Environnement virtuel : `venv`
- Framework de test : `pytest`

Depuis la racine du dépôt, avec l'environnement virtuel actif :

```powershell
# P1 — tests unitaires
.\venv\Scripts\python.exe -m pytest tests\unit\ -v

# P2 — test fonctionnel
.\venv\Scripts\python.exe -m pytest tests\functional\ -v

# P3 — tests d'intégration
.\venv\Scripts\python.exe -m pytest tests\integration\ -v
```

La couverture s'applique à `server.py`; le seuil minimal de 60 % est vérifié
automatiquement. Le rapport détaillé est aussi écrit dans `htmlcov\`.

```powershell
.\venv\Scripts\python.exe -m pytest --cov=server --cov-report=term-missing --cov-report=html
```

Pour exécuter les trois niveaux ensemble :

```powershell
.\venv\Scripts\python.exe -m pytest -v
```

## 7. Critères d'acceptation

- Tous les tests unitaires, d'intégration et fonctionnels passent.
- Aucun scénario d'erreur ne provoque une erreur HTTP 500 inattendue.
- Une réservation refusée ne modifie ni les points du club ni les places
  disponibles.
- Une réservation acceptée met correctement à jour les points et les places.
- Les données de test restent isolées entre les exécutions.

## 8. Résultat de l'exécution unitaire

Exécution effectuée le 26 novembre 2026 : **14 tests unitaires réussis, 0 échec**
en 0,10 seconde.

Le bilan de l'ensemble des tests est consigné séparément dans
[`rapport_tests.md`](./rapport_tests.md).
