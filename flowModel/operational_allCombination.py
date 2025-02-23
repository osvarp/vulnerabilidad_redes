"""
Autor: Oscar Vargas Pabon

Implemento lo relacionado al modelo operacional (ver que rutas habilito )
"""
from itertools import combinations
#https://docs.python.org/3/library/itertools.html#itertools.combinations

import __init__
from networkCost_model import scenario_index
from network import Graph, Objective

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

def operationalAllCombination( G:Graph, obj:Objective, scenario:list[tuple], cantArcos:int, maxIter:int=float('inf'),epsilon:float=1e-6,allData:bool=False ):
	"""
	Parameters
	----------
	G : el grafo. ( tiene informacion como la capacidad, el t0, el tiempo de reparacion y la distancia)
	obj: los objetivos. Esto tiene la demanda del flujo, del preflujo y el delay para cada OD.
	scenario : ((u,v),...(u_k,v_k)) donde (u_i,v_i) representa una arista irrumpida
	cantArcos : la cantidad de arcos que se pueden arreglar
	maxIter: La cantidad maxima de iteraciones a ejecutar en cada subproblema de Equilibrio de Usuario
	epsilon: La precicion a calcular el subproblema de Equilibrio de Usuario

	Returns
	-------
	[(Escenario,Costo)...] donde 
			Escenario := ((u,v),...) y (u,v) es una arista arregladas en el escenario.
			Costo es el costo del escenario, relativo al sistema base(sin aristas irrumpidas).
	Notes
	-----
		* G.t0, G.rt, obj.delay en horas
		* G.dist en kilometros
		* G.cap en (vehiculos/hora)
		* obj.dem en personas
		* obj.predem en vehiculos
	"""
	dim = len(G.t0)
	# Calculo las combinatoria de las aristas de cada escenario
	allComb = combinations( scenario, cantArcos );
	toIndex={"priv","logi"}
	toIndex={"logi"} # para pruebas de logi vs social
	algorithm = "Min_Route"
	dat = scenario_index( G, obj, allComb, maxIter=maxIter, epsilon=epsilon,allData=allData, toIndex=toIndex, algorithm=algorithm );
	return dat;

