"""
revision_shap.py
================
Explainability analysis and replotted figures for the revised manuscript.

    python revision_shap.py                     # explain the best model of each task
    python revision_shap.py --model Hybrid_3    # force one model for all tasks

Design (revised manuscript, Section 2.6)
  * Every model is fitted on the training years (2015-2022) only.
  * Explanations are computed for held-out test-period samples (2023-2024):
    a random sample of hourly test rows and every daily test row.
  * Shapley values are computed EXACTLY by enumerating all 2^M coalitions of the
    M input groups (interventional / marginal expectation over a background
    sample of training rows). The ten one-hot Cloud Type indicators form one
    player, and the four daily cloud-type fractions form one player, so each
    physical variable receives a single Shapley value.
  * Because the stacked ensemble is explained as one function f(x), the
    attributions describe the composite ensemble output.

Outputs: outputs/revision/shap/*.csv and outputs/revision/figures/*.png
"""
import argparse, itertools, json, math, os, time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sklearn.base import clone

import revision_experiments as rx

OUT = rx.OUT
SH = f"{OUT}/shap"
FG = f"{OUT}/figures"
N_HOURLY = 40 if os.environ.get("SMOKE") else 300          # hourly test rows explained (random, seed 42)
N_BG = 100              # background rows drawn from the training years

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13,
                     "axes.titlesize": 14, "axes.labelsize": 13,
                     "xtick.labelsize": 12, "ytick.labelsize": 12,
                     "legend.fontsize": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 300})
RED, BLUE, GREY = "#D7263D", "#1E5AA8", "#6B6B6B"
CMAP = LinearSegmentedColormap.from_list("shap", [BLUE, "#9B59B6", RED])

H_GROUPS = {"Solar zenith angle": ["Solar Zenith Angle"], "Cloud Type": [f"CloudType_{i}" for i in range(10)],
            "Relative humidity": ["Relative Humidity"], "Temperature": ["Temperature"],
            "Pressure": ["Pressure"], "Wind speed": ["Wind Speed"], "Declination": ["delta"]}
D_GROUPS = {"Cloud-type fractions": list(rx.CT_GROUPS), "Declination": ["delta"],
            "Mean relative humidity": ["H_avg"], "Mean temperature": ["T_avg"],
            "Mean pressure": ["P_avg"], "Mean wind speed": ["W_avg"]}
UNITS = {"Hourly": "W m$^{-2}$", "Daily": "kWh m$^{-2}$ day$^{-1}$"}


# ------------------------------------------------------------ exact grouped Shapley
def exact_shapley(f, X, bg, groups, cols):
    """Exact interventional Shapley values for column groups.
    f: callable on DataFrame -> array; X: rows to explain; bg: background rows."""
    M = len(groups)
    gidx = [[cols.index(c) for c in g] for g in groups]
    Xv, Bv = X[cols].to_numpy(float), bg[cols].to_numpy(float)
    n, b = len(Xv), len(Bv)
    v = np.empty((2 ** M, n))
    for mask in range(2 ** M):
        Z = np.repeat(Bv[None, :, :], n, axis=0)            # n x b x p
        for k in range(M):
            if mask >> k & 1:
                Z[:, :, gidx[k]] = Xv[:, None, gidx[k]]
        pred = f(pd.DataFrame(Z.reshape(n * b, -1), columns=cols))
        v[mask] = pred.reshape(n, b).mean(axis=1)
    phi = np.zeros((n, M))
    for k in range(M):
        for mask in range(2 ** M):
            if mask >> k & 1:
                continue
            s = bin(mask).count("1")
            w = math.factorial(s) * math.factorial(M - s - 1) / math.factorial(M)
            phi[:, k] += w * (v[mask | (1 << k)] - v[mask])
    base = v[0].mean()
    fx = v[2 ** M - 1]
    err = np.abs(phi.sum(1) + v[0] - fx).max()                # efficiency check
    return phi, base, fx, err


# ------------------------------------------------------------ helpers
def pick_model(task_name, forced):
    if forced:
        return forced
    p = f"{OUT}/D_holdout.csv"
    r = pd.read_csv(p)
    r = r[(r.task == task_name) & (r.split == "chrono")].set_index("model")
    r4 = r["R2"].round(4)
    best = r4[r4 == r4.max()].index.tolist()
    order = ["LR", "DT", "k-NN", "RF", "GB", "XGBoost", "Hybrid_1", "Hybrid_2", "Hybrid_3"]
    return sorted(best, key=order.index)[0]           # tie -> simpler model


def feature_value(df_rows, gname, groups):
    """Scalar used to colour points / label rows for a (possibly grouped) feature."""
    cols = groups[gname]
    if gname == "Cloud Type":
        return df_rows["Cloud Type"].to_numpy(float)
    if gname == "Cloud-type fractions":
        return df_rows[cols].sum(axis=1).to_numpy(float)        # total cloudy share
    return df_rows[cols[0]].to_numpy(float)


def colour_value(df_rows, gname, groups):
    if gname == "Cloud Type":                                     # cloudy (1) vs clear (0)
        return (df_rows["Cloud Type"].to_numpy() >= 2).astype(float)
    return feature_value(df_rows, gname, groups)


CT_NAMES = {0: "Clear", 1: "Prob. clear", 2: "Fog", 3: "Water", 4: "Supercooled",
            5: "Mixed", 6: "Opaque ice", 7: "Cirrus", 8: "Overlapping", 9: "Overshooting"}


def value_label(gname, val):
    if gname == "Cloud Type":
        return CT_NAMES.get(int(val), str(int(val)))
    if gname == "Cloud-type fractions":
        return f"{100*val:.0f}% cloudy h"
    if "angle" in gname.lower() or gname == "Declination":
        return f"{val:.1f}°"
    if "humidity" in gname.lower():
        return f"{val:.0f}%"
    if "emperature" in gname:
        return f"{val:.1f} °C"
    if "ressure" in gname:
        return f"{val:.0f} mbar"
    if "ind" in gname:
        return f"{val:.1f} m/s"
    return f"{val:.2f}"


# ------------------------------------------------------------ main computation
def run(forced_model=None):
    os.makedirs(SH, exist_ok=True); os.makedirs(FG, exist_ok=True)
    df = rx.load()
    tasks = rx.make_tasks(df, "zenith", "CF")
    store, meta = {}, {}
    rng = np.random.default_rng(rx.SEED)
    for tname, t in tasks.items():
        d, f, y = t["data"], t["feats"], t["target"]
        tr, te = rx.split(t, "chrono")
        mname = pick_model(tname, forced_model)
        model = clone(rx.all_models()[mname])
        model.fit(d.iloc[tr][f], d.iloc[tr][y])
        hourly = tname.startswith("Hourly")
        groups = H_GROUPS if hourly else D_GROUPS
        test = d.iloc[te].copy()
        test["pred"] = model.predict(test[f])
        if hourly:      # hourly clearness kt = GHI / extraterrestrial horizontal irradiance
            test["kt"] = (test["GHI"] / test["Ho_hourly"]).where(test["Ho_hourly"] > 0)
            hi_sun = test[test["Solar Zenith Angle"] < 60]
            ext = [hi_sun["kt"].idxmax(), hi_sun["kt"].idxmin()]
            samp = test.drop(index=ext).sample(N_HOURLY, random_state=rx.SEED)
            X = pd.concat([test.loc[ext], samp])
        else:
            ext = [test["KT"].idxmax(), test["KT"].idxmin()]   # KT used only to SELECT days
            X = pd.concat([test.loc[ext], test.drop(index=ext)])
        bg = d.iloc[tr].sample(N_BG, random_state=rx.SEED)
        t0 = time.perf_counter()
        phi, base, fx, err = exact_shapley(lambda Z: model.predict(Z[f]), X, bg,
                                           list(groups.values()), f)
        log = f"{tname}: {mname} | {len(X)} rows | {2**len(groups)} coalitions | " \
              f"max efficiency error {err:.2e} | {time.perf_counter()-t0:.0f}s"
        print(log, flush=True)
        names = list(groups)
        sv = pd.DataFrame(phi, columns=names, index=X.index)
        sv["base"] = base; sv["f(x)"] = fx; sv["y"] = X[y].values; sv["dt"] = X["dt"].values
        sv.to_csv(f"{SH}/shap_{tname.replace(' ', '_')}.csv")
        store[tname] = dict(phi=phi, base=base, fx=fx, X=X, names=names, groups=groups,
                            ext=ext, model=mname, y=y, test=test, f=f, mdl=model, bg=bg)
        meta[tname] = dict(model=mname, n_explained=len(X), n_background=N_BG,
                           coalitions=2 ** len(groups), max_efficiency_error=float(err),
                           base_value=float(base),
                           mean_abs=dict(zip(names, np.abs(phi).mean(0).round(4).tolist())),
                           clearest=str(X.loc[ext[0], "dt"]), overcast=str(X.loc[ext[1], "dt"]))
    json.dump(meta, open(f"{SH}/shap_summary.json", "w"), indent=2)
    return store


# ------------------------------------------------------------ figures
PANEL = ["(a)", "(b)", "(c)", "(d)"]
ORDER = ["Hourly GHI", "Hourly DNI", "Daily GHI", "Daily DNI"]


def fig_bar(store):
    fig, axs = plt.subplots(2, 2, figsize=(14, 9.5))
    for ax, tn, pl in zip(axs.ravel(), ORDER, PANEL):
        s = store[tn]; ma = np.abs(s["phi"]).mean(0); o = np.argsort(ma)
        names = np.array(s["names"])[o]
        ax.barh(names, ma[o], color=RED, height=0.65)
        for i, v in enumerate(ma[o]):
            ax.text(v, i, f" {v:.3g}", va="center", fontsize=12)
        ax.set_xlim(0, ma.max() * 1.22)
        ax.set_title(f"{pl} {tn} — {s['model']}", loc="left", fontweight="bold")
        ax.set_xlabel(f"mean |SHAP| ({UNITS[tn.split()[0]]})")
    fig.tight_layout(); fig.savefig(f"{FG}/Figure3_SHAP_bar.png"); plt.close(fig)


def fig_beeswarm(store):
    fig, axs = plt.subplots(2, 2, figsize=(16, 11), gridspec_kw=dict(wspace=0.55, hspace=0.35))
    rng = np.random.default_rng(0)
    for ax, tn, pl in zip(axs.ravel(), ORDER, PANEL):
        s = store[tn]; phi = s["phi"]; X = s["X"]
        o = np.argsort(np.abs(phi).mean(0))
        for row, k in enumerate(o):
            g = s["names"][k]
            c = colour_value(X, g, s["groups"])
            lo, hi = np.nanpercentile(c, [5, 95]); cn = np.clip((c - lo) / (hi - lo + 1e-12), 0, 1)
            x = phi[:, k]
            # simple beeswarm: jitter proportional to local density
            bins = np.histogram(x, bins=60)[1]; idx = np.clip(np.digitize(x, bins) - 1, 0, 59)
            cnt = np.bincount(idx, minlength=60).astype(float)
            jit = (rng.random(len(x)) - 0.5) * 0.75 * cnt[idx] / cnt.max()
            ax.scatter(x, row + jit, c=cn, cmap=CMAP, s=9, alpha=0.85, linewidths=0)
        ax.axvline(0, color=GREY, lw=0.8)
        ax.set_yticks(range(len(o))); ax.set_yticklabels(np.array(s["names"])[o])
        ax.set_title(f"{pl} {tn} — {s['model']}", loc="left", fontweight="bold")
        ax.set_xlabel(f"SHAP value ({UNITS[tn.split()[0]]})")
    sm = plt.cm.ScalarMappable(cmap=CMAP); sm.set_array([])
    cb = fig.colorbar(sm, ax=axs, fraction=0.02, pad=0.02, ticks=[0, 1])
    cb.ax.set_yticklabels(["Low", "High"]); cb.set_label("Feature value")
    fig.savefig(f"{FG}/Figure4_SHAP_beeswarm.png", bbox_inches="tight"); plt.close(fig)


def waterfall(ax, s, i, title):
    phi = s["phi"][i]; X = s["X"].iloc[i]; names = s["names"]
    o = np.argsort(np.abs(phi))                         # largest at top
    run = s["base"]
    xs, labels = [], []
    for k in o[::-1]:
        xs.append((run, phi[k])); run += phi[k]
        labels.append(f"{names[k]} = {value_label(names[k], feature_value(X.to_frame().T, names[k], s['groups'])[0])}")
    xs, labels = xs[::-1], labels[::-1]
    span = max(max(a, a + w) for a, w in xs) - min(min(a, a + w) for a, w in xs) + 1e-9
    for row, ((start, w), lab) in enumerate(zip(xs, labels)):
        ax.barh(row, w, left=start, color=RED if w >= 0 else BLUE, height=0.62)
        edge = max(start, start + w) if w >= 0 else min(start, start + w)
        ax.text(edge + (0.02 if w >= 0 else -0.02) * span, row,
                f"{w:+.3g}", va="center", ha="left" if w >= 0 else "right", fontsize=11,
                bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.8))
    ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=11)
    ax.axvline(s["base"], color=GREY, ls="--", lw=1)
    ax.axvline(s["fx"][i], color="black", lw=1)
    lo = min(min(a, a + w) for a, w in xs); hi = max(max(a, a + w) for a, w in xs)
    pad = 0.25 * (hi - lo + 1e-9); ax.set_xlim(lo - pad, hi + pad)
    ax.set_title(title, loc="left", fontweight="bold", fontsize=13)
    s["_note"] = f"E[f(X)] = {s['base']:.3g}   f(x) = {s['fx'][i]:.3g}   observed = {X[s['y']]:.3g}"


def fig_waterfalls(store, scale, fname):
    fig, axs = plt.subplots(2, 2, figsize=(16, 11))
    k = 0
    for tn in [f"{scale} GHI", f"{scale} DNI"]:
        s = store[tn]
        for i, lab in [(0, "clearest"), (1, "most overcast")]:
            ts = pd.Timestamp(s["X"].iloc[i]["dt"])
            when = ts.strftime("%d %b %Y %H:%M UTC") if scale == "Hourly" else ts.strftime("%d %b %Y")
            waterfall(axs.ravel()[k], s, i, f"{PANEL[k]} {tn.split()[1]}, {lab}\n{when}")
            axs.ravel()[k].set_xlabel(f"Model output ({UNITS[scale]})\n{s['_note']}")
            k += 1
    fig.tight_layout(); fig.savefig(f"{FG}/{fname}"); plt.close(fig)


def fig_decision(store):
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.5))
    for ax, tn, pl in zip(axs, ["Daily GHI", "Daily DNI"], PANEL):
        s = store[tn]; X = s["X"]
        c_day = pd.Timestamp(X.iloc[0]["dt"])
        win = (pd.to_datetime(X["dt"]) - c_day).abs() <= pd.Timedelta(days=15)
        idx = np.where(win.values)[0]
        order = np.argsort(np.abs(s["phi"]).mean(0))[::-1]
        names = [s["names"][k] for k in order]
        kt = X["KT"].values
        cn = (kt[idx] - kt[idx].min()) / (np.ptp(kt[idx]) + 1e-9)
        for j, ii in zip(cn, idx):
            path = s["base"] + np.concatenate([[0], np.cumsum(s["phi"][ii, order])])
            ax.plot(path, np.arange(len(path)), color=CMAP(j), lw=1.4, alpha=0.9)
        ax.set_yticks(range(len(names) + 1)); ax.set_yticklabels(["E[f(X)]"] + names)
        ax.invert_yaxis(); ax.axvline(s["base"], color=GREY, ls="--", lw=1)
        ax.set_xlabel(f"Model output ({UNITS['Daily']})")
        ax.set_title(f"{pl} {tn}: {len(idx)} days centred on {c_day:%d %b %Y}",
                     loc="left", fontweight="bold")
    sm = plt.cm.ScalarMappable(cmap=CMAP); sm.set_array([])
    cb = fig.colorbar(sm, ax=axs, fraction=0.02, pad=0.02, ticks=[0, 1])
    cb.ax.set_yticklabels(["Low $K_t$", "High $K_t$"])
    fig.savefig(f"{FG}/Figure7_SHAP_decision.png", bbox_inches="tight"); plt.close(fig)


def fig_model_comparison():
    r = pd.read_csv(f"{OUT}/D_holdout.csv"); r = r[r.split == "chrono"]
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    fig, axs = plt.subplots(2, 2, figsize=(15, 10.5))
    for ax, tn, pl in zip(axs.ravel(), ORDER, PANEL):
        q = r[r.task == tn].set_index("model")
        hy = [m.startswith("Hybrid") for m in q.index]
        ax.bar(q.index, q["R2"], color=["#E3A33A" if h else "#93B7DC" for h in hy],
               edgecolor=["#9A6A10" if h else "#3A68A0" for h in hy], width=0.68, zorder=2)
        lo = max(0, q["R2"].min() - 0.04); hi = min(1.0, q["R2"].max() + 0.02)
        ax.set_ylim(lo, hi); ax.grid(axis="y", color="0.9", zorder=0)
        b = q["R2"].idxmax()
        ax.annotate(f"{q.loc[b,'R2']:.3f}", (list(q.index).index(b), q.loc[b, "R2"]),
                    xytext=(0, 4), textcoords="offset points", ha="center", fontsize=12,
                    fontweight="bold", color="#7A5200")
        ax.set_ylabel("R$^2$"); ax.tick_params(axis="x", rotation=35)
        a2 = ax.twinx(); a2.spines["right"].set_visible(True)
        a2.plot(range(len(q)), q["RMSE"], "o-", color="#C0504D", lw=1.8, ms=6)
        a2.plot(range(len(q)), q["MAE"], "s--", color="#4E8A64", lw=1.8, ms=6)
        a2.set_ylim(0, q["RMSE"].max() * 1.35)
        a2.set_ylabel(f"RMSE / MAE ({UNITS[tn.split()[0]]})")
        ax.set_title(f"{pl} Experiment {ORDER.index(tn)+1} — {tn}", loc="left", fontweight="bold")
    h = [Patch(fc="#93B7DC", ec="#3A68A0", label="Standalone regressor"),
         Patch(fc="#E3A33A", ec="#9A6A10", label="Stacked hybrid ensemble"),
         Line2D([], [], color="#C0504D", marker="o", label="RMSE"),
         Line2D([], [], color="#4E8A64", marker="s", ls="--", label="MAE")]
    fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, fontsize=12)
    fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(f"{FG}/Figure2_model_comparison.png"); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--model", default=None)
    a = ap.parse_args()
    st = run(a.model)
    fig_model_comparison()
    fig_bar(st); fig_beeswarm(st)
    fig_waterfalls(st, "Hourly", "Figure5_SHAP_waterfall_hourly.png")
    fig_waterfalls(st, "Daily", "Figure6_SHAP_waterfall_daily.png")
    fig_decision(st)
    print("figures written to", FG)
