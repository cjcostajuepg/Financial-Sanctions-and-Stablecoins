// =====================================================================
// Cryptocurrencies and economic sanctions - stochastic version
// Impulse responses with and without the crypto rails (Section 5).
// Run: dynare crypto_sanctions
// =====================================================================
@#define PF = 0
@#include "crypto_sanctions_core.inc"

initval;
    C = Css; N = Nss; w = wss; Y = Yss; M = Mss; mc = mcss; Pi = 1; R = 1/bet;
    q = qss; X = Xss; b = bbar; Psi = 1; EXR = EXRss;
    taub = taubss; tauc = taucss; om = omss; taubar = taubarss;
    taubx = taubxss; taucx = taucxss; omx = omxss; taubarx = taubarxss;
    p = psi0; Qc = Qcbar; Qx = Qxbar;
    gdp = Css;
    s = sbar; enf = enfbar; ze = log(enfbar/(1-enfbar)); leg = legbar; vol = volbar;
    a = 0; ystar = 0; po = 0;
    dep = 1; cc = ccbar; xh = 0; hc = hh_on*hbar; H = 0; V = Qcbar + Qxbar + thv*hh_on*hbar;
end;

shocks;
    var es;  stderr 0.10;   // sanction intensity
    var ee;  stderr 0.42;   // enforcement, logits (0.02 in probability at enfbar)
    var el;  stderr 0.50;   // legal environment
    var ev;  stderr 0.30;   // volatility of the settlement asset
    var ea;  stderr 0.01;
    var ey;  stderr 0.02;
    var ep;  stderr 0.10;
    var em;  stderr 0.0025;
    var erp; stderr 0.005;
    var ecc; stderr 0.50;   // capital controls
    var eh;  stderr 0.20;   // household crypto demand
end;

steady;
check;
model_diagnostics;

// Both crypto rails
stoch_simul(order=1, irf=20, nograph, noprint) C Y gdp M q Pi R p Qc Qx om omx taubar b s enf leg vol H hc V cc;
irf_crypto = oo_.irfs;  ss_crypto = oo_.steady_state;

// Import rail only
set_param_value('crypto_x_on', 0);
steady;
stoch_simul(order=1, irf=20, nograph, noprint) C Y gdp M q Pi R p Qc Qx om omx taubar b s enf leg vol H hc V cc;
irf_importonly = oo_.irfs;  ss_importonly = oo_.steady_state;

// No crypto
set_param_value('crypto_on', 0);
steady;
stoch_simul(order=1, irf=20, nograph, noprint) C Y gdp M q Pi R p Qc Qx om omx taubar b s enf leg vol H hc V cc;
irf_nocrypto = oo_.irfs;  ss_nocrypto = oo_.steady_state;

endo_names = M_.endo_names;
save('crypto_sanctions_irfs.mat', 'irf_crypto', 'irf_importonly', 'irf_nocrypto', ...
     'ss_crypto', 'ss_importonly', 'ss_nocrypto', 'endo_names');
