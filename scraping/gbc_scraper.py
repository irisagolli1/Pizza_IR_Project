import requests
import json
import pandas as pd
import re
import time

from datetime import date
from urllib import robotparser
from bs4 import BeautifulSoup

# Reuse the helpers from the BBC scraper, so both datasets
# convert times and find the JSON-LD recipe in the same way.
from bbc_scraper import extract_minutes, find_recipe

HEADERS = {"User-Agent": "Mozilla/5.0"}

BASE_URL = "https://www.greatbritishchefs.com"

COLLECTION_URL = BASE_URL + "/collections/pizza-recipes"

URLS_FILE = "scraping/gbc_urls.txt"

# The pizza collection page only shows the first recipes:
# the others are loaded with a "Load more" button (JavaScript).
# The site also publishes one sitemap per year with every
# recipe URL, so we read those to find the other pizza recipes.
FIRST_SITEMAP_YEAR = 2010

# Words that must appear in the URL of a pizza recipe.
# "dough" is not used, because it also matches doughnuts.
PIZZA_WORDS = re.compile(
    r"(^|-)(pizzas?|pizzette|pizzetta|calzones?|calzoni|stromboli|"
    r"focaccias?|flatbreads?|pinsa|pide|lahmacun|sfincione|"
    r"pissaladiere|margherita)(-|$)"
)

# Words that must appear in the TITLE of a recipe to keep it.
# The URL words above also find focaccias and flatbreads, which are only
# kept when the title says they are a pizza (or a dish called a pizza).
PIZZA_TITLE = re.compile(
    r"pizz|\bpide\b|lahmacun|pissaladi|calzon|naanza|stromboli|"
    r"sfincione|\bpinsa\b",
    re.IGNORECASE,
)

# Words used to decide the dietary categories from the ingredients.
MEAT_FISH = re.compile(
    r"\b(pepperoni|salami|sausages?|chorizo|ham|prosciutto|bacon|pancetta|"
    r"speck|nduja|chicken|beef|pork|meatballs?|mince|turkey|lamb|duck|"
    r"anchov\w*|tuna|prawns?|shrimps?|salmon|clams?|mussels?|squid|crab|"
    r"fish|guanciale|mortadella|bresaola|lardons?|veal|steak|gelatine?)\b",
    re.IGNORECASE,
)

ANIMAL_PRODUCTS = re.compile(
    r"\b(cheeses?|mozzarella|parmesan|parmigiano|ricotta|cheddar|burrata|"
    r"eggs?|butter|milk|cream|honey|gorgonzola|feta|provolone|pecorino|"
    r"mascarpone|fontina|taleggio|scamorza|caciocavallo|paneer|"
    r"yogh?urt|ghee|buttermilk)\b",
    re.IGNORECASE,
)


def is_pizza_recipe(url):
    """True if the URL is a Great British Chefs recipe about pizza."""

    if not url.startswith(BASE_URL + "/recipes/"):
        return False

    slug = url.rstrip("/").split("/")[-1]

    return bool(PIZZA_WORDS.search(slug))


def can_fetch(rules, url):
    """Respect the website's robots.txt."""

    return rules is None or rules.can_fetch(HEADERS["User-Agent"], url)


def find_recipe_urls(rules):
    """Collect pizza recipe URLs from the collection page and the sitemaps."""

    found = []

    # 1) the pizza collection page

    print("Reading the collection page")

    try:

        response = requests.get(COLLECTION_URL, headers=HEADERS, timeout=20)

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        for link in soup.find_all("a", href=True):

            url = link["href"].split("?")[0].split("#")[0]

            if url.startswith("/"):
                url = BASE_URL + url

            if is_pizza_recipe(url):
                found.append(url)

    except requests.RequestException as error:

        print("Request error:", COLLECTION_URL, error)

    # 2) the sitemaps, one per year

    for year in range(FIRST_SITEMAP_YEAR, date.today().year + 1):

        sitemap = f"{BASE_URL}/sitemap-{year}-recipes.xml"

        if not can_fetch(rules, sitemap):
            continue

        try:

            response = requests.get(sitemap, headers=HEADERS, timeout=20)

            if response.status_code == 404:
                continue  # no sitemap for this year

            response.raise_for_status()

            # The sitemap files declare "utf-16" but may really be utf-8,
            # so we read the raw bytes with a regular expression.
            body = response.content

            if body[:2] in (b"\xff\xfe", b"\xfe\xff"):
                body = body.decode("utf-16").encode("utf-8")

            urls = re.findall(rb"<loc>\s*([^<\s]+)\s*</loc>", body)

            pizza_urls = [
                url.decode("utf-8")
                for url in urls
                if is_pizza_recipe(url.decode("utf-8"))
            ]

            print(
                "Sitemap",
                year,
                ":",
                len(urls),
                "recipes,",
                len(pizza_urls),
                "about pizza",
            )

            found.extend(pizza_urls)

        except requests.RequestException as error:

            print("Request error:", sitemap, error)

        time.sleep(1)

    # remove duplicates, keeping the order

    return list(dict.fromkeys(found))


def extract_difficulty(soup):
    """Read the difficulty tag (easy, medium or hard) of a recipe page."""

    levels = {"easy": "Easy", "medium": "Medium", "hard": "Hard"}

    # 1) an element whose class mentions "difficulty"

    for element in soup.find_all(
        class_=re.compile("difficulty", re.IGNORECASE)
    ):

        text = element.get_text(" ", strip=True).lower()

        if text in levels:
            return levels[text]

    # 2) a short piece of text that is exactly easy, medium or hard

    for text in soup.find_all(string=True):

        if text.parent.name in ("script", "style", "option", "title"):
            continue

        value = text.strip().lower()

        if value in levels:
            return levels[value]

    return "Unknown"


def extract_dietary_categories(title, ingredients, keywords):
    """Dietary categories decided from the ingredients.

    Same format as the Jamie Oliver dataset, so the search engine filter works
    on every source: "Vegetarian Diet | Vegan Diet | Gluten Free Diet",
    or "Unknown" when the recipe contains meat or fish."""

    ingredient_text = " ".join(ingredients)

    other_text = title + " " + keywords

    categories = []

    if not MEAT_FISH.search(ingredient_text) and not MEAT_FISH.search(title):

        categories.append("Vegetarian Diet")

        if not ANIMAL_PRODUCTS.search(ingredient_text) or re.search(
            r"\bvegan\b", other_text, re.IGNORECASE
        ):
            categories.append("Vegan Diet")

    if re.search(
        r"gluten[- ]free", other_text + " " + ingredient_text, re.IGNORECASE
    ):
        categories.append("Gluten Free Diet")

    return " | ".join(categories) if categories else "Unknown"


def extract_recipe(url):

    try:

        response = requests.get(url, headers=HEADERS, timeout=20)

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        recipe_data = None

        scripts = soup.find_all("script", type="application/ld+json")

        for script in scripts:

            try:

                content = script.string or script.get_text()

                data = json.loads(content)

                recipe_data = find_recipe(data)

                if recipe_data:
                    break

            except (json.JSONDecodeError, TypeError):
                continue

        if not recipe_data:

            print("No recipe data found:", url)

            return None

        ingredients = recipe_data.get("recipeIngredient", [])

        if isinstance(ingredients, str):
            ingredients = [ingredients]

        description = recipe_data.get("description", "")

        # If the JSON-LD has no description, use the page's meta description.

        if not description:

            meta = soup.find("meta", attrs={"name": "description"})

            if meta and meta.get("content"):
                description = meta["content"].strip()

        # Prefer total time, otherwise estimate
        # from preparation and cooking time.

        total_time = recipe_data.get("totalTime")

        if total_time:

            cooking_time = extract_minutes(total_time)

        else:

            prep = extract_minutes(recipe_data.get("prepTime"))

            cook = extract_minutes(recipe_data.get("cookTime"))

            cooking_time = (
                prep + cook if prep is not None and cook is not None else None
            )

        keywords = recipe_data.get("keywords", "")

        if isinstance(keywords, list):
            keywords = ", ".join(keywords)

        recipe_category = recipe_data.get("recipeCategory", "")

        if isinstance(recipe_category, list):
            recipe_category = ", ".join(recipe_category)

        title = recipe_data.get("name") or ""

        return {
            "title": title,
            "description": description,
            "ingredients": ingredients,
            "cooking_time": cooking_time,
            "difficulty": extract_difficulty(soup),
            "dietary_categories": extract_dietary_categories(
                title, ingredients, keywords
            ),
            "recipe_category": recipe_category,
            "keywords": keywords,
            "original_url": url,
            "source": "Great British Chefs",
        }

    except requests.RequestException as error:

        print("Request error:", url, error)

        return None


def is_complete(recipe):
    """Keep recipes with title, description, ingredients and cooking time."""

    return bool(
        recipe["title"]
        and recipe["description"]
        and recipe["ingredients"]
        and recipe["cooking_time"]
    )


def main():

    # robots.txt tells which pages a crawler may visit

    rules = robotparser.RobotFileParser(BASE_URL + "/robots.txt")

    try:
        rules.read()
    except Exception:
        rules = None

    # find the recipe URLs and save them, like scraping/urls.txt

    urls = find_recipe_urls(rules)

    with open(URLS_FILE, "w") as file:
        file.write("\n".join(urls) + "\n")

    print(
        "\nFound", len(urls), "pizza recipe URLs (saved in", URLS_FILE + ")\n"
    )

    recipes = []

    skipped = 0

    for url in urls:

        if not can_fetch(rules, url):

            print("Not allowed by robots.txt:", url)

            continue

        print("Collecting:", url)

        recipe = extract_recipe(url)

        if recipe and not PIZZA_TITLE.search(recipe["title"]):
            print("Skipped (not a pizza):", url)

        elif recipe and is_complete(recipe):
            recipes.append(recipe)

        elif recipe:
            print("Skipped (missing information):", url)
            skipped += 1

        time.sleep(2)

    df = pd.DataFrame(recipes)

    if not df.empty:

        df.drop_duplicates(subset=["original_url"], inplace=True)

        # the same recipe can be published twice (e.g. a "-old" URL)
        df.drop_duplicates(subset=["title"], inplace=True)

        df.insert(0, "id", [f"GBC{i:03d}" for i in range(1, len(df) + 1)])

    df.to_csv("data/great_british_chefs.csv", index=False)

    df.to_json(
        "data/great_british_chefs.json",
        orient="records",
        indent=4,
        force_ascii=False,
    )

    print("\nCollection completed.")

    print("Total recipes:", len(df))

    print("Skipped (missing information):", skipped)


if __name__ == "__main__":
    main()
