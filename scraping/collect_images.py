"""Collect the main photo of every recipe, for the web interface.

The agreed dataset structure has no image field, so the photos are saved
in a separate file instead of changing the datasets:

    data/recipe_images.csv   (id, image_url)

For each recipe in the BBC Good Food, Jamie Oliver and Great British Chefs
datasets, the original page is downloaded and the image is read from the
JSON-LD recipe data (like the scrapers do), or from the page's og:image tag.

Run from the main project folder:
    python scraping/collect_images.py
"""

import json
import time
from pathlib import Path
from urllib import robotparser
from urllib.parse import urljoin, urlparse

import pandas as pd
import requests
from bs4 import BeautifulSoup

from bbc_scraper import find_recipe

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

DATASETS = [
    "data/bbc_good_food.csv",
    "data/jamie_oliver_recipes.csv",
    "data/great_british_chefs.csv",
]

OUTPUT = "data/recipe_images.csv"

robots_cache = {}


def can_fetch(url):
    """Respect the robots.txt of each website."""

    site = urlparse(url).scheme + "://" + urlparse(url).netloc

    if site not in robots_cache:

        rules = robotparser.RobotFileParser(site + "/robots.txt")

        try:
            rules.read()
        except Exception:
            rules = None

        robots_cache[site] = rules

    rules = robots_cache[site]

    return rules is None or rules.can_fetch(HEADERS["User-Agent"], url)


def image_from_value(value):
    """JSON-LD images can be a URL, a list, or an ImageObject."""

    if isinstance(value, str):
        return value

    if isinstance(value, list):

        for item in value:
            found = image_from_value(item)

            if found:
                return found

    if isinstance(value, dict):
        return value.get("url") or value.get("contentUrl")

    return None


def find_image(html, page_url):
    """The recipe's main image: JSON-LD first, then og:image."""

    soup = BeautifulSoup(html, "html.parser")

    for script in soup.find_all("script", type="application/ld+json"):

        try:
            data = json.loads(script.string or script.get_text())
            recipe = find_recipe(data)
        except (json.JSONDecodeError, TypeError):
            continue

        if recipe:
            image = image_from_value(recipe.get("image"))

            if image:
                return urljoin(page_url, image)

    meta = soup.find("meta", attrs={"property": "og:image"})

    if meta and meta.get("content"):
        return urljoin(page_url, meta["content"])

    return None


def main():

    recipes = pd.concat(
        [pd.read_csv(path) for path in DATASETS if Path(path).exists()],
        ignore_index=True
    )

    # keep the images already found, so the script can be run again
    known = {}

    if Path(OUTPUT).exists():
        saved = pd.read_csv(OUTPUT).dropna()
        known = dict(zip(saved["id"], saved["image_url"]))

    rows = []

    for recipe in recipes.itertuples():

        if recipe.id in known:
            rows.append({"id": recipe.id, "image_url": known[recipe.id]})
            continue

        url = str(recipe.original_url)

        if not can_fetch(url):
            print("Not allowed by robots.txt:", url)
            continue

        print("Image for", recipe.id, url)

        try:
            response = requests.get(url, headers=HEADERS, timeout=20)
            response.raise_for_status()
            image = find_image(response.text, url)

        except requests.RequestException as error:
            print("Request error:", url, error)
            image = None

        if image:
            rows.append({"id": recipe.id, "image_url": image})
        else:
            print("No image found:", url)

        time.sleep(2)

    pd.DataFrame(rows, columns=["id", "image_url"]).to_csv(
        OUTPUT,
        index=False
    )

    print("\nRecipes:", len(recipes))
    print("Images found:", len(rows))
    print("Saved in", OUTPUT)


if __name__ == "__main__":
    main()
