from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

BLEU = RGBColor(0x1F, 0x3A, 0x5F)
GRIS = RGBColor(0x44, 0x44, 0x44)
VERT = RGBColor(0x2E, 0x7D, 0x32)
ROUGE = RGBColor(0xC6, 0x28, 0x28)

def titre_slide(titre, sous_titre=None):
    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.title.text = titre
    s.shapes.title.text_frame.paragraphs[0].font.size = Pt(36)
    s.shapes.title.text_frame.paragraphs[0].font.color.rgb = BLEU
    if sous_titre:
        s.placeholders[1].text = sous_titre
    return s

def slide_bullets(titre, points):
    s = prs.slides.add_slide(prs.slide_layouts[1])
    s.shapes.title.text = titre
    s.shapes.title.text_frame.paragraphs[0].font.size = Pt(28)
    s.shapes.title.text_frame.paragraphs[0].font.color.rgb = BLEU
    tf = s.placeholders[1].text_frame
    tf.text = points[0]
    for p in points[1:]:
        tf.add_paragraph().text = p
    for para in tf.paragraphs:
        para.font.size = Pt(18)
        para.font.color.rgb = GRIS
    return s

def slide_tableau(titre, entetes, lignes, largeurs=None):
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = titre
    s.shapes.title.text_frame.paragraphs[0].font.size = Pt(28)
    s.shapes.title.text_frame.paragraphs[0].font.color.rgb = BLEU
    rows, cols = len(lignes) + 1, len(entetes)
    table = s.shapes.add_table(rows, cols, Inches(0.5), Inches(1.5),
                               Inches(12.3), Inches(0.4 * rows)).table
    if largeurs:
        for j, w in enumerate(largeurs):
            table.columns[j].width = Inches(w)
    for j, e in enumerate(entetes):
        table.cell(0, j).text = e
        for para in table.cell(0, j).text_frame.paragraphs:
            para.font.bold = True
            para.font.size = Pt(14)
            para.font.color.rgb = BLEU
    for i, ligne in enumerate(lignes, start=1):
        for j, val in enumerate(ligne):
            table.cell(i, j).text = str(val)
            for para in table.cell(i, j).text_frame.paragraphs:
                para.font.size = Pt(12)
                para.font.color.rgb = GRIS
    return s

# ---------- SLIDES ----------
titre_slide("Rapport de Performance — GUDLFT",
            "Tests de charge avec Locust\nFlask + JSON · POC plateforme de réservation")

slide_bullets("Objectifs du test de performance", [
    "Mesurer le comportement de l'application sous charge",
    "Identifier les goulots d'étranglement (lecture/écriture JSON)",
    "Vérifier la stabilité : taux d'erreur sous charge",
    "Estimer la capacité maximale supportée par le POC",
    "Fournir des recommandations d'optimisation",
])

slide_bullets("Outil : Locust", [
    "Outil Python de test de charge distribué",
    "Scénarios décrits en Python (classes User / TaskSet)",
    "Interface web temps réel : http://localhost:8089",
    "Métriques : requêtes/s, temps de réponse (médiane, p95, p99), taux d'erreur",
])

slide_tableau("Scénarios simulés",
    ["Scénario", "Poids", "Actions"],
    [
        ["Consultation", "3", "Accueil → /showSummary (GET)"],
        ["Connexion club", "2", "POST /showSummary avec email valide"],
        ["Réservation", "2", "GET /book/<competition>/<club>"],
        ["Achat de places", "1", "POST /purchasePlaces (happy path)"],
        ["Erreur contrôlée", "1", "POST avec places insuffisantes (sad path)"],
    ])

slide_tableau("Plan de charge",
    ["Étape", "Utilisateurs", "Durée", "Objectif"],
    [
        ["Smoke test", "5", "1 min", "Valider le scénario Locust"],
        ["Montée en charge", "10 → 50", "3 min", "Observer la dégradation"],
        ["Palier", "50", "5 min", "Mesurer la stabilité"],
        ["Pic", "100", "2 min", "Tester la limite du POC"],
    ])

slide_tableau("Indicateurs suivis",
    ["Métrique", "Description", "Seuil cible"],
    [
        ["RPS", "Requêtes par seconde", "> 20"],
        ["Temps médian", "50 % des requêtes", "< 200 ms"],
        ["p95", "95 % des requêtes", "< 500 ms"],
        ["p99", "99 % des requêtes", "< 1 s"],
        ["Taux d'erreur", "Réponses HTTP 4xx/5xx", "< 1 %"],
        ["Utilisateurs max", "Avant dégradation", "À déterminer"],
    ])

slide_tableau("Résultats — à compléter après exécution",
    ["Indicateur", "Valeur mesurée", "Statut"],
    [
        ["Requêtes totales", "…", "…"],
        ["RPS moyen", "…", "…"],
        ["Temps médian", "…", "…"],
        ["p95", "…", "…"],
        ["p99", "…", "…"],
        ["Taux d'erreur", "…", "…"],
        ["Utilisateurs max stables", "…", "…"],
    ])

slide_bullets("Analyse attendue (points d'attention)", [
    "Les fichiers JSON sont lus/écrits à chaque requête → risque de contention",
    "Pas de cache → temps de réponse proportionnel à la taille des fichiers",
    "Écritures concurrentes → risque de corruption ou d'erreurs 500",
    "Flask en mode dev (mono-thread) → limite rapidement la charge",
    "Recommandations : cache en mémoire, verrou d'écriture, serveur WSGI (gunicorn/waitress)",
])

slide_bullets("Recommandations d'optimisation", [
    "Passer en production : gunicorn ou waitress (multi-workers)",
    "Ajouter un cache (functools.lru_cache ou Flask-Caching) sur les lectures JSON",
    "Protéger les écritures JSON par un verrou (threading.Lock)",
    "Limiter la taille des fichiers JSON / envisager une vraie base (SQLite)",
    "Surveiller p95/p99, pas seulement la moyenne",
])

slide_tableau(
    "Commandes de lancement",
    ["Action", "Commande"],
    [
        ["Lancer Locust (web)", "locust -f locustfile.py"],
        ["Mode headless", "locust -f locustfile.py --headless -u 50 -r 5 -t 5m"],
        ["Export CSV", "locust -f locustfile.py --headless -u 50 -r 5 -t 5m --csv=resultats"],
        ["Ouvrir l'interface", "http://localhost:8089"],
    ],
)

slide_bullets("Conclusion", [
    "Le POC GUDLFT supporte une charge modérée (à confirmer par les mesures)",
    "Les limites viennent surtout du stockage JSON et du serveur de dev",
    "Les optimisations proposées permettent de viser une charge plus élevée",
    "Rapport à joindre au rapport de test pour la revue QA",
])

prs.save("Rapport_Performance_GUDLFT.pptx")
print("OK -> Rapport_Performance_GUDLFT.pptx")