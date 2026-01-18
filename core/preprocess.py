import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def preprocess_movies(csv_path="data/movies.csv"):
    # Load dataset
    movies = pd.read_csv(csv_path)

    # Keep only required columns
    movies = movies[['title', 'overview', 'genres']]

    # Clean missing data
    movies['title'] = movies['title'].astype(str)
    movies['overview'] = movies['overview'].fillna('')
    movies['genres'] = movies['genres'].fillna('')

    # Combine text features
    movies['features'] = movies['overview'] + " " + movies['genres']

    # TF-IDF (memory-safe for 48k movies)
    tfidf = TfidfVectorizer(
        stop_words='english',
        max_features=12000
    )
    tfidf_matrix = tfidf.fit_transform(movies['features'])

    # Cosine similarity
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

    # Title → index mapping
    indices = pd.Series(
        movies.index,
        index=movies['title'].str.lower()
    ).drop_duplicates()

    return movies, cosine_sim, indices
