import pickle
import pandas as pd
import requests
from flask import Flask, render_template, request

app = Flask(__name__)

# Load Data
try:
    movie_dict = pickle.load(open("movie_dict.pkl", "rb"))
    movies = pd.DataFrame(movie_dict)

    try:
        similarity = pickle.load(open("similarity.pkl", "rb"))
    except FileNotFoundError:
        similarity = pickle.load(open("similaraty.pkl", "rb"))
except Exception as e:
    print(f"Error loading pickle files: {e}")


def fetch_poster(movie_id):
    """TMDB API থেকে সঠিক পোস্টার লিংক আনার ফনশন"""
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US".format(movie_id)
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        poster_path = data.get("poster_path")
        if poster_path:
            return f"https://image.tmdb.org/t/p/w500{poster_path}"
    except Exception:
        pass
    # Fallback image if poster missing or network fails
    return "https://placehold.co/500x750/111827/ffffff?text=No+Poster"


def recommend(movie):
    """৫টি রেকমেন্ডেশন বের করার ফনশন"""
    movie_index = movies[movies["title"] == movie].index[0]
    distances = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distances)), reverse=True, key=lambda x: x[1]
    )[1:6]

    recommendations = []
    id_col = "movie_id" if "movie_id" in movies.columns else "id"

    for i in movie_list:
        movie_id = movies.iloc[i[0]][id_col]
        title = movies.iloc[i[0]]["title"]
        poster = fetch_poster(movie_id)
        recommendations.append({"title": title, "poster": poster})

    return recommendations


@app.route("/", methods=["GET", "POST"])
def index():
    movie_list = movies["title"].values.tolist() if "movies" in globals() else []
    recommendations = []
    selected_movie = None

    if request.method == "POST":
        selected_movie = request.form.get("selected_movie")
        if selected_movie:
            recommendations = recommend(selected_movie)

    return render_template(
        "index.html",
        movies=movie_list,
        recommendations=recommendations,
        selected_movie=selected_movie,
    )


if __name__ == "__main__":
    app.run(debug=True)