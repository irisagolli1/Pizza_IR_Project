# Jamie Oliver Data Collection and Search Engine

Author: Amos Disha

## 1. Responsibilities

- Jamie Oliver recipe collection.
- Dataset cleaning and standardization.
- TF-IDF document and query representation.
- Cosine similarity ranking.
- Cooking time, difficulty and dietary filtering.
- Integration with Rocchio relevance feedback.
- Automated functional testing.

## 2. Web Crawling

The Jamie Oliver dataset was collected using Python,
Requests and BeautifulSoup.

Recipe URLs were discovered from the pizza category page.
Structured recipe information was extracted from JSON-LD
metadata embedded in individual recipe pages.

The crawler checks robots.txt before accessing pages,
uses an identifiable user agent and applies a minimum
two-second delay before page requests.

The raw dataset is stored in:

data/jamie_oliver_raw.csv

## 3. Dataset Cleaning

The cleaning pipeline performs:

- Character encoding correction.
- Duplicate URL removal.
- Cooking time normalization into minutes.
- Dietary category normalization.
- Difficulty estimation when metadata is unavailable.
- Assignment and preservation of recipe identifiers.
- Validation of essential recipe fields.
- Standardization of dataset columns.

Jamie Oliver recipes use identifiers beginning with JAM,
such as JAM001 and JAM002.

The cleaned dataset is stored in:

data/jamie_oliver_recipes.csv

## 4. Dataset Validation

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

### Difficulty Distribution

| Difficulty | Recipes |
|---|---:|
| Easy | 6 |
| Medium | 16 |
| Hard | 7 |
| Unknown | 1 |

Difficulty is estimated using cooking time and the
number of ingredients when official metadata is absent.

Easy:
- Cooking time <= 30 minutes.
- Ingredient count <= 10.

Medium:
- Cooking time <= 75 minutes.
- Ingredient count <= 20.
- Does not satisfy the Easy criteria.

Hard:
- Does not satisfy the Easy or Medium criteria.

Unknown:
- Cooking time is unavailable and no recognized
  difficulty metadata is provided.

## 5. Information Retrieval Model

The search engine implements the Vector Space Model
using TF-IDF and cosine similarity.

Each recipe document combines:

- Title.
- Description.
- Ingredients.

The TF-IDF vectorizer uses:

- Lowercase normalization.
- English stop-word removal.
- Unigrams and bigrams.

The vectorizer is fitted on the combined recipe corpus.

User queries are transformed using the same vectorizer
to ensure a consistent feature space.

Cosine similarity measures the similarity between
the query vector and each recipe document vector.

Results with zero similarity are excluded.
Remaining results are ranked in descending order
of cosine similarity.

## 6. Recipe Filtering

Three filtering mechanisms are implemented.

### Cooking Time

Returns recipes whose recorded cooking time is less
than or equal to the specified maximum.

Recipes with missing cooking times are excluded when
this filter is active.

### Difficulty

Supports case-insensitive matching of recipe difficulty.

### Dietary Categories

Uses normalized, exact category matching.

For example, a vegetarian classification does not
automatically satisfy a vegan filter.

Multiple filters can be applied simultaneously.
All active filtering conditions must be satisfied.

## 7. Dataset Integration

The current search engine indexes:

- BBC Good Food: 40 recipes.
- Jamie Oliver: 30 recipes.
- Total: 70 recipes.

All recipes are represented in a shared TF-IDF
feature space.

The search engine supports configurable dataset paths,
allowing additional standardized CSV datasets to be
integrated.

Duplicate recipe identifiers are rejected.

## 8. Rocchio Integration

The search engine integrates the Rocchio implementation
provided by the relevance feedback component.

Relevant and irrelevant recipe identifiers are mapped
to their corresponding document texts.

The updated query vector is used to recalculate
cosine similarity and produce a revised ranking.

## 9. Automated Testing

The following 12 automated tests passed:

1. Dataset integrity.
2. Standard search.
3. Ranking order.
4. Cooking time filtering.
5. Difficulty filtering.
6. Dietary filtering.
7. Exact dietary matching.
8. Combined filtering.
9. Top-k result limitation.
10. No matching results.
11. Empty query.
12. Rocchio relevance feedback.

All four implementation and testing files also passed
Flake8 inspection without reported violations.

## 10. Reproducibility

Run the following commands from the project root.

Collect Jamie Oliver recipes:

    python scraping/jamie_oliver_scraper.py

Clean and validate the collected dataset:

    python scraping/jamie_oliver_cleaner.py

Run search engine demonstrations:

    python search_engine/search.py

Execute automated tests:

    python search_engine/test_search.py

## 11. Limitations

- Difficulty classifications are heuristic estimates
  when official metadata is unavailable.
- Missing dietary classifications are not inferred.
- One Jamie Oliver recipe has missing cooking time.
- The crawler covers recipes discovered on the initial
  pizza category page, not verified exhaustive coverage.
- BBC Good Food currently has incomplete difficulty
  and dietary metadata.
- Automated tests establish functional correctness,
  not formal retrieval effectiveness or usability.
- Third-source and frontend integration remain pending.
- Recipe keywords were not collected from Jamie Oliver.