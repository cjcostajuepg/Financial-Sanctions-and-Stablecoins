load crypto_sanctions_irfs.mat
ix = @(v) find(strcmp(cellstr(endo_names), v));
sh = {'es','ee','el','ev'}; vars = {'p','Qc','Qx','M','gdp','om','omx'};
for k=1:4
  printf('%s: ', sh{k});
  for v=1:numel(vars), f=[vars{v} '_' sh{k}];
    if isfield(irf_crypto,f), x=irf_crypto.(f); printf('%s=%+.2e ', vars{v}, x(1)); end
  end; printf('\n');
end
g = @(I,S,v) 100*I.([v '_es'])/S(ix(v));
for v={'gdp','C','M'}
  a=g(irf_crypto,ss_crypto,v{1}); b=g(irf_importonly,ss_importonly,v{1}); c=g(irf_nocrypto,ss_nocrypto,v{1});
  printf('%s impact: both %.3f imp-only %.3f none %.3f | leak both %.3f imp-only %.3f\n', v{1}, a(1), b(1), c(1), 1-a(1)/c(1), 1-b(1)/c(1));
end
