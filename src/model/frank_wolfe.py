"""
Autor: Oscar Vargas Pabon

se realiza la implementacion de Frank-Wolfe con funciones BPR

Aqui estan cosas como la implementacion de dijkstra
"""

from model.numericalMethodsAndFunctions import evaluateBPR, minimizeMerge
from utils.pathAlgorithm import dijkstra
from utils.network import Graph

def minimizationOracle( costMatrix:list[list[float]], listOD:[tuple] ) -> list[float]:
	"""
	Retorna un flujo que minimiza el subproblema lineal de Frank-Wolfe

	Parameters
	----------
	costMatrix : Contiene los costos segun el flujo principal
	listOD : una lista que contiene [(O1,D2,Demanda1),...,(Ok,Dk,Demandak)]. Nota: Para que la optimización de
				los dijkstras funcione, esta debe estar ordenada de manera creciente en los O ( O(i) <= O(i+1) )
	"""
	dim = len(costMatrix);
	flowMatrix = [[0 for _ in range(dim)] for _ in range(dim)];

	def updateBatch( strt:int,end:int ) -> None:
		"""
		Actualiza el flujo de los elementos en el rango listOD[strt:end]. Esta función asume que 
			para todo elemento en listOD[strt:end], el origen es el mismo. También asume que no hay
			dos origenes y destinos iguales.
		Usa dijkstra para hallar los arboles compuestos de las aristas de minimo costo. Luego los usa
			para 'empujar' el flujo desde los nodos de mayor profundidad (depth) hasta la raiz. Esto
			lo hago para poder trabajar en tiempo O(V*V*lgV) por cada origen del grafo.
		"""
		# crea los objetivos del dijkstra
		obj = set()
		for i in range(strt,end):
			obj.add( listOD[i][1] );

		# encuentra el arbol de predecesores y su profundidad en el dijkstra
		_,pi,depth = dijkstra( costMatrix, listOD[strt][0], obj );

		list_queue =[ [] for _ in range(max( depth )+1)];# una 'cola de prioridad' solo que en los enteros
		vis = [ False for _ in range(dim) ]; # un vector de visitados para la 'cola de prioridad'
		node_flow = [ 0 for _ in range(dim) ]; # el flujo acumulado del nodo v
		# inicializa los elementos en el rango correspondiente
		for i in range(strt,end):
			list_queue[depth[listOD[i][1]]].append( listOD[i][1] );
			node_flow[listOD[i][1]] = listOD[i][2];
			vis[listOD[i][1]] = True;
		# recorre los nodos encontrados en orden descendiente de su profundidad
		for i in range(max(depth), 0, -1 ):
			for act in list_queue[i]:
				flowMatrix[pi[act]][act] += node_flow[act]; # hemos encontrado el flujo de este arco
				node_flow[pi[act]] += node_flow[act]; # hemos redirigido más flujo al nodo pi[act]
				if ( pi[act] != None and not vis[pi[act]] ):
					# añadimos a la 'cola de prioridad' el nuevo nodo a visitar
					vis[pi[act]] = True;
					list_queue[depth[pi[act]]].append( pi[act] );
	lst = 0; # lst representa el último elemento que actualizamos
	for i in range(1,len(listOD)):
		if ( listOD[i-1][0] != listOD[i][0] ):
			updateBatch( lst, i );
			lst = i;
	if ( lst != len(listOD) ): # no poner esto hace que falle cuando len(listOD) == 0
		updateBatch( lst, len(listOD) );
	return flowMatrix;
	
def getCostMatrix( G:Graph, flowMatrix:list[list[float]], preflow:list[list[float]]=None ) -> list[list[float]]:
	"""
	Evalua las funciones BPR segun el flujo y T0.
	"""
	dim = len(G.t0);
	if ( preflow == None ): preflow = [[0 for _ in range(dim)] for _ in range(dim)]

	costMatrix = [[ 0 for _ in range(dim)] for _ in range(dim) ];
	for rowInd in range(dim):
		for colInd in range(dim):
			if ( G.t0[rowInd][colInd] == 0 ): continue;
			totalFlow = flowMatrix[rowInd][colInd] + preflow[rowInd][colInd];
			costMatrix[rowInd][colInd] = evaluateBPR( totalFlow, G.t0[rowInd][colInd], G.cap[rowInd][colInd], G.rt[rowInd][colInd] );
	return costMatrix;

def calcGap( costMatrix:list[list[float]], flowMatrix:list[list[float]], guessMatrix:list[list[float]] ) -> float :
	"""
	Calculo la relative gap del sistema. Este criterio fue recomendado en:
	https://www.aequilibrae.com/python/latest/modeling_with_aequilibrae/static_traffic_assignment/multi_class_equilibrium.html
	"""
	dim:int = len(costMatrix);
	fullCost:float=0; aonCost:float = 0;
	for u in range(dim):
		for v in range(dim):
			fullCost += costMatrix[u][v]*flowMatrix[u][v]
			aonCost += costMatrix[u][v]*guessMatrix[u][v]
	return 0 if fullCost == 0 else abs(fullCost-aonCost)/fullCost;

def frank_wolfe( G:Graph, listOD:list[tuple], preflow:list[list[float]]=None, epsilon:float=1e-6, maxIter:int=float("inf"), testing:bool=False ):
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
	dim = len(G.t0);
	if ( preflow == None ): preflow = [[0 for _ in range(dim)] for _ in range(dim)]

	# hago la primera asignación de flujo
	firstCostMatrix = getCostMatrix( G, [[0 for _ in range(dim)] for _ in range(dim)], preflow );
	flowMatrix = minimizationOracle( firstCostMatrix , listOD );
	
	relative_gap = float("inf")
	gamma = float("inf") # es importante añadirlo a las condiciones, pues cuando gamma==0, el flujo no vuelve a cambiar
	counter=0
	while ( not epsilon >= relative_gap and gamma > 0 and counter < maxIter ):
		# resuelvo el subproblema lineal de minimizacion
		costMatrix = getCostMatrix(G,flowMatrix,preflow)
		guessMatrix = minimizationOracle( costMatrix, listOD );

		# encuentro el gamma optimo
		gamma = minimizeMerge( flowMatrix, guessMatrix, preflow, G, epsilon**2, maxIter );

		# Calculo el nuevo flujo resultado de xq + gamma*(pq-xq) donde pq es el flujo auxiliar
		for rowInd in range(dim):
			for colInd in range(dim):
				flowMatrix[rowInd][colInd] = flowMatrix[rowInd][colInd]+gamma*(guessMatrix[rowInd][colInd]-flowMatrix[rowInd][colInd]);

		# calculo el costo total para evaluar la convergencia
		relative_gap = calcGap( costMatrix, flowMatrix, guessMatrix );
		counter += 1;
	# para retornar 'counter' en caso de que se pida
	res = flowMatrix if not testing else (flowMatrix,counter);
	return res;

def main():
	MImpedanciaT0 = [
	[0,2,0,2,3,0,0,0,0],
	[2,0,2,0,1,0,0,0,0],
	[0,2,0,0,0,2,0,0,0],
	[2,0,0,0,1,0,3,0,0],
	[3,1,0,1,0,2,0,2,2],
	[0,0,2,0,2,0,0,0,1],
	[0,0,0,3,0,0,0,4,0],
	[0,0,0,0,2,0,4,0,1],
	[0,0,0,0,2,1,0,1,0]];
	"""MImpedanciaT0=[
	[0,1,2,3,0],
	[1,0,0,0,1],
	[2,0,0,0,2],
	[3,0,0,0,3],
	[0,1,2,3,0]
	]"""
	dim = len(MImpedanciaT0)
	mCapacidad = [[15 for _ in range(dim)] for _ in range(dim)]
	res = frank_wolfe(MImpedanciaT0, mCapacidad, [(0,8,10)], epsilon=1e-6)
	print(res);
	cst=getCostMatrix(MImpedanciaT0, mCapacidad, res);
	print(cst);

if __name__ == '__main__':
	main()
