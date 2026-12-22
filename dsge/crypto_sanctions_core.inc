// =====================================================================
// Cryptocurrencies and economic sanctions - model core (Dynare 6.x)
// Costa-Junior, Garcia-Cintado and Tercero-Lucas
//
// Included by crypto_sanctions.mod (stochastic, PF = 0) and by
// crypto_sanctions_pf.mod (non-linear perfect foresight, PF = 1).
// Small open economy New-Keynesian model, commodity exporter, imported
// input, with two-sided crypto settlement: importers buy the settlement
// asset, exporters receive it and sell it, households hold it as a hedge
// and to get around capital controls, and the domestic crypto premium
// clears the net flow of commercial and financial demand.
// =====================================================================

@#ifndef EST
@#define EST = 0
@#endif

var
    C N w Y M mc Pi R q X b Psi
    taub tauc om taubar       // import side: banking cost, crypto cost, crypto share, effective cost
    taubx taucx omx taubarx   // export side: same objects
    p                         // domestic crypto premium
    Qc                        // crypto volume bought by importers
    Qx                        // crypto volume received by exporters
    EXR                       // gross export earnings (foreign goods)
    gdp                       // value added
    s enf leg vol             // sanctions, enforcement, legal environment, volatility
    ze                        // enforcement in logits: enf = 1/(1+exp(-ze))
    a ystar po
    dep                       // nominal depreciation (foreign inflation is zero)
    cc                        // capital-control index (mandatory FX sales)
    xh hc H                   // household crypto holdings: log deviation, level, net purchases
    V                         // total crypto trading volume
    taua oma taubxa omxa      // conventional alternative rail (non-Western currencies and banks): cost and share, imports and exports
    A                         // stock of adaptation that lowers the cost of the alternative rail
@#if EST
    dgdp_obs dM_obs dq_obs infl_obs rate_obs prem_obs share_obs s_obs dpo_obs dlshare_obs
    dlvol_obs cc_obs alt_obs altx_obs
@#endif
;

@#if PF
varexo sexo enfexo legexo volexo ccexo ea ey ep em erp eh Aexo;
@#else
varexo es ee el ev ecc ea ey ep em erp eh eA;
@#endif
@#if EST
varexo me_s me_share me_dls me_v me_alt me_altx;   // measurement errors: sanctions, crypto share, volume
@#endif

parameters
    bet sig phin alf epsp phip eta phipi phiy
    zetb zets sref bbar Rstar ds so
    tau0 phis phisx kap kapx delt chi lam psi0 psi1 psi2 psi3
    sbar enfbar legbar volbar
    rhos rhoe rhol rhov rhoa rhoy rhop
    gam1 gam2 rhoh rhoc ccbar hsh vsh
    crypto_on crypto_x_on hh_on alt_on
    omat                       // reparametrization (repar = 2): steady-state share of the alternative in import payments
    a0m a1m a0x a1x             // measurement of the alternative: intercept and slope of the observed log-odds (imports, exports)
    kapa kapxa phia rhoA gamA  // alternative rail: fixed cost (imports; extra for exports), sanction loading, adaptation persistence and response
    repar omt                 // repar = 1: kap set so that the steady-state import share equals omt
    Nss qss mcss taubss taucss omss taubarss taubxss taucxss omxss taubarxss
    Yss Mss EXRss Xss Css wss chin Ystarbar YO pObar Qcbar Qxbar Qscale hbar thv
;

// ---------------- Structural parameters ----------------
bet   = 0.99;   sig  = 2;     phin = 2;    alf  = 0.25;
epsp  = 6;      phip = 60;    eta  = 1.5;  phipi = 1.5;  phiy = 0.125;
zetb  = 0.01;   // debt-elastic risk premium
zets  = 0.001;  // financial sanctions in the risk premium
sref  = 0.8;    // reference sanction level in the risk premium
bbar  = 0;      Rstar = 1/bet;
ds    = 0.2;    // oil discount per unit of sanction intensity
so    = 0.5;    // oil share of export earnings

// ---------------- Payment rails ----------------
tau0  = 0.01;   phis = 0.10;  phisx = 0.10;
kap   = 0.04;   // user fee on the crypto rail
kapx  = 0.08;   // extra cost for exporters (scale, compliance, counterparties)
delt  = 0.5;    chi  = 0.03;  lam  = 40;
psi0  = 0.03;   psi1 = 0.02;  psi2 = 0.6;   psi3 = 0.02;

sbar = 0.8;  enfbar = 0.05;  legbar = 0;  volbar = 1;
rhos = 0.9;  rhoe = 0.9;  rhol = 0.9;  rhov = 0.9;
rhoa = 0.9;  rhoy = 0.9;  rhop = 0.9;

// ---------------- Household (financial) demand for crypto ----------------
gam1 = 5;      // long-run semi-elasticity of holdings to expected quarterly depreciation
gam2 = 0.5;    // long-run effect of capital controls (cc = 1: 80% mandatory FX sales)
rhoh = 0.8;    rhoc = 0.9;   ccbar = 0;
hsh  = 0.25;   // steady-state holdings, in quarters of imports
vsh  = 0.5;    // households' share of crypto trading volume in steady state

crypto_on   = 1;   // importers can settle in crypto
crypto_x_on = 1;   // exporters can settle in crypto
hh_on       = 1;   // households hold the settlement asset
alt_on      = 0;   // conventional alternative rail (M3, M4)
// Alternative rail: cost tau0 + kapa + phia*s - A, with A = rhoA*A(-1) + gamA*s.
// Calibrated so that, among bank payments, the alternative's share is 33% at s = 0.2
// and 85% at s = 0.8 (Bank of Russia currency structure of import payments, 2019-21 and 2025-26).
phia = 0.02; rhoA = 0.85;
kapa = 0.0377; gamA = 0.0033; kapxa = 0; omat = 0.5;
a0m = 0; a1m = 1; a0x = 0; a1x = 1;
repar       = 0;
omt         = 0.2;

// ---------------- Steady-state normalization at the calibration point ----------------
Nss       = 1/3;  qss = 1;  mcss = (epsp-1)/epsp;
taubss    = tau0 + phis*sbar;
taucss    = kap + psi0 + delt*enfbar + chi*volbar;
omss      = 1/(1+exp(-lam*(taubss-taucss)));
taubarss  = -1/lam*log(exp(-lam*taubss)+exp(-lam*taucss));
taubxss   = tau0 + phisx*sbar;
taucxss   = kap + kapx - psi0 + delt*enfbar + chi*volbar;
omxss     = 1/(1+exp(-lam*(taubxss-taucxss)));
taubarxss = -1/lam*log(exp(-lam*taubxss)+exp(-lam*taucxss));
Yss       = Nss*(mcss*alf/(1+taubarss))^(alf/(1-alf));
Mss       = mcss*alf*Yss/(1+taubarss);
EXRss     = (1+taubarss-omss*psi0)*Mss/(1-taubarxss-omxss*psi0);
Xss       = (1-so)*EXRss;
Css       = Yss - Xss;
wss       = mcss*(1-alf)*Yss/Nss;
chin      = wss/(Nss^phin*Css^sig);
Ystarbar  = Xss;
pObar     = 1;
YO        = so*EXRss/((1-ds*sbar)*pObar);
Qcbar     = omss*Mss;
Qxbar     = omxss*EXRss;
Qscale    = Qcbar;   // scale of the net-flow term in the premium
hbar      = hsh*Mss;
thv       = vsh/(1-vsh)*(Qcbar+Qxbar)/hbar;   // turnover of holdings

model;
    [name='Euler, domestic bond']
    C^(-sig) = bet*R*C(+1)^(-sig)/Pi(+1);
    [name='Euler, foreign bond (UIP)']
    C^(-sig) = bet*Rstar*Psi*C(+1)^(-sig)*q(+1)/q;
    [name='Labor supply']
    w = chin*N^phin*C^sig;
    [name='Risk premium with financial sanctions']
    Psi = exp(-zetb*(b-bbar) + zets*(s-sref) + erp);

    [name='Production']
    Y = exp(a)*N^(1-alf)*M^alf;
    [name='Labor demand']
    w = mc*(1-alf)*Y/N;
    [name='Imported-input demand']
    (1+taubar)*q = mc*alf*Y/M;
    [name='Rotemberg Phillips curve']
    (Pi-1)*Pi = bet*(C(+1)/C)^(-sig)*(Pi(+1)-1)*Pi(+1)*Y(+1)/Y + (epsp/phip)*(mc-(epsp-1)/epsp);

    [name='Non-oil exports']
    X = q^eta*Ystarbar*exp(ystar);
    [name='Gross export earnings']
    EXR = X/q + (1-ds*s)*pObar*exp(po)*YO;
    // Rotemberg price-adjustment costs use up final goods (zero at Pi = 1).
    [name='Goods market']
    Y = C + X + (phip/2)*(Pi-1)^2*Y;
    // The crypto premium is a transfer between residents (importers pay it to
    // domestic sellers of the settlement asset, exporters receive it), so it is
    // removed from the resource costs in the balance of payments and value added.
    [name='Balance of payments']
    // Household purchases of crypto are a capital outflow: intermediaries buy the
    // settlement asset abroad. Holdings sit outside the banking system, so they
    // do not enter the debt-elastic risk premium.
    b = Rstar*Psi(-1)*b(-1) + (1-taubarx-omx*p)*EXR - (1+taubar-om*p)*M - H;

    [name='Taylor rule']
    R = (1/bet)*Pi^phipi*(Y/steady_state(Y))^phiy*exp(em);

    // Import side
    [name='Banking rail, imports']
    taub = tau0 + phis*s;
    [name='Crypto rail, imports']
    tauc = kap + p + delt*enf + chi*vol;
    [name='Crypto share, imports']
    om = crypto_on*exp(-lam*(tauc-taub))/(1 + crypto_on*exp(-lam*(tauc-taub)) + alt_on*exp(-lam*(taua-taub)));
    [name='Effective cost, imports']
    taubar = taub - 1/lam*log(1 + crypto_on*exp(-lam*(tauc-taub)) + alt_on*exp(-lam*(taua-taub)));
    [name='Alternative rail, imports']
    taua = tau0 + kapa + phia*s - A;
    [name='Alternative share, imports']
    oma = alt_on*exp(-lam*(taua-taub))/(1 + crypto_on*exp(-lam*(tauc-taub)) + alt_on*exp(-lam*(taua-taub)));
    [name='Crypto bought by importers']
    Qc = om*M;

    // Export side: exporters sell the settlement asset, so the premium is a gain
    [name='Banking rail, exports']
    taubx = tau0 + phisx*s;
    [name='Crypto rail, exports']
    taucx = kap + kapx - p + delt*enf + chi*vol;
    [name='Crypto share, exports']
    omx = crypto_x_on*exp(-lam*(taucx-taubx))/(1 + crypto_x_on*exp(-lam*(taucx-taubx)) + alt_on*exp(-lam*(taubxa-taubx)));
    [name='Effective cost, exports']
    taubarx = taubx - 1/lam*log(1 + crypto_x_on*exp(-lam*(taucx-taubx)) + alt_on*exp(-lam*(taubxa-taubx)));
    [name='Alternative rail, exports']
    taubxa = tau0 + kapa + kapxa + phia*s - A;
    [name='Alternative share, exports']
    omxa = alt_on*exp(-lam*(taubxa-taubx))/(1 + crypto_x_on*exp(-lam*(taucx-taubx)) + alt_on*exp(-lam*(taubxa-taubx)));
    [name='Crypto received by exporters']
    Qx = omx*EXR;

    [name='Crypto premium clears the net flow']
    p = psi0 + psi1*((Qc+H-Qx)-(Qcbar-Qxbar))/Qscale + psi2*(enf-enfbar) - psi3*(leg-legbar);

    // Financial demand: households hold the settlement asset to hedge expected
    // depreciation and to get around capital controls (reduced form).
    [name='Nominal depreciation']
    dep = q*Pi/q(-1);
    [name='Household crypto holdings']
    // partial adjustment towards a target set by expected depreciation and controls
    xh = rhoh*xh(-1) + (1-rhoh)*(gam1*log(dep(+1)) + gam2*(cc-ccbar)) + eh;
    hc = hh_on*hbar*exp(xh);
    [name='Household net purchases']
    H = hc - hc(-1);
    [name='Crypto trading volume']
    V = Qc + Qx + thv*hc;

    [name='Value added']
    gdp = Y - (taubarx+omx*p)*X + q*((1-taubarx-omx*p)*(1-ds*s)*pObar*exp(po)*YO - (1+taubar-om*p)*M);

@#if PF
    s   = (1-rhos)*sexo   + rhos*s(-1);
    // enforcement is a probability: an AR(1) in logits
    ze  = (1-rhoe)*log(enfexo/(1-enfexo)) + rhoe*ze(-1);
    enf = 1/(1+exp(-ze));
    leg = (1-rhol)*legexo + rhol*leg(-1);
    vol = (1-rhov)*volexo + rhov*vol(-1);
    // capital controls are seen as temporary: each change is an innovation that
    // agents expect to decay at rate rhoc (built in counterfactuals.m)
    cc  = rhoc*cc(-1) + ccexo;
    A   = rhoA*A(-1) + gamA*s + Aexo;
@#else
    s   = (1-rhos)*sbar   + rhos*s(-1)   + es;
    // enforcement is a probability: an AR(1) in logits
    ze  = (1-rhoe)*log(enfbar/(1-enfbar)) + rhoe*ze(-1) + ee;
    enf = 1/(1+exp(-ze));
    leg = (1-rhol)*legbar + rhol*leg(-1) + el;
    vol = (1-rhov)*volbar + rhov*vol(-1) + ev;
    cc  = (1-rhoc)*ccbar  + rhoc*cc(-1)  + ecc;
    A   = rhoA*A(-1) + gamA*s + eA;
@#endif
    a     = rhoa*a(-1)     + ea;
    ystar = rhoy*ystar(-1) + ey;
    po    = rhop*po(-1)    + ep;

@#if EST
    // Measurement equations (quarterly, percent)
    dgdp_obs  = 100*log(gdp/gdp(-1));
    dM_obs    = 100*log(M/M(-1));
    dq_obs    = 100*log(q/q(-1));
    infl_obs  = 100*(Pi-1);
    rate_obs  = 100*(R-1);
    prem_obs  = 100*p;
    share_obs = 100*om + me_share;
    s_obs     = s + me_s;
    dpo_obs   = 100*(po - po(-1));
    dlshare_obs = 100*crypto_on*(log(om+1-crypto_on) - log(om(-1)+1-crypto_on)) + me_dls;
    dlvol_obs = 100*hh_on*(log(V+1-hh_on) - log(V(-1)+1-hh_on)) + me_v;
    cc_obs    = cc;
    // log-odds (x100) of bank-reported payments outside and inside 'unfriendly' currencies;
    // linear in the cost gap, lambda*(taub - taua), so the logistic share is not linearized
    alt_obs   = a0m + a1m*100*alt_on*log((oma+1-alt_on)/(1-om-oma)) + me_alt;
    altx_obs  = a0x + a1x*100*alt_on*log((omxa+1-alt_on)/(1-omx-omxa)) + me_altx;
@#endif
end;
