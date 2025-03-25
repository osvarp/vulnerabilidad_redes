"""
Autor: Oscar Vargas Pabon

Implemento las cosas directamente relacionadas al modelo de vulnerabilidad
"""
import math
from multiprocessing import Process,Queue

from model.conjFrankWolfe import conjugate_frankWolfe
from model.frank_wolfe import frank_wolfe, getCostMatrix
from model.numericalMethodsAndFunctions import evaluateBPR
from utils.network import Graph, Objective
from utils.pathAlgorithm import dijkstra


############################################################
########## constantes asumiendo agua para 3 dias ###########
############################################################

toneladaPorCamion = 28; # tonelada cargada por camion
costoPorToneladaPorKm = 0.5 # costo en dolares de mover una tonelada un kilometro
personaPorCamion = 28000/45; # cantidad de personas beneficiadas por cada camion

#costoPorTonHr = 0.180 # costo en dolares de transportar 1 tonelada por 1 hora _ tomado de
equivalenciaCamionAuto = 2.5 # 2.5 autos = 1 camion _ autos/camion
dolar_pesos = 4366.47 # dolar_pesos pesos = 1 dolar _ valor tomado el dia 10/12/2024
VSTV = 9000/dolar_pesos # Valor Subjetivo del Tiempo de Viaje en dolares/hora _ el valor es 150 pesos/minuto
# 150 peso/min * 60 min/hora * 1/dolar_pesos dolares/peso


# funcion de costo de privacion por persona
a = 0.0216255; b = 0.052425; c = 0.8272;
DeprivationFunction = lambda t : a*(t**2) + b*t + c

identificadorFuncionActual=str(a)+" T^2 * "+str(b)+" T * " +str(c); # nomas para imprimir más rato
# a,b,c estan en dolares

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
def findTravelTime( timeCost:list[list[float]], listOD:list[tuple] ) -> list[float]:
	"""
	Calcula el tiempo de viaje para todos los pares OD almacenados en 'listOD'.
	Esta funcion trabaja ejecutando tantos dijkstra como origenes de 'listOD'

	Parameters
	----------
	timeCost : timeCost[u][v] = BPR evaluada con los datos del arco (u,v)
	listOD : [(O_1,D_1,Demand_1),...,(O_k,D_k,Demand_k)]
	"""
	dim:int = len(listOD)
	# calcular el tiempo para ambos
	travelTime = [ -1 for _ in range(dim)]
	lst:int=0; dijks_obj = set()
	for ind in range(dim+1):
		if ( ind == dim or listOD[ind][0] != listOD[lst][0] ):
			dist,_,_=dijkstra( timeCost, listOD[lst][0], dijks_obj );
			for ind2 in range(lst,ind):
				travelTime[ind2] = dist[listOD[ind2][1]]
			dijks_obj = set(); lst = ind;
		if ( ind < dim ):
			dijks_obj.add( listOD[ind][1] )
	return travelTime;

def costoTransporteTotal( timeCost:list[list[float]], flowMatrix:list[list[float]], preTimeCost:list[list[float]], preflow:list[list[float]] ) -> float :
	"""
	Calcula el costo de la asignacion de carga sobre el sistema vial

	Parameters
	----------
	timeCost BPR evaluada sobre 'flowMatrix'
	flowMatrix : el flujo que combina la carga de la estrategia con el de precarga ( a priori )
	preTimeCost : BPR evaluada sobre 'preflow'
	preflow : el flujo de precarga (a priori) del sistema
	
	Notes
	-----
		* timeCost, preTimeCost entran en horas/auto
		* flowMatrix, preflow entran en autos (la carga de la estrategia esta transformada a autos para la asignacion UE)
		* VSTV esta en dolares/hora
	"""
	dim:int = len(flowMatrix)
	TT1:float = 0; TT2:float = 0;
	for u in range(dim):
		for v in range(dim):
			TT1 += preTimeCost[u][v] * preflow[u][v];
			TT2 += timeCost[u][v] * flowMatrix[u][v];
	res:float = (TT2-TT1)*VSTV;
	return res;

def costoLogisticoTotal( flowMatrix:list[list[float]], preflowMatrix:list[list[float]], distanceCost:list[list[float]] ) -> float:
	"""
	Calcula el CostoLogisticoTotal segun lo descrito en el reporte (separado por arista/via)

	Parameters
	----------
	flowMatrix : Matriz del flujo de la asignacion y el flujo particular
	preflowMatrix : Matriz del flujo particular (preflujo)
	distanceCost : tiene la distancia de cada arco
	"""
	dim:int = len(flowMatrix);

	res:float = 0;
	for u in range(dim):
		for v in range(dim):
			#                     auto                    / (auto/camion)        *     km           *  (ton/camion)   *  ($/(ton*km))
			res += (flowMatrix[u][v]-preflowMatrix[u][v])/equivalenciaCamionAuto *distanceCost[u][v]*toneladaPorCamion*costoPorToneladaPorKm;
	return res;

def costoPrivacionTotal( listOD:list[tuple], travelTime:list[float], delay:list[list[float]] ) -> float:
	"""
	Calcula el CostoPrivacionTotal segun lo descrito en el reporte (separado por par OD)

	Parameters
	----------
	listOD : [(O_1,D_1,Demand_1),...,(O_k,D_k,Demand_k)]
	travelTime: travelTime[i] contiene el tiempo de ir de listOD[i][0] a listOD[i][1]
	delay : el delay de los pares para que inicie a ejecutarse la estrategia de distribucion

	Notes
	-----
		* travelTime, delay entra en horas (siendo muy estrictos, travelTime esta en horas/auto para 
			un camino, pero como asumimos equilibrio, esto se puede ver como horas del par OD)
		* Demand_i esta en camiones OD.
		* DeprivationFunction : Horas -> US$/persona
	"""
	dim:int = len(listOD)

	res:float = 0; tmp=0;
	for ind in range(dim):
		O,D,Demand = listOD[ind]
		res += DeprivationFunction( travelTime[ind]+delay[O][D] ) * personaPorCamion * Demand
	return res;

def costoTotalScenario( scenario:list[tuple], obj:Objective, G:Graph, maxIter:int=float('inf'),epsilon:float=1e-6, algorithm:str="CFW" ) -> float:
	"""
	Parameters
	----------
	scenario : Una lista de las aristas irrumpidas en el escenario que se esta evaluando
	obj: los objetivos. Esto tiene la demanda del flujo, del preflujo y el delay para cada OD.
	G : el grafo. ( tiene informacion como la capacidad, el t0, el tiempo de reparacion y la distancia)
	maxIter: La cantidad maxima de iteraciones a ejecutar en cada subproblema de Equilibrio de Usuario
	epsilon: La precicion/tolerancia a calcular el subproblema de Equilibrio de Usuario
	algorithm : indica el algoritmo para calcular el UE. Opciones: "FW" Frank-Wolfe, "CFW" Conjugate Frank-Wolfe

	Returns
	-------
	( costo de transporte, costo logistico, costo de privacion ) para el escenario ingresado

	Notes
	-----
		* obj.dem entra en camiones
		* obj.predem entra en autos
		* obj.delay, G.t0, G.rt entra en horas
		* G.cap entra en autos/hora
	"""
	dim:int = len(G.t0)
	# guarda los pesos de las aristas que hacen parte del escenario
	scenarioEdges=[None for _ in range(len(scenario))]
	for ind in range(len(scenario)):
		u,v=scenario[ind];
		scenarioEdges[ind] = (G.t0[u][v],G.dist[u][v],G.cap[u][v],G.rt[u][v] );
		G.t0[u][v], G.dist[u][v], G.cap[u][v], G.rt[u][v] =0,0,0,0;

	if ( algorithm == "FW" ): UE_solver = lambda G,od: frank_wolfe(G,od,maxIter=maxIter,epsilon=epsilon)
	elif( algorithm == "CFW" ): UE_solver= lambda G, od: conjugate_frankWolfe(G,od, maxIter=maxIter,epsilon=epsilon)
	elif ( algorithm == "min-dist"): UE_solver=lambda G,od: frank_wolfe(G,od,maxIter=-1)
	else: assert False, "No se que algoritmo es: %s" %(algorithm)

	# Nota: joinedDemand tiene ya transformado a autos la demanda de obj.dem
	joinedDemand = [[obj.dem[u][v]*equivalenciaCamionAuto +obj.predem[u][v] for v in range(dim)] for u in range(dim)]
	preflow = UE_solver(G, sparseMat(obj.predem) )
	flowMatrix = UE_solver( G, sparseMat(joinedDemand) )
	# preflow y flowMatrix tiene la demanda en autos

	"""
	# para hacer display de flujos
	from visualization import displayFromDat,create_clean_xlsx,writeTable
	dat = []
	for i in range(dim):
		for j in range(dim):
			if ( G.t0[i][j] > 0 ):
				dat.append(([(i,j)],flowMatrix[i][j]/equivalenciaCamionAuto))
	name = "flow_base" if len(scenario)==0 else "flow_"+str(scenario[0][0]+1)+"_"+str(scenario[0][1]+1)+'_'
	create_clean_xlsx( "outFiles\\flow_mats.xlsx", name )
	writeTable( "outFiles\\flow_mats.xlsx", [[flowMatrix[i][j]/equivalenciaCamionAuto for j in range(dim)] for i in range(dim)], (1,1),name, "matriz de flujos en camiones", indexation=True )
	displayFromDat(dat ,obj.dem,dim, filePrefix="outFiles\\"+name, openPyvis=False)
	"""
	

	# la matriz de tiempos (BPR evaluada)
	preTimeCost = getCostMatrix( G, preflow );
	timeCost = getCostMatrix( G, flowMatrix );

	# los tiempos de viaje por par OD
	listOD = sparseMat( obj.dem );
	travelTime = findTravelTime( timeCost, listOD );

	# calcula el costo total del escenario
	costoTransporte = costoTransporteTotal(timeCost, flowMatrix, preTimeCost, preflow );
	costoLogistico = costoLogisticoTotal( flowMatrix, preflow, G.dist );
	costoPrivacion = costoPrivacionTotal( listOD, travelTime, obj.delay );

	# Restaura mImpedanciaT0 para que no afecte esta matriz por fuera de la funcion
	for ind in range(len(scenario)):
		u,v=scenario[ind];
		G.t0[u][v], G.dist[u][v], G.cap[u][v], G.rt[u][v] = scenarioEdges[ind];
		assert( flowMatrix[u][v] == 0 )
	return (costoTransporte,costoLogistico,costoPrivacion) 

def calc_scenarios_cost( G:Graph, obj:Objective, scenarios, maxIter:int, epsilon:float, algorithm:str):
	"""
	Utiliza invoca iterativamente a 'costoTotalScenario' y de esta manera
		evalua los costes de todos los escenarios
	"""
	res = []
	for scen in scenarios:
		# Calculo el costo total del escenario
		ret_val = costoTotalScenario( scen, obj, G, maxIter=maxIter,epsilon=epsilon,algorithm=algorithm );
		res.append( (scen,ret_val) );
	return res;

def costoTotalScenario_paral( G:Graph,obj:Objective,scen,maxIter:int,epsilon:float,algorithm:str, q:Queue ):
	"""
	El unico proposito de esta funcion es retornarle a 'calc_scenarios_cost_paral' 
		mediante la cola de multiprocessing.Queue los datos computados en el caso
	"""
	ret_val = costoTotalScenario( scen, obj, G, maxIter=maxIter,epsilon=epsilon,algorithm=algorithm );
	q.put( (scen,ret_val) );
def calc_scenarios_cost_paral( G:Graph, obj:Objective, scenarios, maxIter:int, epsilon:float, algorithm:str):
	"""
	Utiliza multiprocessing para paralelizar las invocaciones a 'costoTotalScenario' y de esta manera
		evaluar los costes de todos los escenarios
	"""
	q = Queue();
	proc = []
	for scen in scenarios:
		p = Process(target = costoTotalScenario_paral, args=(G.copy(),obj.copy(),scen,maxIter,epsilon,algorithm,q,));
		proc.append(p)
		p.start()
	for p in proc:
		p.join()
	res = []
	while ( not q.empty() ):
		res.append( q.get() )
	return res;

def scenario_index( G:Graph, obj:Objective, scenarios, maxIter:int=float('inf'),epsilon:float=1e-6, algorithm:str="CFW", paral:bool=True, toIndex:set[str]={"transp","logi","priv"}, allData:bool=False ):
	"""
	Parameters
	----------
	G : el grafo. ( tiene informacion como la capacidad, el t0, el tiempo de reparacion y la distancia)
	obj: los objetivos. Esto tiene la demanda del flujo, del preflujo y el delay para cada OD.
	cantArcos : la cantidad de arcos que debe tener cada escenario.
	scenarios : un iterable en donde cada elemento tiene un escenario a calcular
	maxIter: La cantidad maxima de iteraciones a ejecutar en cada subproblema de Equilibrio de Usuario
	epsilon: La precicion/tolerancia a calcular el subproblema de Equilibrio de Usuario
	algorithm : indica el algoritmo para calcular el UE. Opciones: "FW" Frank-Wolfe, "CFW" Conjugate Frank-Wolfe
	paral : indica si se ejecutara en paralelo el algoritmo
	toIndex : un set que contiene cadenas que representan los costos que se han de agregar para hallar
				el indice de un escenario. 'transp' representa el costo de transporte, 'logi' representa
				el costo logistico, y 'priv' representa el costo de privacion.
	allData : 'True' si queremos que retorne costo social,transporte,privacion,...
				'False' si solo queremos que retorne el indicador

	Returns
	-------
	[(Escenario,Costo)...] donde 
			Escenario := ((u,v),...) y (u,v) es una arista irrumpida por el escenario.
			Costo es el costo del escenario, relativo al sistema base(sin aristas irrumpidas).
	Notes
	-----
		* obj.dem entra en personas beneficiadas
		* obj.predem entra en autos
		* obj.delay, G.t0, G.rt entran en horas
		* G.cap entran en autos/hora
	"""
	def costoTot( costos:tuple[float] ) -> float:
		"""
		Calcula el costo total de un escenario dados los costos generados por 'costoTotalEscenario'
		"""
		res:float=0;
		if ( "transp" in toIndex ): res += costos[0];
		if ( "logi" in toIndex ): res += costos[1];
		if ( "priv" in toIndex ): res += costos[2];
		return res;

	dim = len(G.t0)
	demCopy = [[0 for _ in range(dim)] for _ in range(dim)]
	for O in range(dim):
		for D in range(dim):
			demCopy[O][D] = obj.dem[O][D]
			obj.dem[O][D] = (obj.dem[O][D])/personaPorCamion ;

	tmp_rt = G.rt; # una copia, pues el escenario base asume todos los tiempos de rehabilitacion como 0
	G.rt = [[0 for _ in range(dim)] for _ in range(dim)]
	
	# Calculo el costo Total del sistema base
	ret_val= costoTotalScenario( (), obj, G, maxIter=maxIter,epsilon=epsilon, algorithm=algorithm );
	costoTotSistemaBase = costoTot( ret_val )

	G.rt = tmp_rt # regreso estos datos a su lugar

	if ( paral ):
		my_calc_scenarios_cost = calc_scenarios_cost_paral
	else:
		my_calc_scenarios_cost = calc_scenarios_cost
	
	dat = [((),(-1,ret_val[0],ret_val[1],ret_val[2]))] if allData else [];
	for scen, ret_val in my_calc_scenarios_cost( G, obj, scenarios, maxIter, epsilon, algorithm ):
		costoTotSistemaEscenario = costoTot( ret_val )
		
		index = (costoTotSistemaEscenario-costoTotSistemaBase)/costoTotSistemaBase
		carga = (index, ret_val[0],ret_val[1],ret_val[2]) if allData else index

		dat.append((scen,carga))
	obj.dem = demCopy;
	return dat;

if __name__ == '__main__':
	pass