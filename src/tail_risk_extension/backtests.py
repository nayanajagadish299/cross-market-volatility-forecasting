"""Coverage and first-order hit-independence diagnostics with explicit boundaries."""
import numpy as np
from scipy.special import xlogy
from scipy.stats import chi2, binomtest


def bernoulli_ll(zeros, ones, p):
    return float(xlogy(ones,p)+xlogy(zeros,1-p))


def coverage(hits, alpha):
    a = np.asarray(hits)
    if a.ndim != 1 or len(a) == 0 or not np.isin(a,[0,1]).all() or not 0 < alpha < 1:
        raise ValueError("Invalid hit sequence")
    a = a.astype(int)
    n, k = len(a), int(a.sum())
    uc = max(0.,2*(bernoulli_ll(n-k,k,k/n)-bernoulli_ll(n-k,k,alpha)))
    counts = np.bincount(2*a[:-1]+a[1:],minlength=4)
    n00,n01,n10,n11 = map(int,counts)
    ind = ind_p = cc = cc_p = None
    reason = "defined; asymptotic references can be unreliable with sparse hits"
    if n < 3 or n00+n01 == 0 or n10+n11 == 0:
        reason = "undefined independence/conditional coverage: insufficient transitions from both states"
    else:
        p = (n01+n11)/(n-1)
        alt = bernoulli_ll(n00,n01,n01/(n00+n01))+bernoulli_ll(n10,n11,n11/(n10+n11))
        null = bernoulli_ll(n00+n10,n01+n11,p)
        ind = max(0.,2*(alt-null))
        ind_p = float(chi2.sf(ind,1))
        cc = uc+ind
        cc_p = float(chi2.sf(cc,2))
    return {"n":n,"actual":k,"expected":n*alpha,"exception_rate":k/n,
            "kupiec_lr":uc,"kupiec_p":float(chi2.sf(uc,1)),
            "exact_binomial_p_iid":float(binomtest(k,n,alpha).pvalue),
            "independence_lr":ind,"independence_p":ind_p,"conditional_coverage_lr":cc,
            "conditional_coverage_p":cc_p,"n00":n00,"n01":n01,"n10":n10,"n11":n11,
            "diagnostic_status":reason,"sparse_exceptions":bool(k<10 or n-k<10)}
