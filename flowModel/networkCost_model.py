"""
Autor: Oscar Vargas Pabon

Implemento las cosas directamente relacionadas al modelo de vulnerabilidad
"""

import __init__
from conjFrankWolfe import conjugate_frankWolfe
from frank_wolfe import frank_wolfe, getCostMatrix
from numericalMethodsAndFunctions import evaluateBPR
from network import Graph, Objective
from pathAlgorithm import dijkstra

############################################################
########## constantes asumiendo agua para 3 dias ###########
############################################################

toneladaPorCamion = 28; # tonelada cargada por camion
costoPorToneladaPorKm = 0.5 # costo en dolares de mover una tonelada un kilometro
personaPorCamion = 28000/45; # cantidad de personas beneficiadas por cada camion

# funcion de costo de privacion por persona
a = 0.0216255; b = 0.052425; c = 0.8272;
DeprivationFunction = lambda t : a*t**2 + b*t + c

identificadorFuncionActual=str(a)+" T^2 * "+str(b)+" T * " +str(c); # nomas para imprimir más rato
# a,b,c estan en dolares

def getPathCost( flowMatrix:list[list[float]], costMatrix:list[list[float]], O:int, D:int ) -> float:
	"""
	Parameters
	----------
	flowMatrix : Matriz de flujo 
	costMatrix : Matriz del costo
	O : vertice de origen
	D : vertice de destino

	Returns
	-------
	El costo de un camino entre O y D (este camino no tiene ninguna propiedad particular)
	Retorna -1 si no existe ninguno
	"""
	dim = len(flowMatrix)
	vis = [-1 for _ in range(dim)]
	stack = [O]
	vis[O] = 0
	while ( vis[D] == -1 and len(stack) > 0 ):
		act = stack.pop();
		for edge in range(dim):
			if ( flowMatrix[act][edge] > 0 and vis[edge] == -1 ):
				vis[edge] = vis[act] + costMatrix[act][edge];
				stack.append( edge );
	return vis[D];

def sparseMat( mat:list[list[float]] ) -> list[tuple[float]]:
	"""
	Crea una lista con (row,col,mat[row][col]) para todos los valores no nulos de la matriz

	Nota:
		Esta ordenado ascendentemente primero por los 'row' y luego por los 'col'
	"""
	res=[];
	for row in range(len(mat)):
		for col in range(len(mat[row])):
			if ( mat[row][col]>0 ):
				res.append( (row,col,mat[row][col]) );
	return res;

def costoLogisticoTotal( flowMatrix:list[list[float]],preflow, dist:list[list[float]] ) -> float:
	"""
	Calcula el CostoLogisticoTotal segun lo descrito en el reporte (separado por arista/via)

	Parameters
	----------
	flowMatrix : Matriz de flujo 
	dist : tiene la distancia de cada arco en km
	"""
	dim:int = len(flowMatrix);
	res:float = 0;
	for u in range(dim):
		for v in range(dim):
			if( flowMatrix[u][v]+1e-2 < preflow[u][v]  ):print(flowMatrix[u][v],preflow[u][v]);
			res += (flowMatrix[u][v]-preflow[u][v])*toneladaPorCamion*costoPorToneladaPorKm
			#res += flowMatrix[u][v]*dist[u][v]*toneladaPorCamion*costoPorToneladaPorKm;
	return res;

def costoPrivacionTotal( timeCost:list[list[float]], obj:Objective ) -> float:
	"""
	Calcula el CostoPrivacionTotal segun lo descrito en el reporte (separado por par OD)

	Parameters
	----------
	timeCost : matriz que contiene el costo en tiempo de transitar la arista/via (esto es despues de la BPR)
	obj: los objetivos. Esto tiene la demanda del flujo, del preflujo y el delay para cada OD.
	"""
	listOD = sparseMat( obj.dem )
	dim:int = len(listOD)
	
	# calcular el tiempo para ambos
	transport_time = [ -1 for _ in range(dim)]
	lst:int=0; dijks_obj = set()
	for ind in range(dim+1):
		if ( ind == dim or listOD[ind][0] != listOD[lst][0] ):
			dist,_,_=dijkstra( timeCost, listOD[lst][0], dijks_obj );
			for ind2 in range(lst,ind):
				transport_time[ind2] = dist[listOD[ind2][1]]
			dijks_obj = set(); lst = ind;
		if ( ind < dim ):
			dijks_obj.add( listOD[ind][1] )

	res:float = 0;
	for ind in range(dim):
		O,D,Demand = listOD[ind]
		res += DeprivationFunction( transport_time[ind]+obj.delay[O][D] ) * personaPorCamion * obj.dem[O][D]
		
		"""# aserto
		dist,_,_=dijkstra(timeCost,O,D)
		if ( dist[D] != transport_time[ind] ):print(dist[D],transport_time[ind])
		assert( dist[D] == transport_time[ind] );"""
	"""
	for O in range(dim):
		for D in range(dim):
			if ( obj.dem[O][D] <= 0 ): continue;
			T = getPathCost( flowMatrix, timeCost, O, D );
			res += DeprivationFunction( T+obj.delay[O][D] ) * personaPorCamion * obj.dem[O][D];
	"""
	return res;

def costoTotalScenario( scenario:list[tuple], obj:Objective, G:Graph, maxIter:int=float('inf'),epsilon:float=1e-6, algorithm:str="CFW", allData:bool=False ) -> float:
	"""
	Parameters
	----------
	scenario : Una lista de las aristas irrumpidas en el escenario que se esta evaluando
	obj: los objetivos. Esto tiene la demanda del flujo, del preflujo y el delay para cada OD.
	G : el grafo. ( tiene informacion como la capacidad, el t0, el tiempo de reparacion y la distancia)
	maxIter: La cantidad maxima de iteraciones a ejecutar en cada subproblema de Equilibrio de Usuario
	epsilon: La precicion a calcular el subproblema de Equilibrio de Usuario
	algorithm : una cadena ["FW","CFW"] que determina el algoritmo de UE a usar

	Returns
	-------
	El costo total del sistema para un escenario.
	"""
	# guarda los pesos de las aristas que hacen parte del escenario
	scenarioEdges=[None for _ in range(len(scenario))]
	for ind in range(len(scenario)):
		u,v=scenario[ind];
		scenarioEdges[ind] = (G.t0[u][v],G.dist[u][v],G.cap[u][v],G.rt[u][v] );
		G.t0[u][v], G.dist[u][v], G.cap[u][v], G.rt[u][v] =0,0,0,0;

	if ( algorithm == "FW" ): UE_solver = frank_wolfe
	elif( algorithm == "CFW" ): UE_solver=conjugate_frankWolfe
	"""
	# calculo el preflujo
	preflow = UE_solver( G, sparseMat(obj.predem), maxIter=maxIter, epsilon=epsilon );

	# calculo el coste de viaje mediante el algoritmo frank_wolfe
	flowMatrix = UE_solver( G, sparseMat(obj.dem), preflow=preflow, maxIter=maxIter,epsilon=epsilon );
	"""
	# idea de calcular uniendo las demandas
	joinedDemand = [[obj.dem[u][v]+obj.predem[u][v] for v in range(len(obj.dem))] for u in range(len(obj.dem))]
	preflow = UE_solver(G, sparseMat(obj.predem),maxIter=maxIter,epsilon=epsilon )
	flowMatrix = UE_solver( G, sparseMat(joinedDemand), maxIter=maxIter,epsilon=epsilon )
	

	timeCost = getCostMatrix( G, flowMatrix, preflow );
	# calcula el costo total del escenario
	costoLogistico = costoLogisticoTotal(flowMatrix,preflow, G.dist)
	costoPrivacion = costoPrivacionTotal(timeCost,obj)
	costoTotal = costoLogistico + costoPrivacion;

	# Restaura mImpedanciaT0 para que no afecte esta matriz por fuera de la funcion
	for ind in range(len(scenario)):
		u,v=scenario[ind];
		G.t0[u][v], G.dist[u][v], G.cap[u][v], G.rt[u][v] = scenarioEdges[ind];
		assert( flowMatrix[u][v] == 0 )
	res = (costoTotal,costoLogistico,costoPrivacion) if allData else costoTotal
	return res;

def scenario_index( G:Graph, obj:Objective, scenarios, maxIter:int=float('inf'),epsilon:float=1e-6, algorithm:str="CFW",allData:bool=False ):
	"""
	Parameters
	----------
	G : el grafo. ( tiene informacion como la capacidad, el t0, el tiempo de reparacion y la distancia)
	obj: los objetivos. Esto tiene la demanda del flujo, del preflujo y el delay para cada OD.
	cantArcos : la cantidad de arcos que debe tener cada escenario.
	scenarios : un iterable en donde cada elemento tiene un escenario a calcular
	maxIter: La cantidad maxima de iteraciones a ejecutar en cada subproblema de Equilibrio de Usuario
	epsilon: La precicion a calcular el subproblema de Equilibrio de Usuario

	Returns
	-------
	[(Escenario,Costo)...] donde 
			Escenario := ((u,v),...) y (u,v) es una arista irrumpida por el escenario.
			Costo es el costo del escenario, relativo al sistema base(sin aristas irrumpidas).
	"""
	dim = len(G.t0)
	demCopy = [[0 for _ in range(dim)] for _ in range(dim)]
	for O in range(dim):
		for D in range(dim):
			demCopy[O][D] = obj.dem[O][D]
			obj.dem[O][D] = (obj.dem[O][D])/personaPorCamion
	
	# Calculo el costo Total del sistema base
	ret_val= costoTotalScenario( (), obj, G, maxIter=maxIter,epsilon=epsilon, algorithm=algorithm,allData=allData );
	costoTotSistemaBase = ret_val[0] if allData else ret_val
	
	dat = [((),(-1,ret_val[0],ret_val[1],ret_val[2]))] if allData else [];
	for scen in scenarios:
		# Calculo el costo total del escenario
		ret_val = costoTotalScenario( scen, obj, G, maxIter=maxIter,epsilon=epsilon,algorithm=algorithm,allData=allData );
		costoTotSistemaEscenario = ret_val[0] if allData else ret_val
		
		index = (costoTotSistemaEscenario-costoTotSistemaBase)/costoTotSistemaBase
		carga = (index,ret_val[0],ret_val[1],ret_val[2]) if allData else index

		dat.append((scen,carga))
	obj.dem = demCopy;
	return dat;

if __name__ == '__main__':
	pass