import streamlit as st
import pickle
import pandas as pd
import requests
import time
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

# Load data
movie_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movie_dict)
similarity = pickle.load(open('similarity.pkl', 'rb'))

# Set up API session with retries
session = requests.Session()
retries = Retry(
    total=3,
    backoff_factor=0.5,
    status_forcelist=[429, 500, 502, 503, 504],
    raise_on_status=False
)
adapter = HTTPAdapter(max_retries=retries)
session.mount("http://", adapter)
session.mount("https://", adapter)

# CSS
st.markdown("""
    <style>
    .stApp {
        background-color: black;
        color: white;
    }
    .stApp * {
        color: white !important;
        font-weight: bold;
    }
    div[data-baseweb="select"] > div {
        background-color: black !important;
        color: white !important;
    }
    div[data-baseweb="menu"],
    div[data-baseweb="option"] {
        background-color: black !important;
        color: white !important;
    }
    .stButton > button {
        background-color: black !important;
        color: white !important;
        border: 2px solid white !important;
        padding: 0.5em 1em;
        font-weight: bold;
        transition: 0.3s ease-in-out;
    }
    .stButton > button:hover {
        background-color: #222 !important;
        color: #00f7ff !important;
        border: 2px solid #00f7ff !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title('🎬 Movie Recommender System')

# ✅ Fetch poster image using TMDb API safely
def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=fd0e4bf3b458d6efdeb5c5b775799660"
        response = session.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        if data.get("poster_path"):
            return "https://image.tmdb.org/t/p/w185/" + data["poster_path"]
        else:
            return "https://via.placeholder.com/185x278?text=No+Poster"
    except Exception as e:
        print(f"[ERROR] Could not fetch poster for movie ID {movie_id}: {e}")
        return "https://via.placeholder.com/185x278?text=Error"

# ✅ Recommendation function
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movie_list = sorted(
        list(enumerate(distances)), reverse=True, key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_movies_posters = []

    for i in movie_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        poster_url = fetch_poster(movie_id)
        recommended_movies_posters.append(poster_url)
        time.sleep(0.2)  # Prevent rate limiting

    return recommended_movies, recommended_movies_posters

# Dropdown
selected_movie_name = st.selectbox(
    "Choose a movie to be recommended!",
    movies['title'].values
)

# Button
if st.button('Recommend'):
    with st.spinner("Fetching recommendations..."):
        try:
            names, posters = recommend(selected_movie_name)
            cols = st.columns(5)
            for i in range(5):
                with cols[i]:
                    st.image(posters[i])
                    st.text(names[i])
        except Exception as e:
            st.error(f"Something went wrong: {e}")
