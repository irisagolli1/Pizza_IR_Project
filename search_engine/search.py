import sys
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT))

from relevance_feedback.rocchio import rocchio_update  # noqa: E402


class PizzaSearchEngine:

    def __init__(self):
        self.data = self.load_datasets()

        self.data["search_text"] = (
            self.data["title"].fillna("") + " " +
            self.data["description"].fillna("") + " " +
            self.data["ingredients"].fillna("")
        )

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            lowercase=True,
            ngram_range=(1, 2)
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.data["search_text"]
        )

        print("Search engine initialized.")
        print("Total recipes indexed:", len(self.data))

    def load_datasets(self):
        bbc_path = PROJECT_ROOT / "data" / "bbc_good_food.csv"
        jamie_path = PROJECT_ROOT / "data" / "jamie_oliver_recipes.csv"

        bbc = pd.read_csv(bbc_path)
        jamie = pd.read_csv(jamie_path)

        # Normalize Jamie Oliver columns
        jamie = jamie.rename(
            columns={"difficulty_level": "difficulty"}
        )

        # Assign unique identifiers
        jamie.insert(
            0,
            "id",
            [f"JAM{i:03d}" for i in range(1, len(jamie) + 1)]
        )

        jamie["source"] = "Jamie Oliver"

        # Combine datasets
        combined = pd.concat(
            [bbc, jamie],
            ignore_index=True
        )

        # Normalize missing values
        for column in [
            "title",
            "description",
            "ingredients",
            "difficulty",
            "dietary_categories",
            "original_url",
            "source"
        ]:
            combined[column] = combined[column].fillna("")

        combined["cooking_time"] = pd.to_numeric(
            combined["cooking_time"],
            errors="coerce"
        )

        return combined

    def search(
        self,
        query,
        max_time=None,
        difficulty=None,
        dietary=None,
        top_k=10,
        relevant_ids=None,
        irrelevant_ids=None
    ):
        relevant_ids = relevant_ids or []
        irrelevant_ids = irrelevant_ids or []

        # Apply Rocchio relevance feedback
        if relevant_ids or irrelevant_ids:

            relevant_docs = self.data.loc[
                self.data["id"].isin(relevant_ids),
                "search_text"
            ].tolist()

            irrelevant_docs = self.data.loc[
                self.data["id"].isin(irrelevant_ids),
                "search_text"
            ].tolist()

            query_vector = rocchio_update(
                original_query=query,
                relevant_docs=relevant_docs,
                irrelevant_docs=irrelevant_docs,
                vectorizer=self.vectorizer
            )

            scores = cosine_similarity(
                query_vector.reshape(1, -1),
                self.tfidf_matrix
            ).flatten()

        else:
            query_vector = self.vectorizer.transform([query])

            scores = cosine_similarity(
                query_vector,
                self.tfidf_matrix
            ).flatten()

        results = self.data.copy()
        results["similarity_score"] = scores

        # Cooking time filter
        if max_time is not None:
            results = results[
                results["cooking_time"] <= max_time
            ]

        # Difficulty filter
        if difficulty is not None:
            results = results[
                results["difficulty"].str.lower()
                == difficulty.lower()
            ]

        # Dietary filter
        if dietary is not None:
            results = results[
                results["dietary_categories"].str.contains(
                    dietary,
                    case=False,
                    regex=False
                )
            ]

        # Remove irrelevant results
        results = results[
            results["similarity_score"] > 0
        ]

        # Rank by cosine similarity
        results = results.sort_values(
            "similarity_score",
            ascending=False
        )

        return results[
            [
                "id",
                "title",
                "source",
                "cooking_time",
                "difficulty",
                "dietary_categories",
                "similarity_score",
                "original_url"
            ]
        ].head(top_k)


if __name__ == "__main__":

    engine = PizzaSearchEngine()

    print("\nTEST 1: Search across both sources")

    print(
        engine.search(
            query="tomato mozzarella pizza"
        ).to_string(index=False)
    )

    print("\nTEST 2: Cooking time filter")

    print(
        engine.search(
            query="pizza",
            max_time=30
        ).to_string(index=False)
    )

    print("\nTEST 3: Rocchio relevance feedback")

    print(
        engine.search(
            query="pizza",
            relevant_ids=["BBC001", "JAM001"],
            irrelevant_ids=["BBC002"]
        ).to_string(index=False)
    )

    