import requests
from bs4 import BeautifulSoup
import pandas as pd
import os

def scrape_imdb_top_movies(limit=50):
    url = "https://www.imdb.com/chart/top/"
    headers = {"User-Agent": "Mozilla/5.0"}
    print("\n Starting IMDB Top Movies scrape...")

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        raise Exception(f"Failed to load page {url}")
        print(" Failed to access IMDB")
        return
    
    soup = BeautifulSoup(response.text, 'html.parser')

    movies = []

    movie_items = soup.select("li.ipc-metadata-list-summary-item")

    for item in movie_items[:limit]:
        title = item.select_one("h3.ipc-title__text").text.strip()
        meta = item.select("span.cli-title-metadata-item")

        year = meta[0].text if len(meta) > 0 else "N/A"
        rating = item.select_one("span.ipc-rating-star--rating")

        rating = rating.text if rating else "N/A"

        movies.append({
            "title": title,
            "year": year,
            "rating": rating
        })

    if len(movies) == 0:
        print(" No movies found. IMDB layout may have changed again.")
        return

    df = pd.DataFrame(movies)

    os.makedirs("data", exist_ok=True)
    df.to_csv("data/movies.csv", index=False)

    print(f"{len(movies)} movies scraped and saved to data/movies.csv")

if __name__ == "__main__":
    scrape_imdb_top_movies()



