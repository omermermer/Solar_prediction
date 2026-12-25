"""
revision_experiments.py
=======================
Additional analyses requested in the first-round review of
"Explainable Hybrid Machine Learning for Hourly and Daily Solar Irradiance
Prediction: A 10-Year Case Study in New Orleans".

Run from the repository root (the folder that contains main.py):

    python revision_experiments.py                 # all blocks
    python revision_experiments.py --blocks A B    # selected blocks only

Blocks
  A  Baseline reproduction (original design: 06-18 window as coded, random 80:20, seed 42)
     + timestamp-aligned MASE
  B  Daylight filter: fixed UTC window vs. solar-zenith filter (z < 90 deg)
  C  Daily models with and without the clearness index (KT); KT replaced by
     daily cloud-type fractions (an input that is not derived from GHI)
  D  Chronological hold-out (train 2015-2022, test 2023-2024) for all four tasks
     + forward-chaining (expanding-window) validation by year
  E  Drop-one-feature ablation (RF and Hybrid_2)
  F  Hyperparameter search (randomized search, year-grouped CV on training years)
  G  Statistical significance (Diebold-Mariano, moving-block bootstrap) and
     computational cost (fit / predict wall-clock time)

All outputs are written to outputs/revision/.
XGBoost (and therefore Hybrid_3) is used when the xgboost package is installed.
"""
import argparse, json, os, sys, time, platform, warnings
import numpy as np
import pandas as pd
from scipy import stats
import sklearn
from sklearn.base import clone
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (RandomForestRegressor, GradientBoostingRegressor,
                              StackingRegressor)
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import (train_test_split, KFold, GroupKFold,
                                     RandomizedSearchCV)
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

warnings.filterwarnings("ignore")
try:
    from xgboost import XGBRegressor
    import xgboost
    HAS_XGB = True
except ImportError:
    HAS_XGB = False

SEED = 42
DATA = "data/processed/combined_10_year_solar_data.csv"
OUT = os.environ.get("REV_OUT", "outputs/revision")
LAT = 29.97
GSC = 1367.0
CT_GROUPS = {            # NSRDB cloud-type codes grouped by cloud phase / structure
    "CF_water":   [2, 3, 4],   # fog, water, super-cooled water
    "CF_ice":     [5, 6],      # mixed, opaque ice
    "CF_cirrus":  [7],
    "CF_overlap": [8, 9],      # overlapping, overshooting
}                              # clear / probably clear (0, 1) is the remainder


def log(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------- data
def load():
    df = pd.read_csv(DATA, skiprows=2)
    df["dt"] = pd.to_datetime(df[["Year", "Month", "Day", "Hour"]].rename(
        columns=str.lower))                                   # timestamps are UTC
    df["date"] = df["dt"].dt.normalize()
    df["doy"] = df["dt"].dt.dayofyear
    df["delta"] = 23.45 * np.sin(np.radians(360 / 365 * (284 + df["doy"])))
    cosz = np.cos(np.radians(df["Solar Zenith Angle"])).clip(lower=0)
    df["Ho_hourly"] = GSC * (1 + 0.033 * np.cos(np.radians(360 * df["doy"] / 365))) * cosz
    df["Cloud Type"] = pd.to_numeric(df["Cloud Type"], errors="coerce").astype(int)
    if os.environ.get("SMOKE"):                       # quick code-path test only
        df = df[df["Day"] <= 3].reset_index(drop=True)
    return df


def hourly(df, mode="window"):
    if mode == "window":                       # original filter: UTC 11-23 (05-17 LST)
        d = df[df["Hour"].between(11, 23)].copy()
    elif mode == "zenith":                     # sun above the horizon
        d = df[df["Solar Zenith Angle"] < 90].copy()
    else:
        raise ValueError(mode)
    oh = pd.get_dummies(pd.Categorical(d["Cloud Type"], categories=range(10)),
                        prefix="CloudType").astype(int)
    oh.index = d.index
    d = pd.concat([d, oh], axis=1)
    feats = ["Temperature", "Wind Speed", "delta", "Solar Zenith Angle", "Pressure",
             "Relative Humidity", *oh.columns]
    return d.reset_index(drop=True), feats


def daily(df):
    g = df.groupby("date")
    d = g.agg(GHI=("GHI", "sum"), DNI=("DNI", "sum"), Ho=("Ho_hourly", "sum"),
              delta=("delta", "first"), T_avg=("Temperature", "mean"),
              W_avg=("Wind Speed", "mean"), P_avg=("Pressure", "mean"),
              H_avg=("Relative Humidity", "mean")).reset_index()
    for c in ["GHI", "DNI", "Ho"]:
        d[c] = d[c] / 1000.0                                  # kWh m-2 day-1
    d["KT"] = (d["GHI"] / d["Ho"]).clip(0, 1.5).fillna(0)
    day = df[df["Solar Zenith Angle"] < 90]                   # daylight hours only
    for name, codes in CT_GROUPS.items():
        frac = day.groupby("date")["Cloud Type"].apply(lambda s: s.isin(codes).mean())
        d[name] = d["date"].map(frac).fillna(0).values
    d["Year"] = d["date"].dt.year
    d["dt"] = d["date"]
    return d


DAILY_SETS = {
    "KT":    ["T_avg", "W_avg", "delta", "P_avg", "H_avg", "KT"],         # original
    "noKT":  ["T_avg", "W_avg", "delta", "P_avg", "H_avg"],
    "CF":    ["T_avg", "W_avg", "delta", "P_avg", "H_avg", *CT_GROUPS],   # KT -> cloud fractions
}


# ---------------------------------------------------------------- models
def base_models(params=None):
    p = params or {}
    m = {
        "LR": LinearRegression(),
        "DT": DecisionTreeRegressor(random_state=SEED, **p.get("DT", {"max_depth": None})),
        "RF": RandomForestRegressor(random_state=SEED, **p.get("RF", {"n_estimators": 100})),
        "GB": GradientBoostingRegressor(random_state=SEED, **p.get(
            "GB", {"n_estimators": 100, "learning_rate": 0.1, "max_depth": 3})),
        "k-NN": Pipeline([("scaler", StandardScaler()),
                          ("knn", KNeighborsRegressor(**p.get("k-NN", {"n_neighbors": 5})))]),
    }
    if HAS_XGB:
        m["XGBoost"] = XGBRegressor(random_state=SEED, verbosity=0, **p.get(
            "XGBoost", {"n_estimators": 100, "learning_rate": 0.3, "max_depth": 6}))
    return m


def all_models(params=None):
    b = base_models(params)
    stack = lambda names: StackingRegressor(
        estimators=[(n, clone(b[n])) for n in names],
        final_estimator=LinearRegression(), cv=5, n_jobs=-1)
    m = dict(b)
    m["Hybrid_1"] = stack(["k-NN", "DT", "GB"])
    m["Hybrid_2"] = stack(["k-NN", "DT", "GB", "RF"])
    if HAS_XGB:
        m["Hybrid_3"] = stack(["k-NN", "DT", "GB", "RF", "XGBoost"])
    order = ["LR", "DT", "RF", "GB", "XGBoost", "k-NN", "Hybrid_1", "Hybrid_2", "Hybrid_3"]
    return {k: m[k] for k in order if k in m}


# ---------------------------------------------------------------- metrics
def lag_lookup(full, target, lag):
    """Series value at timestamp t - lag, taken from the complete (unfiltered) record."""
    s = full.set_index("dt")[target]
    return lambda ts: s.reindex(pd.DatetimeIndex(ts) - lag).values


def mase_original(y_true, y_pred, m):
    """MASE exactly as coded in main.py (naive difference on the test vector as ordered)."""
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    naive = np.mean(np.abs(y_true[m:] - y_true[:-m]))
    return np.mean(np.abs(y_true - y_pred)) / naive


def metrics(y, p, ts_tr=None, y_tr=None, ts_te=None, lagf=None, m=None):
    y, p = np.asarray(y, float), np.asarray(p, float)
    mse = mean_squared_error(y, p)
    out = {"R2": r2_score(y, p), "MAE": mean_absolute_error(y, p), "MSE": mse,
           "RMSE": np.sqrt(mse)}
    if m is not None:
        out["MASE_orig"] = mase_original(y, p, m)
    if lagf is not None:
        # Hyndman & Koehler (2006): scale by the in-sample seasonal-naive MAE,
        # with the lag taken at the true timestamp t - m.
        lag_tr = lagf(ts_tr)
        ok = ~np.isnan(lag_tr)
        scale = np.mean(np.abs(np.asarray(y_tr)[ok] - lag_tr[ok]))
        out["MASE"] = out["MAE"] / scale
        # out-of-sample seasonal-naive benchmark on the same test rows
        lag_te = lagf(ts_te)
        ok = ~np.isnan(lag_te)
        out["MAE_naive_test"] = np.mean(np.abs(y[ok] - lag_te[ok]))
        out["skill_vs_naive"] = 1 - mean_absolute_error(y[ok], p[ok]) / out["MAE_naive_test"]
    return out


def fit_eval(model, Xtr, ytr, Xte, yte, **mk):
    t0 = time.perf_counter(); model.fit(Xtr, ytr); tf = time.perf_counter() - t0
    t0 = time.perf_counter(); p = model.predict(Xte); tp = time.perf_counter() - t0
    r = metrics(yte, p, **mk)
    r.update(fit_s=tf, pred_s=tp, pred_ms_per_1k=1000 * tp / len(Xte) * 1000 / 1000)
    return r, p


# ---------------------------------------------------------------- tasks
def make_tasks(df, hourly_mode="window", daily_set="KT"):
    h, hf = hourly(df, hourly_mode)
    d = daily(df)
    df_d = d[["dt", "GHI", "DNI"]]
    return {
        "Hourly GHI": dict(data=h, feats=hf, target="GHI", m=24,
                           lagf=lag_lookup(df, "GHI", pd.Timedelta(hours=24))),
        "Hourly DNI": dict(data=h, feats=hf, target="DNI", m=24,
                           lagf=lag_lookup(df, "DNI", pd.Timedelta(hours=24))),
        "Daily GHI": dict(data=d, feats=DAILY_SETS[daily_set], target="GHI", m=365,
                          lagf=lag_lookup(df_d, "GHI", pd.Timedelta(days=365))),
        "Daily DNI": dict(data=d, feats=DAILY_SETS[daily_set], target="DNI", m=365,
                          lagf=lag_lookup(df_d, "DNI", pd.Timedelta(days=365))),
    }


def split(task, how):
    d = task["data"]
    if how == "random":
        tr, te = train_test_split(np.arange(len(d)), test_size=0.2, random_state=SEED)
    elif how == "chrono":
        tr = np.where(d["dt"].dt.year <= 2022)[0]
        te = np.where(d["dt"].dt.year >= 2023)[0]
    else:
        raise ValueError(how)
    return tr, te


def run_task(task, how, models, keep_pred=False):
    d, f, t = task["data"], task["feats"], task["target"]
    tr, te = split(task, how)
    rows, preds = [], {}
    for name, mdl in models.items():
        r, p = fit_eval(clone(mdl), d.iloc[tr][f], d.iloc[tr][t], d.iloc[te][f], d.iloc[te][t],
                        ts_tr=d.iloc[tr]["dt"], y_tr=d.iloc[tr][t], ts_te=d.iloc[te]["dt"],
                        lagf=task["lagf"], m=task["m"])
        r["model"] = name
        rows.append(r)
        if keep_pred:
            preds[name] = p
        log(f"    {name:<9} R2={r['R2']:.4f} RMSE={r['RMSE']:.4f} MAE={r['MAE']:.4f} "
            f"MASE={r['MASE']:.3f} (orig {r['MASE_orig']:.3f}) fit={r['fit_s']:.1f}s")
    res = pd.DataFrame(rows).set_index("model")
    if keep_pred:
        return res, preds, d.iloc[te][t].values, d.iloc[te]["dt"].values
    return res


def save(df_, name):
    os.makedirs(OUT, exist_ok=True)
    df_.to_csv(f"{OUT}/{name}.csv")
    log(f"  -> {OUT}/{name}.csv")


def stack_results(dct, keyname):
    return pd.concat({k: v for k, v in dct.items()}, names=[keyname, "model"])


# ---------------------------------------------------------------- blocks
def block_A(df):
    log("\n[A] Baseline reproduction (random 80:20) with aligned MASE")
    tasks = make_tasks(df, "window", "KT")
    out = {}
    for k, t in tasks.items():
        log(f"  {k}")
        out[k] = run_task(t, "random", all_models())
    save(stack_results(out, "task"), "A_baseline_random")


def block_B(df):
    log("\n[B] Daylight filter: UTC window vs zenith < 90")
    h_w, _ = hourly(df, "window"); h_z, _ = hourly(df, "zenith")
    info = {
        "window_rows": len(h_w), "zenith_rows": len(h_z),
        "window_GHI0_rows": int((h_w.GHI == 0).sum()),
        "zenith_GHI0_rows": int((h_z.GHI == 0).sum()),
        "GHIpos_outside_window": int(((df.GHI > 0) & ~df.Hour.between(11, 23)).sum()),
        "GHIpos_outside_zenith": int(((df.GHI > 0) & ~(df["Solar Zenith Angle"] < 90)).sum()),
        "GHI_energy_share_window": float(h_w.GHI.sum() / df.GHI.sum()),
        "GHI_energy_share_zenith": float(h_z.GHI.sum() / df.GHI.sum()),
    }
    # seasonal detail: daylight hours per month that the fixed window misses / adds
    day = df["Solar Zenith Angle"] < 90
    win = df.Hour.between(11, 23)
    mon = pd.DataFrame({"month": df.Month, "day_not_in_window": day & ~win,
                        "night_in_window": ~day & win}).groupby("month").sum()
    mon.to_csv(f"{OUT}/B_filter_by_month.csv")
    json.dump(info, open(f"{OUT}/B_filter_info.json", "w"), indent=2)
    log("  ", info)
    out = {}
    for mode in ["window", "zenith"]:
        tasks = make_tasks(df, mode, "KT")
        for k in ["Hourly GHI", "Hourly DNI"]:
            for how in ["random", "chrono"]:
                log(f"  {mode} | {k} | {how}")
                out[(mode, k, how)] = run_task(tasks[k], how, all_models())
    res = pd.concat(out, names=["filter", "task", "split", "model"])
    save(res, "B_filter_comparison")


def block_C(df):
    log("\n[C] Daily models: KT vs noKT vs cloud fractions")
    out = {}
    for fs in DAILY_SETS:
        tasks = make_tasks(df, "zenith", fs)
        for k in ["Daily GHI", "Daily DNI"]:
            for how in ["random", "chrono"]:
                log(f"  {fs} | {k} | {how}")
                out[(fs, k, how)] = run_task(tasks[k], how, all_models())
    res = pd.concat(out, names=["feature_set", "task", "split", "model"])
    save(res, "C_daily_featuresets")
    # correlation of KT with each daily target (algebraic link)
    d = daily(df)
    corr = d[["KT", "GHI", "DNI", "Ho", *CT_GROUPS]].corr()
    corr.to_csv(f"{OUT}/C_daily_corr.csv")


def block_D(df, daily_set="CF"):
    log(f"\n[D] Chronological hold-out + forward chaining (hourly zenith, daily {daily_set})")
    tasks = make_tasks(df, "zenith", daily_set)
    out = {}
    for k, t in tasks.items():
        for how in ["random", "chrono"]:
            log(f"  {k} | {how}")
            out[(k, how)] = run_task(t, how, all_models())
    save(pd.concat(out, names=["task", "split", "model"]), "D_holdout")
    # cross-validation: shuffled 10-fold vs forward chaining by year
    rows = []
    for k, t in tasks.items():
        d, f, y = t["data"], t["feats"], t["target"]
        yrs = d["dt"].dt.year.values
        schemes = {
            "kfold10_shuffled": list(KFold(10, shuffle=True, random_state=SEED).split(d)),
            "forward_by_year": [(np.where(yrs < Y)[0], np.where(yrs == Y)[0])
                                for Y in range(2019, 2025)],
        }
        for sch, folds in schemes.items():
            for name, mdl in all_models().items():
                sc = []
                for tr, te in folds:
                    mm = clone(mdl).fit(d.iloc[tr][f], d.iloc[tr][y])
                    p = mm.predict(d.iloc[te][f])
                    sc.append((r2_score(d.iloc[te][y], p),
                               np.sqrt(mean_squared_error(d.iloc[te][y], p))))
                sc = np.array(sc)
                rows.append(dict(task=k, scheme=sch, model=name, R2_mean=sc[:, 0].mean(),
                                 R2_std=sc[:, 0].std(), RMSE_mean=sc[:, 1].mean(),
                                 RMSE_std=sc[:, 1].std(), folds=len(folds),
                                 fold_R2=";".join(f"{v:.4f}" for v in sc[:, 0])))
                log(f"    {k} {sch:<17} {name:<9} R2={sc[:,0].mean():.4f}±{sc[:,0].std():.4f}")
    save(pd.DataFrame(rows).set_index(["task", "scheme", "model"]), "D_cv_schemes")


def block_E(df, daily_set="CF"):
    log("\n[E] Drop-one-feature ablation")
    tasks = make_tasks(df, "zenith", daily_set)
    tasks_kt = make_tasks(df, "zenith", "KT")
    groups_h = {"T": ["Temperature"], "W": ["Wind Speed"], "delta": ["delta"],
                "z": ["Solar Zenith Angle"], "P": ["Pressure"], "RH": ["Relative Humidity"],
                "CloudType": [f"CloudType_{i}" for i in range(10)]}
    groups_d = {"T": ["T_avg"], "W": ["W_avg"], "delta": ["delta"], "P": ["P_avg"],
                "RH": ["H_avg"], "CloudFrac": list(CT_GROUPS)}
    groups_dkt = {"T": ["T_avg"], "W": ["W_avg"], "delta": ["delta"], "P": ["P_avg"],
                  "RH": ["H_avg"], "KT": ["KT"]}
    mdl = {k: v for k, v in all_models().items() if k in ("RF", "Hybrid_2")}
    rows = []
    jobs = [(k, tasks[k], groups_h) for k in ["Hourly GHI", "Hourly DNI"]] + \
           [(k, tasks[k], groups_d) for k in ["Daily GHI", "Daily DNI"]] + \
           [(k + " (KT set)", tasks_kt[k], groups_dkt) for k in ["Daily GHI", "Daily DNI"]]
    for k, t, groups in jobs:
        for how in ["random", "chrono"]:
            for dropped in [None, *groups]:
                tt = dict(t)
                tt["feats"] = [c for c in t["feats"] if dropped is None or c not in groups[dropped]]
                tr, te = split(tt, how)
                d, y = tt["data"], tt["target"]
                for name, m in mdl.items():
                    mm = clone(m).fit(d.iloc[tr][tt["feats"]], d.iloc[tr][y])
                    p = mm.predict(d.iloc[te][tt["feats"]])
                    rows.append(dict(task=k, split=how, model=name, dropped=dropped or "none",
                                     R2=r2_score(d.iloc[te][y], p),
                                     RMSE=np.sqrt(mean_squared_error(d.iloc[te][y], p))))
                log(f"  {k} {how} drop={dropped} R2(RF)={rows[-2]['R2']:.4f} "
                    f"R2(H2)={rows[-1]['R2']:.4f}")
    res = pd.DataFrame(rows)
    base = res[res.dropped == "none"].set_index(["task", "split", "model"])[["R2", "RMSE"]]
    res = res.join(base, on=["task", "split", "model"], rsuffix="_full")
    res["dR2"] = res["R2_full"] - res["R2"]
    res["dRMSE_pct"] = 100 * (res["RMSE"] - res["RMSE_full"]) / res["RMSE_full"]
    save(res.set_index(["task", "split", "model", "dropped"]), "E_ablation")


SPACE = {
    "DT": {"max_depth": [4, 6, 8, 10, 12, 15, 20, None],
           "min_samples_leaf": [1, 2, 5, 10, 20, 50]},
    "RF": {"n_estimators": [100, 200, 300, 500], "max_depth": [None, 10, 15, 20, 30],
           "min_samples_leaf": [1, 2, 4, 8], "max_features": [1.0, 0.7, 0.5, "sqrt"]},
    "GB": {"n_estimators": [100, 200, 300, 500], "learning_rate": [0.02, 0.05, 0.1, 0.2],
           "max_depth": [3, 4, 5, 6, 8], "subsample": [0.7, 0.85, 1.0],
           "min_samples_leaf": [1, 5, 10, 20]},
    "XGBoost": {"n_estimators": [100, 200, 300, 500], "learning_rate": [0.02, 0.05, 0.1, 0.3],
                "max_depth": [3, 4, 6, 8, 10], "subsample": [0.7, 0.85, 1.0],
                "colsample_bytree": [0.6, 0.8, 1.0], "min_child_weight": [1, 3, 5, 10]},
    "k-NN": {"knn__n_neighbors": [3, 5, 7, 10, 15, 20, 30, 50],
             "knn__weights": ["uniform", "distance"], "knn__p": [1, 2]},
}
N_ITER = 2 if os.environ.get("SMOKE") else 20


def block_F(df, daily_set="CF"):
    log(f"\n[F] Hyperparameter search (n_iter={N_ITER}, year-grouped 4-fold CV on 2015-2022)")
    tasks = make_tasks(df, "zenith", daily_set)
    best, rows, res_all = {}, [], {}
    for k, t in tasks.items():
        d, f, y = t["data"], t["feats"], t["target"]
        tr, te = split(t, "chrono")
        Xtr, ytr = d.iloc[tr][f], d.iloc[tr][y]
        groups = d.iloc[tr]["dt"].dt.year.values
        cv = list(GroupKFold(n_splits=4).split(Xtr, ytr, groups))
        best[k] = {}
        for name, mdl in base_models().items():
            if name not in SPACE:
                continue
            t0 = time.perf_counter()
            rs = RandomizedSearchCV(clone(mdl), SPACE[name], n_iter=N_ITER, cv=cv,
                                    scoring="neg_root_mean_squared_error",
                                    random_state=SEED, n_jobs=-1, refit=False)
            rs.fit(Xtr, ytr)
            bp = {kk.replace("knn__", ""): vv for kk, vv in rs.best_params_.items()}
            best[k][name] = bp
            rows.append(dict(task=k, model=name, cv_RMSE=-rs.best_score_, best=json.dumps(bp),
                             search_s=time.perf_counter() - t0))
            log(f"  {k} {name}: cvRMSE={-rs.best_score_:.4f} {bp} "
                f"({time.perf_counter()-t0:.0f}s)")
        json.dump(best, open(f"{OUT}/F_best_params.json", "w"), indent=2, default=str)
        tuned = all_models(best[k])
        log(f"  {k}: default vs tuned on chrono test")
        r_def = run_task(t, "chrono", all_models())
        r_tun = run_task(t, "chrono", tuned)
        res_all[(k, "default")] = r_def
        res_all[(k, "tuned")] = r_tun
        save(pd.concat(res_all, names=["task", "config", "model"]), "F_tuned_vs_default")
    save(pd.DataFrame(rows).set_index(["task", "model"]), "F_search_summary")


def dm_test(e1, e2, h_lag):
    """Diebold-Mariano test on squared-error loss with Newey-West variance."""
    dlt = e1 ** 2 - e2 ** 2
    n = len(dlt); dbar = dlt.mean(); dc = dlt - dbar
    g = [np.dot(dc[k:], dc[:n - k]) / n for k in range(h_lag + 1)]
    var = g[0] + 2 * sum((1 - k / (h_lag + 1)) * g[k] for k in range(1, h_lag + 1))
    stat = dbar / np.sqrt(var / n)
    return stat, 2 * (1 - stats.norm.cdf(abs(stat)))


def block_boot(e_a, e_b, block, B=2000, rng=None):
    """Moving-block bootstrap CI of RMSE(a) - RMSE(b)."""
    rng = rng or np.random.default_rng(SEED)
    n = len(e_a); nb = int(np.ceil(n / block)); out = np.empty(B)
    for i in range(B):
        st = rng.integers(0, n - block + 1, nb)
        idx = (st[:, None] + np.arange(block)).ravel()[:n]
        out[i] = np.sqrt(np.mean(e_a[idx] ** 2)) - np.sqrt(np.mean(e_b[idx] ** 2))
    return np.percentile(out, [2.5, 97.5])


def block_G(df, daily_set="CF"):
    log("\n[G] Significance tests and computational cost (chronological test set)")
    tasks = make_tasks(df, "zenith", daily_set)
    rows, cost = [], []
    for k, t in tasks.items():
        res, preds, y, ts = run_task(t, "chrono", all_models(), keep_pred=True)
        order = np.argsort(ts); y = y[order]
        pd.DataFrame({"dt": ts[order], "y": y, **{m: preds[m][order] for m in preds}}).to_csv(
            f"{OUT}/G_predictions_{k.replace(' ', '_')}.csv", index=False)
        err = {m: (preds[m][order] - y) for m in preds}
        hourly_ = k.startswith("Hourly")
        lag, block = (13, 13) if hourly_ else (7, 7)    # ~1 daylight day / 1 week
        standalone = [m for m in res.index if not m.startswith("Hybrid")]
        best_sa = res.loc[standalone, "RMSE"].idxmin()
        hybrids = [m for m in res.index if m.startswith("Hybrid")]
        pairs = [(h, best_sa) for h in hybrids] + \
                [(hybrids[i + 1], hybrids[i]) for i in range(len(hybrids) - 1)]
        for a, b in pairs:
            s, p = dm_test(err[a], err[b], lag)
            lo, hi = block_boot(err[a], err[b], block)
            rows.append(dict(task=k, model_a=a, model_b=b, RMSE_a=res.loc[a, "RMSE"],
                             RMSE_b=res.loc[b, "RMSE"], dRMSE=res.loc[a, "RMSE"] - res.loc[b, "RMSE"],
                             CI95_lo=lo, CI95_hi=hi, DM_stat=s, DM_p=p))
            log(f"  {k}: {a} vs {b} dRMSE={rows[-1]['dRMSE']:.4f} "
                f"CI=[{lo:.4f},{hi:.4f}] DM={s:.2f} p={p:.4f}")
        for m in res.index:
            cost.append(dict(task=k, model=m, fit_s=res.loc[m, "fit_s"],
                             pred_s=res.loc[m, "pred_s"], n_train=int((t["data"]["dt"].dt.year <= 2022).sum()),
                             n_test=len(y)))
    save(pd.DataFrame(rows).set_index(["task", "model_a", "model_b"]), "G_significance")
    save(pd.DataFrame(cost).set_index(["task", "model"]), "G_cost")


def block_H(df, daily_set="CF"):
    """Equal-size base-learner combinations and meta-learner weights (chronological split)."""
    import itertools
    log("\n[H] Equal-size stacking combinations and meta-learner weights")
    tasks = make_tasks(df, "zenith", daily_set)
    b = base_models()
    pool = [m for m in ["k-NN", "DT", "GB", "RF", "XGBoost"] if m in b]
    rows, wrows = [], []
    for k, t in tasks.items():
        d, f, y = t["data"], t["feats"], t["target"]
        tr, te = split(t, "chrono")
        for size in range(3, len(pool) + 1):
            for combo in itertools.combinations(pool, size):
                st = StackingRegressor(estimators=[(n, clone(b[n])) for n in combo],
                                       final_estimator=LinearRegression(), cv=5, n_jobs=-1)
                t0 = time.perf_counter(); st.fit(d.iloc[tr][f], d.iloc[tr][y]); tf = time.perf_counter() - t0
                p = st.predict(d.iloc[te][f])
                name = "+".join(combo)
                rows.append(dict(task=k, size=size, combo=name, R2=r2_score(d.iloc[te][y], p),
                                 RMSE=np.sqrt(mean_squared_error(d.iloc[te][y], p)), fit_s=tf))
                w = dict(task=k, size=size, combo=name, intercept=st.final_estimator_.intercept_)
                for n, c in zip(combo, st.final_estimator_.coef_):
                    w[n] = c
                wrows.append(w)
                log(f"  {k} {name:<32} R2={rows[-1]['R2']:.4f} RMSE={rows[-1]['RMSE']:.4f}")
        save(pd.DataFrame(rows).set_index(["task", "size", "combo"]), "H_combinations")
        save(pd.DataFrame(wrows).set_index(["task", "size", "combo"]), "H_meta_weights")


def environment():
    env = {"python": sys.version.split()[0], "platform": platform.platform(),
           "processor": platform.processor(), "cpu_count": os.cpu_count(),
           "numpy": np.__version__, "pandas": pd.__version__, "scikit-learn": sklearn.__version__,
           "xgboost": xgboost.__version__ if HAS_XGB else "not installed", "seed": SEED}
    try:
        import shap; env["shap"] = shap.__version__
    except ImportError:
        env["shap"] = "not installed"
    json.dump(env, open(f"{OUT}/environment.json", "w"), indent=2)
    log(env)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocks", nargs="*", default=list("ABCDEFGH"))
    ap.add_argument("--daily-set", default="CF")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    environment()
    df = load()
    fn = {"A": block_A, "B": block_B, "C": block_C, "D": block_D, "E": block_E,
          "F": block_F, "G": block_G, "H": block_H}
    for b in a.blocks:
        t0 = time.perf_counter()
        f = fn[b]
        f(df, a.daily_set) if b in "DEFGH" else f(df)
        log(f"[{b}] done in {time.perf_counter()-t0:.0f}s")
