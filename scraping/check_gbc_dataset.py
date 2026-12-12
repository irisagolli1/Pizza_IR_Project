import pandas as pd

df = pd.read_csv("data/great_british_chefs.csv")

print("\nDATASET OVERVIEW")
print("Total recipes:", len(df))

print("\nMISSING VALUES")
print(df.isnull().sum())

print("\nDUPLICATE URLS")
print(df["original_url"].duplicated().sum())

print("\nDUPLICATE TITLES")
print(df["title"].duplicated().sum())

print("\nCOOKING TIME STATISTICS")
print(df["cooking_time"].describe())

print("\nDIFFICULTY")
print(df["difficulty"].value_counts())

print("\nDIETARY CATEGORIES")
print(
    df["dietary_categories"]
    .str.split(" | ", regex=False)
    .explode()
    .value_counts()
)

print("\nAVAILABLE COLUMNS")
print(df.columns.tolist())

print("\nFIRST FIVE RECIPES")
print(df.head().to_string())
