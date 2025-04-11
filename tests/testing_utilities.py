"""
Autor: Oscar Vargas Pabon

Para generar algunos casos pseudo-aleatorios sencillos y hacer mis pruebas
"""

import random

import __init__
from model.functionsAndFormulas import evaluateIntBPR
from utils.network import Graph

def objectiveFunctionVal( flow:list[list[float]],G:Graph ) -> float:
	edim:int = len(G.edg)
	res:float =0;
	for eind in range(edim):
		res += evaluateIntBPR( flow[eind], G.t0[eind], G.cap[eind], G.rt[eind] )
	return res;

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

def randomList( dim:int, lower:float=meinInf,upper:float=meinTope ) -> list[list[float]]:
	"""
	Hago una lista con elementos pseudoaleatorios en [lower,upper]

	Parameters
	----------
	dim : el tamaño de la matriz
	lower : el tope inferior para generar los numeros
	upper : el tope superior para generar los numeros

	Notes
	-----
		* Los números son generados sobre el rango [lower,upper] segun una distribucion uniforme
	"""
	res = [random.uniform( lower, upper ) for _ in range(dim)]
	return res;

def randomGraph( dim:int, density:float, lower:float=meinInf, upper:float=meinTope ) -> Graph:
	G = Graph( dim )
	adj_mat = randomMatrix( dim, density, topeInferior=lower, topeSuperior=upper )
	for i in range(dim):
		for j in range(dim):
			if ( adj_mat[i][j] > 0 ):
				G.add_dedge( i,j, t0=adj_mat[i][j],dist=random.uniform(lower, upper),
				rt=random.uniform(lower, upper), cap=random.uniform(lower, upper) )
	return G;