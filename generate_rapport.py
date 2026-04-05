"""
Génère le rapport Word du projet NoSQL ESIEA 2026
"""
from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import datetime

doc = Document()

# ── Styles de base ────────────────────────────────────────
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)

# Marges
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.8)

def h1(text):
    p = doc.add_heading(text, level=1)
    p.runs[0].font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)
    return p

def h2(text):
    p = doc.add_heading(text, level=2)
    p.runs[0].font.color.rgb = RGBColor(0x2E, 0x74, 0xB5)
    return p

def h3(text):
    return doc.add_heading(text, level=3)

def para(text, bold=False, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    return p

def code_block(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    # Fond gris clair via shading
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'F2F2F2')
    pPr.append(shd)
    return p

def bullet(text):
    p = doc.add_paragraph(text, style='List Bullet')
    return p

def separator():
    doc.add_paragraph()

# ══════════════════════════════════════════════════════════
# PAGE DE GARDE
# ══════════════════════════════════════════════════════════
doc.add_paragraph()
doc.add_paragraph()

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("Rapport de Projet NoSQL")
run.bold = True
run.font.size = Pt(26)
run.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run2 = subtitle.add_run("MongoDB + Neo4j — Exploration et Interrogation\nde Bases de Données NoSQL avec Python")
run2.font.size = Pt(14)
run2.font.color.rgb = RGBColor(0x2E, 0x74, 0xB5)

doc.add_paragraph()
doc.add_paragraph()

info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.add_run("ESIEA — 4ème année Informatique\n").bold = True
info.add_run("Année universitaire 2024 – 2025\n")
info.add_run("\nAuteur : Ludovic BERGERON\n")
info.add_run("Date : avril 2026")

doc.add_page_break()

# ══════════════════════════════════════════════════════════
# SOMMAIRE (manuel)
# ══════════════════════════════════════════════════════════
h1("Table des matières")
toc_items = [
    "1. Introduction et objectifs",
    "2. Architecture et structure du projet",
    "3. Connexion aux bases de données",
    "4. Base de données MongoDB — Questions 1 à 13",
    "5. Base de données Neo4j — Questions 14 à 26",
    "6. Questions transversales — Questions 27 à 30",
    "7. Bonnes pratiques appliquées",
    "8. Difficultés rencontrées et solutions",
    "9. Conclusion",
]
for item in toc_items:
    bullet(item)

doc.add_page_break()

# ══════════════════════════════════════════════════════════
# 1. INTRODUCTION
# ══════════════════════════════════════════════════════════
h1("1. Introduction et objectifs")

para(
    "Ce projet s'inscrit dans le cadre du cours NoSQL Databases de 4ème année à l'ESIEA. "
    "L'objectif est de se familiariser avec deux paradigmes de bases de données NoSQL radicalement "
    "différents : MongoDB, une base orientée document, et Neo4j, une base orientée graphe."
)
para(
    "Le projet consiste à développer une application Python complète avec Streamlit capable de :"
)
bullet("Se connecter à MongoDB et Neo4j via des drivers Python officiels")
bullet("Interroger MongoDB avec des agrégations complexes (questions 1 à 13)")
bullet("Importer les données de MongoDB vers Neo4j et créer un graphe de relations")
bullet("Interroger Neo4j avec le langage Cypher (questions 14 à 26)")
bullet("Répondre à des questions transversales combinant les deux bases (questions 27 à 30)")
bullet("Visualiser les résultats avec Matplotlib, Seaborn et des tableaux Streamlit")

separator()

# ══════════════════════════════════════════════════════════
# 2. ARCHITECTURE
# ══════════════════════════════════════════════════════════
h1("2. Architecture et structure du projet")

para(
    "Le projet suit une architecture modulaire en séparant clairement les responsabilités de chaque fichier, "
    "conformément aux bonnes pratiques recommandées dans le sujet."
)

separator()
h2("2.1 Structure des fichiers")

# Tableau structure
table = doc.add_table(rows=1, cols=2)
table.style = 'Light Shading Accent 1'
hdr = table.rows[0].cells
hdr[0].text = 'Fichier'
hdr[1].text = 'Rôle'
for cell in hdr:
    cell.paragraphs[0].runs[0].bold = True

rows_data = [
    ('db.py', 'Connexion aux bases MongoDB et Neo4j via variables d\'environnement'),
    ('queries_mongo.py', 'Toutes les requêtes MongoDB (Q1 à Q13) avec agrégations et visualisations'),
    ('queries_neo4j.py', 'Toutes les requêtes Cypher Neo4j (Q14 à Q30)'),
    ('import_to_neo4j.py', 'Script d\'import : lit MongoDB, crée nœuds et relations dans Neo4j'),
    ('app.py', 'Interface Streamlit — affichage de toutes les questions'),
    ('.env', 'Variables d\'environnement (URI, credentials) — non versionné'),
    ('requirements.txt', 'Dépendances Python du projet'),
]
for f, r in rows_data:
    row = table.add_row().cells
    row[0].text = f
    row[1].text = r

separator()
h2("2.2 Jeu de données")
para(
    "Les données proviennent du fichier movies.json fourni sur Moodle. Ce fichier contient environ "
    "1 000 films avec les champs : title, year, genre, Director, Actors, Revenue (Millions), "
    "Runtime (Minutes), Votes, Metascore et rating. La base MongoDB est nommée entertainment "
    "et la collection films."
)

doc.add_page_break()

# ══════════════════════════════════════════════════════════
# 3. CONNEXION
# ══════════════════════════════════════════════════════════
h1("3. Connexion aux bases de données")

para(
    "Les informations de connexion sont externalisées dans un fichier .env chargé avec python-dotenv, "
    "ce qui évite de stocker des credentials dans le code source."
)

h2("3.1 MongoDB")
code_block(
    "from pymongo import MongoClient\n"
    "import os\n\n"
    "def get_mongo_collection():\n"
    "    client = MongoClient(os.getenv('MONGO_URI'))\n"
    "    db = client['entertainment']\n"
    "    return db['films']"
)

h2("3.2 Neo4j")
para(
    "La connexion Neo4j utilise le protocole bolt:// (instance standalone) avec authentification."
)
code_block(
    "from neo4j import GraphDatabase\n\n"
    "def get_neo4j_driver():\n"
    "    return GraphDatabase.driver(\n"
    "        os.getenv('NEO4J_URI', ''),\n"
    "        auth=(os.getenv('NEO4J_USER', ''), os.getenv('NEO4J_PASSWORD', ''))\n"
    "    )"
)
para(
    "Note : le schéma bolt:// est nécessaire pour une instance Neo4j standalone. "
    "L'utilisation de neo4j:// provoquerait une erreur Unable to retrieve routing information "
    "car ce schéma est réservé aux clusters Neo4j avec routage."
)

doc.add_page_break()

# ══════════════════════════════════════════════════════════
# 4. MONGODB
# ══════════════════════════════════════════════════════════
h1("4. Base de données MongoDB — Questions 1 à 13")

para(
    "Les requêtes MongoDB utilisent principalement le framework d'agrégation ($group, $sort, $match, "
    "$project, $unwind, $addFields) pour répondre aux questions analytiques."
)

questions_mongo = [
    ("Q1 — Année avec le plus grand nombre de films",
     "$group sur year, tri décroissant, $limit 1.",
     '{"$group": {"_id": "$year", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}, {"$limit": 1}'),

    ("Q2 — Nombre de films sortis après 1999",
     "Filtrage simple avec count_documents.",
     'col.count_documents({"year": {"$gt": 1999}})'),

    ("Q3 — Moyenne des votes des films de 2007",
     "$match sur year=2007 puis $avg sur Votes.",
     '{"$match": {"year": 2007}}, {"$group": {"_id": None, "moyenne": {"$avg": "$Votes"}}}'),

    ("Q4 — Histogramme films par année",
     "Agrégation + visualisation Matplotlib (bar chart).",
     "fig, ax = plt.subplots(); ax.bar(df['Année'], df['Nombre de films'])"),

    ("Q5 — Genres disponibles",
     "distinct() sur le champ genre, puis split sur ',' pour obtenir les genres atomiques.",
     "col.distinct('genre')"),

    ("Q6 — Film avec le plus de revenu",
     "$toDouble sur Revenue (Millions), tri décroissant, $limit 1.",
     '{"$addFields": {"revenue_num": {"$toDouble": "$Revenue (Millions)"}}}, {"$sort": {"revenue_num": -1}}'),

    ("Q7 — Réalisateurs ayant réalisé plus de 5 films",
     "$group sur Director, $match count > 5.",
     '{"$group": {"_id": "$Director", "count": {"$sum": 1}}}, {"$match": {"count": {"$gt": 5}}}'),

    ("Q8 — Genre rapportant le plus en moyenne",
     "$unwind des genres après $split, puis $avg sur Revenue.",
     '{"$unwind": "$genres"}, {"$group": {"_id": "$genres", "avg_revenue": {"$avg": "$revenue"}}}'),

    ("Q9 — Top 3 films par décennie (Metascore)",
     "Calcul de la décennie via $floor($divide(year,10))*10, $push dans un tableau, $slice.",
     '{"$project": {"decennie": {"$multiply": [{"$floor": {"$divide": ["$year", 10]}}, 10]}}},\n'
     '{"$group": {"_id": "$decennie", "top_films": {"$push": {...}}}},\n'
     '{"$project": {"top_films": {"$slice": ["$top_films", 3]}}}'),

    ("Q10 — Film le plus long par genre",
     "$unwind des genres, tri par runtime décroissant, $first.",
     '{"$sort": {"runtime": -1}}, {"$group": {"_id": "$genres", "title": {"$first": "$title"}}}'),

    ("Q11 — Vue MongoDB (Metascore > 80 et Revenue > 50M)",
     "Création d'une vue MongoDB avec db.command('create', viewOn='films', pipeline=[...]).",
     'db.command({"create": "films_top", "viewOn": "films",\n'
     '  "pipeline": [{"$match": {"Metascore": {"$gt": 80}, "Revenue": {"$gt": 50}}}]})'),

    ("Q12 — Corrélation Runtime / Revenue",
     "Conversion en DataFrame Pandas, calcul de corrélation de Pearson, nuage de points + droite de régression.",
     "corr = df['runtime'].corr(df['revenue'])  # r ≈ 0.19\n"
     "np.polyfit(df['runtime'], df['revenue'], 1)  # droite de tendance"),

    ("Q13 — Évolution durée moyenne par décennie",
     "Groupement par décennie, $avg sur Runtime, courbe linéaire Matplotlib.",
     '{"$group": {"_id": "$decennie", "avg_runtime": {"$avg": "$Runtime (Minutes)"}}}'),
]

for title_q, desc, snippet in questions_mongo:
    h2(title_q)
    para(desc)
    code_block(snippet)
    separator()

doc.add_page_break()

# ══════════════════════════════════════════════════════════
# 5. NEO4J
# ══════════════════════════════════════════════════════════
h1("5. Base de données Neo4j — Questions 14 à 26")

h2("5.1 Import des données MongoDB vers Neo4j")
para(
    "Le script import_to_neo4j.py lit tous les films depuis MongoDB et crée le graphe Neo4j. "
    "Quatre types de nœuds sont créés, ainsi que des relations entre eux :"
)

# Tableau nœuds
table2 = doc.add_table(rows=1, cols=3)
table2.style = 'Light Shading Accent 1'
hdr2 = table2.rows[0].cells
hdr2[0].text = 'Nœud'
hdr2[1].text = 'Propriétés'
hdr2[2].text = 'Source'
for cell in hdr2:
    cell.paragraphs[0].runs[0].bold = True

nodes_data = [
    ('Film', '_id, title, year, Votes, Revenue, rating, director', 'MongoDB films'),
    ('Actor', 'name (distinct)', 'Champ Actors de MongoDB'),
    ('Realisateur', 'name', 'Champ Director de MongoDB'),
    ('Genre', 'name', 'Champ genre de MongoDB'),
]
for n, p, s in nodes_data:
    row = table2.add_row().cells
    row[0].text = n
    row[1].text = p
    row[2].text = s

separator()
para("Les relations créées sont :")
bullet("(Actor)-[:A_JOUE]->(Film)")
bullet("(Realisateur)-[:A_REALISE]->(Film)")
bullet("(Film)-[:EST_DE_GENRE]->(Genre)")

separator()
h2("5.2 Requêtes Cypher — Questions 14 à 26")

questions_neo4j = [
    ("Q14 — Acteur ayant joué dans le plus grand nombre de films",
     "MATCH (a:Actor)-[:A_JOUE]->(f:Film)\nRETURN a.name AS acteur, count(f) AS nb_films\nORDER BY nb_films DESC LIMIT 1"),

    ("Q15 — Acteurs ayant joué avec Anne Hathaway",
     "MATCH (anne:Actor {name: 'Anne Hathaway'})-[:A_JOUE]->(f:Film)<-[:A_JOUE]-(other:Actor)\nWHERE other.name <> 'Anne Hathaway'\nRETURN DISTINCT other.name AS acteur, collect(f.title) AS films_en_commun"),

    ("Q16 — Acteur avec le plus de revenus cumulés",
     "MATCH (a:Actor)-[:A_JOUE]->(f:Film)\nWHERE f.revenue IS NOT NULL\nWITH a, sum(toFloat(f.revenue)) AS total\nRETURN a.name AS acteur, round(total) AS total_revenue\nORDER BY total DESC LIMIT 1"),

    ("Q17 — Moyenne des votes",
     "MATCH (f:Film) WHERE f.votes IS NOT NULL\nRETURN round(avg(f.votes)) AS moyenne_votes"),

    ("Q18 — Genre le plus représenté",
     "MATCH (f:Film)-[:EST_DE_GENRE]->(g:Genre)\nRETURN g.name AS genre, count(f) AS nb_films\nORDER BY nb_films DESC LIMIT 1"),

    ("Q19 — Films des acteurs ayant joué avec les membres du projet",
     "MATCH (me:Actor)-[:A_JOUE]->(f1:Film)<-[:A_JOUE]-(coactor:Actor)\nWHERE me.name IN ['Ludovic', ...]\nMATCH (coactor)-[:A_JOUE]->(f2:Film)\nRETURN DISTINCT coactor.name, f2.title"),

    ("Q20 — Réalisateur ayant travaillé avec le plus d'acteurs distincts",
     "MATCH (r:Realisateur)-[:A_REALISE]->(f:Film)<-[:A_JOUE]-(a:Actor)\nRETURN r.name, count(DISTINCT a) AS nb_acteurs\nORDER BY nb_acteurs DESC LIMIT 1"),

    ("Q21 — Films les plus connectés",
     "MATCH (f1:Film)<-[:A_JOUE]-(a:Actor)-[:A_JOUE]->(f2:Film)\nWHERE f1 <> f2\nRETURN f1.title, count(DISTINCT f2) AS nb_films_connectes\nORDER BY nb_films_connectes DESC LIMIT 5"),

    ("Q22 — Top 5 acteurs ayant joué avec le plus de réalisateurs",
     "MATCH (a:Actor)-[:A_JOUE]->(f:Film)<-[:A_REALISE]-(r:Realisateur)\nRETURN a.name, count(DISTINCT r) AS nb_realisateurs\nORDER BY nb_realisateurs DESC LIMIT 5"),

    ("Q23 — Recommandation de film à un acteur",
     "MATCH (a:Actor {name: $name})-[:A_JOUE]->(f:Film)-[:EST_DE_GENRE]->(g:Genre)\nWITH a, collect(DISTINCT g.name) AS genres_aimes\nMATCH (f2:Film)-[:EST_DE_GENRE]->(g2:Genre)\nWHERE g2.name IN genres_aimes AND NOT (a)-[:A_JOUE]->(f2)\nRETURN DISTINCT f2.title, collect(DISTINCT g2.name) AS genres\nORDER BY f2.revenue DESC LIMIT 5"),

    ("Q24 — Relation INFLUENCE_PAR entre réalisateurs",
     "MATCH (r1:Realisateur)-[:A_REALISE]->(f1:Film)-[:EST_DE_GENRE]->(g:Genre)\n<-[:EST_DE_GENRE]-(f2:Film)<-[:A_REALISE]-(r2:Realisateur)\nWHERE r1 <> r2\nWITH r1, r2, count(DISTINCT g) AS genres_communs\nWHERE genres_communs >= 2\nMERGE (r1)-[:INFLUENCE_PAR {genres_communs: genres_communs}]->(r2)"),

    ("Q25 — Chemin le plus court entre deux acteurs",
     "MATCH path = shortestPath(\n  (a1:Actor {name: 'Tom Hanks'})-[:A_JOUE*]-(a2:Actor {name: 'Scarlett Johansson'})\n)\nRETURN [node IN nodes(path) | CASE WHEN node:Actor THEN node.name\n  WHEN node:Film THEN node.title END] AS chemin,\nlength(path) AS longueur"),

    ("Q26 — Communautés d'acteurs",
     "MATCH (a1:Actor)-[:A_JOUE]->(f:Film)<-[:A_JOUE]-(a2:Actor)\nWHERE a1.name < a2.name\nWITH a1, a2, count(DISTINCT f) AS films_ensemble\nWHERE films_ensemble >= 2\nRETURN a1.name, a2.name, films_ensemble\nORDER BY films_ensemble DESC LIMIT 10"),
]

for title_q, snippet in questions_neo4j:
    h3(title_q)
    code_block(snippet)
    separator()

doc.add_page_break()

# ══════════════════════════════════════════════════════════
# 6. QUESTIONS TRANSVERSALES
# ══════════════════════════════════════════════════════════
h1("6. Questions transversales — Questions 27 à 30")

para(
    "Ces questions combinent les données MongoDB et Neo4j pour des analyses plus complexes."
)

questions_trans = [
    ("Q27 — Films avec genres communs mais réalisateurs différents",
     "MATCH (f1:Film)-[:EST_DE_GENRE]->(g:Genre)<-[:EST_DE_GENRE]-(f2:Film)\nWHERE f1 <> f2 AND f1.director <> f2.director\nRETURN DISTINCT f1.title, f2.title, collect(DISTINCT g.name) AS genres_communs\nORDER BY f1.title LIMIT 10"),

    ("Q28 — Recommandation de films selon les préférences d'un acteur",
     "MATCH (a:Actor {name: $name})-[:A_JOUE]->(f:Film)-[:EST_DE_GENRE]->(g:Genre)\nWITH collect(DISTINCT g.name) AS genres_preferes\nMATCH (f2:Film)-[:EST_DE_GENRE]->(g2:Genre)\nWHERE g2.name IN genres_preferes\nRETURN DISTINCT f2.title, collect(DISTINCT g2.name), f2.revenue\nORDER BY f2.revenue DESC LIMIT 5"),

    ("Q29 — Relation EN_CONCURRENCE entre réalisateurs",
     "MATCH (r1:Realisateur)-[:A_REALISE]->(f1:Film)-[:EST_DE_GENRE]->(g:Genre)\n<-[:EST_DE_GENRE]-(f2:Film)<-[:A_REALISE]-(r2:Realisateur)\nWHERE r1 <> r2 AND f1.year = f2.year\nWITH r1, r2, f1.year AS annee, count(DISTINCT g) AS genres_communs\nWHERE genres_communs >= 1\nMERGE (r1)-[:EN_CONCURRENCE {annee: annee}]->(r2)"),

    ("Q30 — Collaborations réalisateurs/acteurs et succès commercial",
     "MATCH (r:Realisateur)-[:A_REALISE]->(f:Film)<-[:A_JOUE]-(a:Actor)\nWITH r, a, count(f) AS nb_collabs, avg(toFloat(f.revenue)) AS avg_revenue\nWHERE nb_collabs >= 2\nRETURN r.name, a.name, nb_collabs, round(avg_revenue) AS revenu_moyen\nORDER BY nb_collabs DESC LIMIT 10"),
]

for title_q, snippet in questions_trans:
    h2(title_q)
    code_block(snippet)
    separator()

doc.add_page_break()

# ══════════════════════════════════════════════════════════
# 7. BONNES PRATIQUES
# ══════════════════════════════════════════════════════════
h1("7. Bonnes pratiques appliquées")

h2("7.1 Environnement virtuel")
para("Un environnement virtuel Python .venv a été utilisé pour isoler les dépendances du projet.")
code_block("python3 -m venv .venv\nsource .venv/bin/activate\npip install -r requirements.txt")

h2("7.2 Gestion des dépendances")
para("Le fichier requirements.txt liste les bibliothèques nécessaires avec leurs versions exactes :")
code_block("pymongo==4.16.0\nneo4j==6.1.0\nstreamlit==1.55.0\npandas==2.3.3\npython-dotenv==1.2.2")

h2("7.3 Sécurité des credentials")
para(
    "Les informations de connexion (URI, user, password) sont stockées dans un fichier .env "
    "non versionné. Le fichier python-dotenv charge ces variables au démarrage."
)

h2("7.4 Organisation modulaire du code")
para(
    "Le code est séparé en modules logiques : db.py pour les connexions, queries_mongo.py "
    "et queries_neo4j.py pour les requêtes, import_to_neo4j.py pour le pipeline d'import, "
    "et app.py pour l'interface Streamlit."
)

h2("7.5 Interface utilisateur Streamlit")
para(
    "L'application Streamlit présente les résultats de toutes les questions dans des onglets "
    "organisés par thème (MongoDB, Neo4j, Transversales). Les résultats tabulaires sont "
    "affichés avec st.dataframe() et les visualisations avec st.pyplot()."
)

doc.add_page_break()

# ══════════════════════════════════════════════════════════
# 8. DIFFICULTÉS ET SOLUTIONS
# ══════════════════════════════════════════════════════════
h1("8. Difficultés rencontrées et solutions")

difficulties = [
    (
        "Erreur de routage Neo4j (ServiceUnavailable)",
        "L'utilisation du schéma neo4j:// (bolt+routing) sur une instance standalone provoquait "
        "une erreur Unable to retrieve routing information.",
        "Remplacement du schéma par bolt:// dans le fichier .env pour cibler directement l'instance "
        "sans passer par le protocole de routage cluster."
    ),
    (
        "Import des données MongoDB vers Neo4j",
        "Le script d'import devait gérer les valeurs nulles, les listes d'acteurs séparées par "
        "des virgules, et éviter les doublons de nœuds.",
        "Utilisation systématique de MERGE au lieu de CREATE dans les requêtes Cypher pour garantir "
        "l'unicité des nœuds. Fonction split_list() pour normaliser les listes CSV."
    ),
    (
        "Syntaxe Cypher — WITH invalide",
        "Une instruction WITH a members = ['Ludovic'] était invalide (reste de code de debug).",
        "Correction : remplacement par WITH a seul, la clause WITH ne peut pas contenir d'affectation."
    ),
    (
        "Dépréciation Streamlit use_container_width",
        "Streamlit 1.55 a déprécié le paramètre use_container_width au profit de width='stretch'.",
        "Remplacement global dans app.py de use_container_width=True par width='stretch'."
    ),
    (
        "Déploiement en local pour la démonstration",
        "Neo4j était initialement hébergé sur une machine du groupe via Tailscale (IP VPN), "
        "rendant le projet non démontrable sans connexion réseau.",
        "Migration vers une instance Neo4j locale via Docker, avec mise à jour du .env en bolt://localhost:7687."
    ),
]

for title_d, problem, solution in difficulties:
    h2(title_d)
    p = doc.add_paragraph()
    p.add_run("Problème : ").bold = True
    p.add_run(problem)
    p2 = doc.add_paragraph()
    p2.add_run("Solution : ").bold = True
    p2.add_run(solution)
    separator()

doc.add_page_break()

# ══════════════════════════════════════════════════════════
# 9. CONCLUSION
# ══════════════════════════════════════════════════════════
h1("9. Conclusion")

para(
    "Ce projet a permis d'explorer deux paradigmes NoSQL complémentaires à travers un cas concret "
    "d'analyse cinématographique. MongoDB s'est révélé particulièrement adapté aux requêtes analytiques "
    "sur des documents (agrégations, statistiques, vues), tandis que Neo4j excelle pour les analyses "
    "de réseau (chemins, communautés, relations d'influence)."
)

para(
    "L'application Streamlit développée répond aux 30 questions du sujet et offre une interface "
    "interactive permettant d'explorer les données des deux bases. Le pipeline d'import MongoDB → Neo4j "
    "garantit la cohérence des données entre les deux systèmes."
)

para(
    "Les bonnes pratiques appliquées (environnement virtuel, séparation des modules, gestion sécurisée "
    "des credentials, documentation) assurent la reproductibilité et la maintenabilité du projet."
)

separator()
para(
    "Technologies utilisées : Python 3.10, MongoDB 7, Neo4j 6.1 (Docker), "
    "Streamlit 1.55, Pandas, Matplotlib, python-dotenv.",
    italic=True
)

# ── Sauvegarde ────────────────────────────────────────────
output_path = "/home/ludo/cours_prog/4A/SQL/Projet/Rapport_NoSQL_BERGERON_Ludovic.docx"
doc.save(output_path)
print(f"Rapport généré : {output_path}")
