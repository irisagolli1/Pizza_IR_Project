import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rocchio import rocchio_update

df = pd.read_csv("data/bbc_good_food.csv") #add BBC recipes
documents = [] #convert recipes to text

for _, row in df.iterrows():
    title = str(row["title"])
    description = str(row["description"])
    ingredients = row["ingredients"]

    if pd.isna(ingredients):
        ingredients = ""
    else:
        ingredients = str(ingredients)

    document_text = title + " " + description + " " + ingredients
    documents.append(document_text)

#create TF-IDF vectors
vectorizer = TfidfVectorizer()
document_vectors = vectorizer.fit_transform(documents)

#search query
query = "vegetarian pizza with tomato and cheese"

#example feedback
relevant_docs = [documents[0]]
irrelevant_docs = [documents[-1]]

#original user query
query_vector = vectorizer.transform([query])

original_scores = cosine_similarity(query_vector,document_vectors).flatten()

#Rocchio
updated_query = rocchio_update(query,relevant_docs,irrelevant_docs,vectorizer)
updated_scores = cosine_similarity(updated_query.reshape(1, -1),document_vectors).flatten()

#show results
print("\nORIGINAL SEARCH RESULTS")

for index in np.argsort(original_scores)[::-1][:10]:
    print(df.iloc[index]["title"], original_scores[index])

print("\nUPDATED SEARCH RESULTS")

for index in np.argsort(updated_scores)[::-1][:10]:
    print(df.iloc[index]["title"], updated_scores[index])