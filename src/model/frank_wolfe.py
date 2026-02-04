"""
Autor: Oscar Vargas Pabon

se realiza la implementacion de Frank-Wolfe con funciones BPR

Aqui estan cosas como la implementacion de dijkstra
"""
from sys import maxsize as int_max_size
from model.numericalMethods import minimizeMerge
from model.functionsAndFormulas import evaluateBPR
from utils.pathAlgorithm import dijkstra
from utils.network import Graph
from typing import Union, Optional
from config.constants import ModelConfig

def minimizationOracle( G:Graph, costMatrix:list[float], listOD:list[tuple] ) -> list[float]:
	"""
	Retorna un flujo que minimiza el subproblema lineal de Frank-Wolfe

	Parameters
	----------
	costMatrix : Contiene los costos segun el flujo principal
	listOD : una lista que contiene [(O1,D2,Demanda1),...,(Ok,Dk,Demandak)]. Nota: Para que la optimización de
				los dijkstras funcione, esta debe estar ordenada de manera creciente en los O ( O(i) <= O(i+1) )
	"""
	dim:int = len(G.adj); edim:int = len(G.edg);
	flowMatrix = [0.0 for _ in range(edim)];

	def updateBatch( strt:int,end:int ) -> None:
		"""
		Actualiza el flujo de los elementos en el rango listOD[strt:end]. Esta función asume que 
			para todo elemento en listOD[strt:end], el origen es el mismo. También asume que no hay
			dos origenes y destinos iguales.
		Usa dijkstra para hallar los arboles compuestos de las aristas de minimo costo. Luego lo usa
			para 'empujar' el flujo desde los nodos de mayor profundidad (depth) hasta la raiz. Esto
			lo hago para poder trabajar en tiempo O(V*V*lgV) por cada origen del grafo. Notar que 
			el dijkstra que 'empuja' a la raiz implementa cola de prioridad en tiempo O(1) usando
			el hecho de que los costes estan en el rango 0..n (la profundidad del arbol del dijkstra)
		"""
		# crea los objetivos del dijkstra
		obj = set()
		for i in range(strt,end):
			obj.add( listOD[i][1] );

		# encuentra el arbol de predecesores y su profundidad en el dijkstra
		_,pi,depth = dijkstra( G.adj, G.edg, costMatrix, listOD[strt][0], obj );

		list_queue =[ [] for _ in range(max( depth )+1)];# una 'cola de prioridad' solo que en los enteros
		vis = [ False for _ in range(dim) ]; # un vector de visitados para la 'cola de prioridad'
		node_flow = [ 0 for _ in range(dim) ]; # el flujo acumulado del nodo v
		# inicializa los elementos en el rango correspondiente
		for i in range(strt,end):
			D,demand = listOD[i][1],listOD[i][2]
			list_queue[depth[D]].append( D );
			node_flow[D] = demand;
			vis[D] = True;
		# recorre los nodos encontrados en orden descendiente de su profundidad

		# notar que en el caso en el que i==0 podria fallar el unpacking de pi[act]
		for i in range(max(depth), 0, -1 ):
			for act in list_queue[i]:
				parent,eind = pi[act]
				flowMatrix[eind] += node_flow[act]; # hemos encontrado el flujo de este arco
				node_flow[parent] += node_flow[act]; # hemos redirigido más flujo al nodo parent
				if ( not vis[parent] ):
					# añadimos a la 'cola de prioridad' el nuevo nodo a visitar
					vis[parent] = True;
					list_queue[depth[parent]].append( parent );
	lst = 0; # lst representa el último elemento que actualizamos
	for i in range(1,len(listOD)):
		if ( listOD[i-1][0] != listOD[i][0] ):
			updateBatch( lst, i );
			lst = i;
	if ( lst != len(listOD) ): # no poner esto hace que falle cuando len(listOD) == 0
		updateBatch( lst, len(listOD) );
	return flowMatrix;
	
def getCostMatrix( G:Graph, flowMatrix:list[float], preflow:Optional[list[float]]=None,config: Optional[ModelConfig]=None ) -> list[float]:
	"""
	Evalua las funciones BPR segun el flujo y T0.
	"""
	if config is None:
		config = ModelConfig()
	edim:int = len(G.edg)
	if ( preflow == None ): preflow = [0 for _ in range(edim)];

	costMatrix = [ 0.0 for _ in range(edim)];
	for eind in range(edim):
		totalFlow = flowMatrix[eind] + preflow[eind];
		costMatrix[eind] = evaluateBPR( totalFlow, G.t0[eind], G.cap[eind], G.rt[eind], config );
	return costMatrix;

def calcGap( costMatrix:list[float], flowMatrix:list[float], guessMatrix:list[float] ) -> float :
	"""
	Calculo la relative gap del sistema. Este criterio fue recomendado en:
	https://www.aequilibrae.com/python/latest/modeling_with_aequilibrae/static_traffic_assignment/multi_class_equilibrium.html
	"""
	fullCost:float=0; aonCost:float = 0;
	for eind in range(len(flowMatrix)):
		fullCost += costMatrix[eind]*flowMatrix[eind]
		aonCost += costMatrix[eind]*guessMatrix[eind]
	gap = 0 if fullCost == 0 else abs(fullCost-aonCost)/fullCost;
	return gap

# TODO: I don't like the return type of this function, why two type? it would be better to have
#       only one return type. It is not an error, so...
def frank_wolfe( G:Graph,
				 listOD:list[tuple],
				 preflow:Optional[list[float]]=None,
				 epsilon:float=1e-6,
				 maxIter:int=int_max_size,
				 testing:bool=False,
				 config: Optional[ModelConfig]=None ) -> Union[list[float], tuple[list[float], int]]:
	"""
	Aplica el algoritmo Frank-Wolfe para hallar el equilibrio de usuario (UE) segun funciones BPR
	para el calcular el costo en los arcos.

	Parameters
	----------
	G : una matriz que tiene el grafo en representacion lista de adyacencia. Esto incluye tiempo a flujo libre, tiempo de reparacion, capacidad de la arista y distancia
	listOD : una lista que contiene [(O1,D2,Demanda1),...,(Ok,Dk,Demandak)]. Nota: 'minimizationOracle' tiene una 
				optimización que depende de que los O esten ordenados ascendentemente.
	preflow : una matriz que genera una carga previa al sistema.
	epsilon : la precicion con la que se va a calcular la respuesta
	maxIter : un tope en la cantidad total de iteraciones que se van a realizar
	testing : indica si se quiere que la funcion retorne otros datos relevantes para hacer pruebas
				como la cantidad de iteraciones.
	config : Configuration object with model constants. If None, uses default values.

	Returns
	-------
	a := una matriz que representa un flujo que resuelve el problema del UE
	b := la cantida de iteraciones utilizadas

	si testing entonces retorna (a,b)		
	de lo contrario retorna a

	Notes
	-----
		* Si mImpedanciaT0[u][v] = 0, se asume que el arco no existe
	"""
	if config is None:
		config = ModelConfig()

	edim = len(G.edg);
	if ( preflow == None ): preflow = [0 for _ in range(edim)];

	# hago la primera asignación de flujo
	firstCostMatrix = getCostMatrix( G, [0 for _ in range(edim)], preflow,config );
	flowMatrix = minimizationOracle( G, firstCostMatrix , listOD );
	
	relative_gap = float("inf")
	gamma = float("inf") # es importante añadirlo a las condiciones, pues cuando gamma==0, el flujo no vuelve a cambiar
	counter=0
	while ( not epsilon >= relative_gap and counter < maxIter and gamma > 0 ):
		# resuelvo el subproblema lineal de minimizacion
		costMatrix = getCostMatrix(G,flowMatrix,preflow)
		guessMatrix = minimizationOracle( G, costMatrix, listOD );

		# encuentro el gamma optimo
		gamma = minimizeMerge( flowMatrix, guessMatrix, preflow, G, epsilon**2, maxIter, config );

		# Calculo el nuevo flujo resultado de xq + gamma*(pq-xq) donde pq es el flujo auxiliar
		for eind in range(edim):
			flowMatrix[eind] = flowMatrix[eind]+gamma*(guessMatrix[eind]-flowMatrix[eind]);

		# calculo el costo total para evaluar la convergencia
		relative_gap = calcGap( costMatrix, flowMatrix, guessMatrix );
		counter += 1;

	# para retornar 'counter' en caso de que se pida
	res = flowMatrix if not testing else (flowMatrix,counter);
	return res;
