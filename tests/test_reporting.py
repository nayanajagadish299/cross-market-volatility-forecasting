"""Report integration on temporary, explicitly synthetic unit-test inputs only."""
import numpy as np
import pandas as pd

from volatility_research.forecasting import forecast
from volatility_research.evaluation import evaluate
from volatility_research.inference import suite
from volatility_research.reporting import write_report
from volatility_research.visualization import replication_figures, extension_figures


def test_generated_report_and_nine_figures(tmp_path, returns, settings):
    f, _ = forecast(returns, returns.index[220], returns.index[249], settings)
    losses, performance, paired = evaluate(f)
    b = {"primary_block":5,"block_lengths":[5,3],"replications":199,"confidence":.95,"seed":7}
    inference = suite(paired,b)
    config = {"models":settings,"bootstrap":b,"splits":{
        "train_end":"2010-09-30","validation_start":"2010-10-01","validation_end":"2010-10-31",
        "test_start":str(returns.index[220].date()),"test_end":str(returns.index[249].date())}}
    fits = {}
    for name,gamma in (("GARCH",0.),("GJR_variance_form",.1)):
        fits[name] = {"parameters":{"mu":.05,"omega":.1,"alpha[1]":.1,"beta[1]":.8,"gamma[1]":gamma},
            "max_relative_se_difference":.001,"hessian_condition_number":100.,
            "persistence":.9+gamma/2,"gamma_robust_normal_p":.2}
    replication = {"fits":fits,"audit_fits":16,"audit_failures":0,"bic_grid_successes":10,
                   "bic_grid_failures":0,"best_bic_p":1,"best_bic_q":1,
                   "printed_values_matched":0,"printed_values_compared":1}
    folder = tmp_path/"results/replication"
    folder.mkdir(parents=True)
    pd.DataFrame([{"table":1,"section":"moments","key":"mean","published_value":.055,
                   "reproduced":returns.SPY.mean(),"matches_printed_precision":False}]).to_csv(folder/"published_comparison.csv",index=False)
    prices = 100*np.exp(returns.cumsum()/100)
    data = {"author_price_rows":len(returns)+1,"author_return_rows":len(returns),"author_zero_returns":0,
            "first":str(prices.index[0].date()),"last":str(prices.index[-1].date()),
            "price_rows":len(prices),"return_rows":len(returns),"source_label":"SYNTHETIC UNIT TEST ONLY"}
    outputs = {spec:{"inference":inference,"performance":performance} for spec in ("expanding","rolling")}
    paths = pd.DataFrame({"GARCH_variance":np.ones(len(returns)),"GJR_variance":np.ones(len(returns))},index=returns.index)
    figures = tmp_path/"results/figures"
    replication_figures(returns[["SPY"]],paths,replication,figures,note="SYNTHETIC UNIT TEST ONLY")
    extension_figures(prices,returns,losses,performance,{s:inference for s in outputs},config,figures,"SYNTHETIC UNIT TEST ONLY")
    write_report(tmp_path,config,replication,outputs,data)
    assert len(list(figures.glob("*.png"))) == 9
    report = (tmp_path/"report/research_report.md").read_text(encoding="utf-8")
    html = (tmp_path/"report/research_report.html").read_text(encoding="utf-8")
    assert "{{" not in report and "partial" in report
    assert '<!doctype html>' in html and '<table>' in html and '<img src="../results/figures/' in html
