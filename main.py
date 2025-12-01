from scraper import scrape_imdb_top_movies
from recommender import recomment_movies
import os

def run_agent():
    print("Starting Movie Recommendation Agent...")

    # Scrape movie data
    scrape_imdb_top_movies(limit=50)

    # check if data exists
    if not os.path.exists("data/movies.csv"):
        print("Movie data not found. Exiting.")
        return
    
    recommendations = recomment_movies(user_min_rating=8.0, top_n=10)

    if recommendations is not None:
        print("\n Agent finished successfully! Here are your recommendations:")
        print(recommendations.title.to_string(index=False))

if __name__ == "__main__":
    run_agent()