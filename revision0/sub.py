# sub.py
# Minimal explanatory script for the study group.
# Purpose: show the raw ingredients of the paper's dataset - nothing else.
# Steps here: (1) load real data, (2) engineer delta & KT, (3) print one combined statistics table.

# ---------------- IMPORTS (all at top) ----------------
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, KFold, cross_val_score
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (RandomForestRegressor,
                              ExtraTreesRegressor,
                              GradientBoostingRegressor,
                              AdaBoostRegressor,
                              HistGradientBoostingRegressor,
                              StackingRegressor)
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.base import clone
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
import shap

# ---------------- LOAD REAL DATA ----------------
real_data = "data/processed/combined_10_year_solar_data.csv"  # combined 10-year solar data (2015-2024)
df = pd.read_csv(real_data, skiprows=2)  # skip first 2 metadata rows (NSRDB format)

# ---------------- ADD DATE COLUMNS ----------------
df["datetime"] = pd.to_datetime(df[["Year", "Month", "Day", "Hour"]])
df["day_of_year"] = df["datetime"].dt.dayofyear

# ---------------- ENGINEERED FEATURE: DELTA (declination angle) ----------------
# delta depends only on day of year (n). Formula: delta = 23.45 * sin( (360/365) * (284 + n) )
df["delta"] = 23.45 * np.sin(np.radians((360 / 365) * (284 + df["day_of_year"])))

# ---------------- ENGINEERED FEATURE: KT (daily clearness index) ----------------
# KT = GHI_daily_kWh / Ho_daily_kWh
Gsc = 1367  # solar constant (W/m2)
df["cos_zenith"] = np.cos(np.radians(df["Solar Zenith Angle"])).clip(lower=0)
df["Ho_hourly"] = Gsc * (1 + 0.033 * np.cos(np.radians(360 * df["day_of_year"] / 365))) * df["cos_zenith"]

# One can compute daily GHI and Ho by summing the hourly values for each day.
# Also average the meteorological columns - these double as daily model features later.
daily = df.groupby(["Year", "Month", "Day"]).agg(
    GHI_daily_Wh=("GHI", "sum"),
    DNI_daily_Wh=("DNI", "sum"),
    Ho_daily_Wh=("Ho_hourly", "sum"),
    delta=("delta", "first"),           # same value all day
    T_avg=("Temperature", "mean"),
    W_avg=("Wind Speed", "mean"),
    P_avg=("Pressure", "mean"),
    H_avg=("Relative Humidity", "mean"),
).reset_index()
daily["GHI_daily_kWh"] = daily["GHI_daily_Wh"] / 1000
daily["DNI_daily_kWh"] = daily["DNI_daily_Wh"] / 1000
daily["Ho_daily_kWh"] = daily["Ho_daily_Wh"] / 1000

# Compute KT
daily["KT"] = (daily["GHI_daily_kWh"] / daily["Ho_daily_kWh"]).clip(0, 1.5).fillna(0)


# Bring KT back onto the hourly df: every hour of a day shares that day's KT value.
df = df.merge(daily[["Year", "Month", "Day", "KT"]], on=["Year", "Month", "Day"])

# ---------------- KEY COLUMNS ----------------
key_cols = ["Temperature", "Relative Humidity", "Pressure", "Wind Speed", "Solar Zenith Angle", "Cloud Type", "GHI", "DNI", "delta", "KT"]

# ---------------- PRINT STATISTICS ----------------
print("Statistics of the important columns (Table 1 in the paper):")
print(df[key_cols].describe().round(2).to_string())

# ---------------- FILTER NIGHT HOURS ----------------
# GHI/DNI are 0 at night, so we keep only daytime hours (UTC 11-23 for New Orleans).
sunrise, sunset = 11, 23
daytime = df[df["Hour"].between(sunrise, sunset)].copy()
print()
print(f"Total hourly rows : {len(df)}")
print(f"Daytime rows kept : {len(daytime)}")
print(f"Night rows removed: {len(df) - len(daytime)}")

# ---------------- ONE-HOT ENCODE CLOUD TYPE ----------------
# Cloud Type is a category code (0-9), not a magnitude, so it is one-hot encoded
# instead of being fed into models as a raw number.
cloudtype_onehot = pd.get_dummies(daytime["Cloud Type"], prefix="CloudType").astype(int)
cloudtype_cols = cloudtype_onehot.columns.tolist()
daytime = pd.concat([daytime, cloudtype_onehot], axis=1)


# ---------------- HOURLY: BUILD  FEATURE (X) AND TARGET (y) MATRICES ----------------
feature_cols = ["Temperature", "Wind Speed", "delta", "Solar Zenith Angle",
                 "Pressure", "Relative Humidity", *cloudtype_cols]
X = daytime[feature_cols]        # feature matrix, same for both targets
y_ghi = daytime["GHI"]           # target 1
y_dni = daytime["DNI"]           # target 2

# ---------------- TRAIN / TEST SPLIT (80/20) ----------------
X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test = train_test_split(X, y_ghi, test_size=0.2, random_state=42)
X_dni_train, X_dni_test, y_dni_train, y_dni_test = train_test_split(X, y_dni, test_size=0.2, random_state=42)

print()
print(f"Hourly feature matrix X shape   : {X.shape}")
print(f"GHI_hourly train/test sizes     : {len(X_ghi_train)} / {len(X_ghi_test)}")
print(f"DNI_hourly train/test sizes     : {len(X_dni_train)} / {len(X_dni_test)}")


# ---------------- DAILY: BUILD FEATURE (X) AND TARGET (y) MATRICES ----------------
daily_feature_cols = ["T_avg", "W_avg", "delta", "P_avg", "H_avg", "KT"]
X_daily = daily[daily_feature_cols]      # feature matrix, same for both targets
y_ghi_daily = daily["GHI_daily_kWh"]     # target 1
y_dni_daily = daily["DNI_daily_kWh"]     # target 2

# ---------------- DAILY: TRAIN / TEST SPLIT (80/20) ----------------
X_ghi_d_train, X_ghi_d_test, y_ghi_d_train, y_ghi_d_test = train_test_split(X_daily, y_ghi_daily, test_size=0.2, random_state=42)
X_dni_d_train, X_dni_d_test, y_dni_d_train, y_dni_d_test = train_test_split(X_daily, y_dni_daily, test_size=0.2, random_state=42)

print()
print(f"Daily feature matrix X_daily shape : {X_daily.shape}")
print(f"GHI_daily train/test sizes         : {len(X_ghi_d_train)} / {len(X_ghi_d_test)}")
print(f"DNI_daily train/test sizes         : {len(X_dni_d_train)} / {len(X_dni_d_test)}")

# ---------------- DEFINE MODELS ----------------
# Same 7 estimators (and same hyperparameters) as main.py.
models = {
    "LR"     : LinearRegression(),
    "DT"     : DecisionTreeRegressor(max_depth=None, random_state=42),
    "RF"     : RandomForestRegressor(n_estimators=100, random_state=42),
    "GBM"    : GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42),
    "XGBoost": XGBRegressor(n_estimators=100, eta=0.3, max_depth=6, verbosity=0, random_state=42),
    "k-NN"   : Pipeline([("scaler", StandardScaler()), ("knn", KNeighborsRegressor(n_neighbors=5))]),
}
# k-NN is wrapped in a Pipeline with StandardScaler because it is distance-based
# and needs features on the same scale (e.g. temperature 0-40 vs. pressure 980-1000).

# ---------------- ADD HYBRID (STACKING) MODELS ----------------
# Each hybrid blends a few base models above through a linear meta-learner.
# Reusing models["..."] as base estimators keeps every hyperparameter in one place.
meta_learner = LinearRegression()

models["Hybrid_1"] = StackingRegressor(
    estimators=[("knn", models["k-NN"]), ("dt", models["DT"]), ("gbm", models["GBM"])],
    final_estimator=meta_learner, cv=5, n_jobs=-1,
)
models["Hybrid_2"] = StackingRegressor(
    estimators=[("knn", models["k-NN"]), ("dt", models["DT"]), ("gbm", models["GBM"]), ("rf", models["RF"])],
    final_estimator=meta_learner, cv=5, n_jobs=-1,
)
models["Hybrid_3"] = StackingRegressor(
    estimators=[("knn", models["k-NN"]), ("dt", models["DT"]), ("gbm", models["GBM"]), ("rf", models["RF"]), ("xgboost", models["XGBoost"])],
    final_estimator=meta_learner, cv=5, n_jobs=-1,
)

# ---------------- DEFINE THE FOUR EXPERIMENTS ----------------
experiments = [
    ("Hourly GHI", X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test),
    ("Hourly DNI", X_dni_train, X_dni_test, y_dni_train, y_dni_test),
    ("Daily GHI",  X_ghi_d_train, X_ghi_d_test, y_ghi_d_train, y_ghi_d_test),
    ("Daily DNI",  X_dni_d_train, X_dni_d_test, y_dni_d_train, y_dni_d_test),
]

# ---------------- TRAIN ALL MODELS ON ALL EXPERIMENTS ----------------
# clone() gives each experiment its own untrained copy of a model, so training
# on one experiment never carries over into the next.
all_r2 = {}   # { experiment_name : { model_name : r2_score } }
for exp_name, X_train, X_test, y_train, y_test in experiments:
    exp_r2 = {}
    for model_name, model in models.items():
        fitted = clone(model)
        fitted.fit(X_train, y_train)
        y_pred = fitted.predict(X_test)
        exp_r2[model_name] = r2_score(y_test, y_pred)
    all_r2[exp_name] = exp_r2

# ---------------- PRINT R2 RESULTS ----------------
print()
print("R2 score per model, per experiment: (Table 7 and Table 8 in the paper)")
for exp_name, exp_r2 in all_r2.items():
    print(f"\n{exp_name}")
    for model_name, r2 in exp_r2.items():
        print(f"  {model_name:<10}: {r2:.4f}")

# ---------------- 10-FOLD CROSS-VALIDATION ----------------
# Uses the FULL dataset per experiment (not the train/test split above) -
# KFold does the splitting internally across all 10 folds.
kf = KFold(n_splits=10, shuffle=True, random_state=42)

cv_experiments = [
    ("Hourly GHI", X,       y_ghi),
    ("Hourly DNI", X,       y_dni),
    ("Daily GHI",  X_daily, y_ghi_daily),
    ("Daily DNI",  X_daily, y_dni_daily),
]

all_cv_r2 = {}   # { experiment_name : { model_name : (mean_r2, std_r2) } }
for exp_name, X_full, y_full in cv_experiments:
    exp_cv_r2 = {}
    for model_name, model in models.items():
        scores = cross_val_score(clone(model), X_full, y_full, cv=kf, scoring="r2", n_jobs=-1)
        exp_cv_r2[model_name] = (scores.mean(), scores.std())
    all_cv_r2[exp_name] = exp_cv_r2

# ---------------- PRINT CV RESULTS ----------------
print()
print("10-fold CV R2, mean (+/- std), per model, per experiment: (Table 9 in the paper)")
for exp_name, exp_cv_r2 in all_cv_r2.items():
    print(f"\n{exp_name}")
    for model_name, (mean_r2, std_r2) in exp_cv_r2.items():
        print(f"  {model_name:<10}: {mean_r2:.4f} (+/- {std_r2:.4f})")


# ---------------- SHAP: MERGE CLOUD TYPE ONE-HOT COLUMNS ----------------
# Cloud Type was one-hot encoded into many CloudType_* columns, so raw SHAP output
# would show a dozen tiny near-invisible bars for it. SHAP values are ADDITIVE, so
# the true combined effect of Cloud Type is simply the SUM of those columns. This
# mirrors main.py's merge_cloudtype helper so both scripts report the same feature set.
def merge_cloudtype(values, names):
    cloud = [i for i, n in enumerate(names) if str(n).startswith("CloudType_")]
    if not cloud:                                   # nothing to merge (daily data)
        return values, names
    keep = [i for i in range(len(names)) if i not in cloud]
    merged = values[:, cloud].sum(axis=1, keepdims=True)   # additive: SUM the SHAP values
    new_values = np.concatenate([values[:, keep], merged], axis=1)
    new_names = [names[i] for i in keep] + ["Cloud Type"]
    return new_values, new_names

# ---------------- SHAP: EXPLAIN THE WINNING MODEL OF EACH EXPERIMENT ----------------
# "Winning" = highest single-split R2 (from all_r2 above). The model is refit on the
# FULL feature matrix (X_full, y_full from cv_experiments) so SHAP explains one model
# trained on all available rows, not just the 80% train split.
exp_shap = {}   # { experiment_name : (best_model_name, {feature_name: mean_abs_shap}) }
for exp_name, X_full, y_full in cv_experiments:
    best_model_name = max(all_r2[exp_name], key=all_r2[exp_name].get)
    best_model = clone(models[best_model_name])
    best_model.fit(X_full, y_full)

    # Tree-based models get the fast, exact TreeExplainer. Everything else (k-NN,
    # LR, the Hybrid stacks) falls back to the general Explainer on model.predict.
    # Sample sizes (300 tree / 100 non-tree) match main.py's Step 8.A so both
    # scripts explain the same number of rows.
    is_tree = isinstance(best_model, (DecisionTreeRegressor, RandomForestRegressor,
                                       ExtraTreesRegressor, GradientBoostingRegressor,
                                       XGBRegressor))
    n_rows = 300 if is_tree else 100
    sample = X_full.sample(min(n_rows, len(X_full)), random_state=42)

    if is_tree:
        explainer = shap.TreeExplainer(best_model)
        shap_values = explainer(sample, check_additivity=False)
    else:
        background = sample.sample(min(100, len(sample)), random_state=42)
        explainer = shap.Explainer(best_model.predict, background)
        shap_values = explainer(sample, silent=True)

    merged_values, merged_names = merge_cloudtype(np.asarray(shap_values.values), list(X_full.columns))
    mean_abs_shap = np.abs(merged_values).mean(axis=0)
    exp_shap[exp_name] = (best_model_name, dict(zip(merged_names, mean_abs_shap)))

# ---------------- PRINT SHAP RESULTS ----------------
print()
print("Mean |SHAP| per feature, for the winning model of each experiment: (Figure 4 in the paper)")
for exp_name, (best_model_name, feature_shap) in exp_shap.items():
    ranked = sorted(feature_shap.items(), key=lambda kv: kv[1], reverse=True)
    print(f"\n{exp_name}  ->  Winning model: {best_model_name}")
    for feature_name, mean_abs in ranked:
        print(f"  {feature_name:<20}: {mean_abs:.4f}")







