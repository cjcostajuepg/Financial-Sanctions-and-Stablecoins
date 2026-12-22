"""Bridge sampling step 2: iterative Meng-Wong estimator of log integrals of the kernel."""
import numpy as np
import pandas as pd
from scipy.stats import multivariate_normal
from scipy.special import logsumexp

B = "/home/claude/bridge/"


def bridge(lq1, lg1, lq2, lg2, iters=1000):
    n1, n2 = len(lq1), len(lq2)
    s1, s2 = n1 / (n1 + n2), n2 / (n1 + n2)
    l1, l2 = lq1 - lg1, lq2 - lg2
    c = np.median(l1)
    l1, l2 = l1 - c, l2 - c
    logr = 0.0
    for _ in range(iters):
        num = logsumexp(l2 - np.logaddexp(np.log(s1) + l2, np.log(s2) + logr)) - np.log(n2)
        den = logsumexp(-np.logaddexp(np.log(s1) + l1, np.log(s2) + logr)) - np.log(n1)
        new = num - den
        if abs(new - logr) < 1e-10:
            logr = new
            break
        logr = new
    return logr + c



import numpy as np
class Gauss:
    """normal log density through the Cholesky factor (scipy's eigenvalue cutoff treats
    the small but positive variances of some parameters as zero)"""
    def __init__(self, mu, S):
        self.mu = mu; self.L = np.linalg.cholesky(S); self.c = -np.log(np.diag(self.L)).sum() - 0.5*len(mu)*np.log(2*np.pi)
    def logpdf(self, x):
        z = np.linalg.solve(self.L, (x - self.mu).T); return self.c - 0.5*(z**2).sum(0)
T = {"m3": "/home/claude/alt_m3/amh_m3b.mat", "m4": "/home/claude/alt_m4/amh_m4b.mat", "m3a": "/home/claude/alt_m3/amh_m3.mat", "m4a": "/home/claude/alt_m4/amh_m4.mat"}
