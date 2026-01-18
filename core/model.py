import pandas as pd
from .preprocess import preprocess_movies

# Load everything ONCE (important for Streamlit)
movies, cosine_sim, indices = preprocess_movies("data/movies.csv")


def recommend(title, n=8):
    title = title.lower()

    if title not in indices:
        return pd.DataFrame(columns=['title', 'overview', 'genres'])

    idx = indices[title]

    # Similarity scores
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    # Skip the movie itself
    sim_scores = sim_scores[1:n+1]

    movie_indices = [i[0] for i in sim_scores]

    return movies.iloc[movie_indices][['title', 'overview', 'genres']]
