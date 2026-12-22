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
hsh = P('hsh'); vsh = P('vsh'); ccbar = P('ccbar');
con = P('crypto_on'); conx = P('crypto_x_on');

Nss = 1/3; qss = 1; mcss = (epsp-1)/epsp;
taubss = tau0 + phis*sbar;
taucss = kap + psi0 + delt*enfbar + chi*volbar;
omss = con/(1+exp(-lam*(taubss-taucss)));
taubarss = con*(-1/lam*log(exp(-lam*taubss)+exp(-lam*taucss))) + (1-con)*taubss;
taubxss = tau0 + phisx*sbar;
taucxss = kap + kapx - psi0 + delt*enfbar + chi*volbar;
omxss = conx/(1+exp(-lam*(taubxss-taucxss)));
taubarxss = conx*(-1/lam*log(exp(-lam*taubxss)+exp(-lam*taucxss))) + (1-conx)*taubxss;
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
Qscale = Qcbar; if con == 0, Qscale = 1; end   % keeps the premium equation well defined
hbar = hsh*Mss;
if con == 0, thv = 0; else, thv = vsh/(1-vsh)*(Qcbar+Qxbar)/hbar; end
Vss = Qcbar + Qxbar + thv*con*hbar;

newp = struct('Nss',Nss,'qss',qss,'mcss',mcss,'taubss',taubss,'taucss',taucss,'omss',omss, ...
  'taubarss',taubarss,'taubxss',taubxss,'taucxss',taucxss,'omxss',omxss,'taubarxss',taubarxss, ...
  'Yss',Yss,'Mss',Mss,'EXRss',EXRss,'Xss',Xss,'Css',Css,'wss',wss,'chin',chin, ...
  'Ystarbar',Xss,'YO',YO,'pObar',pObar,'Qcbar',Qcbar,'Qxbar',Qxbar,'Qscale',Qscale,'hbar',hbar,'thv',thv);
f = fieldnames(newp);
for i = 1:numel(f), params(strcmp(M_.param_names, f{i})) = newp.(f{i}); end

v = struct('C',Css,'N',Nss,'w',wss,'Y',Yss,'M',Mss,'mc',mcss,'Pi',1,'R',1/bet,'q',qss, ...
  'X',Xss,'b',bbar,'Psi',1,'taub',taubss,'tauc',taucss,'om',omss,'taubar',taubarss, ...
  'taubx',taubxss,'taucx',taucxss,'omx',omxss,'taubarx',taubarxss,'p',psi0, ...
  'Qc',omss*Mss,'Qx',omxss*EXRss,'EXR',EXRss,'gdp',Css,'s',sbar,'enf',enfbar,'leg',legbar, ...
  'vol',volbar,'a',0,'ystar',0,'po',0,'dep',1,'cc',ccbar,'xh',0,'hc',con*hbar,'H',0,'V',Vss, ...
  'dgdp_obs',0,'dM_obs',0,'dq_obs',0,'infl_obs',0,'rate_obs',100*(1/bet-1), ...
  'prem_obs',100*psi0,'share_obs',100*omss,'s_obs',sbar,'dpo_obs',0,'dlshare_obs',0,'dlvol_obs',0,'cc_obs',ccbar);
names = cellstr(M_.endo_names);
for i = 1:numel(names)
    if isfield(v, names{i}), ys(i) = v.(names{i}); else, check = 1; end
end
end
