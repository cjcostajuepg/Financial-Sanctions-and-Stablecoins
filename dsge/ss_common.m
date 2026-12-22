function [ys, params, check] = ss_common(ys, exo, M_, options_)
% Closed-form steady state for the estimation version. The normalizing
% parameters (q = 1, N = 1/3 at the calibration point) are recomputed for
% every parameter draw, so the steady state stays consistent with the
% estimated payment-rail parameters.
check = 0;
params = M_.params;
P = @(n) params(strcmp(M_.param_names, n));
bet = P('bet'); sig = P('sig'); phin = P('phin'); alf = P('alf'); epsp = P('epsp');
so = P('so'); ds = P('ds'); bbar = P('bbar');
tau0 = P('tau0'); phis = P('phis'); phisx = P('phisx'); kap = P('kap'); kapx = P('kapx');
delt = P('delt'); chi = P('chi'); lam = P('lam'); psi0 = P('psi0');
sbar = P('sbar'); enfbar = P('enfbar'); legbar = P('legbar'); volbar = P('volbar');
hsh = P('hsh'); vsh = P('vsh'); ccbar = P('ccbar'); hon = P('hh_on');
con = P('crypto_on'); conx = P('crypto_x_on'); aon = P('alt_on');
kapa = P('kapa'); kapxa = P('kapxa'); phia = P('phia'); rhoA = P('rhoA'); gamA = P('gamA');

Nss = 1/3; qss = 1; mcss = (epsp-1)/epsp;
taubss = tau0 + phis*sbar;
taubxss = tau0 + phisx*sbar;
% conventional alternative rail (alt_on = 1): adaptation stock and costs
Ass = gamA*sbar/(1-rhoA);
tauass = tau0 + kapa + phia*sbar - Ass; tauaxss = tauass + kapxa;
ra = aon*exp(-lam*(tauass-taubss)); rax = aon*exp(-lam*(tauaxss-taubxss));
if P('repar') == 2 && aon == 1
  % reparametrization of M3/M4 by steady-state shares of import payments:
  % omat (alternative) and, in M4, omt (crypto); kap and kapa follow, kapx and kapxa stay
  omat = P('omat'); omt = con*P('omt'); omb = 1 - omt - omat;
  kapa = taubss - log(omat/omb)/lam - tau0 - phia*sbar + Ass;
  tauass = tau0 + kapa + phia*sbar - Ass; tauaxss = tauass + kapxa;
  ra = exp(-lam*(tauass-taubss)); rax = exp(-lam*(tauaxss-taubxss));
  if con == 1, kap = taubss - log(omt/omb)/lam - (psi0 + delt*enfbar + chi*volbar); end
end
if P('repar') == 1 && con == 1
  % reparametrization: the user fee follows from the target steady-state share omt
  % (with three rails, crypto/bank odds x solve omt = x/(1+x+ra))
  omt = P('omt'); x = omt*(1+ra)/(1-omt);
  kap = taubss - log(x)/lam - (psi0 + delt*enfbar + chi*volbar);
  if aon == 1
    % exporters: crypto share half the import share, as in the calibration
    omxt = omt/2; xx = omxt*(1+rax)/(1-omxt);
    kapx = taubxss - log(xx)/lam - (-psi0 + delt*enfbar + chi*volbar) - kap;
  end
end
taucss = kap + psi0 + delt*enfbar + chi*volbar;
ec = con*exp(-lam*(taucss-taubss));
omss = ec/(1+ec+ra); omass = ra/(1+ec+ra);
taubarss = taubss - log(1+ec+ra)/lam;
taucxss = kap + kapx - psi0 + delt*enfbar + chi*volbar;
ecx = conx*exp(-lam*(taucxss-taubxss));
omxss = ecx/(1+ecx+rax); omxass = rax/(1+ecx+rax);
taubarxss = taubxss - log(1+ecx+rax)/lam;
Yss = Nss*(mcss*alf/(1+taubarss))^(alf/(1-alf));
Mss = mcss*alf*Yss/(1+taubarss);
EXRss = (1+taubarss-omss*psi0)*Mss/(1-taubarxss-omxss*psi0);
Xss = (1-so)*EXRss;
Css = Yss - Xss;
wss = mcss*(1-alf)*Yss/Nss;
chin = wss/(Nss^phin*Css^sig);
pObar = 1;
YO = so*EXRss/((1-ds*sbar)*pObar);
Qcbar = omss*Mss; Qxbar = omxss*EXRss;
hbar = hsh*Mss;
% scale of the net-flow term in the premium: commercial demand, or household
% holdings in the financial-only model (no commercial use), or 1 without crypto
if con == 1, Qscale = Qcbar; elseif hon == 1, Qscale = hbar; else, Qscale = 1; end
if hon == 0, thv = 0; elseif con + conx == 0, thv = 1; else, thv = vsh/(1-vsh)*(Qcbar+Qxbar)/hbar; end
Vss = Qcbar + Qxbar + thv*hon*hbar;

newp = struct('kap',kap,'kapx',kapx,'kapa',kapa,'Nss',Nss,'qss',qss,'mcss',mcss,'taubss',taubss,'taucss',taucss,'omss',omss, ...
  'taubarss',taubarss,'taubxss',taubxss,'taucxss',taucxss,'omxss',omxss,'taubarxss',taubarxss, ...
  'Yss',Yss,'Mss',Mss,'EXRss',EXRss,'Xss',Xss,'Css',Css,'wss',wss,'chin',chin, ...
  'Ystarbar',Xss,'YO',YO,'pObar',pObar,'Qcbar',Qcbar,'Qxbar',Qxbar,'Qscale',Qscale,'hbar',hbar,'thv',thv);
f = fieldnames(newp);
for i = 1:numel(f), params(strcmp(M_.param_names, f{i})) = newp.(f{i}); end

v = struct('C',Css,'N',Nss,'w',wss,'Y',Yss,'M',Mss,'mc',mcss,'Pi',1,'R',1/bet,'q',qss, ...
  'X',Xss,'b',bbar,'Psi',1,'taub',taubss,'tauc',taucss,'om',omss,'taubar',taubarss, ...
  'taubx',taubxss,'taucx',taucxss,'omx',omxss,'taubarx',taubarxss,'p',psi0, ...
  'Qc',omss*Mss,'Qx',omxss*EXRss,'EXR',EXRss,'gdp',Css,'s',sbar,'enf',enfbar,'ze',log(enfbar/(1-enfbar)),'leg',legbar, ...
  'vol',volbar,'taua',tauass,'oma',omass,'taubxa',tauaxss,'omxa',omxass,'A',Ass,'alt_obs',P('a0m')+P('a1m')*100*aon*log((omass+1-aon)/(1-omss-omass)),'altx_obs',P('a0x')+P('a1x')*100*aon*log((omxass+1-aon)/(1-omxss-omxass)),'a',0,'ystar',0,'po',0,'dep',1,'cc',ccbar,'xh',0,'hc',hon*hbar,'H',0,'V',Vss, ...
  'dgdp_obs',0,'dM_obs',0,'dq_obs',0,'infl_obs',0,'rate_obs',100*(1/bet-1), ...
  'prem_obs',100*psi0,'share_obs',100*omss,'s_obs',sbar,'dpo_obs',0,'dlshare_obs',0,'dlvol_obs',0,'cc_obs',ccbar);
names = cellstr(M_.endo_names);
for i = 1:numel(names)
    if isfield(v, names{i}), ys(i) = v.(names{i}); else, check = 1; end
end
end
