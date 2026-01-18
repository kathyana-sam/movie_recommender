import streamlit as st
import requests
import re
import ast
from core.model import movies, recommend
from rapidfuzz import process, fuzz

# --- Your TMDB API Key ---
TMDB_API_KEY = "d551d9c95dc0fad19ef024bec15ce62f"
IMG = "https://image.tmdb.org/t/p/w500"

st.set_page_config(page_title="Netflix Movie Recommender", layout="wide")

# --- Netflix Red + Black UI + Animations ---
st.markdown("""
<style>
body { background-color: #000000; color: white; font-family: Arial, Helvetica, sans-serif; }
.netflix-title { text-align: center; color: #e50914; font-size: 48px; font-weight: bold; margin-bottom: 30px; }
.card { background: #141414; padding: 15px; border-radius: 12px; transition: transform 0.3s, box-shadow 0.3s; margin-bottom: 20px; }
.card:hover { transform: scale(1.05); box-shadow: 0px 10px 30px rgba(229,9,20,0.6); }
.stButton>button { background-color: #e50914; color: white; border-radius: 8px; }
.expander-header { cursor: pointer; color: #e50914; font-weight: bold; transition: color 0.3s; }
.expander-header:hover { color: #ff3333; }
.imdb-badge { background-color: #f5c518; color: black; font-weight: bold; padding: 2px 6px; border-radius: 4px; display: inline-block; margin-bottom: 5px; transition: transform 0.3s; }
.imdb-badge:hover { transform: scale(1.2); }
</style>
""", unsafe_allow_html=True)

# --- Centered Title ---
st.markdown("<div class='netflix-title'>🎬 NETFLIX MOVIE RECOMMENDER</div>", unsafe_allow_html=True)
def normalize(text):
    return re.sub(r"[^a-z0-9 ]", "", text.lower())


# =========================================================
# 🔧 CHANGE 1: CLEAN GENRES
# =========================================================
def clean_genres(genre_str):
    try:
        genre_list = ast.literal_eval(genre_str)
        return ", ".join(g["name"] for g in genre_list)
    except:
        return genre_str

movies["clean_genres"] = movies["genres"].apply(clean_genres)

# =========================================================
# 🔧 CHANGE 2: SMART SEARCH (case & punctuation insensitive)
# =========================================================
def normalize(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())

movies["norm_title"] = movies["title"].apply(normalize)

# =========================================================
# 🔧 SMART GOOGLE-STYLE SEARCH BAR (case & punctuation insensitive)
# =========================================================

search_input = st.text_input("🔍 Search a movie")

movie_name = None
if search_input.strip():
    norm_input = normalize(search_input)
    # Fuzzy match without extra boxes
    normalized_titles = movies["norm_title"].tolist()
    match = process.extractOne(
        norm_input,
        normalized_titles,
        scorer=fuzz.WRatio
    )
    if match and match[1] > 60:
        movie_name = movies.iloc[match[2]]["title"]
        st.caption(f"Top match: **{movie_name}**")
    else:
        st.warning("No close match found. Try another title.")

# --- Genre Filter ---
all_genres = sorted(
    set(
        g for sub in movies["clean_genres"]
        for g in sub.split(", ")
    )
)
selected_genres = st.multiselect("Filter by genre", all_genres)

# --- TMDB Poster + Trailer + Rating Fetch ---
def fetch_tmdb(title):
    search = requests.get(
        "https://api.themoviedb.org/3/search/movie",
        params={"api_key": TMDB_API_KEY, "query": title}
    ).json()

    if not search["results"]:
        return None, None, None

    movie = search["results"][0]
    poster = IMG + movie["poster_path"] if movie.get("poster_path") else None
    rating = movie.get("vote_average", None)

    videos = requests.get(
        f"https://api.themoviedb.org/3/movie/{movie['id']}/videos",
        params={"api_key": TMDB_API_KEY}
    ).json()

    trailer = None
    for v in videos.get("results", []):
        if v["site"] == "YouTube" and v["type"] == "Trailer":
            trailer = f"https://www.youtube.com/watch?v={v['key']}"
            break

    return poster, trailer, rating

# --- Recommend Movies ---
if st.button("✨ Recommend Movies") and movie_name:
    results = recommend(movie_name, 8)

    results["clean_genres"] = results["genres"].apply(clean_genres)

    if selected_genres:
        results = results[
            results["clean_genres"].apply(
                lambda x: any(g in x for g in selected_genres)
            )
        ]

    cols = st.columns(4)
    for i, (_, row) in enumerate(results.iterrows()):
        poster, trailer, rating = fetch_tmdb(row["title"])
        with cols[i % 4]:
            st.markdown("<div class='card'>", unsafe_allow_html=True)

            if poster:
                st.image(poster, use_container_width=True)

            st.markdown(f"### {row['title']}")
            st.caption(row["clean_genres"])

            if rating:
                st.markdown(
                    f"<span class='imdb-badge'>IMDb: {rating}/10</span>",
                    unsafe_allow_html=True
                )

            if row["overview"]:
                with st.expander("📖 Overview"):
                    st.markdown(
                        f"<p style='line-height:1.6'>{row['overview']}</p>",
                        unsafe_allow_html=True
                    )

            if trailer:
                st.link_button("▶ Watch Official Trailer", trailer)

            st.markdown("</div>", unsafe_allow_html=True)
