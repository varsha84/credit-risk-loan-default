# Inputs: how the form matches the notebook

The models use **20 columns that are known on the application day** (notebook cell 6). Columns that are only known later, such as payments made or the final loan status, are not used, so there is no leakage.

The Loan Risk Check form asks for 17 inputs. The backend turns them into the same 20 columns, and after one-hot encoding (notebook cell 8) into the same **37 columns, in the same order**, that the models learned on. The column list is saved in `backend/prep.json`.

## Form to notebook column

| Form field | Notebook column | Type | Allowed range on the form |
|---|---|---|---|
| Loan amount ($) | `loan_amnt` | number | 500 to 40,000 |
| Loan length | `term` | 36 or 60 months | 36, 60 |
| Why is the loan needed? | `purpose` | text, one-hot | 13 values (car, credit card, ...) |
| Yearly income ($) | `annual_inc` | number | 0 to 1,000,000 |
| Years in current job | `emp_length` | number | 0 to 10 (10 means 10 or more) |
| Home | `home_ownership` | text, one-hot | MORTGAGE, RENT, OWN, OTHER |
| Income checked by bank? | `verification_status` | text, one-hot | Not Verified, Source Verified, Verified |
| Debt-to-income (%) | `dti` | number | 0 to 100 |
| Credit score (FICO) | `fico_range_low`, `fico_range_high` | number | 600 to 850 |
| Years since first credit | `earliest_cr_line` (as `credit_history_years`) | number | 0 to 60 |
| Late payments, last 2 years | `delinq_2yrs` | number | 0 to 40 |
| Credit checks, last 6 months | `inq_last_6mths` | number | 0 to 40 |
| Open credit accounts | `open_acc` | number | 0 to 100 |
| All credit accounts ever | `total_acc` | number | 1 to 200 |
| Public records (bankruptcy) | `pub_rec` | number | 0 to 20 |
| Credit card balance ($) | `revol_bal` | number | 0 to 1,000,000 |
| Credit card limit used (%) | `revol_util` | number | 0 to 150 |

## Three things that work differently from the raw columns

1. **Credit score.** The slider sets `fico_range_low`. The backend sets `fico_range_high` to low + 4, because LendingClub's score ranges are 4 points wide.
2. **Credit history.** The notebook turns `earliest_cr_line` (a date) into years in cell 8 and calls it `credit_history_years`. The form asks for the years directly.
3. **Two fixed columns.** `initial_list_status` is fixed to `f` and `application_type` is fixed to `Individual`, the most common values. A bank officer would not type these, so they are not on the form.

## Where this is done in the code

| Step | File |
|---|---|
| Form fields and sample customers | `frontend/index.html` |
| Keep numbers inside the allowed range (`clean`) | `backend/server.py` |
| Build the 37-column row (`make_row`) and fill missing values with the training medians | `backend/predict.py` |
| Column names and medians learned from the training data | `backend/prep.json` (saved by notebook cell 20) |
