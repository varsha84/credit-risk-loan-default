# Credit Risk Prediction: Loan Default

Team project from the ReDI AI course (Varsha Verma and Jyoti Kumari).

We predict if a loan will be repaid, using LendingClub loans (2012 to 2015), and compare **four models**:
Logistic Regression, Random Forest, XGBoost and a Neural Network.

The **Loan Risk Check** page lets you type a customer, click **Test this customer**, and see
**APPROVE / MANUAL REVIEW / DECLINE** with the answer of all four models.

![Approve](docs/app_approve.png)

## How it works (flow)

```mermaid
flowchart LR
    A[LendingClub CSV<br/>data/] --> B[Notebook<br/>01_data_cleaning_and_models.ipynb]
    B -->|last cell saves| C[backend/<br/>4 models + prep.json]
    C --> D[predict.py<br/>scores one customer]
    D --> E[server.py<br/>API on port 8000]
    F[frontend/index.html<br/>form + result page] -->|customer details| E
    E -->|4 chances + advice| F
```

In words:
1. The notebook cleans the data, trains the four models and checks them on 2015 loans.
2. Its last cell saves the models into `backend/`.
3. `predict.py` loads the models and scores one customer with all four.
4. `server.py` gives this as an API: `POST /api/check`.
5. `index.html` sends the form to the API and shows the result.

## Each file and what it does

| File | What it does | Connected to |
|---|---|---|
| `notebooks/01_data_cleaning_and_models.ipynb` | Main code. Loads data, cleans, date split (train 2012-2014, test 2015), trains 4 models, results table, risk bands. Last cell saves the models. | Writes into `backend/` |
| `backend/xgb_model.json` | Trained XGBoost model | Read by `predict.py` |
| `backend/models/*.joblib` | Trained Logistic Regression, Random Forest, Neural Network | Read by `predict.py` |
| `backend/prep.json` | Column names, median values (for empty inputs), real default rate per risk band | Read by `predict.py` |
| `backend/predict.py` | Turns the form into the 37 model columns, scores with 4 models, finds the risk band and the main reasons | Used by `server.py` |
| `backend/server.py` | Small web API (port 8000). Checks the numbers, calls `predict.py`, sends JSON back | Called by `index.html` |
| `frontend/index.html` | The page: sample customers, form, advice banner, four model cards, reasons | Calls `server.py` |
| `docs/` | Screenshots, `inputs.md` (form field to column map), `notebook_last_cell.py` | Documentation |
| `requirements.txt` | Python packages | Used for setup |

## Risk bands and advice

| Chance of not repaid | Band | Advice |
|---|---|---|
| up to 15% | Low | APPROVE |
| 15% to 25% | Medium | MANUAL REVIEW |
| above 25% | High | DECLINE |

The advice uses the **average of the four models**. The page also says how close the four models are.
Reasons come from XGBoost (SHAP) and show what makes the loan riskier or safer than an average customer.

## Results (2015 test loans, cut-off 0.20)

| Model | ROC-AUC | PR-AUC | Recall | Precision |
|---|---|---|---|---|
| Logistic Regression | 0.710 | 0.390 | 0.55 | 0.35 |
| Random Forest | 0.714 | 0.391 | 0.55 | 0.36 |
| XGBoost | 0.718 | 0.394 | 0.58 | 0.35 |
| Neural Network | 0.717 | 0.393 | 0.59 | 0.35 |

Real result per band (XGBoost): Low 10.4% were not repaid, Medium 22.2%, High 40.3%. High risk is about 4 times Low risk.

Only information known on the day of the application is used (no leakage).

## Data

Save the LendingClub accepted loans file in `data/`. The `data/` folder is **not** on GitHub.

## Run it on your PC (Windows PowerShell, in the project folder)

Set up once:

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

1. **Notebook:** open it, choose the `.venv` kernel, click **Run All**. The last cell saves the models into `backend/`.
2. **Backend** (terminal 1): `python backend/server.py`
3. **Frontend** (terminal 2): `python -m http.server 5500 --directory frontend`
4. Open http://localhost:5500, click a sample customer, then **Test this customer**.

## Screenshots

| Safer customer | In-between customer | Riskier customer |
|---|---|---|
| ![Approve](docs/app_approve.png) | ![Review](docs/app_review.png) | ![Decline](docs/app_decline.png) |

More: [docs/inputs.md](docs/inputs.md) shows how each form field maps to a notebook column.

Nordhavn Bank and all customers are fictional. Learning project, not for real lending decisions.
