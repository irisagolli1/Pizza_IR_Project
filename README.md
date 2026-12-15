# Pizza Recipe Information Retrieval System

## 1. Project Overview

The Pizza Recipe Information Retrieval System is a search application designed to help users find pizza recipes from multiple online cooking websites.

The system collects recipe information from different sources and uses information retrieval techniques to rank results according to their relevance.

The project also includes filtering options, relevant text snippets and a relevance feedback mechanism.

### Project Objectives

- Collect pizza recipes from multiple online sources.
- Implement an effective recipe search engine.
- Rank search results according to their relevance.
- Allow users to filter recipes using different attributes.
- Display relevant snippets with highlighted query terms.
- Improve search results through user relevance feedback.

## 2. Main Features

### Recipe Search

Users can enter a search query to find relevant pizza recipes.

### TF-IDF and Cosine Similarity

The search engine implements the Vector Space Model using TF-IDF to represent recipe documents and queries as numerical vectors.

Each recipe document combines its title, description and ingredients.

The TF-IDF vectorizer uses:

- Lowercase normalization.
- English stop-word removal.
- Unigrams and bigrams.

Cosine similarity is used to calculate the similarity between the query and each recipe.

Results with zero similarity are excluded, and the remaining results are ranked in descending order of similarity.

### Recipe Filtering

Users can narrow down search results using three filtering options:

- Maximum cooking time in minutes.
- Recipe difficulty.
- Dietary classification.

Multiple filters can be applied simultaneously.

Difficulty matching is case-insensitive, while dietary filtering uses normalized, exact category matching.

Recipes with unknown cooking times are excluded when the cooking time filter is active.

### Result Snippets

Each result in the interface shows a short extract of the recipe (a Google-style snippet) with the query terms highlighted. See section 5.

### Rocchio Relevance Feedback

Users can mark retrieved recipes as relevant or irrelevant. The Rocchio algorithm uses this feedback to update the original query vector and improve the ranking of subsequent results.

### Similar Recipes and Negated Queries

The recipe page suggests three similar recipes, using the opened recipe as relevance feedback (see section 6). Queries can exclude ingredients with "without", "no", "not", "except" or a minus sign (for example "pizza without tomato"), and an empty search lists all recipes.

## 3. Data Collection

The project is designed to collect pizza recipes from three online sources:

- BBC Good Food
- Jamie Oliver
- Great British Chefs

Recipe information is collected and organized into structured datasets for use by the search engine.

### BBC Good Food Dataset

The BBC Good Food collection was retrieved using Python, Requests and BeautifulSoup. Recipe information was extracted from structured JSON-LD data where available.

The collected dataset currently contains **40 recipes**.

### Standardized Dataset Fields

- id: Unique recipe identifier.
- title: Recipe title.
- description: Recipe description.
- ingredients: List of recipe ingredients.
- cooking_time: Recorded recipe duration in minutes.
- difficulty: Recipe difficulty.
- dietary_categories: Dietary classification.
- recipe_category: Recipe category.
- keywords: Recipe-related keywords.
- original_url: Original recipe webpage.
- source: Website from which the recipe was collected.

### BBC Dataset Validation

The collected dataset was checked for missing values and duplicate records.

- Total recipes: 40
- Duplicate URLs: 0
- Duplicate titles: 0
- Missing IDs: 0
- Missing titles: 0
- Missing descriptions: 0
- Missing ingredients: 0
- Missing cooking times: 0

Cooking time statistics:

- Minimum: 20 minutes
- Average: 56.25 minutes
- Median: 50 minutes
- Maximum: 120 minutes

**Data limitations:** Difficulty is currently set to Unknown for all BBC recipes, and dietary categories have not yet been extracted. These fields should not be interpreted as verified classifications.

The BBC datasets are stored in CSV and JSON formats.

### Jamie Oliver Dataset

The Jamie Oliver collection was retrieved using Python, Requests and BeautifulSoup.

Recipe URLs were discovered from the pizza category page, and recipe information was extracted from structured JSON-LD metadata.

The crawler checks robots.txt, uses an identifiable user agent and applies a minimum two-second delay before recipe page requests.

The collected dataset contains **30 recipes**.

Raw dataset:

`data/jamie_oliver_raw.csv`

Cleaned dataset:

`data/jamie_oliver_recipes.csv`

### Jamie Oliver Data Preprocessing

The preprocessing pipeline performs:

- Character encoding correction.
- Duplicate URL removal.
- Cooking time normalization.
- Dietary category normalization.
- Difficulty estimation.
- Permanent recipe ID assignment.
- Dataset column standardization.
- Essential field validation.

Jamie Oliver recipes use identifiers beginning with JAM, while BBC Good Food recipes use identifiers beginning with BBC.

### Jamie Oliver Dataset Validation

| Metric | Result |
|---|---:|
| Total recipes | 30 |
| Unique IDs | 30 |
| Duplicate URLs | 0 |
| Missing titles | 0 |
| Missing descriptions | 0 |
| Missing ingredients | 0 |
| Missing cooking times | 1 |
| Unknown dietary classifications | 16 |

Difficulty distribution:

| Difficulty | Recipes |
|---|---:|
| Easy | 6 |
| Medium | 16 |
| Hard | 7 |
| Unknown | 1 |

When official difficulty metadata is unavailable, difficulty is estimated using cooking time and ingredient count.

- Easy: Up to 30 minutes and 10 ingredients.
- Medium: Up to 75 minutes and 20 ingredients, excluding recipes classified as Easy.
- Hard: Recipes exceeding the Easy and Medium criteria.
- Unknown: Recipes without cooking time or recognized difficulty metadata.

**Data limitations:** Difficulty classifications are heuristic estimates. Missing dietary categories are not inferred. One recipe has missing cooking time. Recipe keywords were not collected. The crawler covers recipes discovered on the initial pizza category page rather than verified exhaustive website coverage.

### Great British Chefs Dataset

The Great British Chefs collection was retrieved using Python, Requests and BeautifulSoup, with the same approach as the BBC scraper (it reuses its helper functions). Recipe information was extracted from structured JSON-LD metadata.

The pizza collection page only shows the first recipes, because the others are loaded with a "Load more" button (JavaScript). For this reason the crawler also reads the yearly sitemaps of the website (`sitemap-YEAR-recipes.xml`), which list every recipe, and keeps the URLs containing a pizza word (pizza, calzone, focaccia, flatbread, pide, ...). The URLs found are saved in `scraping/gbc_urls.txt`. These words also find focaccias and flatbreads, so a recipe is only kept when its title says it is a pizza, or a dish usually called a pizza (pide, lahmacun, pissaladière, naanza).

The crawler checks robots.txt and waits two seconds between recipe page requests.

Food Network was the first choice for the third source, but from Italy foodnetwork.com redirects to the Italian website (foodnetwork.it), so it was replaced by Great British Chefs.

The collected dataset contains **29 recipes**.

Dataset:

`data/great_british_chefs.csv` (and `.json`)

### Great British Chefs Data Processing

- Same columns as the BBC Good Food and Jamie Oliver datasets.
- Recipe IDs beginning with GBC (GBC001, GBC002, ...).
- Cooking time in minutes (total time, or preparation + cooking time).
- Difficulty read from the tag shown on each recipe page (Easy, Medium, Hard), or Unknown.
- Dietary categories decided from the ingredients, in the same format as the Jamie Oliver dataset: "Vegetarian Diet", "Vegan Diet" and "Gluten Free Diet" joined with " | ", or "Unknown" when the recipe contains meat or fish.
- Recipes without a title, description, ingredients or cooking time are skipped.
- Recipes whose title is not a pizza (for example focaccias and flatbreads) are skipped.
- Duplicate URLs and duplicate titles are removed (the same recipe was published twice, once with an "-old" URL).

### Great British Chefs Dataset Validation

The dataset is checked with `scraping/check_gbc_dataset.py`.

| Metric | Result |
|---|---:|
| Total recipes | 29 |
| Duplicate URLs | 0 |
| Duplicate titles | 0 |
| Missing values | 5 (keywords only) |

Difficulty distribution:

| Difficulty | Recipes |
|---|---:|
| Easy | 24 |
| Medium | 5 |
| Hard | 0 |
| Unknown | 0 |

**Data limitations:** dietary categories are decided automatically from the ingredients, so optional ingredients also count (for example "prosciutto, optional" makes a recipe not vegetarian). Gluten-free is only set when the recipe says so. Great British Chefs shows a limited number of recipes for free; after that it asks visitors to sign in or become a member (a free student membership is available), so a user following the link to the original recipe may be asked to sign in. Only freely available page data (title, description, ingredients, times, difficulty) is collected.

### Recipe Images

The agreed dataset structure has no image field, so the recipe photos are stored in a separate file instead of changing the datasets:

`data/recipe_images.csv` (columns: `id`, `image_url`)

`scraping/collect_images.py` opens the original page of every recipe in the three datasets and reads the main image from the JSON-LD recipe data, or from the page's `og:image` tag. It checks robots.txt and waits two seconds between requests. Running it again only retries the recipes that still have no image.

The interface shows the photo of each recipe and uses a pizza illustration when there is no photo or it cannot be loaded.

### Combined Dataset

The search engine currently indexes:

| Source | Recipes |
|---|---:|
| BBC Good Food | 40 |
| Jamie Oliver | 30 |
| Great British Chefs | 29 |
| Total | 99 |

All recipes are indexed within a shared TF-IDF feature space.

The search engine supports configurable dataset paths, allowing additional standardized CSV datasets to be integrated.

## 4. Rocchio Relevance Feedback

The project implements the Rocchio algorithm to improve search results based on user feedback.

The algorithm modifies the original query vector by considering relevant and irrelevant documents.

The Rocchio formula is:

Q_new = αQ_old + βD_relevant − γD_irrelevant

Where:

- Q_old is the original query vector.
- D_relevant is the centroid of relevant document vectors.
- D_irrelevant is the centroid of irrelevant document vectors.
- α controls the influence of the original query.
- β controls the influence of relevant documents.
- γ controls the influence of irrelevant documents.

The implementation uses TF-IDF document vectors and NumPy to calculate the updated query vector.

### Parameters

- α (alpha): 1.0
- β (beta): 0.75
- γ (gamma): 0.15

Negative values in the updated query vector are clipped to zero.

The search engine integrates the Rocchio implementation by mapping relevant and irrelevant recipe identifiers to their corresponding document texts.

Cosine similarity is recalculated using the updated query vector to produce a revised ranking.

## 5. Result Snippets

Each search result shows a short extract of the recipe (a Google-style snippet) with the query words highlighted. It is implemented in `snippets/snippets.py` (function `make_snippet`).

The algorithm:

1. Join the recipe text: description, method steps (if available) and ingredients. The ingredients are read in every format used in `data/`: a list (JSON), a list written as text (BBC and Great British Chefs CSV) and a list separated by " | " (Jamie Oliver CSV, whose section headers such as "DOUGH" are skipped).
2. Normalise the words of the text and of the query in the same way: lowercase, no punctuation, simple plurals removed (pizzas -> pizza, tomatoes -> tomato). Stop words such as "the" and "with" are ignored.
3. Slide a window of 30 words over the text and score each position:

   score = 100 × (number of different query words in the window) + (total number of matches)

   A window containing different query words is preferred to one that repeats the same word. On ties, the window whose first match is closest to its start wins, so the highlighted words are not cut by the 3-line limit of the interface.
4. If a sentence starts up to 8 words before the chosen window, the snippet starts there.
5. The text is HTML-escaped and every query word is wrapped in `<mark>` (highlighted). "…" is added where the text was cut.
6. If no query word appears in the text, the first 30 words are shown.

**Limitation:** the normalisation does not do full stemming, so for example "baking" does not match "bake".

## 6. User Interface

The interface is a Flask web application in the `interface/` folder (`app.py`, `templates/` and `static/`). It connects all the parts of the project:

- the search engine (`search_engine/search.py`) loads the datasets (passed with `dataset_paths`), ranks the recipes with TF-IDF and cosine similarity and applies the filters;
- the relevance feedback (`relevance_feedback/rocchio.py`) is used by the search engine when the user marks results;
- the snippets (`snippets/snippets.py`) are generated for every result.

Pages:

- **Home** (`/`) – search bar, example searches and four recipes to try (one from each website first).
- **Results** (`/search?q=...`) – an empty search lists all recipes, which can still be filtered. Otherwise, results ranked by the search engine, 10 per page, each with its snippet, cooking time, difficulty and dietary categories.
  - Filters: maximum cooking time (30, 60 or 120 minutes), difficulty (Easy, Medium, Hard) and diet (Vegetarian, Vegan, Gluten-free), one choice each, like the parameters of the search engine. Next to each option, the number of results it would give.
  - Relevance feedback: every result has "Relevant" / "Not relevant" buttons. "Refine results" sends the choices to the search engine, which updates the query with the Rocchio algorithm. The votes are kept when changing page or filters, and "Reset" removes them.
- **Recipe** (`/recipe/<id>`) – website, title, description, dietary categories, cooking time, difficulty, number of ingredients, the ingredients list (with the section headers of the Jamie Oliver recipes) and a link to the original recipe. The datasets do not contain the method steps, so the page links to the original website for them.
  - Similar recipes ("more like this"): three recipes similar to the one opened. Opening a recipe counts as relevance feedback: the Rocchio algorithm moves the query toward this recipe (and toward the recipes marked as relevant, away from those marked as not relevant). Without a query, the recipe itself is the query. The filters of the search still apply, and each card shows its snippet with the query words highlighted. The recipe page keeps the search (query, filters and votes) in its URL, so "Back to results" returns to the same results.

Every recipe shows its photo from the original website (see "Recipe Images"), or a pizza illustration when there is none. On Great British Chefs recipes, a note explains that the website may ask for a membership.

The design was first prototyped in Figma and then written in HTML and CSS. The pages adapt to tablets and phones (1100px, 760px and 430px).

## 7. Testing and Results

### Rocchio Unit Tests

The following scenarios were tested:

1. Positive feedback only.
2. Negative feedback only.
3. Combined positive and negative feedback.
4. No feedback.

All tests completed successfully.

The no-feedback test confirmed that the updated query vector remains identical to the original query vector when no relevant or irrelevant documents are provided.

### BBC Good Food Dataset Test

The algorithm was also tested using the collected BBC Good Food dataset.

A sample query was used:

"vegetarian pizza with tomato and cheese"

The original search ranking was compared with the ranking after applying relevance feedback.

The example feedback used the first recipe in the dataset as relevant and the last recipe as irrelevant.

The original search results ranked "Spinach & blue cheese pizza" first, with a similarity score of approximately 0.2823.

After applying Rocchio feedback, "Pizza Margherita in 4 easy steps" ranked first, with a similarity score of approximately 0.6590.

This demonstrated that the relevance feedback mechanism can change the query representation and ranking based on the selected documents.

### Combined Search Engine Tests

The search engine was tested using the combined dataset of 70 recipes.

| Test | Result |
|---|---|
| Dataset integrity | Passed |
| Standard search | Passed |
| Ranking order | Passed |
| Cooking time filtering | Passed |
| Difficulty filtering | Passed |
| Dietary filtering | Passed |
| Exact dietary matching | Passed |
| Combined filtering | Passed |
| Top-k result limitation | Passed |
| No matching results | Passed |
| Empty query | Passed |
| Rocchio relevance feedback | Passed |

**Total automated search engine tests: 12/12 passed.**

### Snippet Tests

The snippet algorithm was tested with 9 unit tests (`snippets/test_snippets.py`):

| Test | Result |
|---|---|
| Word normalisation | Passed |
| Highlighting with punctuation | Passed |
| HTML escaping | Passed |
| Choice of the best window | Passed |
| Recipe without matches | Passed |
| Matches in the ingredients | Passed |
| Empty recipe | Passed |
| Ingredient formats of all datasets | Passed |
| Jamie Oliver section headers skipped | Passed |

**Total snippet tests: 9/9 passed.**

It was also tested on the BBC Good Food dataset (`snippets/test_bbc_snippets.py`). For the query "vegetarian pizza with tomato and cheese", the first result "Spinach & blue cheese pizza" gets the snippet:

"This **vegetarian** **pizza** is super-quick to make because the base is yeast free. Packed with spinach, walnuts, mushrooms and blue **cheese**, it's super-tasty too. …"

### Code Quality

The Jamie Oliver scraper, data cleaner, search engine and automated search engine tests passed Flake8 inspection without reported violations. The Great British Chefs scraper, the image collector, the snippets and their tests, and the web application also passed Flake8 inspection without reported violations.

### Testing Limitations

These technical tests establish functional correctness but do not constitute a formal evaluation of retrieval effectiveness or usability.

## 8. Technologies Used

- Python 3
- Requests
- BeautifulSoup
- Pandas
- NumPy
- Scikit-learn
- TF-IDF
- Cosine Similarity
- Flask (web application)
- HTML and CSS (user interface)
- Figma (interface prototype)
- Rocchio Relevance Feedback
- Unittest
- Flake8

## 9. Installation and Setup

### Requirements

- Python 3.10 or newer (tested with Python 3.11, 3.12 and 3.13)
- pip
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/irisagolli1/Pizza_IR_Project.git
cd Pizza_IR_Project
```

Alternatively, open the existing project folder in VS Code.

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
```

### Step 3: Activate the Virtual Environment

On macOS or Linux:

```bash
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

## 10. Running the Tests

Run the following commands from the main project directory.

### Test Rocchio Implementation

```bash
python relevance_feedback/test_rocchio.py
```

### Test Rocchio with BBC Recipes

```bash
python relevance_feedback/test_bbc_rocchio.py
```

### Validate BBC Dataset

```bash
python scraping/check_dataset.py
```

### Collect Jamie Oliver Recipes

```bash
python scraping/jamie_oliver_scraper.py
```

### Clean and Validate Jamie Oliver Dataset

```bash
python scraping/jamie_oliver_cleaner.py
```

### Collect Great British Chefs Recipes

```bash
python scraping/gbc_scraper.py
```

### Validate Great British Chefs Dataset

```bash
python scraping/check_gbc_dataset.py
```

### Collect Recipe Images

```bash
python scraping/collect_images.py
```

### Run Search Engine Demonstrations

```bash
python search_engine/search.py
```

### Run Automated Search Engine Tests

```bash
python search_engine/test_search.py
```

### Test Result Snippets

```bash
python snippets/test_snippets.py
```

### Test Snippets with BBC Recipes

```bash
python snippets/test_bbc_snippets.py
```

### Code Quality Inspection

Install Flake8 if necessary:

```bash
python -m pip install flake8
```

Run the inspection:

```bash
python -m flake8 scraping/jamie_oliver_scraper.py scraping/jamie_oliver_cleaner.py search_engine/search.py search_engine/test_search.py
python -m flake8 scraping/gbc_scraper.py scraping/check_gbc_dataset.py scraping/collect_images.py snippets interface/app.py
```

## 11. Running the Application

From the main project folder, with the virtual environment active:

```bash
python interface/app.py
```

Then open http://127.0.0.1:5000 in the browser.

The application uses the BBC Good Food, Jamie Oliver and Great British Chefs datasets (99 recipes).

## 12. Project Evaluation

The system was evaluated by three students from the class, who were not involved in the project. After a short explanation of the system, each user completed the same tasks: searching for a recipe with and without a certain ingredient, refining the results with relevance feedback, using the filters, and browsing the interface.

They reported two problems, both fixed:

- Searching "without tomato" returned recipes with tomato, because the search engine drops "without" as a stop word. Words after "without", "no", "not" or "except" now exclude the recipes that contain them.
- The recipe page had two buttons leading to the same original page. Only the "Read the method" button remains.

One user also thought the relevance feedback bar looked like a search field, so it was redesigned as a tip with an icon and a title. All other tasks were completed without problems. The full evaluation is described in the final project report.

## 13. Project Contributors

- Iris Agolli – BBC Good Food data collection and Rocchio relevance feedback.
- Amos Disha – Jamie Oliver data collection, dataset preprocessing, TF-IDF, cosine similarity, recipe filtering and automated search engine testing.
- Sofia Mamone – Great British Chefs data collection, user interface, result snippets and integration of the components in the web application.

### Technical Documentation

Additional implementation details are available in:

- `documentation/notes_iris.md`
- `documentation/notes_amos.md`
- `documentation/notes_sofia.md`

## 14. Conclusion

The project combines recipe data collection, information retrieval techniques and user relevance feedback to create a specialized pizza recipe search system.

By combining TF-IDF, cosine similarity, filtering and the Rocchio algorithm, the system aims to provide relevant search results and allow users to improve those results through feedback.