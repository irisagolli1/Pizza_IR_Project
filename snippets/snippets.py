"""Google-style result snippets.

For each search result we show the short piece of the recipe (about 30 words)
that contains the most query words, with those words highlighted.

    from snippets import make_snippet, highlight

    make_snippet(recipe, "neapolitan dough")
    -> '… Make the <mark>Neapolitan</mark> <mark>dough</mark>: mix the …'

The function returns HTML, so in the Jinja template use:
    {{ result.snippet|safe }}

A recipe can be a dict or a row of the search engine's DataFrame
(pandas Series): both have .get(). The ingredients can be in any of
the formats used in data/:
    a list                          (JSON files)
    "['300g flour', '1 tsp salt']"  (BBC / GBC CSV)
    "DOUGH | 1kg flour | 1 tsp salt" (Jamie Oliver CSV, headers in capitals)
"""

import ast
import html
import re

WINDOW = 30  # words in a snippet (the CSS cuts it to 3 lines anyway)
SENTENCE_LOOKBACK = (
    8  # move the start back up to 8 words to begin at a sentence
)

STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "in",
    "into",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "with",
    "your",
    "you",
    "this",
    "that",
    "recipe",
    "recipes",
}


# ---------------------------------------------------------------------------
# 1) Normalising words, so "Pizzas," in the text matches "pizza" in the query
# ---------------------------------------------------------------------------
def normalise(word):
    """lowercase, keep only letters/digits, remove simple plural endings."""
    w = re.sub(r"[^a-zà-ÿ0-9]", "", word.lower())
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"  # berries -> berry
    if len(w) > 4 and w.endswith(("oes", "ches", "shes", "sses", "xes")):
        return w[:-2]  # tomatoes -> tomato, dishes -> dish
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]  # pizzas -> pizza
    return w


def query_terms(query):
    """The set of normalised query words, without stop words."""
    terms = {normalise(w) for w in query.split()}
    return {t for t in terms if t and t not in STOPWORDS}


# ---------------------------------------------------------------------------
# 2) Highlighting
# ---------------------------------------------------------------------------
def highlight(text, terms):
    """Escape the text (safe HTML) and wrap the query words in <mark>."""
    out = []
    for part in re.split(r"(\s+)", text):  # keep the spaces as they are
        escaped = html.escape(part)
        if part.strip() and normalise(part) in terms:
            # keep punctuation outside the highlight:
            # "dough," -> <mark>dough</mark>,
            m = re.match(r"^(\W*)(.*?)(\W*)$", part)
            before, word, after = m.groups()
            out.append(
                f"{html.escape(before)}"
                f"<mark>{html.escape(word)}</mark>"
                f"{html.escape(after)}"
            )
        else:
            out.append(escaped)
    return "".join(out)


# ---------------------------------------------------------------------------
# 3) Reading the recipe's text
# ---------------------------------------------------------------------------
def text_value(value):
    """A field as text: missing values (None, NaN) become ""."""
    if value is None or (
        isinstance(value, float) and value != value
    ):  # NaN != NaN
        return ""
    return str(value).strip()


def is_section_header(item):
    """Jamie Oliver lists contain headers such as 'DOUGH' or 'TOMATO SAUCE'."""
    letters = re.sub(r"[^A-Za-z]", "", item)
    return bool(letters) and letters.isupper() and len(item) <= 40


def ingredient_list(value):
    """Ingredients as a Python list, whatever format they are stored in."""
    if isinstance(value, list):
        return [str(i).strip() for i in value if str(i).strip()]
    text = text_value(value)
    if not text:
        return []
    if text.startswith("["):
        try:
            items = ast.literal_eval(text)
            if isinstance(items, list):
                return [str(i).strip() for i in items if str(i).strip()]
        except (ValueError, SyntaxError):
            pass
    if " | " in text:
        return [i.strip() for i in text.split(" | ") if i.strip()]
    return [text]


def recipe_text(recipe):
    """The text a snippet can come from: description, method, ingredients."""
    parts = [text_value(recipe.get("description"))]
    instructions = recipe.get("instructions")
    if isinstance(instructions, list):
        parts += instructions
    ingredients = [
        i
        for i in ingredient_list(recipe.get("ingredients"))
        if not is_section_header(i)
    ]
    if ingredients:
        parts.append("Ingredients: " + ", ".join(ingredients) + ".")
    # make sure every part ends like a sentence, so we can find sentence starts
    return " ".join(
        p if p.rstrip().endswith((".", "!", "?", ":")) else p.rstrip() + "."
        for p in parts
        if p.strip()
    )


# ---------------------------------------------------------------------------
# 4) Choosing the best window
# ---------------------------------------------------------------------------
def best_window(norm_words, terms, size):
    """Index where the best window starts, and its score.
    Score = 100 x (different query words in the window) + (total matches).
    Ties -> the window whose first match is closest to its start (so the
    highlighted words appear in the first line and are not cut by the
    3-line limit), then the earliest window.
    """
    best_start, best_key = 0, None
    for start in range(
        len(norm_words)
    ):  # also the last, shorter windows at the end
        window = norm_words[start:start + size]
        positions = [i for i, w in enumerate(window) if w in terms]
        score = 100 * len({window[i] for i in positions}) + len(positions)
        first_match = positions[0] if positions else size
        key = (score, -first_match)
        if best_key is None or key > best_key:
            best_start, best_key = start, key
    return best_start, best_key[0]


def make_snippet(recipe, query, size=WINDOW):
    """HTML snippet for one recipe (description, instructions, ingredients)."""
    words = recipe_text(recipe).split()
    if not words:
        return ""
    terms = query_terms(query)
    norm_words = [normalise(w) for w in words]

    start, score = best_window(norm_words, terms, size) if terms else (0, 0)
    if score <= 0:
        start = 0  # no query word in the text: show the beginning

    # begin at a sentence if one starts a few words before the best window
    for i in range(start, max(-1, start - SENTENCE_LOOKBACK), -1):
        if i == 0 or words[i - 1].endswith((".", "!", "?", ":")):
            start = i
            break

    end = min(len(words), start + size)
    snippet = highlight(" ".join(words[start:end]), terms)
    if start > 0:
        snippet = "… " + snippet
    if end < len(words):
        snippet = snippet.rstrip(".,;:") + " …"
    return snippet
