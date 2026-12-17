# backend/predict.py
# Loads the models saved by the notebook and scores one customer.
import json
import math
from pathlib import Path

import joblib
import pandas as pd
import xgboost as xgb
from xgboost import XGBClassifier

FOLDER = Path(__file__).parent

# Risk bands: same cut-offs as the notebook (cell 18)
LOW_MAX = 0.15
HIGH_MIN = 0.25

TEXT_COLUMNS = ['home_ownership', 'verification_status', 'purpose',
                'initial_list_status', 'application_type']

MODEL_NAMES = ['XGBoost', 'Logistic Regression', 'Random Forest', 'Neural Network']


def load_models():
    # All four models saved by the notebook (last cell) + the prep info
    models = {}
    xgb_model = XGBClassifier()
    xgb_model.load_model(str(FOLDER / 'xgb_model.json'))
    models['XGBoost'] = xgb_model
    models['Logistic Regression'] = joblib.load(FOLDER / 'models' / 'logistic_regression.joblib')
    models['Random Forest'] = joblib.load(FOLDER / 'models' / 'random_forest.joblib')
    models['Neural Network'] = joblib.load(FOLDER / 'models' / 'neural_network.joblib')
    prep = json.loads((FOLDER / 'prep.json').read_text())
    return models, prep


def make_row(values, prep):
    # One customer (a dict) -> one row with the same columns as in training
    d = dict(values)
    d['fico_range_low'] = d.pop('fico')
    d['fico_range_high'] = d['fico_range_low'] + 4
    row = pd.get_dummies(pd.DataFrame([d]), columns=TEXT_COLUMNS)   # text columns to 0/1 columns
    row = row.reindex(columns=prep['columns'], fill_value=0)        # same column order as in training
    return row.fillna(prep['medians']).astype(float)


def group_name(col):
    # join the 0/1 columns of one text field, and the two credit score columns
    for name in ['home_ownership', 'verification_status', 'purpose']:
        if col.startswith(name + '_'):
            return name
    return 'fico' if col.startswith('fico_range') else col


def band_of(chance):
    return 'Low' if chance <= LOW_MAX else 'Medium' if chance <= HIGH_MIN else 'High'


def factors_for(name, model, row, prep):
    # How much each input pushed the risk up or down
    if name == 'XGBoost':
        # exact method for XGBoost (Tree SHAP)
        contrib = model.get_booster().predict(xgb.DMatrix(row), pred_contribs=True)[0][:-1]
        series = pd.Series(contrib, index=row.columns).groupby(group_name).sum()
        return {k: float(v) for k, v in series.items()}
    # simple method for the other models: replace one input by the average value
    # and see how much the chance changes
    logit = lambda p: math.log(p / (1 - p))     # same scale as XGBoost's factors (log-odds)
    base = logit(float(model.predict_proba(row)[0, 1]))
    groups = {}
    for col in row.columns:
        groups.setdefault(group_name(col), []).append(col)
    result = {}
    for group, cols in groups.items():
        test = row.copy()
        for c in cols:
            test[c] = prep['medians'][c]
        result[group] = base - logit(float(model.predict_proba(test)[0, 1]))
    return result


def check_customer(values, models, prep, model_name='XGBoost'):
    # Chance that the loan is NOT repaid, for ALL four models, plus the details of the chosen model
    row = make_row(values, prep)
    all_models = {}
    for name in MODEL_NAMES:
        chance = float(models[name].predict_proba(row)[0, 1])
        all_models[name] = {'chance': chance, 'band': band_of(chance)}
    chosen = all_models[model_name]
    return {'model': model_name,
            'chance': chosen['chance'],
            'band': chosen['band'],
            'real_rate': prep['band_rates'][model_name][chosen['band']],
            'factors': factors_for(model_name, models[model_name], row, prep),
            'all_models': all_models}
