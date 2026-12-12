import sys
import re
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT))

from relevance_feedback.rocchio import rocchio_update  # noqa: E402


class PizzaSearchEngine:

    def __init__(self, dataset_paths=None):
        self.data = self.load_datasets(dataset_paths)

        self.data["search_text"] = (
            self.data["title"] + " " +
            self.data["description"] + " " +
            self.data["ingredients"]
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
        print("\nRecipes by source:")
        print(self.data["source"].value_counts())

    def load_datasets(self, dataset_paths=None):

        if dataset_paths is None:
            dataset_paths = [
                PROJECT_ROOT / "data" / "bbc_good_food.csv",
                PROJECT_ROOT / "data" / "jamie_oliver_recipes.csv"
            ]

        datasets = [
            pd.read_csv(path)
            for path in dataset_paths
        ]

        combined = pd.concat(
            datasets,
            ignore_index=True
        )

        required_columns = [
            "id",
            "title",
            "description",
            "ingredients",
            "cooking_time",
            "difficulty",
            "dietary_categories",
            "original_url",
            "source"
        ]

        missing = [
            column for column in required_columns
            if column not in combined.columns
        ]

        if missing:
            raise ValueError(
                f"Missing required columns: {missing}"
            )

        for column in required_columns:
            if column != "cooking_time":
                combined[column] = (
                    combined[column].fillna("").astype(str)
                )

        combined["cooking_time"] = pd.to_numeric(
            combined["cooking_time"],
            errors="coerce"
        )

        if combined["id"].str.strip().eq("").any():
            raise ValueError("Missing recipe IDs.")

        if not combined["id"].is_unique:
            raise ValueError("Duplicate recipe IDs detected.")

        return combined

    @staticmethod
    def normalize_diet(value):
        value = str(value).lower()

        value = re.sub(
            r"https?://schema\.org/",
            "",
            value
        )

        value = re.sub(r"[^a-z0-9]", "", value)

        if value.endswith("diet"):
            value = value[:-4]

        return value

    def matches_diet(self, categories, dietary):
        requested = self.normalize_diet(dietary)

        categories = re.split(
            r"[|,;]",
            str(categories)
        )

        available = [
            self.normalize_diet(category)
            for category in categories
        ]

        return requested in available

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

            query_vector = self.vectorizer.transform(
                [query]
            )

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
        if difficulty:
            results = results[
                results["difficulty"].str.strip().str.lower()
                == difficulty.strip().lower()
            ]

        # Dietary filter
        if dietary:
            results = results[
                results["dietary_categories"].apply(
                    lambda categories: self.matches_diet(
                        categories,
                        dietary
                    )
                )
            ]

        # Remove results with zero similarity
        results = results[
            results["similarity_score"] > 0
        ]

        # Rank results
        results = results.sort_values(
            "similarity_score",
            ascending=False
        )

        return results[
            [
                "id",
                "title",
                "description",
                "ingredients",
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

    display_columns = [
        "id",
        "title",
        "source",
        "cooking_time",
        "difficulty",
        "similarity_score"
    ]

    print("\nTEST 1: Standard search")

    print(
        engine.search(
            query="tomato mozzarella pizza"
        )[display_columns].to_string(index=False)
    )

    print("\nTEST 2: Cooking time filter")

    print(
        engine.search(
            query="pizza",
            max_time=30
        )[display_columns].to_string(index=False)
    )

    print("\nTEST 3: Difficulty filter")

    print(
        engine.search(
            query="pizza",
            difficulty="Easy"
        )[display_columns].to_string(index=False)
    )

    print("\nTEST 4: Dietary filter")

    print(
        engine.search(
            query="pizza",
            dietary="Vegetarian"
        )[display_columns].to_string(index=False)
    )

    print("\nTEST 5: Combined filters")

    print(
        engine.search(
            query="pizza",
            max_time=45,
            difficulty="Easy",
            dietary="Vegetarian"
        )[display_columns].to_string(index=False)
    )

    print("\nTEST 6: Rocchio relevance feedback")

    print(
        engine.search(
            query="pizza",
            relevant_ids=["BBC001", "JAM001"],
            irrelevant_ids=["BBC002"]
        )[display_columns].to_string(index=False)
    )
