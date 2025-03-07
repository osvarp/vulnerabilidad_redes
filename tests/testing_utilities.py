"""
Autor: Oscar Vargas Pabon

Para generar algunos casos pseudo-aleatorios sencillos y hacer mis pruebas
"""

import random

import __init__
from utils.network import Graph

# testing utilities
meinInf=1;meinTope =10;
def randomMatrix( dim:int, density:float, topeInferior:int=meinInf, topeSuperior:int=meinTope ) -> list[list[float]]:
	"""
	crea una matriz/grafo aleatoria bajo el modelo erdos-renyi

	Parameters
	----------
	dim : el tamaño de la matriz/grafo
	density : un numero entre [0,100] que representa el porcentaje de aristas a tomar
 	topeInferior : el menor valor posible a asignar en el peso
 	topeSuperior : el mayor valor posible a asignar en el peso

 	Notes
 	-----
 	La matriz cumple que mat[i][i] = 0 para cualquier i valido
 	La matriz cumple que mat[u][v] == 0 o topeInferior <= mat[u][v] <= topeSuperior
	"""
	mat = [ [ 0 for _ in range(dim) ] for _ in range(dim) ];
	for row in range(dim):
		for col in range(dim):
			if ( random.random()*100 < density ):
				mat[row][col] = random.uniform(topeInferior, topeSuperior);
	# me aseguro que no hay autociclos
	for ind in range(dim):
		mat[ind][ind] = 0;
	return mat;

def randomCopy( mat:list[list[float]], lower:float=meinInf,upper:float=meinTope ) -> list[list[float]]:
	"""
	Hago una matriz en donde los elementos no-nulos de mat tienen valores flotantes distintos.

	Parameters
	----------
	mat : la matriz de referencia para hacer la 'copia aleatoria'
	lower : el tope inferior para generar los numeros
	upper : el tope superior para generar los numeros

	Notes
	-----
		* Los números son generados sobre el rango [lower,upper] segun una distribucion uniforme
	"""
	res = [[0 for _ in range(len(mat))] for _ in range(len(mat))];
	for i in range(len(mat)):
		for j in range(len(mat)):
			if ( mat[i][j] > 0 ):
				res[i][j] = random.uniform( lower, upper );
	return res;

def randomGraph( dim:int, density:float, lower:float=meinInf, upper:float=meinTope ) -> Graph:
	G = Graph( dim )
	G.t0 = randomMatrix( dim, density, topeInferior=lower, topeSuperior=upper )
	G.rt = randomCopy( G.t0, lower=lower, upper=upper )
	G.dist =randomCopy( G.t0, lower=lower, upper=upper )
	G.cap = randomCopy( G.t0, lower=lower, upper=upper )
	return G;