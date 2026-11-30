# Lab 01 – Sentiment Analysis Using Traditional Machine Learning

**Module:** PUSL3205 – Large Language Models and Generative AI  
**Environment:** Google Colab | Python

## Objective

The laboratory investigates binary sentiment classification using traditional machine learning, covering text preprocessing, exploratory data analysis, numerical feature extraction, model training and evaluation.

## Dataset

The UCI Sentiment Labelled Sentences dataset contains 3,000 reviews, with labels 0 (negative) and 1 (positive). No missing values were reported.

| Source | Positive | Negative | Total |
|---|---:|---:|---:|
| Amazon | 500 | 500 | 1,000 |
| IMDb | 500 | 500 | 1,000 |
| Yelp | 500 | 500 | 1,000 |
| Total | 1,500 | 1,500 | 3,000 |

## Tasks and implementation

| Task | Recorded implementation |
|---|---|
| 1. Dataset loading | Combined three tab-separated files using Pandas. |
| 2. Preprocessing | Lowercase conversion, punctuation removal, whitespace normalisation and negation preservation. |
| 3. Exploratory analysis | Class distribution, sample reviews and frequent-word analysis. |
| 4. Data splitting | Stratified 80:20 split, with 2,400 training and 600 testing samples; random seed 42. |
| 5. Bag of Words | CountVectorizer fitted on training data; vocabulary of 4,547 features. |
| 6. Model training | Logistic Regression with a maximum of 1,000 iterations. |
| 7. Evaluation | Accuracy, precision, recall, F1-score and confusion matrix. |
| 8. Prediction | Six additional sentences processed using the fitted vectoriser and classifier. |
| Additional comparison | TF-IDF with Logistic Regression on the same split. |

## Results and supporting evidence

### Class distribution and word frequencies

![Sentiment distribution](evidence/plots/cell-07-output-04.png)

![Frequent words](evidence/plots/cell-08-output-01.png)

### Model performance

| Metric | Bag of Words | TF-IDF |
|---|---:|---:|
| Accuracy | 82.83% | 82.50% |
| Precision | 80.88% | 79.82% |
| Recall | 86.00% | 87.00% |
| F1-score | 83.36% | 83.25% |

![Confusion matrix](evidence/plots/cell-16-output-02.png)

| Actual / Predicted | Negative | Positive |
|---|---:|---:|
| Negative | 239 | 61 |
| Positive | 42 | 258 |

Correct predictions: 497 of 600. Incorrect predictions: 103 of 600.

![Feature representation comparison](evidence/plots/cell-20-output-01.png)

### Additional sentence predictions

| Sentence | Predicted sentiment |
|---|---|
| The food was absolutely delicious and the service was excellent. | Positive |
| This product is a complete waste of money. | Negative |
| I really enjoyed this movie. | Positive |
| The customer service was terrible. | Negative |
| The battery works perfectly. | Positive |
| The food was not good. | Negative |

## Observations and limitations

The recorded word frequencies include 201 occurrences of “great” in positive reviews and 463 occurrences of “not” in negative reviews. Negation also appears in positive reviews, so individual words cannot determine sentiment reliably in every context.

Bag of Words achieved slightly higher accuracy, precision and F1-score, whereas TF-IDF achieved higher recall. The accuracy difference was only 0.33 percentage points. The confusion matrix shows 61 false positives and 42 false negatives. These results are specific to the recorded test split and do not establish general superiority of either representation.

Word-frequency representations have limited capacity to capture context, sarcasm and complex negation. Potential further investigations include duplicate detection, n-gram features and cross-validation. These extensions were not evaluated in the recorded experiment.

## Technical learning outcomes covered

- Loading and inspecting labelled text datasets.
- Cleaning text and retaining sentiment-relevant negation.
- Visualising class distributions and word frequencies.
- Applying stratified train/test splitting and numerical text representation.
- Training and evaluating a supervised binary classifier.
- Interpreting confusion matrices and comparing feature representations.
- Avoiding feature-extraction leakage by fitting vectorisers on training data only.

## Conclusion

The recorded experiment demonstrates a complete traditional machine-learning sentiment classification workflow. Logistic Regression with Bag of Words achieved 82.83% test accuracy, while TF-IDF achieved 82.50%. Both representations produced comparable results on the selected split. All six additional predictions matched the apparent sentiment of the examples, although their absence from the original dataset has not been verified.

## Running the notebook

1. Open the [notebook](notebooks/Lab_01_Sentiment_Analysis.ipynb) in Google Colab.
2. Upload the three labelled TXT files from the `notebooks` directory to the runtime working directory.
3. Select **Runtime > Run all**.
4. Inspect the outputs and evaluation metrics.

Dependencies are listed in [requirements.txt](requirements.txt). The [Colab PDF export](evidence/Colab_Export.pdf) contains the recorded execution evidence.

## References

- Kotzias et al. (2015). *From Group to Individual Labels using Deep Features*. KDD 2015.
- UCI Machine Learning Repository. [Sentiment Labelled Sentences](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences). See also the [supplied dataset documentation](notebooks/readme.txt).
- [Scikit-learn documentation](https://scikit-learn.org/stable/).