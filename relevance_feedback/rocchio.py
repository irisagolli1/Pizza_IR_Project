import numpy as np

def rocchio_update(original_query, relevant_docs, irrelevant_docs, vectorizer, alpha=1.0, beta=0.75, gamma=0.15):
    """
    Update a search query using Rocchio relevance feedback.

    Parameters:
        original_query: Original user search query.
        relevant_docs: List of relevant recipe texts.
        irrelevant_docs: List of irrelevant recipe texts.
        vectorizer: Fitted TF-IDF vectorizer.
        alpha: Original query weight.
        beta: Relevant documents weight.
        gamma: Irrelevant documents weight.

    Returns:
        Updated query vector.
    """

    #convert user query to TF-IDF vector
    query_vector = vectorizer.transform([original_query])


    if relevant_docs:
        relevant_vectors = vectorizer.transform(relevant_docs) #recipes marked as relevant docs
        relevant_centroid = np.asarray(relevant_vectors.mean(axis=0)).ravel() #avg vector of all relevant docs
    else:
        relevant_centroid = np.zeros(query_vector.shape[1])


    if irrelevant_docs:
        irrelevant_vectors = vectorizer.transform(irrelevant_docs) #recipes marked as irrelevant docs
        irrelevant_centroid = np.asarray(irrelevant_vectors.mean(axis=0)).ravel() #avg vector of all irrelevant docs
    else:
        irrelevant_centroid = np.zeros(query_vector.shape[1])

    #Rocchio formula
    updated_query = (alpha * query_vector.toarray().ravel() + beta * relevant_centroid - gamma * irrelevant_centroid)

    updated_query = np.maximum(updated_query, 0)  #remove negative values

    return updated_query
