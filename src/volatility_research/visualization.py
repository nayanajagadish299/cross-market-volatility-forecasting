from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from statsmodels.tsa.stattools import acf

COLORS = {"SPY": "#126782", "EEM": "#c45a24", "GARCH": "#126782", "GJR": "#923b70", "EWMA": "#7a7d7d"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .18})


def save(fig, path, note):
    fig.text(.01, .012, note, fontsize=7, color="#555")
    fig.tight_layout(rect=(0, .045, 1, 1))
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def replication_figures(author_returns, paths, summary, output, note="Source: Engle–Patton author-supplied DJIA data; independent calculations."):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    r = author_returns.iloc[:, 0]
    fig, axes = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
    axes[0].plot(r.index, np.exp(r.cumsum()/100)*100, color=COLORS["GARCH"])
    axes[0].set(title="Author-sample accumulated log returns", ylabel="Index (pre-return level = 100)")
    axes[1].plot(r.index, r, lw=.6, color=COLORS["GARCH"])
    axes[1].set(ylabel="Daily return (%)", xlabel="Date")
    save(fig, output/"01_author_returns.png", note)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
    for ax, x, title in zip(axes, (r, r*r), ("Returns", "Squared returns")):
        y = acf(x, nlags=20, fft=True)[1:]
        ax.bar(range(1, 21), y, color=COLORS["GARCH"])
        ax.set(title=title, xlabel="Lag (source observations)", ylabel="Sample autocorrelation")
    save(fig, output/"02_author_dependence.png", note)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    for column, label in (("GARCH_variance", "GARCH"), ("GJR_variance", "GJR")):
        ax.plot(paths.index, np.sqrt(paths[column]*252), lw=.8, label=label, color=COLORS[label])
    ax.set(title="Full-sample fitted conditional volatility", xlabel="Date", ylabel="Annualized volatility (%)")
    ax.legend()
    save(fig, output/"03_filtered_volatility.png", note+" Full-sample fits; not out-of-sample forecasts.")
    fig, ax = plt.subplots(figsize=(7, 3.8))
    shocks = np.linspace(-4, 4, 301)
    for name, label in (("GARCH", "GARCH"), ("GJR_variance_form", "GJR")):
        p = summary["fits"][name]["parameters"]
        h = p["omega"] + (p["alpha[1]"]+p.get("gamma[1]", 0)*(shocks < 0))*shocks**2 + p["beta[1]"]*r.var(ddof=1)
        ax.plot(shocks, h, label=label, color=COLORS[label])
    ax.set(title="News-impact curves at a shared prior variance", xlabel="Previous residual (%)", ylabel="Next variance (%²)")
    ax.legend()
    save(fig, output/"04_news_impact.png", note+" Other state held fixed; no causal leverage identification.")
    fig, ax = plt.subplots(figsize=(7, 3.6))
    k = np.arange(1, 253)
    for name, label in (("GARCH", "GARCH"), ("GJR_variance_form", "GJR")):
        rho = summary["fits"][name]["persistence"]
        ax.plot(k, rho**k, color=COLORS[label], label=label)
    ax.set(title="Normalized expected variance-shock decay", xlabel="Horizon (source observations)", ylabel="Remaining fraction")
    ax.legend()
    save(fig, output/"05_persistence.png", note+" Symmetric standardized innovations assumed for GJR persistence.")


def extension_figures(prices, returns, losses, performance, inference_by_spec, config, output, note):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
    for ticker in prices:
        axes[0].plot(prices.index, prices[ticker]/prices[ticker].iloc[0]*100, label=ticker, color=COLORS[ticker])
        axes[1].plot(returns.index, returns[ticker].rolling(60).std(ddof=1)*np.sqrt(252),
                     color=COLORS[ticker], lw=.8, label=ticker)
    axes[0].set(title="ETF exposure histories", ylabel="Adjusted price index = 100")
    axes[1].set(ylabel="60-day annualized vol. (%)", xlabel="Date")
    axes[0].legend()
    save(fig, output/"06_etf_histories.png", note)
    fig, axes = plt.subplots(2, 1, figsize=(10, 5.5), sharex=True)
    for ax, ticker in zip(axes, ["SPY", "EEM"]):
        subset = losses[losses.ETF == ticker]
        actual = subset[subset.model == "GARCH"]
        ax.plot(actual.date, actual.squared_return, color="#c6c6c6", lw=.6, label="Squared return (noisy proxy)")
        for model in ("EWMA", "GARCH", "GJR"):
            f = subset[subset.model == model]
            ax.plot(f.date, f.variance, label=model, color=COLORS[model], lw=.8)
        ax.set(title=ticker, ylabel="Daily variance (%²)", yscale="symlog")
    axes[0].legend(ncol=2, fontsize=8)
    axes[-1].set_xlabel("Target date (symmetric-log variance scale)")
    save(fig, output/"07_walk_forward_variances.png", note)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
    for ax, metric, label in zip(axes, ("mean_qlike", "rmse_pct2"), ("Mean QLIKE", "RMSE (%²)")):
        for i, model in enumerate(("EWMA", "GARCH", "GJR")):
            f = performance[performance.model == model].set_index("ETF").loc[["SPY", "EEM"]]
            ax.bar(np.arange(2)+(i-1)*.24, f[metric], width=.24, label=model, color=COLORS[model])
        ax.set_xticks([0, 1], ["SPY", "EEM"])
        ax.set(title=label, ylabel=label)
    axes[0].legend(fontsize=8)
    save(fig, output/"08_model_performance.png", note+" Primary expanding specification.")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, (name, table) in zip(axes, inference_by_spec.items()):
        main = table[table.block_length == config["bootstrap"]["primary_block"]]
        ax.hlines(np.arange(3), main.ci_low, main.ci_high, color=COLORS["GJR"], lw=3)
        ax.scatter(main.estimate, np.arange(3), color=COLORS["GJR"], zorder=3)
        ax.axvline(0, color="black", ls="--", lw=1)
        ax.set(title=name.capitalize(), xlabel="Mean QLIKE difference")
    axes[0].set_yticks([0, 1, 2], ["SPY: GJR − GARCH", "EEM: GJR − GARCH", "Contrast: EEM − SPY"])
    save(fig, output/"09_paired_inference.png", note+" Pointwise 95% basic paired-block intervals; negative within ETF favors GJR.")
