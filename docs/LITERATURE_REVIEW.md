# Literature review and final paper selection

Review date: 19 November 2026. The [matrix](literature_matrix.csv) records six surveys and thirteen original papers, with actual inspection levels and data-access status. The [search log](literature_search_log.json) records scope, queries and retrieval limitations. This is a bounded scoping review, not an exhaustive census or a claimed PRISMA database search. Surveys' underlying study counts are not counts of papers individually read here.

## Survey map

| Source | Coverage inspected | Project implication |
| --- | --- | --- |
| [Bollerslev, Chou & Kroner (1992)](https://doi.org/10.1016/0304-4076(92)90064-X) | Publisher abstract and author bibliography | Establishes ARCH-family attribution; not a current forecasting leaderboard |
| [Poon & Granger (2003)](https://doi.org/10.1257/jel.41.2.478) | Selected published methodology/conclusion sections | Its 93-study review foregrounds target measurement, heterogeneous designs and forecast evaluation |
| [Andersen et al. (2006)](https://public.econ.duke.edu/~boller/Published_Papers/abcd_hand_06.pdf) | Selected model/evaluation sections | Distinguish conditional variance, realized measures, stochastic volatility and correlation tasks |
| [Gunnarsson et al. (2024)](https://doi.org/10.1016/j.irfa.2024.103221) | Publisher abstract; complete PDF unverified | Modern ML/explainability context; no detailed study-quality claims beyond inspected material |
| [Leushuis & Petkov (2026)](https://doi.org/10.1186/s40854-025-00809-5) | Scope, taxonomy and conclusions | Realized-volatility survey, 32 model types across 41 selected articles; its scope excludes latent-volatility GARCH studies |
| [Kassenova et al. (2026)](https://doi.org/10.3390/jrfm19090740) | Search methods, synthesis and limitations | 210-study map; performance depends on targets/information/design, and bibliometric prominence is not predictive superiority |

The design inference is to prioritize a verifiable target, shared information set and transparent uncertainty over a large model collection. Heterogeneous papers do not provide a controlled universal ranking. Better data/proxies, additional predictors, fitting windows and horizons can account for apparent gains attributed to architectures.

## Original-paper screening

[Engle (1982)](https://doi.org/10.2307/1912773) and [Bollerslev (1986)](https://public.econ.duke.edu/~boller/Published_Papers/joe_86.pdf) establish attribution; the former received bibliographic verification, not a new full reading. [Engle & Ng (1993; working paper 1991)](https://www.nber.org/papers/w3681) supports the distinction between sign response and generic parameter differences; original Japanese data were not verified.

[Lamoureux & Lastrapes (1990)](https://doi.org/10.1080/07350015.1990.10509794), screened from its publisher abstract, motivates caution about unmodeled structural shifts and persistence. The scanned [Andersen & Bollerslev (1998)](https://public.econ.duke.edu/~boller/Published_Papers/ier_98.pdf) was located but not independently read in full; it is a measurement reference rather than a claimed replication here.

[Hansen & Lunde (2005)](https://doi.org/10.1002/jae.800), whose relevant full-text sections were inspected, compares 330 volatility models and finds different results for currencies and IBM. Its original archive returned access errors in this review. Later documentation describes a bundled forecast matrix, but reproducing evaluation from saved forecasts is not re-estimating every model. It remains a methodological reference rather than the selected full empirical exercise.

[Patton (2011)](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf) provides the inspected theory/application foundation for comparisons with imperfect volatility proxies. Its IBM example uses rolling-window and RiskMetrics forecasts. Author-listed MATLAB code was identified, but original historical TAQ access was not verified. [Liu, Patton & Sheppard (2015)](https://public.econ.duke.edu/~ap172/Liu_Patton_Sheppard_JoE_2015.pdf) further motivates attention to realized-measure quality; its extensive intraday panel is outside the scope of this daily public-data study.

[Corsi (2009)](https://doi.org/10.1093/jjfinec/nbp001) was screened from the publisher abstract; original inputs were unverified. HAR is a credible alternative after an original-data gate, not an exact-replication claim based on substituted modern data. [Branco, Rubesam & Zevallos (2024)](https://doi.org/10.1016/j.jempfin.2024.101524), screened from publisher material, offers a counterpoint to universal nonlinear-ML superiority. A complete original package was not verified.

[Chassot & Audrino (2025)](https://doi.org/10.1016/j.ijforecast.2025.06.003) informed the importance of estimation-window choices. Its [author repository](https://github.com/JLDC/HARd-to-Beat) supplies Python code but explicitly requires authorized proprietary WRDS TAQ data. Public code alone does not pass this project's free-input constraint. The exact 1,260-session check here is an independently fixed design choice, not a claim of an optimal window established by that paper.

The user's linked [Gupta et al. (2024)](https://doi.org/10.5109/7326932) was inspected through methods/results and original tables. Exact instruments and the reported cross-market inference were insufficiently clear for it to be the main template. Its fitted coefficient comparison also addresses a different object from paired out-of-sample forecast loss. This is a methodological assessment, not an allegation about author conduct.

## Selected foundation and observed outcome

The entire nine-page published [Engle–Patton (2001)](https://doi.org/10.1088/1469-7688/1/2/305) was read, selected tables rendered, and its original author file downloaded. Accessible inputs, identifiable equations and a small empirical core made it the most practical choice. The project targets Tables 1/2/4 rather than promising every paper output.

The completed implementation goes beyond the initial feasibility check: sixteen numerical-convention fits, ten BIC orders, an independent variance filter, analytic scores and a sandwich covariance comparison were executed. The outcome remains partial exact numerical replication. The report and [replication notes](REPLICATION_NOTES.md) retain unmatched printed estimates and uncertainty; numerical agreement with the modern package does not identify every historical discrepancy's cause.

The original contribution is computational and empirical: a documented source audit, a frozen retrospective GJR-versus-GARCH forecast-loss contrast across two ETF exposures, and one estimation-memory check. These are not new mathematical methods or a claim of first-in-literature novelty. The earlier SPY/EEM studies remain archived. They cannot retroactively create a pristine holdout for a redesigned historical question.

The completed report combines effect sizes, intervals, fixed sensitivities and substantive limits. A null result or a transparent partial replication remains a legitimate research outcome. More models or date searches are not added merely because a p-value is disappointing.
