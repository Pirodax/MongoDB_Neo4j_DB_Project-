"""
Script d'import : MongoDB -> Neo4j
Crée les noeuds Film, Actor, Realisateur et les relations
"""
from db import get_mongo_collection, get_neo4j_driver

col = get_mongo_collection()
driver = get_neo4j_driver()

# ── Helpers ───────────────────────────────────────────────
def split_list(value):
    """Split une string CSV en liste propre"""
    if not value:
        return []
    return [x.strip() for x in value.split(",") if x.strip()]

# ── Reset complet (optionnel, utile pour relancer proprement) ──
def clear_db(tx):
    tx.run("MATCH (n) DETACH DELETE n")

# ── Créer noeuds Film ─────────────────────────────────────
def create_films(tx, film):
    tx.run("""
        MERGE (f:Film {id: $id})
        SET f.title     = $title,
            f.year      = $year,
            f.votes     = $votes,
            f.revenue   = $revenue,
            f.rating    = $rating,
            f.director  = $director
    """, 
        id       = str(film.get("_id", "")),
        title    = film.get("title", ""),
        year     = film.get("year", 0),
        votes    = film.get("Votes", 0),
        revenue  = film.get("Revenue (Millions)", 0.0),
        rating   = film.get("rating", ""),
        director = film.get("Director", "")
    )

# ── Créer noeuds Actor + relation A_JOUE ─────────────────
def create_actors(tx, film):
    actors = split_list(film.get("Actors", ""))
    for actor in actors:
        tx.run("""
            MERGE (a:Actor {name: $name})
            WITH a
            MATCH (f:Film {id: $film_id})
            MERGE (a)-[:A_JOUE]->(f)
        """, name=actor, film_id=str(film.get("_id", "")))

# ── Créer noeuds Realisateur + relation A_REALISE ────────
def create_directors(tx, film):
    director = film.get("Director", "").strip()
    if not director:
        return
    tx.run("""
        MERGE (r:Realisateur {name: $name})
        WITH r
        MATCH (f:Film {id: $film_id})
        MERGE (r)-[:A_REALISE]->(f)
    """, name=director, film_id=str(film.get("_id", "")))

# ── Créer noeuds Genre + relation EST_DE_GENRE ───────────
def create_genres(tx, film):
    genres = split_list(film.get("genre", ""))
    for genre in genres:
        tx.run("""
            MERGE (g:Genre {name: $name})
            WITH g 
            MATCH (f:Film {id: $film_id})
            MERGE (f)-[:EST_DE_GENRE]->(g)
        """, name=genre, film_id=str(film.get("_id", "")))

# ── Membres du projet (Q du sujet) ───────────────────────
def create_project_members(tx):
    members = ["Ludo"]
    # On les attache au premier film dispo
    film = col.find_one()
    film_id = str(film["_id"]) if film else None
    for member in members:
        tx.run("""
            MERGE (a:Actor {name: $name})
            WITH a
            MATCH (f:Film {id: $film_id})
            MERGE (a)-[:A_JOUE]->(f)
        """, name=member, film_id=film_id)

# ── Main ──────────────────────────────────────────────────
if __name__ == "__main__":
    films = list(col.find())
    print(f"📦 {len(films)} films à importer...")

    with driver.session() as session:
        # Reset
        session.execute_write(clear_db)
        print("[\_/] Base Neo4j vidée")

        # Import film par film
        for i, film in enumerate(films):
            session.execute_write(create_films, film)
            session.execute_write(create_actors, film)
            session.execute_write(create_directors, film)
            session.execute_write(create_genres, film)
            if (i + 1) % 10 == 0:
                print(f"  [V] {i+1}/{len(films)} films importés")

        # Membres du projet
        session.execute_write(create_project_members)
        print("👥 Membres du projet ajoutés")

        # Stats finales
        def count_label(tx, label):
            return tx.run(f"MATCH (n:{label}) RETURN count(n) AS c").single()["c"]

        films_count     = session.execute_read(count_label, "Film")
        actors_count    = session.execute_read(count_label, "Actor")
        directors_count = session.execute_read(count_label, "Realisateur")
        genres_count    = session.execute_read(count_label, "Genre")
        print(f"\n📊 Résultat Neo4j :")
        print(f"   Films       : {films_count}")
        print(f"   Acteurs     : {actors_count}")
        print(f"   Réalisateurs: {directors_count}")
        print(f"   Genres      : {genres_count}")

    driver.close()
    print("\n✅ Import terminé !")