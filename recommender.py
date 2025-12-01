import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler

def recomment_movies(user_min_rating=8.0, top_n=10):
    print("\n Starting movie recommendation process...")

    # Load the scraped movie data
    df = pd.read_csv("data/movies.csv")

    if df.empty:
        print("No movie data available for recommendations.")
        return
    
    # convert rating to numeric
    df["rating"] = pd.to_numeric(df["rating"], errors='coerce')
    df = df.dropna(subset=["rating"])

    # normalize ratings
    scaler = MinMaxScaler()
    df["rating_scaled"] = scaler.fit_transform(df[["rating"]])

    # create similarity matrix
    similarity_matrix = cosine_similarity(df[["rating_scaled"]])

    # filter movies by user preference
    preferred_movies = df[df["rating"] >= user_min_rating]

    if preferred_movies.empty:
        print(f"No movies match your rating preference.")
        return
    
    # get top recommendations
    recommendations = preferred_movies.sort_values(
        by="rating", ascending=False
    ).head(top_n)

    #save recommendations
    recommendations.to_csv("output/recommendations.csv", index=False)

    print(f"Top {top_n} movie recommendations saved to output/recommendations.csv\n")

    return recommendations

if __name__ == "__main__":
    recomment_movies()