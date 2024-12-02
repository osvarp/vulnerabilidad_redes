"""
Autor: Oscar Vargas Pabon

Implemento lo relacionado al modelo operacional (ver que rutas habilito )
"""
from itertools import combinations
#https://docs.python.org/3/library/itertools.html#itertools.combinations

import __init__
from vulnerability_allCombination import *
from network import Graph

def invertScenario( fullScenario:list[tuple], complement:list[tuple] ) -> list[tuple]:
	"""
	Halla las aristas correspondientes a un escenario segun el escenario completo (todas las irrumpidas)
	 y su complemento (las que permanecieron irrumpidas)

	Parameters
	----------
	fullScenario : una lista de aristas
	complement : una lista de aristas. Notar que complement es subconjunto de fullScenario

	Notes
	-----
		* Asumo que 'complement' esta ordenado lexicograficamente (menor) segun su aparicion
			en 'fullScenario'
	"""
	scen=[]
	ind1,ind2=0,0
	while ( ind1 <len(fullScenario) ):
		if ( ind2 < len(complement) and fullScenario[ind1] == complement[ind2] ):
			ind1 += 1; ind2 += 1;
		else:
			scen.append( fullScenario[ind1] );
			ind1 += 1;
	return scen;

def operationalAllCombination( G:Graph, matrizOD:list[list[float]], scenario:list[tuple], amountFixableEdges:int, preFlowMatOD:list[list[float]]=None, maxIter:int=float('inf'),epsilon:float=1e-6 ):
	"""
	Parameters
	----------
	G : el grafo. ( tiene informacion como la capacidad, el t0, el tiempo de reparacion y la distancia)
	matrizOD : matrizOD[O][D] contiene la demanda del vertice O al D
	scenario : ((u,v),...(u_k,v_k)) donde (u_i,v_i) representa una arista irrumpida
	amountFixableEdges : la cantidad de arcos que se pueden arreglar
	preFlowMatOD : contiene la demanda dada en el preflujo
	maxIter: La cantidad maxima de iteraciones a ejecutar en cada subproblema de Equilibrio de Usuario
	epsilon: La precicion a calcular el subproblema de Equilibrio de Usuario

	Returns
	-------
	[(Escenario,Costo)...] donde 
			Escenario := ((u,v),...) y (u,v) es una arista arregladas en el escenario.
			Costo es el costo del escenario, relativo al sistema base(sin aristas irrumpidas).
	"""
	dim = len(G.t0)
	# Calculo las combinatoria de las aristas de cada escenario
	allComb = combinations( scenario, len(scenario)-amountFixableEdges );

	listOD=sparseMat( matrizOD );
	# hallo ceil(personas/personaPorCamion) para transformar de personas a camiones
	listOD = list(map( lambda OD: (OD[0],OD[1],(OD[2]+personaPorCamion-1)//personaPorCamion), listOD ));
	
	if ( preFlowMatOD==None ):
		preFlowOD=None;
	else:
		preFlowOD = sparseMat( preFlowMatOD );
	# Calculo el costo Total del sistema base
	costoTotSistemaBase = costoTotalScenario( (), listOD,G, preFlowOD=preFlowOD, maxIter=maxIter,epsilon=epsilon );
	raw_dat = [((),costoTotSistemaBase)];# este es para revisar de vez en cuando los costos asignados
	
	dat =[];
	for raw_comb in allComb:
		# Calculo el costo total del escenario
		costoTotSistemaEscenario = costoTotalScenario( raw_comb, listOD,G, preFlowOD=preFlowOD, maxIter=maxIter,epsilon=epsilon );

		comb = invertScenario( scenario, raw_comb)
		# manejo 'edge cases'
		if ( costoTotSistemaEscenario == float("inf") ):
			dat.append( ( comb, float("inf") ) );
		else:
			dat.append( ( comb, abs(costoTotSistemaEscenario-costoTotSistemaBase)/costoTotSistemaEscenario ) );
		raw_dat.append((comb,costoTotSistemaEscenario))
	return dat;

