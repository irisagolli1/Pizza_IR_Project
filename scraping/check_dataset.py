import pandas as pd

df = pd.read_csv("data/bbc_good_food.csv")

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

print("\nAVAILABLE COLUMNS")
print(df.columns.tolist())

print("\nFIRST FIVE RECIPES")
print(df.head().to_string())