import re
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

INPUT_FILE = DATA_DIR / "jamie_oliver_raw.csv"
OUTPUT_FILE = DATA_DIR / "jamie_oliver_recipes.csv"


def fix_encoding(text):
    if pd.isna(text):
        return ""

    text = str(text)

    if any(char in text for char in ["â", "Â", "Ã"]):
        for encoding in ["cp1252", "latin1"]:
            try:
                return text.encode(encoding).decode("utf-8")
            except (UnicodeError, ValueError):
                continue

    return text


def classify_difficulty(row):
    original = str(row["difficulty_level"]).strip().lower()

    if original in ["easy", "medium", "hard"]:
        return original.capitalize()

    cooking_time = row["cooking_time"]

    ingredient_count = len([
        ingredient
        for ingredient in row["ingredients"].split("|")
        if ingredient.strip()
    ])

    if pd.isna(cooking_time):
        return "Unknown"

    if cooking_time <= 30 and ingredient_count <= 10:
        return "Easy"

    if cooking_time <= 75 and ingredient_count <= 20:
        return "Medium"

    return "Hard"


def clean_dietary_categories(value):
    if pd.isna(value) or not str(value).strip():
        return "Unknown"

    cleaned = []

    for category in str(value).split("|"):
        category = category.strip()

        category = re.sub(
            r"^https?://schema\.org/",
            "",
            category
        )

        category = re.sub(
            r"(?<=[a-z])(?=[A-Z])",
            " ",
            category
        )

        if category and category not in cleaned:
            cleaned.append(category)

    return " | ".join(cleaned) if cleaned else "Unknown"


def assign_ids(df):
    existing_ids = {}

    if OUTPUT_FILE.exists():
        previous = pd.read_csv(OUTPUT_FILE)

        if "id" in previous.columns:
            existing_ids = dict(
                zip(previous["original_url"], previous["id"])
            )
        else:
            existing_ids = {
                url: f"JAM{i:03d}"
                for i, url in enumerate(
                    previous["original_url"], start=1
                )
            }

    next_id = max(
        [
            int(recipe_id[3:])
            for recipe_id in existing_ids.values()
            if re.fullmatch(r"JAM\d+", str(recipe_id))
        ],
        default=0
    ) + 1

    ids = []

    for url in df["original_url"]:
        if url not in existing_ids:
            existing_ids[url] = f"JAM{next_id:03d}"
            next_id += 1

        ids.append(existing_ids[url])

    return ids


def main():
    df = pd.read_csv(INPUT_FILE)

    if df.empty:
        raise ValueError("Raw dataset is empty.")

    df = df.drop_duplicates(
        subset="original_url"
    ).reset_index(drop=True)

    for column in [
        "title",
        "description",
        "ingredients",
        "original_url"
    ]:
        df[column] = df[column].apply(fix_encoding)

    df["cooking_time"] = pd.to_numeric(
        df["cooking_time"],
        errors="coerce"
    )

    df["difficulty_level"] = df.apply(
        classify_difficulty,
        axis=1
    )

    df["dietary_categories"] = df[
        "dietary_categories"
    ].apply(clean_dietary_categories)

    df = df.rename(
        columns={"difficulty_level": "difficulty"}
    )

    df.insert(0, "id", assign_ids(df))

    df["source"] = "Jamie Oliver"
    df["recipe_category"] = "Pizza"
    df["keywords"] = ""

    columns = [
        "id",
        "title",
        "description",
        "ingredients",
        "cooking_time",
        "difficulty",
        "dietary_categories",
        "recipe_category",
        "keywords",
        "original_url",
        "source"
    ]

    df = df[columns]

    assert df["id"].is_unique, "Duplicate IDs detected."
    assert df["original_url"].is_unique, "Duplicate URLs detected."

    for column in ["title", "description", "ingredients", "original_url"]:
        assert df[column].str.strip().ne("").all(), (
            f"Missing values in {column}"
        )

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8"
    )

    print("\nDATA CLEANING COMPLETED")
    print("-----------------------")
    print("Total recipes:", len(df))
    print("Unique IDs:", df["id"].nunique())
    print("Duplicate URLs:", df["original_url"].duplicated().sum())

    print("\nDIFFICULTY DISTRIBUTION:")
    print(df["difficulty"].value_counts())

    print("\nDIETARY CATEGORIES:")
    print(df["dietary_categories"].value_counts())

    print("\nMISSING COOKING TIMES:")
    print(df["cooking_time"].isna().sum())

    print("\nFIRST FIVE RECIPES:")
    print(df[["id", "title", "source"]].head().to_string(index=False))

    print("\nCleaned dataset saved to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()
