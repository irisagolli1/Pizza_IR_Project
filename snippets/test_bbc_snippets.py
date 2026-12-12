import html
import json
import os
import sys

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snippets import make_snippet  # noqa: E402

# The JSON file keeps the ingredients as a list
# (in the CSV they are one string)
with open("data/bbc_good_food.json") as file:
    recipes = json.load(file)

# Add the Great British Chefs recipes too, if they have been collected
if os.path.exists("data/great_british_chefs.json"):
    with open("data/great_british_chefs.json") as file:
        recipes += json.load(file)

# convert recipes to text (same as test_bbc_rocchio.py)
documents = [
    recipe["title"]
    + " "
    + recipe["description"]
    + " "
    + " ".join(recipe["ingredients"])
    for recipe in recipes
]

# create TF-IDF vectors and rank the recipes for the query
vectorizer = TfidfVectorizer()
document_vectors = vectorizer.fit_transform(documents)

queries = [
    "vegetarian pizza with tomato and cheese",
    "pepperoni",
    "pizza dough",
]

for query in queries:

    query_vector = vectorizer.transform([query])
    scores = cosine_similarity(query_vector, document_vectors).flatten()

    print("\nQUERY:", query)

    for index in np.argsort(scores)[::-1][:5]:

        recipe = recipes[index]

        # <mark>...</mark> is shown as [...] so the highlight is visible in
        # the terminal, and html.unescape turns &#x27; back into '
        # (the browser does this by itself)
        snippet = (
            make_snippet(recipe, query)
            .replace("<mark>", "[")
            .replace("</mark>", "]")
        )
        snippet = html.unescape(snippet)

        print(
            "\n ",
            recipe["title"],
            f"({recipe['source']}, score {scores[index]:.3f})",
        )
        print("   ", snippet)
