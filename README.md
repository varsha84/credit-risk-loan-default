# Credit Risk Prediction: Loan Default
**Models on Hugging Face:** https://huggingface.co/varsha84/credit-risk-loan-default-models

Team project from the ReDI AI course (Varsha Verma and Jyoti Kumari).

We predict if a loan will be repaid, using LendingClub loans (2012 to 2015), and compare **four models**:
Logistic Regression, Random Forest, XGBoost and a Neural Network.

The **Loan Risk Check** page lets you type a customer, click **Test this customer**, and see
**APPROVE / MANUAL REVIEW / DECLINE** with the answer of all four models.

![Approve](docs/app_approve.png)

## How it works (flow)

```mermaid
flowchart TB
    subgraph PART_A["PART A: Build the models (once, in the notebook)"]
        direction LR
        A1["LendingClub CSV<br/>data/ folder"] --> A2["01_data_cleaning_and_models<br/>cells 1-19: clean, train, test"]
        A2 --> A3["Cell 20<br/>saves 4 models into backend/"]
        A3 --> A4["Saved models<br/>xgb_model.json, models/, prep.json"]
    end
    subgraph PART_B["PART B: Test a customer (every click on Test)"]
        direction LR
        B1["index.html<br/>the page, port 5500"] <--> B2["server.py<br/>the door, port 8000"]
        B2 <--> B3["predict.py<br/>asks all 4 models"]
        B3 <--> B4["Saved models<br/>loaded by predict.py"]
    end
    PART_A -. "same files" .-> PART_B

    classDef a fill:#eaf3fc,stroke:#8ab8e0,color:#25496e
    classDef b fill:#fff1de,stroke:#e9a85c,color:#6e4310
    class A1,A2,A3,A4 a
    class B1,B2,B3,B4 b
    style PART_A fill:#f4f9fe,stroke:#cfe2f5,color:#2f5f8f
    style PART_B fill:#fff9f1,stroke:#f3dcbc,color:#9a5b13
```

**Part A** happens once, on your PC, when you run the notebook.
**Part B** happens every time someone clicks **Test this customer**.
The link between them is the saved model files in `backend/`.

## What happens when you click "Test this customer"

1. **The page** (`frontend/index.html`) collects the numbers from the form and sends them to the server.
2. **The server** (`backend/server.py`) checks the numbers (for example, credit score must be between 600 and 850) and passes them on.
3. **The predictor** (`backend/predict.py`) turns the numbers into the same 37 columns the models learned from, and asks all four models: "what is the chance this loan is not repaid?"
4. **The server** sends the four answers back.
5. **The page** shows the average, the advice (APPROVE, MANUAL REVIEW or DECLINE), the four model cards, and the main reasons.

## Each file, in simple words

### `notebooks/01_data_cleaning_and_models.ipynb` (PART A, the main code)
This is where the models are made. Think of it as the kitchen: it takes raw loan data and cooks four models.

| Notebook cells | What they do |
|---|---|
| 1 to 4 | Load the loan data and look at it |
| 5 to 10 | Clean the data, keep only 2012 to 2015 loans, split into train (2012 to 2014) and test (2015), fill empty values with the median |
| 11 to 15 | Train the models: Logistic Regression, Random Forest, XGBoost, Neural Network |
| 16 to 19 | Show the results table, the cut-off table, the risk bands and the chart |
| 20 | **Save the four models into `backend/`** so the page can use them |

### `backend/xgb_model.json` and `backend/models/*.joblib` (the saved models)
These are the four trained models, saved as files. Think of them as the finished dishes. Cell 20 creates them. `predict.py` opens them.

### `backend/prep.json` (the notes)
A small notes file made by cell 20. It holds the column names, the median values to use when something is empty, and the real "not repaid" rate for each risk band.

### `backend/predict.py` (PART B, the brain)
It takes one customer and gives the answer. Inside:
- `make_row` turns the 17 form numbers into the 37 columns the models know.
- `check_customer` asks all four models and finds the risk band (Low, Medium, High).
- It also finds the main reasons, which show what makes the loan riskier or safer.

### `backend/server.py` (PART B, the door)
A small web server on port 8000. The page knocks on this door with `POST /api/check`. It checks the numbers, calls `predict.py`, and sends the answer back.

### `frontend/index.html` (PART B, the page)
What the user sees. It has the form, the three sample customers, the colour advice banner, the four model cards and the reasons. It talks to `server.py`.

### `docs/`
Screenshots, `inputs.md` (which form field matches which notebook column) and `notebook_last_cell.py` (the code of cell 20).

### `requirements.txt`
The list of Python packages to install.

## Risk bands and advice

| Chance of not repaid | Band | Advice |
|---|---|---|
| up to 15% | Low | APPROVE |
| 15% to 25% | Medium | MANUAL REVIEW |
| above 25% | High | DECLINE |

The advice uses the **average of the four models**. The page also says how close the four models are.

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

**Safer customer: APPROVE**

![Approve](docs/app_approve.png)

**In-between customer: MANUAL REVIEW**

![Review](docs/app_review.png)

**Riskier customer: DECLINE**

![Decline](docs/app_decline.png)

More: [docs/inputs.md](docs/inputs.md) shows how each form field maps to a notebook column.

Nordhavn Bank and all customers are fictional. Learning project, not for real lending decisions.
