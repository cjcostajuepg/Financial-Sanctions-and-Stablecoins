init = struct('sexo', 0.2, 'enfexo', 0.02, 'legexo', 0, 'volexo', 1);
ev0 = {'sexo', 1, 0.8; 'enfexo', 2, 0.05; 'legexo', 12, 1; 'enfexo', 13, 0.10};
cc1 = {'ccexo', 1, 1.0; 'ccexo', 2, 0.625; 'ccexo', 3, 0};
cc2 = [cc1; {'ccexo', 8, 0.9}];
cc3 = [cc2; {'ccexo', 11, 0.675; 'ccexo', 12, 0.45; 'ccexo', 15, 0}];
tests = {[ev0; cc1], [ev0; cc2], [ev0; cc3]};
for k=1:3
  sc = struct('name','t','params',{{'crypto_on',1;'crypto_x_on',1}},'init',init,'events',{tests{k}});
  try, r = run_scenario(M_, options_, oo_, sc); printf('test %d OK maxH=%g\n', k, max(r.path(strcmp(M_.endo_names,'H'),:)));
  catch e, printf('test %d FAIL %s\n', k, e.message); end
end
