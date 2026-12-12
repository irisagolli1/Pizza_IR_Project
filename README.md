# Pizza Recipe Information Retrieval System

## 1. Project Overview

The Pizza Recipe Information Retrieval System is a search application designed to help users find pizza recipes from multiple online cooking websites.

The system collects recipe information from different sources and allows users to search for recipes based on their queries. It uses information retrieval techniques to rank results according to their relevance.

The project also provides filtering options, relevant text snippets and a relevance feedback mechanism that allows users to improve search results based on their preferences.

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
The search engine uses TF-IDF to represent recipe documents and queries as numerical vectors. Cosine similarity is used to calculate the similarity between the query and each recipe.

### Recipe Filtering
Users can narrow down search results using recipe attributes such as cooking time, recipe category and other available metadata.

### Result Snippets
The application displays short text snippets containing relevant information from each recipe, with query terms highlighted.

### Rocchio Relevance Feedback
Users can mark retrieved recipes as relevant or irrelevant. The Rocchio algorithm uses this feedback to update the original query vector and improve the ranking of subsequent results.

## 3. Data Collection

The project collects pizza recipes from multiple online sources:

- BBC Good Food
- Jamie Oliver
- Great British Chefs

Recipe information is collected and organized into structured datasets for use by the search engine.

### BBC Good Food Dataset

The BBC Good Food collection was retrieved using Python, Requests and BeautifulSoup. Recipe information was extracted from structured JSON-LD data where available.

The collected dataset currently contains **40 recipes**.

The dataset includes the following fields:

- id : Unique recipe identifier
- title : Recipe title
- description: Recipe description
- ingredients : List of recipe ingredients
- cooking_time : Preparation + Cooking time (in minutes)
- difficulty : Recipe difficulty (could be Unknown)
- dietary_categories : Dietary classification
- keywords : Recipe-related keywords
- original_url : Original recipe webpage
- source : Website from where the recipe is collected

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

The datasets are stored in CSV and JSON formats.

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

The following parameter values are used:
- α (alpha) : 1.0 
- β (beta) : 0.75 
- γ (gamma) : 0.15 

Negative values in the updated query vector are clipped to zero.

After updating the query, cosine similarity can be recalculated between the updated query and all recipe document vectors to produce a new ranking.

## 5. Testing and Results

The Rocchio implementation was tested using manually created pizza documents and the BBC Good Food dataset.

### Rocchio Unit Tests

The following scenarios were tested:

1. Positive feedback only.
2. Negative feedback only.
3. Combined positive and negative feedback.
4. No feedback.

All additional tests completed successfully.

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

**Note:** This is an example technical test using manually selected feedback documents, not a formal evaluation of user relevance.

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

## 7. Installation and Setup

### Requirements

- Python 3
- pip
- Git (if cloning the project repository)

### Step 1: Clone the Repository

```bash
git clone [PROJECT_REPOSITORY_URL]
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

These commands test the relevance feedback implementation and inspect the BBC recipe dataset.

## 9. Running the Application

The complete application should be started using the command specified by the group once the search engine and interface have been integrated.

**Application startup command:** To be added after final integration.

## 10. Project Evaluation

The completed system is evaluated by three students.

The evaluation considers:

- Search functionality.
- Relevance of retrieved recipes.
- Filtering functionality.
- Usefulness of result snippets.
- Relevance feedback.
- Overall user experience.

The observations and feedback from the three students are included in the final project report.

## 11. Project Contributors

- Iris Agolli – BBC Good Food data collection and Rocchio relevance feedback.
- Amos Disha – TF-IDF, cosine similarity and recipe filtering.
- Sofia Mamone – User interface and result snippets.

## 12. Conclusion

The project combines recipe data collection, information retrieval techniques and user relevance feedback to create a specialized pizza recipe search system.

By combining TF-IDF, cosine similarity, filtering and the Rocchio algorithm, the system aims to provide relevant search results and allow users to improve those results through feedback.