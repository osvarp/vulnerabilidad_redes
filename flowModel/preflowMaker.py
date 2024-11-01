"""
Autor: Oscar Vargas Pabon

Tengo el algoritmo que genera flujos de manera pseudo-aleatoria
"""
import __init__
import math
from pathAlgorithm import floydWarshal
from randomDistributions import *

def randomOD( prob_dist:Distribution, dim:int ) -> tuple[list[float],list[float]]:
	"""
	Genera los vectores O y D de manera aleatoria. Esto lo hace 'generando' una matriz
		que luego usa para sumarlos en O y en D.

	Parameters
	----------
	prob_dist : una función que no recibe ningun argumento y retorna un flotante. (de preferencia pseudo-aleatoria)
	dim : las dimensiones de los vectores

	Returns
	-------
	sum(O) == sum(D)
	"""
	O, D = [ 0 for _ in range(dim)], [ 0 for _ in range(dim)];
	for i in range(dim):
		for j in range(dim):
			act:float = prob_dist.gen()
			O[i] += act
			D[j] += act
	return O, D

def gravity_center( O:list[float], D:list[float], f_C:list[list[float]],epsilon:float=1e-6 ) -> list[list[float]]:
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

def preflow_maker( G:list[list[float]], prob_dist:Distribution, f=lambda c:math.exp(-0.75*c), epsilon:float=1e-6 ) -> list[list[float]]:
	"""
	Genera una matriz de preflujo pseudo-aleatoria que toma en consideracion los costos del grafo
	
	Parameters
	----------
	G : el grafo en lista matriz de adyacencia
	prob_dist : una distribucion para calcular la matriz pseudo-aleatoria de la que generaremos O y D
	f : la funcion con la que se va a modificar la matriz de costos C
	epsilon: la precision con la que se calculara la respuesta

	Returns
	-------
	list[list[float]] : una matriz que tiene en V[i][j] la demanda que sale de i y va a j. 

	"""
	dim = len(G);
	C = floydWarshal( G ); # Hallo los costos
	# Esto para no recalcular demasiado la funcion f
	f_C = [[ f(C[i][j]) for j in range(dim) ] for i in range(dim)];

	O, D = randomOD( prob_dist, dim ) # Hallo el flujo de salida de 'O' y el de entrada 'D'
	A, B = gravity_center( O, D, f_C, epsilon=epsilon ); # calculo A y B
	# Calculo el vector 'V' de preflujo aplicando la formula
	V = [ [ A[i]*O[i] * B[j]*D[j] * f_C[i][j] if i!=j else 0 for j in range(dim)] for i in range(dim)];

	return V;

if __name__=="__main__":
	import random
	G = [
	[0,2,0,2,3,0,0,0,0],
	[2,0,2,0,1,0,0,0,0],
	[0,2,0,0,0,2,0,0,0],
	[2,0,0,0,1,0,3,0,0],
	[3,1,0,1,0,2,0,2,2],
	[0,0,2,0,2,0,0,0,1],
	[0,0,0,3,0,0,0,4,0],
	[0,0,0,0,2,0,4,0,1],
	[0,0,0,0,2,1,0,1,0]];
	tmp = preflow_maker( G, UniformDistribution(500,1000), epsilon=1e-9);
	for lst in tmp:
		print( " ".join(map(lambda x: "%10.2f"%(x),lst)) )

