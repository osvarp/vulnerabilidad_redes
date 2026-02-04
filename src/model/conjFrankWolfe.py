"""
Autor: Oscar Vargas Pabon

Descripcion de
The Stiff is Moving - Conjugate Direction Frank-Wolfe Methods with Applications to Traffic Assignment

"""
from typing import Optional
from sys import maxsize as int_max_size
from model.frank_wolfe import *
from model.functionsAndFormulas import evaluateDerBPR
from model.numericalMethods import minimizeMerge
from utils.sum_master import sum_abstr
# TODO: The name of the variable propose some functions att as Matrix and the types
#       were list[list[float]] but reviewing the code where the function is use, they 
#       are just list. But I guess it works (?)
# Ohh, it works because the matrix is diagonal, so multiplying by the matrix can
# be done in O(n). The list[list[float]] must have been a remanent for when I used
# adjacency matrix representation for the graph.
def calculateDirectionMerge(G:Graph,
                            direction:list[float],
                            guessMatrix:list[float],
                            flowMatrix:list[float],
                            config: Optional[ModelConfig]=None ) -> float:
	"""
	Notes
	-----
		* La literatura asume que el flujo esta en un vector x_i donde x_i representa el flujo
			de un arco. Tomar en cuenta para ver las dimensiones de las formulas
		* La hessiana de la funcion de beckmann es una matriz diagonal de segundas derivadas
	"""
	if config is None:
		config = ModelConfig()
	# Nom and den aren't floats
	nom=sum_abstr(); den=sum_abstr();
	for e in range(len(G.edg)):
		hess = evaluateDerBPR( flowMatrix[e], G.t0[e], G.cap[e], G.rt[e], config )
		nom += (direction[e]-flowMatrix[e])*(guessMatrix[e]-flowMatrix[e])*hess;
		den += (direction[e]-flowMatrix[e])*(guessMatrix[e]-direction[e])*hess;
	theta:float=0;
	nom = nom.retrieve(); den = den.retrieve(); 
	if ( den != 0 ):
		theta = max( 0, min( 1, nom/den ) )
	return theta;


def conjugate_frankWolfe(G:Graph,
                         listOD:list[tuple],
                         preflow:Optional[list[float]]=None,
                         epsilon:float=1e-6,
                         maxIter:int=int_max_size,
                         testing:bool=False,
                         config: Optional[ModelConfig]=None ) ->  Union[list[float], tuple[list[float], int]]:
	if config is None:
		config = ModelConfig()
		
	edim:int = len(G.edg);
	if ( preflow == None ) : preflow = [0 for _ in range(edim)];
	frank_wolfe_result = frank_wolfe( G, listOD, preflow=preflow, epsilon=epsilon, maxIter=0,config=config )
    
	# TODO: Quiet don't like this type annotation solution, this is because the 
	# 		frank_wolfe return type...
	if isinstance(frank_wolfe_result, tuple):
		flowMatrix = frank_wolfe_result[0]  # Extract just the flow matrix
	else:
		flowMatrix = frank_wolfe_result
	# flowMatrix = frank_wolfe( G, listOD, preflow=preflow, epsilon=epsilon, maxIter=0 )

	counter = 0; relative_gap=float("inf"); prev_cero_gamma = 1;
	while ( counter < maxIter and not epsilon >= relative_gap ):# and prev_cero_gamma < 2 ):

		if isinstance(frank_wolfe_result, tuple):
			flowMatrix = frank_wolfe_result[0]  
		else:
			flowMatrix = frank_wolfe_result
		costMatrix = getCostMatrix( G, flowMatrix, preflow, config )
		guessMatrix = minimizationOracle( G, costMatrix, listOD )

		if ( prev_cero_gamma > 0 ): 
			direction =guessMatrix;
		else:
			theta= calculateDirectionMerge( G, direction, guessMatrix, flowMatrix, config )
			for e in range(len(G.edg)):
				direction[e] = guessMatrix[e] + theta*(-guessMatrix[e]+direction[e])

		gamma = minimizeMerge( flowMatrix, direction, preflow, G, epsilon**2, maxIter, config );
		for e in range(len(G.edg)):
			flowMatrix[e] = flowMatrix[e] + gamma*(direction[e]-flowMatrix[e])

		relative_gap = calcGap( costMatrix, flowMatrix, guessMatrix );
		if ( gamma == 0 ): prev_cero_gamma += 1;
		else: prev_cero_gamma = 0
		counter += 1
	res = flowMatrix if not testing else (flowMatrix,counter);
	return res

