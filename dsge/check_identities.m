% Residual of the household budget constraint (Online Appendix OA.2) along the
% simulated paths, with profits computed from their definitions:
%   C + q(b - R*Psi(-1) b(-1)) + q(1+p)H = wN + PiF + PiX + PiI
%   PiF = Y - wN - q(1+taubar)M - AC,  PiX = q(1-taubarx)EX - X,  PiI = q p (Qc + H - Qx)
load pf_results.mat
nm = cellstr(names); g = @(r, v) r.path(strcmp(nm, v), :);
P = M_.params; pp = @(n) P(strcmp(M_.param_names, n));
maxres = 0;
for k = 1:numel(out)
  r = out{k};
  C = g(r,'C'); q = g(r,'q'); b = g(r,'b'); Psi = g(r,'Psi'); p = g(r,'p'); H = g(r,'H');
  Y = g(r,'Y'); w = g(r,'w'); N = g(r,'N'); M = g(r,'M'); X = g(r,'X'); EX = g(r,'EXR');
  tb = g(r,'taubar'); tbx = g(r,'taubarx'); Qc = g(r,'Qc'); Qx = g(r,'Qx'); Pi = g(r,'Pi');
  AC = pp('phip')/2*(Pi-1).^2.*Y;
  t = 2:numel(C);
  lhs = C(t) + q(t).*(b(t) - pp('Rstar')*Psi(t-1).*b(t-1)) + q(t).*(1+p(t)).*H(t);
  rhs = (Y(t) - q(t).*(1+tb(t)).*M(t) - AC(t)) + (q(t).*(1-tbx(t)).*EX(t) - X(t)) + q(t).*p(t).*(Qc(t)+H(t)-Qx(t));
  res = max(abs(lhs - rhs)./C(t));
  printf('%-28s max |residual|/C = %.2e\n', r.name, res); maxres = max(maxres, res);
end
fid = fopen('identity_check.txt','w'); fprintf(fid, 'max relative residual of household budget: %.3e\n', maxres); fclose(fid);
