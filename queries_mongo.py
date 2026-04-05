import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from db import get_mongo_collection

col = get_mongo_collection()

# Q1 — Année avec le plus grand nombre de films
def q1_annee_plus_films():
    pipeline = [
        {"$group": {"_id": "$year", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 1}
    ]
    result = list(col.aggregate(pipeline))
    return result[0] if result else None

# Q2 — Nombre de films sortis après 1999
def q2_films_apres_1999():
    return col.count_documents({"year": {"$gt": 1999}})

# Q3 — Moyenne des votes des films sortis en 2007
def q3_moyenne_votes_2007():
    pipeline = [
        {"$match": {"year": 2007}},
        {"$group": {"_id": None, "moyenne_votes": {"$avg": "$Votes"}}}
    ]
    result = list(col.aggregate(pipeline))
    return round(result[0]["moyenne_votes"], 2) if result else None

# Q4 — Histogramme nombre de films par année
def q4_histogramme_films_par_annee():
    pipeline = [
        {"$group": {"_id": "$year", "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}}
    ]
    data = list(col.aggregate(pipeline))
    df = pd.DataFrame(data).rename(columns={"_id": "Année", "count": "Nombre de films"})
    fig, ax = plt.subplots(figsize=(14, 5))
    ax.bar(df["Année"], df["Nombre de films"], color="steelblue")
    ax.set_title("Nombre de films par année")
    ax.set_xlabel("Année")
    ax.set_ylabel("Nombre de films")
    plt.tight_layout()
    return fig

# Q5 — Genres disponibles (distincts)
def q5_genres_disponibles():
    genres_raw = col.distinct("genre")
    genres = set()
    for g in genres_raw:
        for part in g.split(","):
            genres.add(part.strip())
    return sorted(genres)

# Q6 — Film avec le plus de revenu
def q6_film_plus_revenu():
    pipeline = [
        {"$match": {"Revenue (Millions)": {"$nin": [None, ""]}}},
        {"$addFields": {"revenue_num": {"$toDouble": "$Revenue (Millions)"}}},
        {"$sort": {"revenue_num": -1}},
        {"$limit": 1},
        {"$project": {"title": 1, "Revenue (Millions)": 1, "_id": 0}}
    ]
    result = list(col.aggregate(pipeline))
    return result[0] if result else None

# Q7 — Réalisateurs ayant réalisé plus de 5 films
def q7_realisateurs_plus_5_films():
    pipeline = [
        {"$group": {"_id": "$Director", "count": {"$sum": 1}}},
        {"$match": {"count": {"$gt": 5}}},
        {"$sort": {"count": -1}}
    ]
    return list(col.aggregate(pipeline))

# Q8 — Genre rapportant en moyenne le plus de revenus
def q8_genre_plus_revenu_moyen():
    pipeline = [
        {"$match": {"Revenue (Millions)": {"$exists": True, "$ne": None}}},
        {"$project": {
            "genres": {"$split": ["$genre", ","]},
            "revenue": "$Revenue (Millions)"
        }},
        {"$unwind": "$genres"},
        {"$group": {
            "_id": {"$trim": {"input": "$genres"}},
            "avg_revenue": {"$avg": "$revenue"}
        }},
        {"$sort": {"avg_revenue": -1}},
        {"$limit": 1}
    ]
    result = list(col.aggregate(pipeline))
    return result[0] if result else None

# Q9 — 3 films les mieux notés (Metascore) par décennie
def q9_top3_par_decennie():
    pipeline = [
        {"$match": {"Metascore": {"$exists": True, "$ne": None}}},
        {"$addFields": {
            "decennie": {
                "$concat": [
                    {"$toString": {"$multiply": [{"$floor": {"$divide": ["$year", 10]}}, 10]}},
                    "s"
                ]
            }
        }},
        {"$sort": {"Metascore": -1}},
        {"$group": {
            "_id": "$decennie",
            "top_films": {"$push": {"title": "$title", "Metascore": "$Metascore", "year": "$year"}}
        }},
        {"$project": {
            "top_films": {"$slice": ["$top_films", 3]}
        }},
        {"$sort": {"_id": 1}}
    ]
    return list(col.aggregate(pipeline))

# Q10 — Film le plus long par genre
def q10_film_plus_long_par_genre():
    pipeline = [
        {"$match": {"Runtime (Minutes)": {"$exists": True, "$ne": None}}},
        {"$project": {
            "genres": {"$split": ["$genre", ","]},
            "title": 1,
            "runtime": "$Runtime (Minutes)"
        }},
        {"$unwind": "$genres"},
        {"$sort": {"runtime": -1}},
        {"$group": {
            "_id": {"$trim": {"input": "$genres"}},
            "title": {"$first": "$title"},
            "runtime": {"$first": "$runtime"}
        }},
        {"$sort": {"_id": 1}}
    ]
    return list(col.aggregate(pipeline))

# Q11 — Vue MongoDB : films avec Metascore > 80 ET Revenue > 50M
def q11_create_view():
    db = col.database
    # Supprimer la vue si elle existe déjà
    if "films_top" in db.list_collection_names():
        db.drop_collection("films_top")
    db.command({
        "create": "films_top",
        "viewOn": "films",
        "pipeline": [
            {"$match": {
                "Metascore": {"$gt": 80},
                "Revenue (Millions)": {"$gt": 50}
            }}
        ]
    })
    return list(db["films_top"].find({}, {"title": 1, "Metascore": 1, "Revenue (Millions)": 1, "_id": 0}))

# Q12 — Corrélation Runtime vs Revenue
def q12_correlation_runtime_revenue():
    pipeline = [
        {"$match": {
            "Runtime (Minutes)": {"$nin": [None, ""]},
            "Revenue (Millions)": {"$nin": [None, ""]}
        }},
        {"$project": {"runtime": "$Runtime (Minutes)", "revenue": "$Revenue (Millions)"}}
    ]
    data = list(col.aggregate(pipeline))
    df = pd.DataFrame(data)
    df["runtime"] = pd.to_numeric(df["runtime"], errors="coerce")
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")
    df = df.dropna(subset=["runtime", "revenue"])
    corr = df["runtime"].corr(df["revenue"])

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(df["runtime"], df["revenue"], alpha=0.4, color="steelblue")
    ax.set_title(f"Corrélation Runtime vs Revenue (r = {corr:.2f})")
    ax.set_xlabel("Durée (minutes)")
    ax.set_ylabel("Revenu (millions $)")
    # Ligne de tendance
    import numpy as np
    z = np.polyfit(df["runtime"], df["revenue"], 1)
    p = np.poly1d(z)
    ax.plot(sorted(df["runtime"]), p(sorted(df["runtime"])), "r--", linewidth=1.5)
    plt.tight_layout()
    return fig, round(corr, 4)

# Q13 — Évolution durée moyenne des films par décennie
def q13_duree_moyenne_par_decennie():
    pipeline = [
        {"$match": {"Runtime (Minutes)": {"$exists": True, "$ne": None}}},
        {"$addFields": {
            "decennie": {"$multiply": [{"$floor": {"$divide": ["$year", 10]}}, 10]}
        }},
        {"$group": {
            "_id": "$decennie",
            "avg_runtime": {"$avg": "$Runtime (Minutes)"}
        }},
        {"$sort": {"_id": 1}}
    ]
    data = list(col.aggregate(pipeline))
    df = pd.DataFrame(data).rename(columns={"_id": "Décennie", "avg_runtime": "Durée moyenne (min)"})

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df["Décennie"], df["Durée moyenne (min)"], marker="o", color="steelblue", linewidth=2)
    ax.set_title("Évolution de la durée moyenne des films par décennie")
    ax.set_xlabel("Décennie")
    ax.set_ylabel("Durée moyenne (minutes)")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig