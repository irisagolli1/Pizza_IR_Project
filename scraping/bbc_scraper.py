
import requests
import json
import pandas as pd
import re
import time

from bs4 import BeautifulSoup


HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


def extract_minutes(duration):
    """Convert ISO 8601 duration into minutes."""

    if not duration:
        return None

    hours = re.search(r"(\d+)H", duration)
    minutes = re.search(r"(\d+)M", duration)

    total = 0

    if hours:
        total += int(hours.group(1)) * 60

    if minutes:
        total += int(minutes.group(1))

    return total


def find_recipe(data):
    """Find a Recipe object in JSON-LD."""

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

        for value in data.values():

            if isinstance(value, (dict, list)):

                result = find_recipe(value)

                if result:
                    return result

    return None


def extract_recipe(url):

    try:

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=20
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        recipe_data = None

        scripts = soup.find_all(
            "script",
            type="application/ld+json"
        )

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

        ingredients = recipe_data.get(
            "recipeIngredient", []
        )

        if isinstance(ingredients, str):
            ingredients = [ingredients]

        description = recipe_data.get(
            "description", ""
        )

        # Prefer total time, otherwise estimate
        # from preparation and cooking time.

        total_time = recipe_data.get("totalTime")

        if total_time:

            cooking_time = extract_minutes(total_time)

        else:

            prep = extract_minutes(
                recipe_data.get("prepTime")
            )

            cook = extract_minutes(
                recipe_data.get("cookTime")
            )

            cooking_time = (
                prep + cook
                if prep is not None and cook is not None
                else None
            )

        keywords = recipe_data.get("keywords", "")

        if isinstance(keywords, list):
            keywords = ", ".join(keywords)

        recipe_category = recipe_data.get(
            "recipeCategory", ""
        )

        if isinstance(recipe_category, list):
            recipe_category = ", ".join(recipe_category)

        return {

            "title": recipe_data.get("name"),

            "description": description,

            "ingredients": ingredients,

            "cooking_time": cooking_time,

            "difficulty": "Unknown",

            "dietary_categories": "",

            "recipe_category": recipe_category,

            "keywords": keywords,

            "original_url": url,

            "source": "BBC Good Food"

        }

    except requests.RequestException as error:

        print("Request error:", url, error)

        return None


def main():

    with open(
        "scraping/urls.txt",
        "r"
    ) as file:

        urls = [
            line.strip()
            for line in file
            if line.strip()
        ]

    recipes = []

    for url in urls:

        print("Collecting:", url)

        recipe = extract_recipe(url)

        if recipe:
            recipes.append(recipe)

        time.sleep(2)

    df = pd.DataFrame(recipes)

    if not df.empty:

        df.drop_duplicates(
            subset=["original_url"],
            inplace=True
        )

        df.insert(
            0,
            "id",
            [
                f"BBC{i:03d}"
                for i in range(1, len(df) + 1)
            ]
        )

    df.to_csv(
        "data/bbc_good_food.csv",
        index=False
    )

    df.to_json(
        "data/bbc_good_food.json",
        orient="records",
        indent=4,
        force_ascii=False
    )

    print("\nCollection completed.")

    print("Total recipes:", len(df))


if __name__ == "__main__":
    main()
