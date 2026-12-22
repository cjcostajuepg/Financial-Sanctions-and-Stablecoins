x0 = zeros(M_.exo_nbr,1);
x0(strcmp(M_.exo_names,'sexo'))=0.8; x0(strcmp(M_.exo_names,'enfexo'))=0.05; x0(strcmp(M_.exo_names,'volexo'))=1;
for c = [0 0.5 1]
 x0(strcmp(M_.exo_names,'ccexo'))=c;
 [ys, pp, info] = evaluate_steady_state(oo_.steady_state, x0, M_, options_, true);
 printf('cc=%g info=%d xh=%g hc=%g b=%g q=%g\n', c, info(1), ys(strcmp(M_.endo_names,'xh')), ys(strcmp(M_.endo_names,'hc')), ys(strcmp(M_.endo_names,'b')), ys(strcmp(M_.endo_names,'q')));
end
