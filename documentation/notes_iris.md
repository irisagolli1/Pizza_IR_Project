Author: Iris Agolli

## 1. BBC Good Food Data Collection
- Source: BBC Good Food
- Collection URL: https://www.bbcgoodfood.com/recipes/collection/pizza-recipes
- Number of recipes collected: 40
- Collection method: Python, Requests and BeautifulSoup
- Data format: CSV and JSON
- Extracted information: title, description, ingredients, cooking time, recipe category, keywords and URL.

## 2. Dataset Validation
- Total recipes: 40
- Duplicate URLs: 0
- Duplicate titles: 0
- Missing titles: 0
- Missing descriptions: 0
- Missing ingredients: 0
- Missing cooking times: 0
- Difficulty: Unknown for all recipes
- Dietary categories: Not extracted yet

## 3. Rocchio Relevance Feedback
- Implemented in rocchio.py
- Tests: test_rocchio.py
- Algorithm used is the Rocchio algorithm
- Alpha: 1.0
- Beta: 0.75
- Gamma: 0.15
- Vector representation: TF-IDF

## 4. Testing
- Positive feedback
- Negative feedback
- Combined feedback
- No feedback