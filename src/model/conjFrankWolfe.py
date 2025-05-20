"""
Autor: Oscar Vargas Pabon

Descripcion de
The Stiff is Moving - Conjugate Direction Frank-Wolfe Methods with Applications to Traffic Assignment

"""
from model.frank_wolfe import *
from model.functionsAndFormulas import evaluateDerBPR
from model.numericalMethods import minimizeMerge
from utils.sum_master import sum_abstr

def calculateDirectionMerge( G:Graph, direction:list[list[float]],guessMatrix:list[list[float]], flowMatrix:list[list[float]] ) -> float:
	"""
	Notes
	-----
		* La literatura asume que el flujo esta en un vector x_i donde x_i representa el flujo
			de un arco. Tomar en cuenta para ver las dimensiones de las formulas
		* La hessiana de la funcion de beckmann es una matriz diagonal de segundas derivadas
	"""
	nom:float=sum_abstr(); den:float=sum_abstr();
	for e in range(len(G.edg)):
		hess = evaluateDerBPR( flowMatrix[e], G.t0[e], G.cap[e], G.rt[e] )
		nom += (direction[e]-flowMatrix[e])*(guessMatrix[e]-flowMatrix[e])*hess;
		den += (direction[e]-flowMatrix[e])*(guessMatrix[e]-direction[e])*hess;
	theta:float=0;
	nom = nom.retrieve(); den = den.retrieve(); 
	if ( den != 0 ):
		theta = max( 0, min( 1, nom/den ) )
	return theta;

def conjugate_frankWolfe( G:Graph, listOD:list[tuple], preflow:list[float]=None, epsilon:float=1e-6, maxIter:int=float("inf"), testing:bool=False ) -> list[float]:
	edim:int = len(G.edg);
	if ( preflow == None ) : preflow = [0 for _ in range(edim)];

	flowMatrix = frank_wolfe( G, listOD, preflow=preflow, epsilon=epsilon, maxIter=0 )
	counter = 0; relative_gap=float("inf"); prev_cero_gamma = 1;
	while ( counter < maxIter and not epsilon >= relative_gap ):# and prev_cero_gamma < 2 ):
		costMatrix = getCostMatrix( G, flowMatrix, preflow )
		guessMatrix = minimizationOracle( G, costMatrix, listOD )

		if ( prev_cero_gamma > 0 ): 
			direction =guessMatrix;
		else:
			theta= calculateDirectionMerge( G, direction, guessMatrix, flowMatrix )
			for e in range(len(G.edg)):
				direction[e] = guessMatrix[e] + theta*(-guessMatrix[e]+direction[e])

		gamma = minimizeMerge( flowMatrix, direction, preflow, G, epsilon**2, maxIter );
		for e in range(len(G.edg)):
			flowMatrix[e] = flowMatrix[e] + gamma*(direction[e]-flowMatrix[e])

		relative_gap = calcGap( costMatrix, flowMatrix, guessMatrix );
		if ( gamma == 0 ): prev_cero_gamma += 1;
		else: prev_cero_gamma = 0
		counter += 1
	res = flowMatrix if not testing else (flowMatrix,counter);
	return res

