"""Slice: the web interface of the pizza search engine.

Run from the main project folder:
    python interface/app.py
then open http://127.0.0.1:5000

It connects the three parts of the project:
    search_engine/search.py        (Amos)  TF-IDF + cosine similarity, filters
    relevance_feedback/rocchio.py  (Iris)  used when the user votes
    snippets/snippets.py           (Sofia) snippets with highlighted words
"""

import re
import sys
from pathlib import Path
from urllib.parse import urlencode

import pandas as pd
from flask import Flask, abort, render_template, request, url_for

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from search_engine.search import PizzaSearchEngine  # noqa: E402
from snippets.snippets import (  # noqa: E402
    highlight,
    ingredient_list,
    is_section_header,
    make_snippet,
    normalise,
    query_terms,
    text_value,
)

app = Flask(__name__)

# The search engine loads the BBC Good Food and Jamie Oliver datasets,
# plus Great British Chefs once it has been collected.
DATASETS = [
    PROJECT_ROOT / "data" / "bbc_good_food.csv",
    PROJECT_ROOT / "data" / "jamie_oliver_recipes.csv",
    PROJECT_ROOT / "data" / "great_british_chefs.csv",
]

engine = PizzaSearchEngine(dataset_paths=[p for p in DATASETS if p.exists()])

# Photos of the recipes, collected by scraping/collect_images.py
IMAGES_FILE = PROJECT_ROOT / "data" / "recipe_images.csv"
IMAGES = {}
if IMAGES_FILE.exists():
    images = pd.read_csv(IMAGES_FILE).dropna()
    IMAGES = dict(zip(images["id"], images["image_url"]))
recipes = engine.data.set_index("id", drop=False)  # look up a recipe by its id

PER_PAGE = 10
EXAMPLES = [
    "neapolitan dough",
    "vegan pizza",
    "quick pepperoni",
    "gluten free",
]
TIME_OPTIONS = [(30, "≤ 30 min"), (60, "≤ 1 hour"), (120, "≤ 2 hours")]
DIFFICULTIES = ["Easy", "Medium", "Hard"]
# value sent to the search engine -> label shown in the interface
DIETS = [
    ("Vegetarian", "Vegetarian"),
    ("Vegan", "Vegan"),
    ("Gluten Free", "Gluten-free"),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def minutes(value):
    """Cooking time as an int, or None when missing."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return None if number != number else int(number)  # NaN check


def diet_labels(value):
    """'Gluten Free Diet | Vegetarian Diet' -> ['Gluten-free', 'Vegetarian']"""
    labels = []
    for part in text_value(value).split("|"):
        part = part.strip().replace(" Diet", "")
        if part and part != "Unknown":
            labels.append("Gluten-free" if part == "Gluten Free" else part)
    return labels


def difficulty_label(value):
    value = text_value(value)
    return value if value in DIFFICULTIES else None


def short_url(url):
    return (
        text_value(url)
        .replace("https://", "")
        .replace("http://", "")
        .replace("www.", "")
        .rstrip("/")
    )


def card(row, query=""):
    """Everything a page needs to show one recipe."""
    terms = query_terms(query)
    return {
        "id": row["id"],
        "title": text_value(row["title"]),
        "title_html": highlight(text_value(row["title"]), terms),
        "source": text_value(row["source"]),
        "url": text_value(row["original_url"]),
        "image": IMAGES.get(row["id"]),
        "short_url": short_url(row["original_url"]),
        "time": minutes(row["cooking_time"]),
        "difficulty": difficulty_label(row["difficulty"]),
        "diets": diet_labels(row.get("dietary_categories")),
        # without a query, the snippet is the start of the description
        "snippet": make_snippet(row, query),
    }


@app.template_filter("duration")
def duration(value):
    """75 -> '1 hr 15 min'"""
    if not value:
        return "–"
    hours, mins = divmod(int(value), 60)
    if not hours:
        return f"{mins} min"
    return f"{hours} hr" + (f" {mins} min" if mins else "")


@app.context_processor
def common_values():
    return {"n_sources": recipes["source"].nunique()}


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    # "Recipes to try": one recipe from each website first
    # (with cooking time and difficulty when possible)
    data = engine.data
    ordered = data.assign(
        complete=data["difficulty"].isin(DIFFICULTIES)
        & data["cooking_time"].notna()
    )
    ordered = ordered.sort_values(["complete", "id"], ascending=[False, True])
    picks = list(
        ordered.groupby("source", sort=False).head(1).itertuples(index=False)
    )
    picks += [
        r
        for r in ordered.itertuples(index=False)
        if r.id not in {p.id for p in picks}
    ]
    featured = [card(recipes.loc[p.id]) for p in picks[:4]]
    return render_template("home.html", featured=featured, examples=EXAMPLES)


def all_recipes():
    """Every recipe, for browsing without a query.

    The sources are interleaved (BBC001, GBC001, JAM001, BBC002, ...),
    so the first page shows recipes from all three websites."""
    data = engine.data.reset_index(drop="id" in engine.data.columns)
    number = data["id"].str[3:].astype(int)
    return data.assign(number=number).sort_values(["number", "id"])


def filter_recipes(data, max_time, difficulty, diet):
    """The same filters as the search engine, for browse mode."""
    if max_time is not None:
        data = data[data["cooking_time"] <= max_time]
    if difficulty:
        data = data[
            data["difficulty"].fillna("").str.strip().str.lower()
            == difficulty.strip().lower()
        ]
    if diet:
        data = data[
            [
                engine.matches_diet(categories, diet)
                for categories in data["dietary_categories"]
            ]
        ]
    return data


# Words that negate the next word of a query: "without tomato", "no meat".
# The search engine removes them as stop words, so on its own it would
# search for "tomato". The interface handles them as a Boolean NOT.
NEGATIONS = {"without", "no", "not", "except", "minus"}
JOINERS = {"and", "or", "nor"}  # "without tomato or olives"


def split_query(query):
    """'pizza without tomato or olives' -> ('pizza', {'tomato', 'olive'}).

    A word after a negation (or written as -word) is excluded instead of
    searched for. Words are compared in the snippets' simple singular form,
    so "tomato" also excludes "tomatoes"."""
    words = query.split()
    keep, exclude = [], set()
    i = 0
    while i < len(words):
        word = words[i]
        if word.lower() in NEGATIONS and i + 1 < len(words):
            exclude.add(normalise(words[i + 1]))
            i += 2
            # "without tomato and olives": the joined words are excluded too
            while (
                i + 1 < len(words)
                and words[i].lower() in JOINERS
            ):
                exclude.add(normalise(words[i + 1]))
                i += 2
        elif word.startswith("-") and len(word) > 1:
            exclude.add(normalise(word[1:]))
            i += 1
        else:
            keep.append(word)
            i += 1
    return " ".join(keep), {w for w in exclude if w}


def recipe_words(row):
    """Every word of a recipe's title, description and ingredients.

    "olive oil" is left out, so "without olives" does not remove every
    recipe that uses olive oil. Hyphens split words ("tomato-based")."""
    text = " ".join(
        [text_value(row["title"]), text_value(row["description"])]
        + ingredient_list(row["ingredients"])
    ).lower()
    text = re.sub(r"olive[\s-]+oil", " ", text)
    return {normalise(w) for w in re.findall(r"[a-zà-ÿ0-9]+", text)}


WORDS = {row["id"]: recipe_words(row) for _, row in recipes.iterrows()}


def drop_excluded(data, exclude):
    """Remove the recipes that contain an excluded word."""
    if not exclude:
        return data
    return data[[not (exclude & WORDS[rid]) for rid in data["id"]]]


def read_search(args):
    """The query, filters and votes of a search, from the URL.

    "query" is what the search engine looks for; "exclude" holds the
    words after "without", "no", ... (see split_query)."""
    query, exclude = split_query(args.get("q", "").strip())
    # relevance feedback: radio buttons named vote-<recipe id>
    votes = {
        key[5:]: value
        for key, value in args.items()
        if key.startswith("vote-")
    }
    return {
        # an empty search lists every recipe (browse mode)
        "query": query,
        "exclude": exclude,
        "max_time": args.get("time", type=int),
        "difficulty": args.get("difficulty") or None,
        "diet": args.get("diet") or None,
        "votes": votes,
        "relevant_ids": [
            rid
            for rid, vote in votes.items()
            if vote == "relevant" and rid in recipes.index
        ],
        "irrelevant_ids": [
            rid
            for rid, vote in votes.items()
            if vote == "not-relevant" and rid in recipes.index
        ],
    }


def search_context(args):
    """The part of a search URL that a recipe page carries along,
    so it can go back to the same results and find similar recipes."""
    keep = ("q", "time", "difficulty", "diet")
    return {
        key: value
        for key, value in args.items()
        if value and (key in keep or key.startswith("vote-"))
    }


@app.route("/search")
def search():
    s = read_search(request.args)
    query = request.args.get("q", "").strip()  # as typed, for the page
    wanted, exclude = s["query"], s["exclude"]
    max_time, difficulty, diet = s["max_time"], s["difficulty"], s["diet"]
    votes = s["votes"]
    relevant_ids, irrelevant_ids = s["relevant_ids"], s["irrelevant_ids"]
    page = max(1, request.args.get("page", 1, type=int))

    everything = len(recipes)
    if wanted or relevant_ids or irrelevant_ids:
        results = engine.search(
            wanted,
            max_time=max_time,
            difficulty=difficulty,
            dietary=diet,
            top_k=everything,
            relevant_ids=relevant_ids,
            irrelevant_ids=irrelevant_ids,
        )
        # counts shown next to each filter option
        # (results of the query without filters)
        unfiltered = engine.search(
            wanted,
            top_k=everything,
            relevant_ids=relevant_ids,
            irrelevant_ids=irrelevant_ids,
        )
    else:
        unfiltered = all_recipes()
        results = filter_recipes(unfiltered, max_time, difficulty, diet)
    results = drop_excluded(results, exclude)
    unfiltered = drop_excluded(unfiltered, exclude)
    counts = {
        "time": {
            limit: int((unfiltered["cooking_time"] <= limit).sum())
            for limit, _ in TIME_OPTIONS
        },
        "difficulty": {
            d: int((unfiltered["difficulty"] == d).sum()) for d in DIFFICULTIES
        },
        "diet": {
            value: sum(
                engine.matches_diet(categories, value)
                for categories in unfiltered["dietary_categories"]
            )
            for value, _ in DIETS
        },
    }

    total = len(results)
    pages = max(1, -(-total // PER_PAGE))
    page = min(page, pages)
    first = (page - 1) * PER_PAGE
    shown = results.iloc[first:first + PER_PAGE]
    cards = [card(recipes.loc[rid], wanted) for rid in shown["id"]]

    def link(**changes):
        """URL of this search with some parameters changed.

        A parameter set to None is removed."""
        args = {k: v for k, v in request.args.items()}
        args["q"] = query
        for key, value in changes.items():
            if value is None:
                args.pop(key, None)
            else:
                args[key] = value
        return url_for("search") + "?" + urlencode(args)

    without_votes = {k: None for k in request.args if k.startswith("vote-")}
    page_numbers = sorted(
        {1, pages, *range(max(1, page - 2), min(pages, page + 2) + 1)}
    )

    return render_template(
        "list.html",
        query=query,
        excluded=sorted(exclude),
        cards=cards,
        total=total,
        page=page,
        pages=pages,
        page_numbers=page_numbers,
        link=link,
        reset_feedback=link(page=None, **without_votes),
        clear_filters=link(time=None, difficulty=None, diet=None, page=None),
        max_time=max_time,
        difficulty=difficulty,
        diet=diet,
        votes=votes,
        n_relevant=len(relevant_ids),
        n_irrelevant=len(irrelevant_ids),
        time_options=TIME_OPTIONS,
        difficulties=DIFFICULTIES,
        diets=DIETS,
        counts=counts,
        context=search_context(request.args),
    )


SIMILAR = 3  # similar recipes shown on a recipe page


def similar_recipes(recipe_id, s):
    """Recipes similar to an opened recipe ("more like this").

    Opening a recipe counts as relevance feedback: Rocchio moves the
    query toward this recipe (and toward the recipes the user marked as
    relevant, away from the ones marked as not relevant). Without a
    query, the recipe itself is the query. The filters still apply."""
    relevant = [recipe_id] + [
        rid for rid in s["relevant_ids"] if rid != recipe_id
    ]
    irrelevant = [rid for rid in s["irrelevant_ids"] if rid != recipe_id]
    skip = set(relevant) | set(irrelevant)  # already seen or rejected

    def ranked(**filters):
        results = engine.search(
            s["query"],
            top_k=len(recipes),
            relevant_ids=relevant,
            irrelevant_ids=irrelevant,
            **filters,
        )
        results = drop_excluded(results, s["exclude"])
        return [rid for rid in results["id"] if rid not in skip]

    ids = ranked(
        max_time=s["max_time"],
        difficulty=s["difficulty"],
        dietary=s["diet"],
    )[:SIMILAR]
    if len(ids) < SIMILAR:  # the filters leave too few: fill without them
        ids += [rid for rid in ranked() if rid not in ids]
    return ids[:SIMILAR]


@app.route("/recipe/<recipe_id>")
def recipe(recipe_id):
    if recipe_id not in recipes.index:
        abort(404)
    row = recipes.loc[recipe_id]
    r = card(row)
    r["description"] = text_value(row["description"])
    r["ingredients"] = [
        {"text": item, "header": is_section_header(item)}
        for item in ingredient_list(row["ingredients"])
    ]
    r["n_ingredients"] = sum(
        1 for item in r["ingredients"] if not item["header"]
    )
    keywords = text_value(row.get("keywords")) or text_value(
        row.get("recipe_category")
    )
    # skip keywords that repeat what the page already shows
    shown = {"pizza", "pizzas", text_value(row["difficulty"]).lower()}
    r["keywords"] = [
        k.strip()
        for k in keywords.split(",")
        if k.strip() and k.strip().lower() not in shown
    ][:8]

    s = read_search(request.args)
    context = search_context(request.args)
    similar = [
        card(recipes.loc[rid], s["query"])
        for rid in similar_recipes(recipe_id, s)
    ]
    back = url_for("search") + ("?" + urlencode(context) if context else "")
    # the full list of similar recipes: the same search, refined with this
    # recipe marked as relevant (the same Rocchio feedback as the votes)
    all_similar = (
        url_for("search")
        + "?"
        + urlencode({**context, "vote-" + recipe_id: "relevant"})
    )
    return render_template(
        "recipe.html",
        r=r,
        back=back,
        all_similar=all_similar,
        similar=similar,
        context=context,
        query=request.args.get("q", "").strip(),
        feedback=bool(s["relevant_ids"] or s["irrelevant_ids"]),
        filtered=bool(s["max_time"] or s["difficulty"] or s["diet"]),
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
