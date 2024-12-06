"""
Autor: Oscar Vargas Pabon

Descripcion de
The Stiff is Moving - Conjugate Direction Frank-Wolfe Methods with Applications to Traffic Assignment

"""
import __init__
from frank_wolfe import *
from numericalMethodsAndFunctions import *

def copy_matrix( mat:list[list[float]] ) -> list[list[float]]:
	return [[mat[u][v] for v in range(len(mat[u]))] for u in range(len(mat))];

def calculateDirectionMerge( G:Graph, direction:list[list[float]],guessMatrix:list[list[float]], flowMatrix:list[list[float]] ) -> float:
	"""
	Notes
	-----
		* La literatura asume que el flujo esta en un vector x_i donde x_i representa el flujo
			de un arco. Tomar en cuenta para ver las dimensiones de las formulas
		* La hessiana de la funcion de beckmann es una matriz diagonal de segundas derivadas
	"""
	dim:int = len(G.t0)
	nom:float=0; den:float=0;
	for u in range(dim):
		for v in range(dim):
			hess = evaluateDerBPR( flowMatrix[u][v], G.t0[u][v], G.cap[u][v], G.rt[u][v] )
			nom += (direction[u][v]-flowMatrix[u][v])*(guessMatrix[u][v]-flowMatrix[u][v])*hess;
			den += (direction[u][v]-flowMatrix[u][v])*(guessMatrix[u][v]-direction[u][v])*hess;
	theta:float=0;
	if ( den != 0 ):
		theta = max( 0, min( 1, nom/den ) )
	return theta;

def conjugate_frankWolfe( G:Graph, listOD:list[tuple], preflow:list[list[float]]=None, epsilon:float=1e-6, maxIter:int=float("inf"), testing:bool=False ) -> list[list[float]]:
	dim:int = len(G.t0);
	if ( preflow == None ) : preflow = [[0 for _ in range(dim)] for _ in range(dim)];

	flowMatrix = frank_wolfe( G, listOD, preflow=preflow, epsilon=epsilon, maxIter=0 )
	counter = 0; relative_gap=float("inf"); prev_cero_gamma = 1;
	while ( counter < maxIter and not epsilon >= relative_gap and prev_cero_gamma < 2 ):
		costMatrix = getCostMatrix( G, flowMatrix, preflow )
		guessMatrix = minimizationOracle( costMatrix, listOD )

		if ( prev_cero_gamma > 0 ): 
			direction =guessMatrix;
		else:
			theta= calculateDirectionMerge( G, direction, guessMatrix, flowMatrix )
			for u in range(dim):
				for v in range(dim):
					direction[u][v] = guessMatrix[u][v] + theta*(-guessMatrix[u][v]+direction[u][v])

		gamma = minimizeMerge( flowMatrix, direction, preflow, G, epsilon**2, maxIter );
		for u in range(dim):
			for v in range(dim):
				flowMatrix[u][v] = flowMatrix[u][v] + gamma*(direction[u][v]-flowMatrix[u][v])

		relative_gap = calcGap( costMatrix, flowMatrix, preflow, guessMatrix );
		if ( gamma == 0 ): prev_cero_gamma += 1;
		else: prev_cero_gamma = 0
		counter += 1
	res = flowMatrix if not testing else (flowMatrix,counter);
	return res

