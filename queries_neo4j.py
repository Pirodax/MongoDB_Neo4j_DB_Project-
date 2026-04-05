"""
Queries Neo4j - Questions 14 à 26
Toutes les fonctions retournent une liste de dictionnaires
"""
from db import get_neo4j_driver

driver = get_neo4j_driver()

def run_query(cypher, params={}):
    """Exécute une query Cypher et retourne les résultats"""
    with driver.session() as session:
        results = session.run(cypher, params)
        return [record.data() for record in results]

# Q14 — Acteur ayant joué dans le plus grand nombre de films
def q14_acteur_plus_films():
    return run_query("""
        MATCH (a:Actor)-[:A_JOUE]->(f:Film)
        RETURN a.name AS acteur, count(f) AS nb_films
        ORDER BY nb_films DESC
        LIMIT 1
    """)

# Q15 — Acteurs ayant joué dans les mêmes films qu'Anne Hathaway
def q15_acteurs_avec_anne_hathaway():
    return run_query("""
        MATCH (anne:Actor {name: "Anne Hathaway"})-[:A_JOUE]->(f:Film)<-[:A_JOUE]-(other:Actor)
        WHERE other.name <> "Anne Hathaway"
        RETURN DISTINCT other.name AS acteur, collect(f.title) AS films_en_commun
        ORDER BY acteur
    """)

# Q16 — Acteur ayant joué dans les films totalisant le plus de revenus
def q16_acteur_plus_revenus():
    return run_query("""
        MATCH (a:Actor)-[:A_JOUE]->(f:Film)
        WHERE f.revenue IS NOT NULL AND f.revenue <> ''
        WITH a, sum(toFloat(f.revenue)) AS total_revenue
        RETURN a.name AS acteur, round(total_revenue) AS total_revenue
        ORDER BY total_revenue DESC
        LIMIT 1
    """)

# Q17 — Moyenne des votes
def q17_moyenne_votes():
    return run_query("""
        MATCH (f:Film)
        WHERE f.votes IS NOT NULL
        RETURN round(avg(f.votes)) AS moyenne_votes
    """)

# Q18 — Genre le plus représenté
def q18_genre_plus_represente():
    return run_query("""
        MATCH (f:Film)-[:EST_DE_GENRE]->(g:Genre)
        RETURN g.name AS genre, count(f) AS nb_films
        ORDER BY nb_films DESC
        LIMIT 1
    """)

# Q19 — Films dans lesquels les acteurs ayant joué avec "nous" ont joué
def q19_films_acteurs_projet():
    return run_query("""
        MATCH (me:Actor)-[:A_JOUE]->(f1:Film)<-[:A_JOUE]-(coactor:Actor)
        WHERE me.name IN ["Ludovic", "Prenom2", "Prenom3"]
        AND NOT coactor.name IN ["Ludovic", "Prenom2", "Prenom3"]
        MATCH (coactor)-[:A_JOUE]->(f2:Film)
        RETURN DISTINCT coactor.name AS acteur, f2.title AS film
        ORDER BY acteur
    """)

# Q20 — Réalisateur ayant travaillé avec le plus d'acteurs distincts
def q20_realisateur_plus_acteurs():
    return run_query("""
        MATCH (r:Realisateur)-[:A_REALISE]->(f:Film)<-[:A_JOUE]-(a:Actor)
        RETURN r.name AS realisateur, count(DISTINCT a) AS nb_acteurs
        ORDER BY nb_acteurs DESC
        LIMIT 1
    """)

# Q21 — Films les plus "connectés" (plus d'acteurs en commun avec d'autres films)
def q21_films_plus_connectes():
    return run_query("""
        MATCH (f1:Film)<-[:A_JOUE]-(a:Actor)-[:A_JOUE]->(f2:Film)
        WHERE f1 <> f2
        RETURN f1.title AS film, count(DISTINCT f2) AS nb_films_connectes
        ORDER BY nb_films_connectes DESC
        LIMIT 5
    """)

# Q22 — 5 acteurs ayant joué avec le plus de réalisateurs différents
def q22_acteurs_plus_realisateurs():
    return run_query("""
        MATCH (a:Actor)-[:A_JOUE]->(f:Film)<-[:A_REALISE]-(r:Realisateur)
        RETURN a.name AS acteur, count(DISTINCT r) AS nb_realisateurs
        ORDER BY nb_realisateurs DESC
        LIMIT 5
    """)

# Q23 — Recommander un film à un acteur selon ses genres
def q23_recommandation_film(acteur_name="Tom Hanks"):
    return run_query("""
        MATCH (a:Actor {name: $name})-[:A_JOUE]->(f:Film)-[:EST_DE_GENRE]->(g:Genre)
        WITH a, collect(DISTINCT g.name) AS genres_aimes
        MATCH (f2:Film)-[:EST_DE_GENRE]->(g2:Genre)
        WHERE g2.name IN genres_aimes
        AND NOT (a)-[:A_JOUE]->(f2)
        RETURN DISTINCT f2.title AS film_recommande, 
               collect(DISTINCT g2.name) AS genres,
               f2.revenue AS revenue
        ORDER BY revenue DESC
        LIMIT 5
    """, {"name": acteur_name})

# Q24 — Relation INFLUENCE_PAR entre réalisateurs (genres similaires)
def q24_create_influence_relations():
    run_query("""
        MATCH (r1:Realisateur)-[:A_REALISE]->(f1:Film)-[:EST_DE_GENRE]->(g:Genre)
        <-[:EST_DE_GENRE]-(f2:Film)<-[:A_REALISE]-(r2:Realisateur)
        WHERE r1 <> r2
        WITH r1, r2, count(DISTINCT g) AS genres_communs
        WHERE genres_communs >= 2
        MERGE (r1)-[:INFLUENCE_PAR {genres_communs: genres_communs}]->(r2)
    """)
    return run_query("""
        MATCH (r1:Realisateur)-[rel:INFLUENCE_PAR]->(r2:Realisateur)
        RETURN r1.name AS realisateur, r2.name AS influence_par, rel.genres_communs
        ORDER BY rel.genres_communs DESC
        LIMIT 10
    """)

# Q25 — Chemin le plus court entre deux acteurs
def q25_chemin_plus_court(acteur1="Tom Hanks", acteur2="Scarlett Johansson"):
    return run_query("""
        MATCH path = shortestPath(
            (a1:Actor {name: $acteur1})-[:A_JOUE*]-(a2:Actor {name: $acteur2})
        )
        RETURN [node IN nodes(path) | 
            CASE 
                WHEN node:Actor THEN node.name 
                WHEN node:Film THEN node.title 
                ELSE '' 
            END
        ] AS chemin,
        length(path) AS longueur
    """, {"acteur1": acteur1, "acteur2": acteur2})

# Q26 — Communautés d'acteurs (Louvain via GDS si dispo, sinon clustering manuel)
def q26_communautes_acteurs():
    # Version sans GDS : on liste les acteurs qui travaillent souvent ensemble
    return run_query("""
        MATCH (a1:Actor)-[:A_JOUE]->(f:Film)<-[:A_JOUE]-(a2:Actor)
        WHERE a1.name < a2.name
        WITH a1, a2, count(DISTINCT f) AS films_ensemble
        WHERE films_ensemble >= 2
        RETURN a1.name AS acteur1, a2.name AS acteur2, films_ensemble
        ORDER BY films_ensemble DESC
        LIMIT 10
    """)

# ── Questions Transversales ───────────────────────────────

# Q27 — Films avec genres en commun mais réalisateurs différents
def q27_memes_genres_realisateurs_differents():
    return run_query("""
        MATCH (f1:Film)-[:EST_DE_GENRE]->(g:Genre)<-[:EST_DE_GENRE]-(f2:Film)
        WHERE f1 <> f2 AND f1.director <> f2.director
        RETURN DISTINCT f1.title AS film1, f2.title AS film2, 
               collect(DISTINCT g.name) AS genres_communs
        ORDER BY film1
        LIMIT 10
    """)

# Q28 — Recommander des films à un utilisateur selon les préférences d'un acteur
def q28_recommandation_par_acteur(acteur_name="Leonardo DiCaprio"):
    return run_query("""
        MATCH (a:Actor {name: $name})-[:A_JOUE]->(f:Film)-[:EST_DE_GENRE]->(g:Genre)
        WITH collect(DISTINCT g.name) AS genres_preferes
        MATCH (f2:Film)-[:EST_DE_GENRE]->(g2:Genre)
        WHERE g2.name IN genres_preferes
        RETURN DISTINCT f2.title AS film, 
               collect(DISTINCT g2.name) AS genres,
               f2.revenue AS revenue
        ORDER BY revenue DESC
        LIMIT 5
    """, {"name": acteur_name})

# Q29 — Relation CONCURRENCE entre réalisateurs (films similaires la même année)
def q29_create_concurrence_relations():
    run_query("""
        MATCH (r1:Realisateur)-[:A_REALISE]->(f1:Film)-[:EST_DE_GENRE]->(g:Genre)
        <-[:EST_DE_GENRE]-(f2:Film)<-[:A_REALISE]-(r2:Realisateur)
        WHERE r1 <> r2 AND f1.year = f2.year
        WITH r1, r2, f1.year AS annee, count(DISTINCT g) AS genres_communs
        WHERE genres_communs >= 1
        MERGE (r1)-[:EN_CONCURRENCE {annee: annee}]->(r2)
    """)
    return run_query("""
        MATCH (r1:Realisateur)-[c:EN_CONCURRENCE]->(r2:Realisateur)
        RETURN r1.name AS realisateur1, r2.name AS realisateur2, c.annee AS annee
        ORDER BY annee DESC
        LIMIT 10
    """)

# Q30 — Collaborations fréquentes réalisateurs/acteurs + succès commercial
def q30_collaborations_succes():
    return run_query("""
        MATCH (r:Realisateur)-[:A_REALISE]->(f:Film)<-[:A_JOUE]-(a:Actor)
        WITH r, a, count(f) AS nb_collabs,
             avg(CASE WHEN f.revenue IS NOT NULL AND f.revenue <> '' THEN toFloat(f.revenue) END) AS avg_revenue,
             avg(CASE WHEN f.votes IS NOT NULL AND f.votes <> '' THEN toFloat(f.votes) END) AS avg_votes
        WHERE nb_collabs >= 2
        RETURN r.name AS realisateur, a.name AS acteur,
               nb_collabs,
               round(avg_revenue) AS revenu_moyen,
               round(avg_votes) AS votes_moyens
        ORDER BY nb_collabs DESC, avg_revenue DESC
        LIMIT 10
    """)


if __name__ == "__main__":
    print("Q14 —", q14_acteur_plus_films())
    print("Q17 —", q17_moyenne_votes())
    print("Q18 —", q18_genre_plus_represente())
    print("Q20 —", q20_realisateur_plus_acteurs())
    print("Q25 —", q25_chemin_plus_court())