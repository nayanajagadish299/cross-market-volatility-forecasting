"""Generate research Markdown, printable offline HTML, and a short findings page."""
from pathlib import Path
import html
import re

import pandas as pd


def table(frame):
    def fmt(v):
        if pd.isna(v):
            return "—"
        if isinstance(v, float):
            return f"{v:.6g}"
        return str(v)
    return "\n".join(["| "+" | ".join(frame.columns)+" |", "| "+" | ".join(["---"]*len(frame.columns))+" |",
        *["| "+" | ".join(fmt(v) for v in row)+" |" for row in frame.itertuples(index=False, name=None)]])


def render_html(markdown):
    def inline(s):
        s = html.escape(s)
        s = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', s)
        s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
        s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', s)
        return s
    body, paragraph = [], []
    lines = markdown.splitlines()
    def flush():
        if paragraph:
            body.append('<p>'+inline(' '.join(paragraph))+'</p>')
            paragraph.clear()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush()
        elif line.startswith('#'):
            flush()
            level = len(line)-len(line.lstrip('#'))
            body.append(f'<h{level}>'+inline(line[level:].strip())+f'</h{level}>')
        elif line.startswith('|'):
            flush()
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                row = [c.strip() for c in lines[i].strip('|').split('|')]
                if not all(re.fullmatch(r'[:\- ]+', c) for c in row):
                    rows.append(row)
                i += 1
            body.append('<table>'+''.join('<tr>'+''.join(f'<{"th" if n==0 else "td"}>'+inline(c)+f'</{"th" if n==0 else "td"}>' for c in row)+'</tr>' for n,row in enumerate(rows))+'</table>')
            continue
        elif line.startswith('!['):
            flush()
            match = re.fullmatch(r'!\[([^]]*)\]\(([^)]+)\)', line)
            if match:
                body.append(f'<figure><img src="{html.escape(match[2], quote=True)}" alt="{html.escape(match[1], quote=True)}"><figcaption>{inline(match[1])}</figcaption></figure>')
        else:
            paragraph.append(line)
        i += 1
    flush()
    css = """body{max-width:1050px;margin:40px auto;padding:0 28px;color:#17232d;font:16px/1.6 Georgia,serif}h1,h2,h3{font-family:Arial,sans-serif;color:#12566b;line-height:1.2}h1{font-size:32px}h2{margin-top:36px}table{border-collapse:collapse;width:100%;font:12px/1.4 Arial,sans-serif;margin:20px 0}th,td{border-bottom:1px solid #d5dce1;padding:8px;text-align:left}th{background:#eaf1f4}tr:nth-child(even){background:#f7f9fa}figure{margin:24px 0;break-inside:avoid}img{max-width:100%;height:auto}figcaption{font:12px Arial,sans-serif;color:#59646d}code{background:#f0f3f5;padding:1px 4px}a{color:#126782}@media print{body{font-size:10pt;max-width:none;margin:0;padding:0}h1{font-size:22pt}h2{font-size:15pt;break-after:avoid}table{font-size:8pt}figure{max-width:85%;margin:15px auto}a{color:inherit;text-decoration:none}}@page{size:A4;margin:18mm}"""
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Volatility replication and forecasting research</title><style>'+css+'</style></head><body>'+''.join(body)+'</body></html>'


def write_report(root, config, replication, outputs, data_summary):
    root = Path(root)
    out = root/"report"
    out.mkdir(parents=True, exist_ok=True)
    main = outputs["expanding"]["inference"]
    rolling = outputs["rolling"]["inference"]
    length = config["bootstrap"]["primary_block"]
    p = main[(main.estimand == "contrast") & (main.block_length == length)].iloc[0]
    robust = rolling[(rolling.estimand == "contrast") & (rolling.block_length == length)].iloc[0]
    conclusion = ("The primary interval excludes zero, providing exploratory evidence of unequal relative forecast loss across the two ETF exposures."
                  if p.reject_zero_by_ci else "The primary interval includes zero; this experiment does not establish a cross-market difference and does not demonstrate equivalence.")
    gjr = replication["fits"]["GJR_variance_form"]
    parameters = gjr["parameters"]
    ratio = (parameters["alpha[1]"]+parameters["gamma[1]"])/parameters["alpha[1]"]
    comparison = pd.read_csv(root/"results/replication/published_comparison.csv")
    covariance = pd.DataFrame([{"model": name, "max_relative_SE_difference": s["max_relative_se_difference"],
                               "Hessian_condition": s["hessian_condition_number"]} for name,s in replication["fits"].items()])
    contrast_table = pd.concat([o["inference"].assign(specification=name) for name,o in outputs.items()])
    contrast_table = contrast_table[contrast_table.estimand == "contrast"][["specification", "block_length", "estimate", "ci_low", "ci_high", "p_value", "n"]]
    text = f"""# From Volatility Asymmetry to Forecast Accuracy

## An Engle–Patton replication audit and a cross-ETF walk-forward extension

## 1. Abstract

This study audits a targeted replication of Engle and Patton (2001) and evaluates whether adding a negative-shock variance term improves forecasts differently for SPY and EEM. The original author dataset is used for the replication. Percentage log returns, Gaussian likelihood, constant-mean GARCH and variance-form GJR are compared with published reference values, with an explicit initialization and covariance audit. The forecasting extension uses separately fitted zero-mean GARCH/GJR procedures and EWMA, daily state updates, chronological validation and final retrospective evaluation. The primary cross-market QLIKE contrast is {p.estimate:.6f}, with a {p.confidence:.0%} paired-block basic confidence interval [{p.ci_low:.6f}, {p.ci_high:.6f}], p={p.p_value:.4f}, over {int(p.n):,} synchronized dates. {conclusion} The bounded original-paper audit is complete, but exact numerical reproduction of all selected published estimates and significance claims is not established.

## 2. Motivation and contribution

Volatility models estimate the dispersion of future returns rather than their direction. Persistent variance and different responses to positive and negative shocks are familiar empirical features, but fitting such features historically does not guarantee more accurate forecasts. The project therefore separates an original-data replication from a new forecast comparison. GARCH, GJR, EWMA, Gaussian quasi-likelihood, QLIKE and the block bootstrap are established methods, not inventions of this project.

The computational contribution is a traceable comparison of published and modern-package calculations, an independently checked likelihood/filter/covariance implementation, and a reproducible empirical extension. The original historical/EWMA/GARCH experiments and their expanded-history follow-up are retained privately in the verified archive. This redesigned comparison was chosen after those results were known. It is retrospective and exploratory, not a newly untouched confirmatory test. No claim of first-in-literature novelty or a causal effect of market development is made.

## 3. Literature and replication scope

The review screens six surveys and thirteen original papers, with actual inspection depth and data availability documented in the literature matrix. Older surveys emphasize the importance of targets and forecast evaluation; recent work expands the model universe but often requires richer or licensed intraday data. Public code is not sufficient when the original inputs are unavailable. Engle–Patton was selected because its empirical equations, reference outputs and author-supplied daily data are accessible. Hansen–Lunde and Patton motivate careful forecast comparison and treatment of noisy proxies. The detailed review distinguishes selected-section reading, abstract screening and full-paper reading.

The replication targets Tables 1, 2 and 4: moments and two constant-mean Gaussian variance models. Every transcribed number is marked as a reference target. Other paper tables, the exogenous-variance model and the full suite of original long-horizon plots are outside scope. Full-sample filtered volatility is descriptive and is not labelled an out-of-sample forecast. The source paper's model names are mapped by their equations: the variance-threshold model uses power two and is called GJR here, avoiding confusion with a power-one scale model.

## 4. Data and preprocessing

The author file contains {data_summary['author_price_rows']:,} prices from August 1988 to August 2000 and {data_summary['author_return_rows']:,} calculated returns. Its {data_summary['author_zero_returns']} zero returns are retained. The source's repeating prices are not newly forward-filled observations. For the ETF extension, explicit Yahoo Adj Close observations cover {data_summary['first']} through {data_summary['last']}, giving {data_summary['price_rows']:,} matched prices and {data_summary['return_rows']:,} returns. Both ETFs must share exactly the same observed sessions; no prices are filled or silently removed to create alignment. Simultaneous provider omissions cannot be detected without an independent exchange calendar.

Returns are r_t=100 log(P_t/P_(t−1)). Variances and variance RMSE use squared percentage points (%²); annualization by sqrt(252) is confined to descriptive volatility figures. Yahoo adjustments account for provider-defined distributions and splits, yielding total-return-like historical prices rather than executable investor returns. Historical revisions, taxes, fees and exact reinvestment are outside scope. Raw bytes, extraction metadata, options and SHA-256 hashes are retained privately. Public download access does not grant redistribution rights.

SPY proxies US large-cap equity exposure and EEM diversified emerging-market exposure. Both trade as USD-listed US-session ETFs; EEM embeds currencies, sectors and nonsynchronous underlying closes. They cannot identify a general developed/emerging-market law. The design compares separately estimated procedures across exposures; it does not transfer parameters learned on one ETF to the other.

## 5. Mathematical methods

For the historical replication r_t=mu+epsilon_t and epsilon_t=sqrt(h_t) z_t, with standard Gaussian z_t. GARCH uses h_t=omega+alpha epsilon_(t−1)²+beta h_(t−1). The variance-form asymmetric model adds gamma I(epsilon_(t−1)<0) epsilon_(t−1)². The mean, intercept and dynamic coefficients are estimated jointly. Parameters satisfy positivity constraints; under symmetric standardized innovations, expected variance persistence is alpha+beta+gamma/2. Strictly less than one is required for the usual finite long-run variance. A large beta by itself is not the complete persistence measure.

Equal-magnitude negative and positive residuals differ in their next-variance contribution by gamma times the squared magnitude. This is a conditional response association, not identification of a causal balance-sheet leverage mechanism. The news-impact chart fixes a shared prior variance. For symmetric GARCH, long-run variance is omega/(1−alpha−beta) when defined, and variance-shock half-life is log(.5)/log(alpha+beta), in observation steps. Boundary behavior and near-integration restrict interpretation.

The ETF extension deliberately imposes zero mean for both GARCH variants. This differs from the paper replication and maintains a common daily variance target under the negligible conditional-mean approximation. With a nonzero conditional mean, squared returns estimate the conditional second moment, not variance alone. EWMA uses decay {config['models']['ewma_lambda']}, initialized from the first {config['models']['initialization']} training returns' sample variance, then updated causally without resetting at evaluation boundaries.

Gaussian estimation can be interpreted as quasi-maximum likelihood under regularity assumptions, but numerical convergence does not prove correct specification. Symmetric innovations, tails, stationary moments and structural stability remain assumptions. Robust covariance and residual diagnostics are reported; they do not automatically fix model misspecification.

## 6. Original-data numerical audit

The audit executes {replication['audit_fits']} fixed combinations: package versus sample-variance backcast, two optimizer tolerances, and automatic versus published-reference starting values, separately for GARCH/GJR. The main replication specification is fixed to the package backcast and tight tolerance. Its higher-likelihood deterministic start is selected within that same likelihood specification, never by closeness to the printed coefficients. All attempts and warnings are retained. Reference starting values are starting points, not substituted estimates. Audit failures: {replication['audit_failures']}.

The independent filter reproduces the package conditional variances and Gaussian objective. An analytic per-observation score and an independently differenced Hessian reconstruct the sandwich covariance. The comparison below quantifies agreement with the package; this checks the modern calculation rather than assuming the historical implementation used identical conventions.

{table(covariance)}

A BIC grid over p=1,…,5 and q=1,2 uses a common author return sample. Successful grid fits: {replication['bic_grid_successes']}/10; failed fits: {replication['bic_grid_failures']}. The computed best BIC order is ({replication['best_bic_p']},{replication['best_bic_q']}); the reference order is not forced to win. Full results and optimizer warnings are in the replication directory.

{table(comparison[['table','section','key','published_value','reproduced','matches_printed_precision']])}

There are {replication['printed_values_matched']} matches at printed precision among {replication['printed_values_compared']} reference quantities. Mean, skewness and Pearson kurtosis reproduce their printed values; variance and several fitted quantities differ. In the modern GJR fit, the negative-to-positive point response ratio is {ratio:.3f}, while the robust normal-approximation gamma p-value is {gjr['gamma_robust_normal_p']:.4f}. This point asymmetry must not be confused with reproducing the paper's reported uncertainty. The exact parameter/significance replication remains partial. Backcast changes and starting values do not resolve all differences; original presample/software details were not recovered. No data were trimmed or altered to chase the table. The discrepancy is an observed result and a limit on replication, not an invented correction or an allegation about the authors.

![Original-data fitted news-impact curves](../results/figures/04_news_impact.png)

## 7. Forecasting design and information timing

Training runs through {config['splits']['train_end']}; validation covers {config['splits']['validation_start']} through {config['splits']['validation_end']}; retrospective final scoring covers {config['splits']['test_start']} through {config['splits']['test_end']}. No hyperparameter grid is selected using final losses. A freeze artifact records settings, source and data hashes after validation and before scoring the new GJR comparison. It is a local integrity aid, not externally verifiable preregistration, and cannot erase prior exposure to historical outcomes.

At target t, only returns through t−1 are used. Both estimated models refit every {config['models']['refit_every']} target sessions on expanding observations. Between fits, parameters stay fixed while conditional variance updates daily with the latest observed return and its sign. At a refit, the independent one-step recursion is checked against the package forecast. Target dates, information-end dates, fit dates, parameters, diagnostics and convergence are saved. Target and future perturbation tests include refit boundaries.

## 8. Out-of-sample forecast accuracy

QLIKE(h,y)=log(h)+y/h is calculated on every date, with y=r² and strictly positive h. Lower loss is better; outcome-only constants are omitted, allowing zero realized returns. Under a shared change of return units the log-scale constant cancels from paired model differences. RMSE=sqrt(mean((h−y)²)) is in %² and gives extreme noisy proxies large weight. Absolute QLIKE levels across ETF return distributions do not directly measure universal forecasting difficulty.

{table(outputs['expanding']['performance'])}

![Retrospective final forecast performance](../results/figures/08_model_performance.png)

## 9. Primary hypothesis and uncertainty

For ETF m, d_(m,t)=QLIKE_(GJR,m,t)−QLIKE_(GARCH,m,t). The primary estimand is Delta=E[d_(EEM,t)−d_(SPY,t)]. The two-sided null is Delta=0. Negative d favors GJR within an ETF; negative Delta means its relative loss differential is more favorable for EEM. Neither sign requires GJR to win on both exposures.

The estimated contrast is **{p.estimate:.6f}**, {p.confidence:.0%} basic CI **[{p.ci_low:.6f}, {p.ci_high:.6f}]**, centered equal-tail bootstrap p=**{p.p_value:.4f}**, n={int(p.n)}. {conclusion}

Paired circular moving blocks use the same sampled dates for SPY/EEM, preserve within-block order, concatenate ceil(n/l) blocks and truncate to n. Main length is {length}; supporting lengths are also fixed before new scoring. There are {config['bootstrap']['replications']:,} draws with seed {config['bootstrap']['seed']}. If q_a is a bootstrap-mean quantile, the basic interval is [2 Delta_hat−q_(1−a/2), 2 Delta_hat−q_(a/2)]. Null evidence uses centered replicate means, a doubled smaller tail and a plus-one finite-simulation adjustment. Approximate p-values and interval decisions can differ slightly near thresholds through Monte Carlo resolution and interpolation; the stated primary decision is interval zero exclusion.

{table(contrast_table)}

Within-ETF p-values are supporting evidence, with Holm adjustments for the two-market supporting family recorded separately. The single primary cross-market hypothesis is not selected from those results. Alternative blocks are not independent discoveries or a menu from which to pick significance. Basic confidence intervals describe repeated-sample uncertainty under maintained assumptions; inclusion of zero is not proof of equality or adequate power for equivalence. This bootstrap concerns the realized forecast-loss process conditional on the chosen procedures and does not refit models inside every resample.

## 10. One estimation-window robustness check

The robustness specification changes only GARCH/GJR parameter memory to the most recent {config['models']['rolling_window']:,} prior matched sessions. Models, target dates, zero-mean convention, likelihood, refit schedule, loss, seed and block lengths remain fixed. EWMA follows the same unchanged path. The rolling contrast is {robust.estimate:.6f}, interval [{robust.ci_low:.6f}, {robust.ci_high:.6f}], p={robust.p_value:.4f}. Its interval zero-exclusion conclusion {'agrees with' if bool(robust.reject_zero_by_ci)==bool(p.reject_zero_by_ci) else 'differs from'} the primary specification. This is a sensitivity check on the same outcomes, not independent replication or an optimized window search.

![Paired effects under both fixed specifications](../results/figures/09_paired_inference.png)

## 11. Limitations and interpretation

The historical numerical replication is partial despite a complete bounded audit. The source file's original presample and software conventions are not fully specified, and robust standard-error differences materially affect the asymmetry inference. The independent covariance check supports the modern computation but does not explain every historical discrepancy. Only selected source tables are targeted.

The extension uses two ETF proxies and one historical evaluation period already examined in a predecessor project. It cannot support a causal claim about market development or unqualified universal generalization. USD exposure, sectors, fund construction and nonsynchronous underlying trading are confounded. Adjusted data can be revised, simultaneous missing sessions can escape matching checks, and daily squared returns are noisy proxies under an approximate zero mean.

Gaussian symmetric standardized innovations and a fixed 21-target schedule are restrictive. Expanding windows may adapt slowly; fixed windows can increase parameter uncertainty. Near-unit persistence and structural changes can challenge bootstrap stability and effective sample size. Circular blocks introduce artificial joins and do not preserve every long-range dependency. The bootstrap does not encompass all specification search, data revisions or numerical-convention uncertainty. A significant fitted coefficient does not guarantee a useful forecast, and a favorable average loss does not establish trading value.

## 12. Conclusion

{conclusion} The final evidence is the combination of an explicitly qualified replication audit and a frozen retrospective forecasting comparison. Reproduced quantities, unresolved source differences, forecasts and uncertainty are generated from actual data. Further independent replication or a truly prospective holdout would be needed to strengthen generality. No additional model search was performed to obtain a preferred p-value.

## References and attribution

[Engle & Patton (2001), What good is a volatility model?](https://doi.org/10.1088/1469-7688/1/2/305). [Original author data](https://public.econ.duke.edu/~ap172/dowjones.txt).

[Bollerslev (1986), Generalized autoregressive conditional heteroskedasticity](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf).

[Hansen & Lunde (2005), A forecast comparison of volatility models](https://doi.org/10.1002/jae.800).

[Patton (2011), Volatility forecast comparison using imperfect volatility proxies](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf).

[Künsch (1989), The jackknife and the bootstrap for general stationary observations](https://doi.org/10.1214/aos/1176347265).

[Lamoureux & Lastrapes (1990), Persistence in variance, structural change, and the GARCH model](https://doi.org/10.1080/07350015.1990.10509794).

[arch model specification](https://arch.readthedocs.io/en/latest/univariate/generated/arch.univariate.GARCH.html). Broader survey coverage and access limits are in the literature matrix and review. Initial implementation, execution and documentation received coding-agent assistance. Applicant review, modification and independent understanding must be recorded honestly in the contribution document.
"""
    (out/"research_report.md").write_text(text, encoding="utf-8")
    (out/"research_report.html").write_text(render_html(text), encoding="utf-8")
    findings = f"""# Verified findings

This is a retrospective exploratory comparison, not a pristine confirmatory test.

Primary GJR-minus-GARCH cross-market QLIKE contrast: **{p.estimate:.6f}**, 95% CI **[{p.ci_low:.6f}, {p.ci_high:.6f}]**, p=**{p.p_value:.4f}**, n={int(p.n)} dates per ETF. {conclusion}

Rolling-window contrast: **{robust.estimate:.6f}**, 95% CI **[{robust.ci_low:.6f}, {robust.ci_high:.6f}]**, p=**{robust.p_value:.4f}**.

The original-paper audit matched {replication['printed_values_matched']}/{replication['printed_values_compared']} reference quantities at printed precision. An independent filter and robust covariance agree with the modern package, but exact published parameters and significance were not fully reproduced. This limitation is retained explicitly.

See [the report](../report/research_report.html), replication tables and bootstrap sensitivity CSVs. Negative within-market loss differences favor GJR; a negative cross-market contrast means a more favorable GJR differential for EEM. No equivalence or causal market-development claim follows.
"""
    (root/"results/FINDINGS.md").write_text(findings, encoding="utf-8")
