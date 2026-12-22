% Export impulse responses to irfs.csv (run after crypto_sanctions.mod)
load crypto_sanctions_irfs.mat
decl = cellstr(endo_names);
names = {'C','Y','gdp','M','q','Pi','R','p','Qc','Qx','om','omx','taubar','b','s','enf','leg','vol','V','H','hc','cc'};
shocks = {'es','ee','el','ev','eh','ecc'};
fid = fopen('irfs.csv','w'); fprintf(fid,'economy,shock,var,h,irf,ss\n');
E = {irf_crypto, irf_importonly, irf_nocrypto}; S = {ss_crypto, ss_importonly, ss_nocrypto};
lab = {'crypto','importonly','nocrypto'};
for e=1:3, for k=1:numel(shocks), for v=1:numel(names)
  f=[names{v} '_' shocks{k}]; ssv = S{e}(strcmp(decl,names{v}));
  if isfield(E{e},f), x=E{e}.(f); else x=zeros(1,20); end
  for h=1:20, fprintf(fid,'%s,%s,%s,%d,%.10g,%.10g\n',lab{e},shocks{k},names{v},h-1,x(h),ssv); end
end, end, end
fclose(fid);
