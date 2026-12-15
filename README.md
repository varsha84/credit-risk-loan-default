# Loan Default Prediction – Credit Risk Analysis

## Project Overview

This project predicts whether a borrower will default on a loan, using historical LendingClub data.

We use data analysis and machine learning to help **Nordhavn Bank** (a fictional bank) find high-risk borrowers, improve lending decisions and reduce possible financial losses.

## Business Problem

Can machine learning find risky loans before the bank gives the money? How much better are stronger models than a simple baseline?

## Project Objectives

- Analyse historical loan data and find default patterns.
- Clean and prepare the data, and avoid data leakage.
- Build and compare four models against a simple baseline.
- Choose a cut-off and group loans into risk bands.
- Explain the predictions (SHAP) and check fairness (next steps).

## Dataset

- **Source:** LendingClub accepted loans, 2007 to 2018 (Kaggle), about 2.26 million loans.
- **Finished loans only:** "Fully Paid" or "Charged Off" (1,345,310 loans).
- **Years used:** 2012 to 2015 (786,818 loans). 18.6% were not paid back.
- **Target:** `default` (1 = Charged Off, 0 = Fully Paid).
- **Inputs:** 20 columns the bank knows on the day of the application (no data leakage). After preparation: 37 numeric columns.

**Train and test split (by date, not at random):**

| Set | Years | Loans | Default rate |
|---|---|---|---|
| Train | 2012 to 2014 | 411,273 | 17.2% |
| Test | 2015 | 375,545 | 20.2% |

The data file is too big for GitHub. Download it from Kaggle (LendingClub, `accepted_2007_to_2018Q4.csv`), save it in the `data/` folder and name it `accepted_2007_to_2018q4.csv` (this is the name used in the notebook).

## Data Preparation

1. Keep finished loans and the years 2012 to 2015.
2. Keep only the 20 columns known on the application day (prevents leakage).
3. Text to numbers: `term` ("36 months" to 36), `emp_length` ("10+ years" to 10).
4. First credit date to `credit_history_years`.
5. One-hot encoding for the word columns (37 columns).
6. Split by date: train 2012 to 2014, test 2015.
7. Fill empty cells with the median, learned from the training data only.
8. Check: no empty cells and no leakage.

## Models

All models use the same data, the same inputs and the same test year.

| # | Model | Idea in simple words |
|---|---|---|
| 1 | Logistic Regression (baseline) | A score sheet: each clue adds or removes points. |
| 2 | Random Forest | 100 decision trees vote together. |
| 3 | XGBoost | Small trees one after another; each fixes the mistakes of the previous ones. |
| 4 | Neural Network | Two layers (64 and 32 neurons) that learn from mistakes. |

XGBoost and the Neural Network use simple settings and are not tuned.

## Results (2015 test loans, cut-off 0.20)

| Model | ROC-AUC | PR-AUC | Recall | Precision |
|---|---|---|---|---|
| Logistic Regression (baseline) | 0.710 | 0.390 | 0.55 | 0.35 |
| Random Forest | 0.714 | 0.391 | 0.55 | 0.36 |
| **XGBoost** | **0.718** | **0.394** | 0.58 | 0.35 |
| Neural Network | 0.717 | 0.393 | 0.59 | 0.35 |

All four models are close. The stronger models are only a little better than the baseline (ROC-AUC +0.004 to +0.008). The Neural Network result can differ by about 0.001 on another computer.

**Metrics:** ROC-AUC (ranking of risky above safe loans), PR-AUC (like ROC-AUC, better for rare defaults), Recall (share of real defaulters found), Precision (share of flagged loans that really defaulted).

### Cut-off (XGBoost)

| Cut-off | Loans flagged | Recall | Precision |
|---|---|---|---|
| 0.10 | 71.1% | 0.89 | 0.25 |
| 0.20 | 33.0% | 0.58 | 0.35 |
| 0.30 | 14.5% | 0.32 | 0.45 |
| 0.40 | 5.8% | 0.15 | 0.53 |

The cut-off is a business decision: a low cut-off finds more defaulters but flags more good borrowers.

### Risk bands (XGBoost)

| Band | Predicted risk | Share of loans | Real default rate |
|---|---|---|---|
| Low | up to 15% | 50.6% | 10.4% |
| Medium | 15% to 25% | 27.5% | 22.2% |
| High | above 25% | 21.9% | 40.3% |

High-risk loans are not paid back about 4 times more often than low-risk loans.

## Limitations

- US data from past years, not Danish data.
- One train/test split; the default rate rose from 17.2% (train) to 20.2% (test).
- ROC-AUC of about 0.72 is useful but far from perfect.
- Models are not tuned.
- Educational project, not for real lending decisions.

## Next Steps

- Tune the models.
- SHAP: show which clues change each prediction.
- Fairness check for different groups (for example by state).
- A simple web page that shows the predictions.

## Tools & Technologies

Python, Pandas, NumPy, Scikit-learn, XGBoost, Matplotlib, Jupyter Notebook, Git & GitHub.

## How to Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (Git Bash: source .venv/Scripts/activate)
pip install -r requirements.txt
```

Put the data file in `data/` (see Dataset), open `notebooks/01_data_cleaning_and_models.ipynb` in Jupyter or VS Code and choose **Restart + Run All**. The Random Forest, XGBoost and Neural Network cells take a few minutes.

## Project Structure

```text
credit-risk-loan-default/
├── data/                  (not on GitHub)
├── notebooks/
│   └── 01_data_cleaning_and_models.ipynb
├── README.md
├── requirements.txt
└── .gitignore
```

## Disclaimer

This is an educational project. Nordhavn Bank is fictional, and the models are made for learning and demonstration.

## Team

Developed by a team of three beginner data analysts: Varsha Verma, Jyoti Kumari and Tanja Miljkovic, as part of the ReDI School AI course. The team repository is [JyotiHYF/credit-risk-prediction](https://github.com/JyotiHYF/credit-risk-prediction).
