import unittest

from search import PizzaSearchEngine


class TestPizzaSearchEngine(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.engine = PizzaSearchEngine()
        cls.total = len(cls.engine.data)

    def test_dataset_integrity(self):
        self.assertGreaterEqual(self.total, 70)
        self.assertTrue(self.engine.data["id"].is_unique)

        sources = self.engine.data["source"].unique()

        self.assertIn("BBC Good Food", sources)
        self.assertIn("Jamie Oliver", sources)

    def test_standard_search(self):
        results = self.engine.search(
            "tomato mozzarella pizza"
        )

        self.assertFalse(results.empty)
        self.assertTrue(
            (results["similarity_score"] > 0).all()
        )

    def test_ranking_order(self):
        results = self.engine.search("pizza")

        self.assertTrue(
            results["similarity_score"].is_monotonic_decreasing
        )

    def test_cooking_time_filter(self):
        results = self.engine.search(
            "pizza",
            max_time=30,
            top_k=self.total
        )

        self.assertFalse(results.empty)
        self.assertTrue(
            (results["cooking_time"] <= 30).all()
        )

    def test_difficulty_filter(self):
        results = self.engine.search(
            "pizza",
            difficulty="Easy",
            top_k=self.total
        )

        self.assertFalse(results.empty)
        self.assertTrue(
            (results["difficulty"].str.lower() == "easy").all()
        )

    def test_dietary_filter(self):
        results = self.engine.search(
            "pizza",
            dietary="Vegetarian",
            top_k=self.total
        )

        self.assertFalse(results.empty)

        for categories in results["dietary_categories"]:
            self.assertTrue(
                self.engine.matches_diet(
                    categories,
                    "Vegetarian"
                )
            )

    def test_exact_dietary_matching(self):
        self.assertFalse(
            self.engine.matches_diet(
                "Vegetarian Diet",
                "Vegan"
            )
        )

        self.assertTrue(
            self.engine.matches_diet(
                "Vegetarian Diet | Vegan Diet",
                "Vegan"
            )
        )

    def test_combined_filters(self):
        results = self.engine.search(
            "pizza",
            max_time=45,
            difficulty="Easy",
            dietary="Vegetarian",
            top_k=self.total
        )

        self.assertFalse(results.empty)

        self.assertTrue(
            (results["cooking_time"] <= 45).all()
        )

        self.assertTrue(
            (results["difficulty"].str.lower() == "easy").all()
        )

        for categories in results["dietary_categories"]:
            self.assertTrue(
                self.engine.matches_diet(
                    categories,
                    "Vegetarian"
                )
            )

    def test_top_k(self):
        results = self.engine.search(
            "pizza",
            top_k=5
        )

        self.assertEqual(len(results), 5)

    def test_no_matching_results(self):
        results = self.engine.search(
            "xyznonexistentwordxyz"
        )

        self.assertTrue(results.empty)

    def test_empty_query(self):
        results = self.engine.search("")

        self.assertTrue(results.empty)

    def test_rocchio_feedback(self):
        baseline = self.engine.search(
            "pizza",
            top_k=self.total
        ).set_index("id")

        updated = self.engine.search(
            "pizza",
            relevant_ids=["BBC001", "JAM001"],
            irrelevant_ids=["BBC002"],
            top_k=self.total
        ).set_index("id")

        for recipe_id in ["BBC001", "JAM001"]:
            self.assertGreater(
                updated.loc[recipe_id, "similarity_score"],
                baseline.loc[recipe_id, "similarity_score"]
            )

        self.assertIn("BBC001", updated.index[:2])
        self.assertIn("JAM001", updated.index[:2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
