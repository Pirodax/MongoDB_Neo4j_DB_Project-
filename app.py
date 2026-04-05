import streamlit as st
import matplotlib.pyplot as plt
from queries_mongo import (
    q1_annee_plus_films, q2_films_apres_1999, q3_moyenne_votes_2007,
    q4_histogramme_films_par_annee, q5_genres_disponibles, q6_film_plus_revenu,
    q7_realisateurs_plus_5_films, q8_genre_plus_revenu_moyen,
    q9_top3_par_decennie, q10_film_plus_long_par_genre, q11_create_view,
    q12_correlation_runtime_revenue, q13_duree_moyenne_par_decennie
)
from db import get_mongo_collection, get_neo4j_driver
import json
from queries_neo4j import (
    q14_acteur_plus_films, q15_acteurs_avec_anne_hathaway,
    q16_acteur_plus_revenus, q17_moyenne_votes, q18_genre_plus_represente,
    q19_films_acteurs_projet, q20_realisateur_plus_acteurs,
    q21_films_plus_connectes, q22_acteurs_plus_realisateurs,
    q23_recommandation_film, q24_create_influence_relations,
    q25_chemin_plus_court, q26_communautes_acteurs,
    q27_memes_genres_realisateurs_differents, q28_recommandation_par_acteur,
    q29_create_concurrence_relations, q30_collaborations_succes
)
import pandas as pd

st.set_page_config(page_title="NoSQL Movies Explorer", layout="wide")
st.title("🎬 NoSQL Movies Explorer")
st.caption("Projet MongoDB + Neo4j — ESIEA 2026 - Par Ludovic BERGERON")

# ── Sidebar navigation ─────────────────────────────────────
section = st.sidebar.radio("Navigation", [
    " MongoDB — Statistiques",
    " MongoDB — Visualisations",
    " Neo4j — Acteurs & Films",
    " Neo4j — Analyses Avancées",
    " Questions Transversales",
    " Requêtes Personnalisées"
])

# ══════════════════════════════════════════════════════════
# SECTION 1 — MongoDB Statistiques
# ══════════════════════════════════════════════════════════
if section == " MongoDB — Statistiques":
    st.header("MongoDB — Statistiques")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("Q1 — Année la plus productive")
        res = q1_annee_plus_films()
        if res:
            st.metric("Année", res["_id"], f"{res['count']} films")

    with col2:
        st.subheader("Q2 — Films après 1999")
        st.metric("Nombre de films", q2_films_apres_1999())

    with col3:
        st.subheader("Q3 — Moyenne votes 2007")
        st.metric("Moyenne des votes", f"{q3_moyenne_votes_2007():,}")

    st.divider()

    col4, col5 = st.columns(2)

    with col4:
        st.subheader("Q5 — Genres disponibles")
        genres = q5_genres_disponibles()
        st.write(", ".join(genres))

    with col5:
        st.subheader("Q6 — Film avec le plus de revenus")
        res = q6_film_plus_revenu()
        if res:
            st.metric(res["title"], f"${res['Revenue (Millions)']}M")

    st.divider()

    st.subheader("Q7 — Réalisateurs avec plus de 5 films")
    res = q7_realisateurs_plus_5_films()
    if res:
        df = pd.DataFrame(res).rename(columns={"_id": "Réalisateur", "count": "Nb films"})
        st.dataframe(df, width="stretch")
    else:
        st.info("Aucun réalisateur avec plus de 5 films dans ce dataset.")

    st.divider()

    st.subheader("Q8 — Genre le plus lucratif en moyenne")
    res = q8_genre_plus_revenu_moyen()
    if res:
        st.metric(res["_id"], f"${res['avg_revenue']:.2f}M de revenu moyen")

    st.divider()

    st.subheader("Q9 — Top 3 films par décennie (Metascore)")
    res = q9_top3_par_decennie()
    for decade in res:
        with st.expander(f"Décennie {decade['_id']}"):
            for film in decade["top_films"]:
                st.write(f"**{film['title']}** ({film['year']}) — Metascore: {film['Metascore']}")

    st.divider()

    st.subheader("Q10 — Film le plus long par genre")
    res = q10_film_plus_long_par_genre()
    if res:
        df = pd.DataFrame(res).rename(columns={"_id": "Genre", "title": "Film", "runtime": "Durée (min)"})
        st.dataframe(df, width="stretch")

    st.divider()

    st.subheader("Q11 — Vue MongoDB : Metascore > 80 et Revenue > 50M")
    res = q11_create_view()
    if res:
        df = pd.DataFrame(res)
        st.dataframe(df, width="stretch")
    else:
        st.info("Aucun film ne correspond aux critères.")

# ══════════════════════════════════════════════════════════
# SECTION 2 — MongoDB Visualisations
# ══════════════════════════════════════════════════════════
elif section == " MongoDB — Visualisations":
    st.header("MongoDB — Visualisations")

    st.subheader("Q4 — Nombre de films par année")
    fig = q4_histogramme_films_par_annee()
    st.pyplot(fig)

    st.divider()

    st.subheader("Q12 — Corrélation Durée vs Revenu")
    fig, corr = q12_correlation_runtime_revenue()
    st.pyplot(fig)
    if abs(corr) < 0.3:
        interpretation = "faible — la durée n'influence pas vraiment le revenu"
    elif abs(corr) < 0.6:
        interpretation = "modérée"
    else:
        interpretation = "forte"
    st.info(f"Coefficient de corrélation de Pearson : **{corr}** → corrélation {interpretation}")

    st.divider()

    st.subheader("Q13 — Évolution durée moyenne par décennie")
    fig = q13_duree_moyenne_par_decennie()
    st.pyplot(fig)

# ══════════════════════════════════════════════════════════
# SECTION 3 — Neo4j Acteurs & Films
# ══════════════════════════════════════════════════════════
elif section == " Neo4j — Acteurs & Films":
    st.header("Neo4j — Acteurs & Films")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Q14 — Acteur avec le plus de films")
        res = q14_acteur_plus_films()
        if res:
            st.metric(res[0]["acteur"], f"{res[0]['nb_films']} films")

    with col2:
        st.subheader("Q16 — Acteur avec le plus de revenus")
        res = q16_acteur_plus_revenus()
        if res:
            st.metric(res[0]["acteur"], f"${res[0]['total_revenue']}M")

    st.divider()

    st.subheader("Q15 — Acteurs ayant joué avec Anne Hathaway")
    res = q15_acteurs_avec_anne_hathaway()
    if res:
        df = pd.DataFrame(res)
        df["films_en_commun"] = df["films_en_commun"].apply(lambda x: ", ".join(x))
        st.dataframe(df, width="stretch")
    else:
        st.info("Anne Hathaway non trouvée dans le dataset.")

    st.divider()

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Q17 — Moyenne des votes")
        res = q17_moyenne_votes()
        if res:
            st.metric("Moyenne", f"{int(res[0]['moyenne_votes']):,}")

    with col4:
        st.subheader("Q18 — Genre le plus représenté")
        res = q18_genre_plus_represente()
        if res:
            st.metric(res[0]["genre"], f"{res[0]['nb_films']} films")

    st.divider()

    st.subheader("Q19 — Films des acteurs ayant joué avec les membres du projet")
    res = q19_films_acteurs_projet()
    if res:
        df = pd.DataFrame(res)
        st.dataframe(df, width="stretch")

    st.divider()

    st.subheader("Q20 — Réalisateur avec le plus d'acteurs distincts")
    res = q20_realisateur_plus_acteurs()
    if res:
        st.metric(res[0]["realisateur"], f"{res[0]['nb_acteurs']} acteurs distincts")

    st.divider()

    st.subheader("Q21 — Films les plus connectés")
    res = q21_films_plus_connectes()
    if res:
        df = pd.DataFrame(res)
        st.dataframe(df, width="stretch")

    st.divider()

    st.subheader("Q22 — Top 5 acteurs ayant joué avec le plus de réalisateurs")
    res = q22_acteurs_plus_realisateurs()
    if res:
        df = pd.DataFrame(res)
        st.dataframe(df, width="stretch")

# ══════════════════════════════════════════════════════════
# SECTION 4 — Neo4j Analyses Avancées
# ══════════════════════════════════════════════════════════
elif section == " Neo4j — Analyses Avancées":
    st.header("Neo4j — Analyses Avancées")

    st.subheader("Q23 — Recommandation de film pour un acteur")
    acteur_input = st.text_input("Nom de l'acteur", value="Tom Hanks")
    if acteur_input:
        res = q23_recommandation_film(acteur_input)
        if res:
            df = pd.DataFrame(res)
            df["genres"] = df["genres"].apply(lambda x: ", ".join(x))
            st.dataframe(df, width="stretch")
        else:
            st.warning(f"Acteur '{acteur_input}' non trouvé ou pas de recommandation.")

    st.divider()

    st.subheader("Q24 — Relations INFLUENCE_PAR entre réalisateurs")
    if st.button("Générer les relations d'influence"):
        res = q24_create_influence_relations()
        if res:
            df = pd.DataFrame(res)
            st.dataframe(df, width="stretch")

    st.divider()

    st.subheader("Q25 — Chemin le plus court entre deux acteurs")
    col1, col2 = st.columns(2)
    with col1:
        acteur1 = st.text_input("Acteur 1", value="Tom Hanks")
    with col2:
        acteur2 = st.text_input("Acteur 2", value="Scarlett Johansson")

    if acteur1 and acteur2:
        res = q25_chemin_plus_court(acteur1, acteur2)
        if res:
            chemin = res[0]["chemin"]
            longueur = res[0]["longueur"]
            st.success(f"Chemin trouvé en {longueur} étapes :")
            st.write(" → ".join(chemin))
        else:
            st.warning("Aucun chemin trouvé entre ces deux acteurs.")

    st.divider()

    st.subheader("Q26 — Communautés d'acteurs (collaborations fréquentes)")
    res = q26_communautes_acteurs()
    if res:
        df = pd.DataFrame(res)
        st.dataframe(df, width="stretch")

# ══════════════════════════════════════════════════════════
# SECTION 5 — Questions Transversales
# ══════════════════════════════════════════════════════════
elif section == " Questions Transversales":
    st.header("Questions Transversales MongoDB + Neo4j")

    st.subheader("Q27 — Films avec genres communs mais réalisateurs différents")
    res = q27_memes_genres_realisateurs_differents()
    if res:
        df = pd.DataFrame(res)
        df["genres_communs"] = df["genres_communs"].apply(lambda x: ", ".join(x))
        st.dataframe(df, width="stretch")

    st.divider()

    st.subheader("Q28 — Recommandation selon les préférences d'un acteur")
    acteur_rec = st.text_input("Acteur de référence", value="Leonardo DiCaprio")
    if acteur_rec:
        res = q28_recommandation_par_acteur(acteur_rec)
        if res:
            df = pd.DataFrame(res)
            df["genres"] = df["genres"].apply(lambda x: ", ".join(x))
            st.dataframe(df, width="stretch")

    st.divider()

    st.subheader("Q29 — Relations de concurrence entre réalisateurs")
    if st.button("Générer les relations de concurrence"):
        res = q29_create_concurrence_relations()
        if res:
            df = pd.DataFrame(res)
            st.dataframe(df, width="stretch")

    st.divider()

    st.subheader("Q30 — Collaborations fréquentes et succès commercial")
    res = q30_collaborations_succes()
    if res:
        df = pd.DataFrame(res)
        st.dataframe(df, width="stretch")
    else:
        st.info("Pas assez de collaborations répétées dans ce dataset (102 films).")

# ══════════════════════════════════════════════════════════
# SECTION 6 — Requêtes Personnalisées
# ══════════════════════════════════════════════════════════
elif section == " Requêtes Personnalisées":
    st.header("Requêtes Personnalisées")
    st.caption("Interrogez directement MongoDB ou Neo4j depuis l'interface.")

    tab_mongo, tab_neo4j = st.tabs(["MongoDB", "Neo4j (Cypher)"])

    # ── MongoDB ──────────────────────────────────────────
    with tab_mongo:
        st.subheader("Requête MongoDB")
        mode = st.radio("Mode", ["find (filtre)", "aggregate (pipeline)"], horizontal=True)

        if mode == "find (filtre)":
            st.caption("Entrez un filtre JSON. Exemple : `{\"year\": 2015}` ou `{\"Revenue (Millions)\": {\"$gt\": 100}}`")
            raw = st.text_area("Filtre JSON", value='{"year": 2015}', height=120)
            limit = st.number_input("Limite de résultats", min_value=1, max_value=500, value=20)
            if st.button("Exécuter", key="mongo_find"):
                try:
                    filtre = json.loads(raw)
                    col = get_mongo_collection()
                    results = list(col.find(filtre, {"_id": 0}).limit(limit))
                    if results:
                        st.success(f"{len(results)} document(s) trouvé(s)")
                        st.dataframe(pd.DataFrame(results), width="stretch")
                    else:
                        st.warning("Aucun résultat.")
                except json.JSONDecodeError as e:
                    st.error(f"JSON invalide : {e}")
                except Exception as e:
                    st.error(f"Erreur MongoDB : {e}")
        else:
            st.caption("Entrez un pipeline JSON. Exemple : `[{\"$group\": {\"_id\": \"$Director\", \"count\": {\"$sum\": 1}}}, {\"$sort\": {\"count\": -1}}, {\"$limit\": 5}]`")
            default_pipeline = json.dumps([
                {"$group": {"_id": "$Director", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
                {"$limit": 5}
            ], indent=2)
            raw = st.text_area("Pipeline JSON", value=default_pipeline, height=200)
            if st.button("Exécuter", key="mongo_agg"):
                try:
                    pipeline = json.loads(raw)
                    if not isinstance(pipeline, list):
                        st.error("Le pipeline doit être une liste JSON `[...]`.")
                    else:
                        col = get_mongo_collection()
                        results = list(col.aggregate(pipeline))
                        for r in results:
                            r.pop("_id", None) if "_id" in r and r["_id"] is None else None
                        if results:
                            st.success(f"{len(results)} document(s)")
                            st.dataframe(pd.DataFrame(results), width="stretch")
                        else:
                            st.warning("Aucun résultat.")
                except json.JSONDecodeError as e:
                    st.error(f"JSON invalide : {e}")
                except Exception as e:
                    st.error(f"Erreur MongoDB : {e}")

    # ── Neo4j ─────────────────────────────────────────────
    with tab_neo4j:
        st.subheader("Requête Cypher (Neo4j)")
        st.caption("Entrez une requête Cypher. Les requêtes en lecture seule sont recommandées.")
        default_cypher = "MATCH (a:Actor)-[:A_JOUE]->(f:Film)\nRETURN a.name AS acteur, f.title AS film\nLIMIT 10"
        cypher = st.text_area("Requête Cypher", value=default_cypher, height=160)
        if st.button("Exécuter", key="neo4j_run"):
            try:
                driver = get_neo4j_driver()
                with driver.session() as session:
                    result = session.run(cypher)  # type: ignore[arg-type]
                    records = [dict(r) for r in result]
                driver.close()
                if records:
                    st.success(f"{len(records)} résultat(s)")
                    st.dataframe(pd.DataFrame(records), width="stretch")
                else:
                    st.warning("Requête exécutée — aucun résultat retourné.")
            except Exception as e:
                st.error(f"Erreur Neo4j : {e}")