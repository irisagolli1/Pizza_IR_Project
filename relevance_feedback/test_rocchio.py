import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rocchio import rocchio_update


# Example pizza recipes
documents = [
    "vegetarian mozzarella tomato pizza",
    "vegan tomato vegetable pizza",
    "pepperoni meat cheese pizza",
    "vegetarian mushroom cheese pizza",
    "chicken bacon meat pizza"
]

query = "pizza" #user query
vectorizer = TfidfVectorizer() #create and fit TF-IDF vectorizer

document_vectors = vectorizer.fit_transform(documents)

relevant_docs = [documents[0], documents[1], documents[3]]
irrelevant_docs = [documents[2], documents[4]]

#original query vector
original_vector = vectorizer.transform([query])

#Rocchio
updated_vector = rocchio_update(query,relevant_docs,irrelevant_docs,vectorizer)

#original similarity scores
original_scores = cosine_similarity(original_vector,document_vectors)[0]

#updated similarity scores
updated_scores = cosine_similarity(updated_vector.reshape(1, -1),document_vectors)[0]

#show original results
print("\nORIGINAL SEARCH RESULTS")

for index in original_scores.argsort()[::-1]:
    print(documents[index], round(original_scores[index], 3))

#show updated results
print("\nUPDATED SEARCH RESULTS")

for index in updated_scores.argsort()[::-1]:
    print(documents[index],round(updated_scores[index], 3))



print("\nADDITIONAL ROCCHIO TESTS")


#Test 1: Only positive feedback
positive_only = rocchio_update(query,relevant_docs,[],vectorizer)
print("\nTEST 1: Positive feedback only")
print("Updated vector:", positive_only)

#Test 2: Only negative feedback
negative_only = rocchio_update(query,[],irrelevant_docs,vectorizer)
print("\nTEST 2: Negative feedback only")
print("Updated vector:", negative_only)

#Test 3: No feedback
no_feedback = rocchio_update(query, [], [], vectorizer)
print("\nTEST 3: No feedback")
print("Original vector:", original_vector.toarray().ravel())
print("Updated vector:", no_feedback)

#Check that no feedback leaves query unchanged
assert np.allclose(original_vector.toarray().ravel(), no_feedback)
print("\nAll additional tests completed successfully.")
