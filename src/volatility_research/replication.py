"""Executed targeted replication and bounded numerical-convention audit."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox

from .common import write_json
from .models import fit_raw, independent_covariance, independent_filter, normalized_params


def replicate(author_returns, targets_path, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    values = author_returns.iloc[:, 0].to_numpy(dtype=float)
    moments = {"mean": float(values.mean()), "variance_ddof0": float(values.var(ddof=0)),
        "variance_ddof1": float(values.var(ddof=1)), "skewness_biased": float(stats.skew(values, bias=True)),
        "pearson_kurtosis_biased": float(stats.kurtosis(values, fisher=False, bias=True))}
    pd.DataFrame([moments]).to_csv(output/"moments.csv", index=False)
    conventions, chosen, fits = [], {}, {}
    references = {False: [.0603, .0082, .0399, .9505], True: [.0509, .0184, .0151, .0654, .9282]}
    for asymmetric, name in ((False, "GARCH"), (True, "GJR_variance_form")):
        eligible = []
        for initial_name, backcast in (("package_backcast", None), ("sample_variance", moments["variance_ddof1"])):
            for tolerance in (1e-6, 1e-10):
                for start_name, start in (("automatic", None), ("published_reference_start", references[asymmetric])):
                    row = {"model": name, "initialization": initial_name, "tolerance": tolerance, "start": start_name}
                    try:
                        result, messages = fit_raw(values, asymmetric=asymmetric, mean="Constant", backcast=backcast,
                                                   starting_values=start, tolerance=tolerance)
                        row.update(status="passed", log_likelihood=float(result.loglikelihood),
                                   backcast=float(result.model._backcast), warnings=" | ".join(messages),
                                   **normalized_params(result))
                        if initial_name == "package_backcast" and tolerance == 1e-10:
                            eligible.append((result.loglikelihood, result, messages, start_name))
                    except Exception as exc:
                        row.update(status="failed", error=f"{type(exc).__name__}: {exc}")
                    conventions.append(row)
        if not eligible:
            raise RuntimeError(f"No successful prespecified replication baseline for {name}")
        # Highest likelihood within the same fixed-backcast specification, never closest coefficients.
        _, result, messages, selected_start = max(eligible, key=lambda item: item[0])
        h, losses, scores = independent_filter(result.params.to_numpy(), values, float(result.model._backcast), asymmetric)
        np.testing.assert_allclose(h, np.asarray(result.conditional_volatility)**2, rtol=1e-9, atol=1e-9)
        np.testing.assert_allclose(-losses.sum(), result.loglikelihood, rtol=1e-10)
        independent_se, condition = independent_covariance(result.params.to_numpy(), values,
                                                           float(result.model._backcast), asymmetric)
        package_se = result.std_err.to_numpy()
        covariance_agreement = float(np.max(np.abs(independent_se/package_se-1)))
        if covariance_agreement > .03:
            raise RuntimeError("Independent and package robust standard errors disagree by over 3%")
        z = np.asarray(result.std_resid)
        params = normalized_params(result)
        rho = params["alpha"]+params["beta"]+params["gamma"]/2
        fits[name] = result
        chosen[name] = {"parameters": {str(k): float(v) for k,v in result.params.items()},
                       "robust_standard_errors": {str(k): float(v) for k,v in result.std_err.items()},
                       "independent_standard_errors": dict(zip(result.params.index, independent_se.tolist())),
                       "max_relative_se_difference": covariance_agreement,
                       "hessian_condition_number": condition, "filter_max_absolute_error": float(np.max(abs(h-result.conditional_volatility**2))),
                       "log_likelihood": float(result.loglikelihood), "backcast": float(result.model._backcast),
                       "selected_start": selected_start, "warnings": messages, "persistence": rho,
                       "variance_shock_half_life": float(np.log(.5)/np.log(rho)) if 0 < rho < 1 else None,
                       "long_run_variance": float(params["omega"]/(1-rho)) if rho < 1 else None,
                       "ljung_box_squared_Q20": float(acorr_ljungbox(z*z, lags=[20], return_df=True).lb_stat.iloc[0]),
                       "ljung_box_squared_p20_df0": float(acorr_ljungbox(z*z, lags=[20], return_df=True).lb_pvalue.iloc[0]),
                       "gamma_robust_normal_p": float(2*stats.norm.sf(abs(result.params["gamma[1]"]/result.std_err["gamma[1]"]))) if asymmetric else None}
    pd.DataFrame(conventions).to_csv(output/"convention_audit.csv", index=False)
    targets = pd.read_csv(targets_path)
    observed = []
    for row in targets.itertuples():
        if row.section == "moments":
            observed.append(moments[row.key])
        else:
            name, category = row.section.split(".")
            observed.append(chosen[name][category][row.key])
    targets["reproduced"] = observed
    targets["absolute_difference"] = abs(targets.reproduced-targets.published_value)
    targets["matches_printed_precision"] = [f"{r.reproduced:.{r.decimals}f}" == f"{r.published_value:.{r.decimals}f}" for r in targets.itertuples()]
    targets.to_csv(output/"published_comparison.csv", index=False)
    grid = []
    for p in range(1, 6):
        for q in (1, 2):
            row = {"p": p, "q": q}
            try:
                result, messages = fit_raw(values, mean="Constant", p=p, q=q, tolerance=1e-10)
                row.update(status="passed", bic=float(result.bic), n=int(result.nobs),
                           log_likelihood=float(result.loglikelihood), warnings=" | ".join(messages))
            except Exception as exc:
                row.update(status="failed", error=f"{type(exc).__name__}: {exc}")
            grid.append(row)
    table = pd.DataFrame(grid)
    table.to_csv(output/"bic_grid.csv", index=False)
    successful = table[table.status == "passed"]
    best = successful.sort_values("bic").iloc[0]
    summary = {"status": "audit_completed_partial_numerical_replication", "return_rows": len(values),
               "moments": moments, "fits": chosen, "audit_fits": len(conventions),
               "audit_failures": sum(r["status"] != "passed" for r in conventions),
               "printed_values_matched": int(targets.matches_printed_precision.sum()),
               "printed_values_compared": len(targets),
               "bic_grid_successes": len(successful), "bic_grid_failures": len(table)-len(successful),
               "best_bic_p": int(best.p), "best_bic_q": int(best.q),
               "selection_rule": "tight-tolerance package backcast; highest likelihood of two deterministic starts; no coefficient-distance selection",
               "resolution": "Independent variance filter and sandwich covariance agree with arch. Alternative initialization and starts do not fully recover the printed estimates. Original presample/software details remain unresolved; exact parameter and significance replication is not claimed."}
    write_json(output/"summary.json", summary)
    paths = pd.DataFrame({"GARCH_variance": np.asarray(fits["GARCH"].conditional_volatility)**2,
                          "GJR_variance": np.asarray(fits["GJR_variance_form"].conditional_volatility)**2}, index=author_returns.index)
    paths.to_csv(output/"filtered_variances.csv", float_format="%.15g")
    return summary, paths
