import csv
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_FILE = DATA_DIR / "jamie_oliver_raw.csv"

BASE_URL = "https://www.jamieoliver.com"
START_URL = BASE_URL + "/recipes/dishtype/pizza/"

HEADERS = {"User-Agent": "PizzaIRStudentProject"}

FIELDS = [
    "title",
    "description",
    "ingredients",
    "cooking_time",
    "difficulty_level",
    "dietary_categories",
    "original_url"
]


def convert_time(duration):
    if not duration:
        return None

    match = re.fullmatch(
        r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?",
        str(duration)
    )

    if not match:
        return None

    days, hours, minutes, seconds = [
        int(value or 0) for value in match.groups()
    ]

    return days * 1440 + hours * 60 + minutes + (seconds + 59) // 60


def find_recipe(data):
    if isinstance(data, list):
        for item in data:
            result = find_recipe(item)
            if result:
                return result

    elif isinstance(data, dict):
        recipe_type = data.get("@type", [])

        if isinstance(recipe_type, str):
            recipe_type = [recipe_type]

        if "Recipe" in recipe_type:
            return data

        for key in ("@graph", "mainEntity"):
            if key in data:
                result = find_recipe(data[key])
                if result:
                    return result

    return None


def fetch_page(url, robots):
    if not robots.can_fetch(HEADERS["User-Agent"], url):
        print("Blocked by robots.txt:", url)
        return None

    delay = robots.crawl_delay(HEADERS["User-Agent"]) or 2
    time.sleep(max(2, delay))

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=20
    )

    response.raise_for_status()

    return BeautifulSoup(
        response.content,
        "html.parser",
        from_encoding="utf-8"
    )


def get_recipe_data(url, robots):
    soup = fetch_page(url, robots)

    if soup is None:
        return None

    for script in soup.find_all(
        "script",
        type="application/ld+json"
    ):
        try:
            data = json.loads(
                script.string or script.get_text()
            )

            recipe = find_recipe(data)

            if recipe:
                return recipe

        except (json.JSONDecodeError, TypeError):
            continue

    return None


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    robots = RobotFileParser()

    response = requests.get(
        BASE_URL + "/robots.txt",
        headers=HEADERS,
        timeout=20
    )

    response.raise_for_status()
    robots.parse(response.text.splitlines())

    soup = fetch_page(START_URL, robots)

    if soup is None:
        raise RuntimeError("Listing page blocked by robots.txt")

    recipe_links = set()

    excluded_categories = [
        "all", "books", "course", "dishtype",
        "special-diets", "tv", "ingredients"
    ]

    for link in soup.find_all("a", href=True):
        full_url = urljoin(START_URL, link["href"])
        parsed = urlparse(full_url)

        if (
            parsed.netloc == "www.jamieoliver.com"
            and parsed.path.startswith("/recipes/")
            and "pizza" in parsed.path.lower()
            and not any(
                parsed.path.startswith(f"/recipes/{category}/")
                for category in excluded_categories
            )
        ):
            recipe_links.add(
                f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
            )

    print("Potential recipes:", len(recipe_links))

    recipes = []

    for index, url in enumerate(sorted(recipe_links), start=1):
        print(f"Processing {index}/{len(recipe_links)}: {url}")

        try:
            recipe = get_recipe_data(url, robots)

            if recipe is None:
                print("No recipe data found.")
                continue

            ingredients = recipe.get("recipeIngredient") or []

            if isinstance(ingredients, str):
                ingredients = [ingredients]

            dietary = recipe.get("suitableForDiet") or []

            if isinstance(dietary, str):
                dietary = [dietary]

            recipes.append({
                "title": recipe.get("name", ""),
                "description": recipe.get("description", ""),
                "ingredients": " | ".join(
                    str(item) for item in ingredients
                ),
                "cooking_time": convert_time(
                    recipe.get("totalTime")
                ),
                "difficulty_level": recipe.get("difficulty", ""),
                "dietary_categories": " | ".join(
                    str(item) for item in dietary
                ),
                "original_url": url
            })

        except requests.RequestException as error:
            print("Request failed:", error)

    if not recipes:
        raise RuntimeError("No recipes collected. CSV not overwritten.")

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=FIELDS, lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(recipes)

    print("\nCollection completed.")
    print("Recipes saved:", len(recipes))
    print("File:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
