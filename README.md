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

The planned interface displays short text snippets containing relevant information from each recipe, with query terms highlighted.

### Rocchio Relevance Feedback

Users can mark retrieved recipes as relevant or irrelevant. The Rocchio algorithm uses this feedback to update the original query vector and improve the ranking of subsequent results.

## 3. Data Collection

The project is designed to collect pizza recipes from three online sources:

- BBC Good Food
- Jamie Oliver
- Great British Chefs (pending confirmation and integration)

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

### Combined Dataset

The search engine currently indexes:

| Source | Recipes |
|---|---:|
| BBC Good Food | 40 |
| Jamie Oliver | 30 |
| Total | 70 |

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

## 5. Testing and Results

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

### Code Quality

The Jamie Oliver scraper, data cleaner, search engine and automated search engine tests passed Flake8 inspection without reported violations.

### Testing Limitations

These technical tests establish functional correctness but do not constitute a formal evaluation of retrieval effectiveness or usability.

## 6. Technologies Used

- Python 3
- Requests
- BeautifulSoup
- Pandas
- NumPy
- Scikit-learn
- TF-IDF
- Cosine Similarity
- Rocchio Relevance Feedback
- Unittest
- Flake8

## 7. Installation and Setup

### Requirements

- A Python version compatible with requirements.txt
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

## 8. Running the Tests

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

### Run Search Engine Demonstrations

```bash
python search_engine/search.py
```

### Run Automated Search Engine Tests

```bash
python search_engine/test_search.py
```

### Code Quality Inspection

Install Flake8 if necessary:

```bash
python -m pip install flake8
```

Run the inspection:

```bash
python -m flake8 scraping/jamie_oliver_scraper.py scraping/jamie_oliver_cleaner.py search_engine/search.py search_engine/test_search.py
```

## 9. Running the Application

The search engine is operational with the BBC Good Food and Jamie Oliver datasets.

The complete application startup command will be added after the third dataset and user interface have been integrated.

**Application startup command:** Pending final integration.

## 10. Project Evaluation

The completed system will be evaluated by three students.

The evaluation will consider:

- Search functionality.
- Relevance of retrieved recipes.
- Filtering functionality.
- Usefulness of result snippets.
- Relevance feedback.
- Overall user experience.

The observations and feedback from the three students will be included in the final project report.

## 11. Project Contributors

- Iris Agolli – BBC Good Food data collection and Rocchio relevance feedback.
- Amos Disha – Jamie Oliver data collection, dataset preprocessing, TF-IDF, cosine similarity, recipe filtering and automated search engine testing.
- Sofia Mamone – User interface and result snippets.

### Technical Documentation

Additional implementation details are available in:

- `documentation/notes_iris.md`
- `documentation/notes_amos.md`

## 12. Conclusion

The project combines recipe data collection, information retrieval techniques and user relevance feedback to create a specialized pizza recipe search system.

By combining TF-IDF, cosine similarity, filtering and the Rocchio algorithm, the system aims to provide relevant search results and allow users to improve those results through feedback.