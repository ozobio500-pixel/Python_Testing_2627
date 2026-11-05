# Rapport de tests — GUDLFT

Date d'exécution : 5 novembre 2026

## Objectif

Vérifier les parcours principaux et les erreurs attendues pour les réservations,
la connexion et le classement public des clubs.

## Environnement

- Windows
- Python 3.14.8
- Flask 3.1.3
- pytest 9.1.1
- pytest-cov / coverage 7.16.2
- flake8 7.4.1
- Données de test chargées depuis `clubs.json` et `competitions.json`

Les outils de validation ont été exécutés depuis l'environnement Python déjà
installé dans le dossier parent du projet.

## Résultats

- **63 tests réussis, 0 échec**
- **Couverture de `server.py` : 100 % (96 instructions)**
- **flake8 : aucune erreur** pour `server.py` et `tests/`

## Scénarios couverts

- Page d'accueil et connexion avec une adresse valide ou inconnue.
- Réservation valide avec confirmation.
- Refus d'une quantité nulle ou non numérique.
- Refus d'une compétition passée ou complète.
- Limite de 12 places et vérification du solde de points et des places restantes.
- Accès à une compétition avec un club ou un nom de compétition inconnu.
- Accès direct à une compétition disponible, passée ou complète.
- Réservations avec un club ou une compétition inconnus.
- Consultation de `/points` et déconnexion via `/logout`.

## Commandes de validation

Depuis `Python_Testing_2627\`, dans l'environnement Python du dossier parent :

```powershell
..\venv\Scripts\python.exe -m pytest tests/ -v
..\venv\Scripts\python.exe -m pytest --cov=server --cov-report=term-missing tests/
..\venv\Scripts\python.exe -m flake8 server.py tests/
```

## Conclusion

Tous les scénarios automatisés réussissent. La couverture mesurée concerne
`server.py`; elle ne représente pas une couverture de l'ensemble des templates
ou des autres fichiers du projet.
