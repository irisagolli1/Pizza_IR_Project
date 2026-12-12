"""Tests for snippets.py.

Run from the main project folder:
    python snippets/test_snippets.py
"""

import os
import sys

sys.path.insert(
    0, os.path.dirname(os.path.abspath(__file__))
)  # so "import snippets" finds snippets.py

from snippets import (  # noqa: E402
    highlight,
    ingredient_list,
    is_section_header,
    make_snippet,
    normalise,
    query_terms,
)

RECIPE = {
    "description": "A simple pizza for a weeknight dinner.",
    "instructions": [
        "Preheat the oven to its highest setting.",
        "For the Neapolitan dough, mix the flour, yeast and salt, "
        "then add warm water.",
        "Knead the dough for ten minutes and leave it to rise for two hours.",
        "Top with tomatoes and mozzarella and bake for 8 minutes.",
    ],
    "ingredients": [
        "500g 00 flour",
        "7g yeast",
        "400g tomatoes",
        "1 ball of mozzarella",
    ],
}


def test_normalise():
    assert normalise("Pizzas,") == "pizza"
    assert normalise("tomatoes") == "tomato"
    assert normalise("berries") == "berry"
    assert normalise("glass") == "glass"
    assert query_terms("The best Neapolitan doughs") == {
        "best",
        "neapolitan",
        "dough",
    }


def test_highlight_keeps_punctuation_outside():
    assert (
        highlight("Make the dough, then rest.", {"dough"})
        == "Make the <mark>dough</mark>, then rest."
    )


def test_highlight_escapes_html():
    out = highlight("<script>pizza</script>", {"pizza"})
    assert "<script>" not in out and "&lt;" in out


def test_snippet_chooses_the_part_with_the_query_words():
    s = make_snippet(RECIPE, "neapolitan dough")
    assert "<mark>Neapolitan</mark>" in s and "<mark>dough</mark>" in s
    assert s.startswith(
        "… For the"
    )  # starts at the beginning of that sentence
    assert s.endswith("…")


def test_snippet_without_matches_shows_the_beginning():
    s = make_snippet(RECIPE, "pineapple")
    assert s.startswith("A simple pizza") and "<mark>" not in s


def test_snippet_finds_ingredients_too():
    s = make_snippet(RECIPE, "mozzarella tomatoes")
    assert "<mark>mozzarella</mark>" in s and "<mark>tomatoes</mark>" in s
    assert s.startswith(
        "… Top with"
    )  # the sentence near the end is reachable too
    assert s.endswith(
        "mozzarella</mark>."
    )  # nothing after the last word -> no "…"


def test_empty_recipe():
    assert make_snippet({}, "pizza") == ""


def test_ingredient_formats_of_all_datasets():
    as_list = ["300g flour", "1 tsp salt"]
    assert ingredient_list(as_list) == as_list  # JSON
    assert (
        ingredient_list("['300g flour', '1 tsp salt']") == as_list
    )  # BBC / GBC CSV
    assert (
        ingredient_list("DOUGH | 300g flour | 1 tsp salt")
        == ["DOUGH"] + as_list
    )  # Jamie Oliver CSV
    assert ingredient_list(float("nan")) == [] and ingredient_list(None) == []
    assert is_section_header("DOUGH") and is_section_header("TOMATO SAUCE")
    assert not is_section_header("300g flour") and not is_section_header(
        "1 x 7g sachet of dried yeast"
    )


def test_snippet_skips_jamie_section_headers():
    recipe = {
        "description": "Deep-pan pizza.",
        "ingredients": (
            "DOUGH | 1kg strong white bread flour | "
            "TOMATO SAUCE | 1 clove of garlic"
        ),
    }
    s = make_snippet(recipe, "garlic")
    assert (
        "DOUGH" not in s
        and "TOMATO SAUCE" not in s
        and "<mark>garlic</mark>" in s
    )


if __name__ == "__main__":
    tests = [
        (name, fn)
        for name, fn in list(globals().items())
        if name.startswith("test_")
    ]
    for name, fn in tests:
        fn()
        print("passed:", name)
    print(f"All {len(tests)} snippet tests passed.")
