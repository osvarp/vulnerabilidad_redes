"""
Autor: Oscar Vargas Pabon

Las implementaciones para que el modelo pueda calcular los costes dado un sistema vial
"""
from sys import maxsize as int_max_size
from model.conjFrankWolfe import conjugate_frankWolfe
from model.frank_wolfe import frank_wolfe, getCostMatrix
from utils.network import Graph, Objective
from utils.pathAlgorithm import dijkstra
from config.constants import ModelConfig
from typing import Optional

def findTravelTime(G:Graph, timeCost:list[float], listOD:list[tuple] ) -> list[float]:
    """
	Calcula el tiempo de viaje para todos los pares OD almacenados en 'listOD'.
	Esta funcion trabaja ejecutando tantos dijkstra como origenes de 'listOD'

	Parameters
	----------
	timeCost : timeCost[u][v] = BPR evaluada con los datos del arco (u,v)
	listOD : [(O_1,D_1,Demand_1),...,(O_k,D_k,Demand_k)]
	"""
    dim: int = len(listOD)
    if dim == 0:
        return []
    # calcular el tiempo para ambos
    travelTime = [-1.0 for _ in range(dim)]
    lst: int = 0
    dijks_obj = set()
    for ind in range(dim + 1):
        if ind == dim or listOD[ind][0] != listOD[lst][0]:  # O1!=O2
            # Dijkstra doesn't return three things
            dist, _, _ = dijkstra(G.adj, G.edg, timeCost, listOD[lst][0], dijks_obj)
            for ind2 in range(lst, ind):
                travelTime[ind2] = dist[listOD[ind2][1]]
            dijks_obj = set()
            lst = ind
        if ind < dim:
            dijks_obj.add(listOD[ind][1])  # D
    return travelTime


def costoTransporteTotal(
		timeCost: list[float],
		flow: list[float],
		preTimeCost: list[float],
		preflow: list[float],
		config: Optional[ModelConfig] = None) -> float:
    """
    Calcula el costo de la asignacion de carga sobre el sistema vial

    Parameters
    ----------
    timeCost BPR evaluada sobre 'flow'
    flow : el flujo que combina la carga de la estrategia con el de precarga ( a priori )
    preTimeCost : BPR evaluada sobre 'preflow'
    preflow : el flujo de precarga (a priori) del sistema
    config : Configuration object with model constants. If None, uses default values.

    Notes
    -----
            * timeCost, preTimeCost entran en horas/auto
            * flow, preflow entran en autos (la carga de la estrategia esta transformada a autos para la asignacion UE)
            * VSTV esta en dolares/hora
    """
    if config is None:
        config = ModelConfig()
    
    edim:int = len(flow)
    TT1:float = 0; TT2:float = 0;
    for eind in range(edim):
        TT1 += preTimeCost[eind] * preflow[eind];
        TT2 += timeCost[eind] * flow[eind];
    res:float = (TT2-TT1)*config.vstv;
    return res;


def costoLogisticoTotal(
		flow: list[float],
		preflow: list[float],
		distanceCost: list[float],
		config: Optional[ModelConfig] = None) -> float:
    """
    Calcula el CostoLogisticoTotal segun lo descrito en el reporte (separado por arista/via)

    Parameters
    ----------
    flow : Matriz del flujo de la asignacion y el flujo particular
    preflow : Matriz del flujo particular (preflujo)
    distanceCost : tiene la distancia de cada arco
    config : Configuration object with model constants. If None, uses default values.
    """
    if config is None:
        config = ModelConfig()
    
    edim:int = len(flow);

    res:float = 0;
    for eind in range(edim):
        #                     auto                    / (auto/camion)        *     km           *  (ton/camion)   *  ($/(ton*km))
        res += (flow[eind]-preflow[eind])/config.truck_car_equivalence *distanceCost[eind]*config.tons_per_truck*config.cost_per_ton_per_km;
    return res;


def costoPrivacionTotal(listOD:list[tuple], travelTime:list[float], config: Optional[ModelConfig] = None ) -> float:
	"""
	Calcula el CostoPrivacionTotal segun lo descrito en el reporte (separado por par OD)

	Parameters
	----------
	listOD : [(O_1,D_1,Demand_1),...,(O_k,D_k,Demand_k)]
	travelTime: travelTime[i] contiene el tiempo de ir de listOD[i][0] a listOD[i][1]
	delay : el delay de los pares para que inicie a ejecutarse la estrategia de distribucion
	config : Configuration object with model constants. If None, uses default values.

	Notes
	-----
		* travelTime, delay entra en horas (siendo muy estrictos, travelTime esta en horas/auto para 
			un camino, pero como asumimos equilibrio, esto se puede ver como horas del par OD)
		* Demand_i esta en camiones OD.
		* DeprivationFunction : Horas -> US$/persona
	"""
	if config is None:
		config = ModelConfig()
		
	dim:int = len(listOD)

	res:float = 0; tmp=0;
	for ind in range(dim):
		O,D,demand, delay = listOD[ind]
		#                    (deprFun( time ) -> $/person)  *  person/truck    * truck
		res += config.deprivation_function( travelTime[ind]+delay ) * config.persons_per_truck * demand
	return res;


def demand_joiner(listOD:list[tuple], prelistOD:list[tuple], config: Optional[ModelConfig] = None ) -> list[tuple]:
	"""
	Une las demandas de la estrategia de distribucion y la precarga del sistema.
		Notar que las demandas de listOD entran en camiones, mientras que las de 
		prelistOD entran en vehiculos(carros)
	Notar que se asume que los dos arreglos estan ordenados ascendentemente en (O,D)

	Parameters
	----------
	* listOD : [(O_1,D_1,demand_1,delay_1),...,(O_k,D_k,demand_k,delay_k)] donde
				O_i es el nodo de origen, D_i el de destino, demand_i es la cantidad
				de camiones a enviar entre O_i y D_i.
	* prelistOD : [(O_1,D_1,demand_1),...,(O_k,D_k,demand_k)] donde
				O_i es el nodo de origen, D_i el de destino, demand_i es la cantidad
				de vehiculos(carros) a enviar entre O_i y D_i.
	* config : Configuration object with model constants. If None, uses default values.
	Notes
	-----
	* Se asume que los dos arreglos estan ordenados ascendentemente en (O,D)
	"""
	if config is None:
		config = ModelConfig()
		
	res=[]
	i1 = 0; i2 = 0;
	while ( i1 < len(listOD) and i2 < len(prelistOD) ):
		if  (  listOD[i1][0] < prelistOD[i2][0]  ):
			#         O1     <       O2
			res.append( (listOD[i1][0], listOD[i1][1], listOD[i1][2]*config.truck_car_equivalence) )
			i1 += 1
		elif ( listOD[i1][0] > prelistOD[i2][0] ):
			#        O1      >       O2
			res.append( (prelistOD[i2][0], prelistOD[i2][1],prelistOD[i2][2]) )
			i2 += 1
		elif ( listOD[i1][1] < prelistOD[i2][1] ):
			#        D1      <       D2         and O1==O2
			res.append( (listOD[i1][0], listOD[i1][1], listOD[i1][2]*config.truck_car_equivalence) )
			i1 += 1
		elif ( listOD[i1][1] > prelistOD[i2][1] ):
			#        D1      >       D2         and O1==O2
			res.append( (prelistOD[i2][0], prelistOD[i2][1],prelistOD[i2][2]) )
			i2 += 1
		else:
			# O1==O2 and D1==D2
			res.append( (prelistOD[i2][0], prelistOD[i2][1],prelistOD[i2][2]+listOD[i1][2]*config.truck_car_equivalence) )
			i1 += 1; i2 += 1;
	while ( i1 < len(listOD) ):
		res.append( (listOD[i1][0], listOD[i1][1], listOD[i1][2]*config.truck_car_equivalence) )
		i1 += 1;
	while ( i2 < len(prelistOD) ):
		res.append( (prelistOD[i2][0], prelistOD[i2][1],prelistOD[i2][2]) )
		i2 += 1;
	return res;

def costoTotalSistema( G:Graph,
                       obj:Objective,
                       config: Optional[ModelConfig] = None,
                       maxIter:int=int_max_size,
                       epsilon:float=1e-6,
                       algorithm:str="CFW" ) -> tuple[float,float,float]:
	"""
	Parameters
	----------
	G : el grafo. ( tiene informacion como la capacidad, el t0, el tiempo de reparacion y la distancia)
	obj: los objetivos. Esto tiene la demanda del flujo, del preflujo y el delay para cada OD.
	config : Configuration object with model constants. If None, uses default values.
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
	if config is None:
		config = ModelConfig()
	
	obj.order(); # de esto depende la correctitud de algunas funciones (como demand_joiner o cosas de frank_wolfe)
	dim:int = len(G.adj); edim:int = len(G.edg);

	if ( algorithm == "FW" ): UE_solver = lambda G,od: frank_wolfe(G,od,maxIter=maxIter,epsilon=epsilon,config=config)
	elif( algorithm == "CFW" ): UE_solver= lambda G, od: conjugate_frankWolfe(G,od, maxIter=maxIter,epsilon=epsilon,config=config)
	elif ( algorithm == "min-dist"): UE_solver=lambda G,od: frank_wolfe(G,od,maxIter=-1,config=config)
	else: assert False, "Algorithm not recognized: %s" %(algorithm)

	# Nota: joinedDemand tiene ya transformado a autos la demanda de obj.dem
	# preflow y flow tiene el flujo en autos
	# Extract flow matrix from potentially different return types
	preflow_result = UE_solver(G, obj.predem)
	flow_result = UE_solver(G, demand_joiner(obj.dem, obj.predem, config))

	if isinstance(preflow_result, tuple):
		preflow = preflow_result[0] 
  		# Extract flow matrix from tuple
	else:
		preflow = preflow_result
  		# Already a flow matrix

	if isinstance(flow_result, tuple):
		flow = flow_result[0]
  		# Extract flow matrix from tuple
	else:
		flow = flow_result   

	# los tiempos por arista (BPR evaluada)
	preTimeCost = getCostMatrix( G, preflow,None, config );
	timeCost = getCostMatrix( G, flow,None, config );

	# los tiempos de viaje por par OD
	travelTime = findTravelTime(G, timeCost, obj.dem);

	# calcula el costo total del escenario
	costoTransporte = costoTransporteTotal(timeCost, flow, preTimeCost, preflow, config);
	costoLogistico = costoLogisticoTotal(flow, preflow, G.dist, config);
	costoPrivacion = costoPrivacionTotal(obj.dem, travelTime, config);

	return (costoTransporte,costoLogistico,costoPrivacion) 
