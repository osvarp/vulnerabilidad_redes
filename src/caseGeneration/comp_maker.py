"""
Autor: Oscar Vargas Pabon

Este archivo tratara de generar una estrategia de distribucion pseudo-aleatoria
"""
import math
import random

from utils.randomDistributions import *
from utils.pathAlgorithm import floydWarshal_block
from caseGeneration.gravitationalAlgo import gravity_center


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

def preflow_maker( G:list[list[float]], prob_dist:Distribution, beta:float=0.75, epsilon:float=1e-9 ) -> list[list[float]]:
	"""
	Genera una matriz de preflujo pseudo-aleatoria que toma en consideracion los costos del grafo
	
	Parameters
	----------
	G : el grafo en lista matriz de adyacencia
	prob_dist : una distribucion para calcular la matriz pseudo-aleatoria de la que generaremos O y D
	beta : representa el 'awareness' de un usuario sobre la ruta (¿que tan propensos son a tomar la ruta mas corta?)
	epsilon: la precision con la que se calculara la respuesta

	Returns
	-------
	list[list[float]] : una matriz que tiene en preflow_od[i][j] la demanda que sale de i y va a j. 

	"""
	dim = len(G);
	C = floydWarshal_block( G ); # Hallo los costos

	O, D = randomOD( prob_dist, dim ) # Hallo el flujo de salida de 'O' y el de entrada 'D'
	
	preflow_od = gravity_center( C, O, D, lambda c:math.exp(-beta*c), epsilon=epsilon );

	return preflow_od;

def strategy_maker( G:list[list[float]], n:int, prob_dist:Distribution, beta:float=0.75, epsilon:float=1e-9 ):
	dim = len(G);
	C = floydWarshal_block( G ); # Hallo los costos

	O,D=[0 for _ in range(dim)],[0 for _ in range(dim)]
	for _ in range(n):
		dem = prob_dist.gen();
		O[random.randint(0,dim-1)] += dem; # salida
		O[random.randint(0,dim-1)] -= dem; # entrada
	so:float = 0; sd:float = 0;
	for i in range(dim):
		if ( O[i] < 0 ):
			D[i] = -O[i]; # i es de entrada
			O[i]=0;
		so += O[i]; sd += D[i];
	
	tope = max(so,sd)
	for i in range(dim):
		# a = c, d = e
		# a/c = d/e
		O[i] *= tope/so;
		D[i] *= tope/sd;
	assert( abs(sum(O)-sum(D)) <= 1e-6 )
	distr_od = gravity_center( C, O, D, lambda c:math.exp(-beta*c), epsilon=epsilon );
	return distr_od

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
	beta=0.75
	tmp = preflow_maker( G, UniformDistribution(500,1000), beta=beta, epsilon=1e-9);
	tmp2 = strategy_maker( G, 6, UniformDistribution(1000,5000), beta=beta, epsilon=1e-9);
	for lst in tmp2:
		print( " ".join(map(lambda x: "%10.2f"%(x),lst)) )