"""
Autor: Oscar Vargas Pabon

Tengo el algoritmo 'gravitacional' que genera flujos de manera pseudo-aleatoria.
	Preguntarle a Macea para generar referencias de esto de donde salio
"""

def gravity_center_iter( O:list[float], D:list[float], f_C:list[list[float]],epsilon:float=1e-6 ) -> list[list[float]]:
	"""
	Itera hasta que los vectores A y B convergan. Esto lo hace mediante el algoritmo 'gravitacional'

	Parameters
	----------
	O : El flujo saliendo del nodo u se representa en O[u]
	D : El flujo entrante del nodo u se representa en D[u]
	f_C : f_C[u][v] = f(C[u][v]) para la funcion de costos C y la funcion f
	epsilon : la precision con la que se calcula

	Notes
	-----
	 * no he revisado si mi criterio de convergencia asegura que siempre pare
	"""
	dim = len(f_C);
	A, B = [1 for _ in range(dim)], [1 for _ in range(dim)]; # el valor inicial A^(1), B^(1)
	keep_iterating = True;
	while (keep_iterating) :
		keep_iterating=False;
		for i in range(dim):
			tmp:float = 0;
			for j in range(dim):
				if ( i == j ): continue; # para no sobrecontar raro
				tmp += B[j]*D[j]*f_C[i][j]; # calculo el denominador de la formula
			keep_iterating = keep_iterating or abs(A[i]-pow(tmp,-1)) >= epsilon;
			A[i] = pow(tmp,-1);
			
		for j in range(dim):
			tmp:float = 0;
			for i in range(dim):
				if ( i == j ): continue;
				tmp += A[i]*O[i]*f_C[i][j]; # calculo el denominador de la formula
			keep_iterating = keep_iterating or abs(B[j]-pow(tmp,-1)) >= epsilon;
			B[j] = pow(tmp,-1);
	return A, B;

def gravity_center( C:list[list[float]], O:list[float], D:list[float], f, epsilon:float=1e-6 ) -> list[list[float]]:
	"""
	Calcula la matriz V segun el algoritmo 'gravitacional'

	Parameters
	----------
	C : una matriz de costos
	O : una lista que indica cuanto sale del nodo i en O[i]
	D : una lista que indica cuanto sale del nodo i en D[i]
	f : una funcion que transformara C
	epsilon : la precision sobre la cual se iterara para hallar A y B
	"""
	dim = len(C);
	f_C = [[ f(C[i][j]) for j in range(dim) ] for i in range(dim)];

	
	A, B = gravity_center_iter( O, D, f_C, epsilon=epsilon ); # calculo A y B
	# Calculo el vector 'V' de preflujo aplicando la formula
	V = [ [ A[i]*O[i] * B[j]*D[j] * f_C[i][j] if i!=j else 0 for j in range(dim)] for i in range(dim)];

	return V;

if __name__=="__main__":
	pass