Author: Sofia Mamone

## 1. Great British Chefs Data Collection
- Source: Great British Chefs
- Collection URL: https://www.greatbritishchefs.com/collections/pizza-recipes
- Number of recipes collected: 29
- Collection method: Python, Requests and BeautifulSoup (same approach as the BBC scraper, reusing its helper functions)
- Finding the recipes: the collection page only shows the first recipes ("Load more" button uses JavaScript), so the scraper also reads the site's yearly sitemaps (sitemap-YEAR-recipes.xml) and keeps the URLs that contain a pizza word (pizza, calzone, focaccia, flatbread, pide...). The URLs found are saved in scraping/gbc_urls.txt
- Only pizzas: a recipe is kept only if its title says it is a pizza or a dish usually called a pizza (pide, lahmacun, pissaladière, naanza); focaccias and flatbreads are skipped (71 recipes before this rule, 29 after)
- Polite crawling: robots.txt is respected, 2 seconds between requests
- Data format: CSV and JSON, same fields as the BBC and Jamie Oliver datasets
- Recipe IDs: GBC001, GBC002, ... (like BBC001 and JAM001)
- Extracted information: title, description, ingredients, cooking time, difficulty, dietary categories, recipe category, keywords and URL
- Recipes missing title, description, ingredients or cooking time are skipped
- Limitation: Great British Chefs shows a limited number of recipes for free, then asks to sign in or become a member (free student membership exists). Only freely available page data is collected; the method steps are not collected (no dataset has them)
- Food Network was the first choice, but from Italy foodnetwork.com redirects to the Italian site (foodnetwork.it), so it was replaced by Great British Chefs

## 2. Difficulty and Dietary Categories
- Difficulty: read from the tag shown on each recipe page (easy, medium, hard) -> Easy / Medium / Hard, or Unknown if not found
- Dietary categories: decided from the ingredients, written in the same format as the Jamie Oliver dataset so the search engine filter works on all sources
    - "Vegetarian Diet": no meat or fish
    - "Vegan Diet": vegetarian and no animal products (cheese, eggs, butter, milk, honey...), or the recipe says it is vegan
    - "Gluten Free Diet": only when the recipe says so
    - joined with " | " (e.g. "Vegetarian Diet | Vegan Diet"); "Unknown" when the recipe contains meat or fish
- Limitation: optional ingredients count too (e.g. "prosciutto, optional" makes a recipe not vegetarian)

## 3. Dataset Validation
- Script: scraping/check_gbc_dataset.py
- Total recipes: 29
- Duplicate URLs: 0
- Duplicate titles: 0 (one recipe was published twice, with a "-old" URL; duplicate titles are now removed)
- Missing values: 5, all in keywords (some pages have no keywords)
- Cooking time: min 10, mean 78.45, median 60, max 240 minutes
- Difficulty: Easy 24, Medium 5, Hard 0, Unknown 0
- Diet: Vegetarian 13, Gluten-free 1, Unknown 15

## 3b. Recipe Images
- Script: scraping/collect_images.py -> data/recipe_images.csv (id, image_url)
- Separate file, because the agreed dataset structure has no image field (the datasets are not changed)
- For every recipe of the three datasets: image from the JSON-LD recipe data (URL, list or ImageObject), otherwise og:image; relative links made absolute
- robots.txt respected, 2 seconds between requests; running it again only retries recipes without an image
- The interface shows the photo, or the pizza illustration if there is none or it fails to load

## 4. Result Snippets
- Implemented in snippets/snippets.py (function make_snippet)
- Tests: snippets/test_snippets.py (9 tests) and snippets/test_bbc_snippets.py (real BBC recipes)
- Text used: description, method steps (if available), ingredients
- Ingredient formats handled: list (JSON), list written as text (BBC / GBC CSV), " | " separated (Jamie Oliver CSV, section headers like "DOUGH" skipped)
- Window: 30 words, chosen with score = 100 x (different query words) + (total matches)
- Ties: the window whose first match is closest to its start (so the highlight is not cut by the 3-line limit)
- The snippet starts at the beginning of a sentence when one starts up to 8 words before
- Query words are highlighted with <mark>; the text is HTML-escaped first
- Normalisation: lowercase, punctuation removed, simple plurals (pizzas -> pizza, tomatoes -> tomato)
- Limitation: no full stemming ("baking" does not match "bake")

## 5. User Interface and Integration
- Flask app: interface/app.py (run: python interface/app.py, then http://127.0.0.1:5000)
- Uses PizzaSearchEngine from search_engine/search.py (Amos), which uses rocchio_update from relevance_feedback/rocchio.py (Iris), and make_snippet from snippets/snippets.py
- The Great British Chefs dataset has the same columns as the BBC and Jamie Oliver ones; the app passes it to PizzaSearchEngine with dataset_paths (no change to search_engine/search.py)
- Pages: / (home), /search (results), /recipe/<id> (recipe)
- Filters (one choice each, like the search engine's parameters): cooking time (max_time), difficulty, diet (dietary); the diet counts use the search engine's own matches_diet, so they agree with the filter
- Relevance feedback: radio buttons named vote-<recipe id> (relevant / not-relevant) -> relevant_ids and irrelevant_ids of search(); the votes are kept in the URL when changing page or filters
- 10 results per page; the numbers next to the filters are the results of the query without filters
- Empty search: lists all recipes (sources interleaved: BBC001, GBC001, JAM001, ...), still filterable; feedback works with only the votes
- Similar recipes on the recipe page ("more like this"): engine.search with relevant_ids = [opened recipe] + the user's relevant votes, irrelevant_ids = the not-relevant votes, same query and filters (filled without filters if fewer than 3); the opened and already-voted recipes are skipped; top 3 shown with snippets. The search (q, filters, votes) is carried in the recipe page URL, so "Back to results" returns to the same results
- The datasets have no ratings, authors or method steps: the pages show cooking time and difficulty instead of ratings, and link to the original website for the method (with a membership note on Great British Chefs recipes)
- Photos come from data/recipe_images.csv (templates/photo.html), with the pizza illustration as fallback
- Design: first prototype in Figma, then HTML and CSS; colours tomato red, cream, basil green, wood brown; fonts DM Serif Display and DM Sans; responsive at 1100px, 760px and 430px

## 6. Code Quality
- All my Python files pass Flake8 (same check as the rest of the project):
  python -m flake8 scraping/gbc_scraper.py scraping/check_gbc_dataset.py scraping/collect_images.py snippets interface/app.py
