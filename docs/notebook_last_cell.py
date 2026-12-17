# Cell 20: save all four models for the backend (this is the LAST cell of the notebook)
import json
import joblib
from pathlib import Path

backend = Path('../backend')          # the notebook is in notebooks/, so the backend is one folder up
(backend / 'models').mkdir(parents=True, exist_ok=True)

# 1. the four trained models from the notebook
xgb.save_model(str(backend / 'xgb_model.json'))                  # XGBoost (cell 14)
joblib.dump(lr2, backend / 'models' / 'logistic_regression.joblib')   # Logistic Regression (cell 12)
joblib.dump(rf, backend / 'models' / 'random_forest.joblib', compress=3)  # Random Forest (cell 13)
joblib.dump(nn, backend / 'models' / 'neural_network.joblib')    # Neural Network (cell 15)

# 2. the column names and the median values from cell 10 (for missing values)
prep = {'columns': list(X_train.columns),
        'medians': dict(zip(X_train.columns, imputer.statistics_.tolist()))}

# 3. the real default rate in each risk band, for every model (same idea as cell 18)
all_p = {'Logistic Regression': p2, 'Random Forest': p4, 'XGBoost': p5, 'Neural Network': p6}
band_rates = {}
for name, p in all_p.items():
    b = pd.cut(p, [0, 0.15, 0.25, 1], labels=['Low', 'Medium', 'High'], include_lowest=True)
    rate = pd.DataFrame({'band': b, 'default': y_test.values}).groupby('band', observed=True)['default'].mean()
    band_rates[name] = {k: round(float(v) * 100, 1) for k, v in rate.items()}
prep['band_rates'] = band_rates

with open(backend / 'prep.json', 'w') as f:
    json.dump(prep, f)

print('Saved 4 models and prep.json in backend/')
print(band_rates)
