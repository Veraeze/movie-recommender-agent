import streamlit as st
import pandas as pd
import requests
from config import OMDB_API_KEY

st.set_page_config(page_title="Movie Recommendation Agent", layout="wide")

st.title("Movie Recommendation Agent")
st.write("Discover movies tailored to your preferences!")

# Load movie data
@st.cache_data
def load_data():
    df = pd.read_csv("data/movies.csv")
    return df

df = load_data()
STOCK_POSTER = "assets/stock_poster.png"

# OMDb API integration
@st.cache_data
def get_movie_details(title):
    url = f"http://www.omdbapi.com/?t={title}&apikey={OMDB_API_KEY}"
    response = requests.get(url)
    data = response.json()

    if data.get('Response') == 'True':
        return {
            "poster": data.get("Poster", "N/A"),
            "plot": data.get("Plot", ""),
            "genre": data.get("Genre", ""),
            "runtime": data.get("Runtime", ""),
            "director": data.get("Director", ""),
            "actors": data.get("Actors", ""),
        }
    else:
        return None

# Sidebar for user input
st.sidebar.header("Select Movie")

selected_title = st.sidebar.selectbox("Choose a movie", df["title"].unique())

year_range = st.sidebar.slider(
    "Filter by year",
    int(df["year"].min()),
    int(df["year"].max()),
    (int(df["year"].min()), int(df["year"].max()))
)

min_rating = st.sidebar.slider("Minimum rating", 0.0, 10.0, 0.0, 0.1)

# Check if selected movie meets the filters
selected_movie_row = df[df["title"] == selected_title]

if selected_movie_row.empty:
    st.warning("Selected movie not found in the dataset.")
    st.stop()

selected_movie_year = selected_movie_row.iloc[0]["year"]
selected_movie_rating = selected_movie_row.iloc[0]["rating"]

if not (year_range[0] <= selected_movie_year <= year_range[1]) or selected_movie_rating < min_rating:
    st.warning("The selected movie does not meet the current filter criteria. Please adjust your filters or select another movie.")
    st.stop()

# Apply filters
filtered_df = df[
    (df["year"].between(year_range[0], year_range[1])) &
    (df["rating"] >= min_rating)
]

# Get details of selected movie
movie_data = selected_movie_row.iloc[0]
details = get_movie_details(selected_title)

# Display movie details
col1, col2 = st.columns([1, 2])

with col1:
    poster_url = details["poster"] if details and details["poster"] != "N/A" else STOCK_POSTER
    st.image(poster_url, width=150)
with col2:
    st.subheader(f"{movie_data['title']} ({movie_data['year']})")
    st.write(f"Rating: {movie_data['rating']}")

    if details:
        st.write(f"**Genre:** {details['genre']}")
        st.write(f"**Runtime:** {details['runtime']}")
        st.write(f"**Director:** {details['director']}")
        st.write(f"**Actors:** {details['actors']}")
        st.write(f"**Plot:** {details['plot']}")

# Recommendations   
st.subheader("Recommended Movies")

recommended = filtered_df[
    (abs(filtered_df["year"] - movie_data["year"]) <= 3) &
    (abs(filtered_df["rating"] - movie_data["rating"]) <= 0.5) &
    (filtered_df["title"] != selected_title)
].sort_values(by="rating", ascending=False).head(6)

if recommended.empty:
    st.write("No recommendations found based on the current filters.")
else:
    cols = st.columns(3)
    for idx, row in enumerate(recommended.itertuples()):
        col = cols[idx % 3]
        details = get_movie_details(row.title)
        with col:
            poster_url = details["poster"] if details and details["poster"] != "N/A" else STOCK_POSTER
            st.image(poster_url, width=150)
            st.write(f"**{row.title} ({row.year})**")
            st.write(f"Rating: {row.rating}")

    # Download buttons for recommendations
    st.download_button(
        "Download Recommendations as CSV",
        recommended.to_csv(index=False),
        file_name="movie_recommendations.csv",
    )
    st.download_button(
        "Download Recommendations as TXT",
        recommended.to_string(index=False),
        file_name="movie_recommendations.txt",
    )

# Top movies section
st.subheader("Top Rated Movies")
top_movies = df.sort_values(by="rating", ascending=False).head(9)

cols = st.columns(3)
for idx, row in enumerate(top_movies.itertuples()):
    col = cols[idx % 3]
    details = get_movie_details(row.title)
    with col:
        poster_url = details["poster"] if details and details["poster"] != "N/A" else STOCK_POSTER
        st.image(poster_url, width=150)
        st.write(f"**{row.title} ({row.year})**")
        st.write(f"Rating: {row.rating}")
