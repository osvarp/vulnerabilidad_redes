"""
Autor: Oscar Vargas Pabon

Las implementaciones para que el modelo pueda calcular los indices de vulnerabilidad
	para un conjunto de escenarios a evaluar.
"""
from sys import maxsize as int_max_size
from typing import Optional
from utils.network import Graph, Objective
from model.networkCost_model import costoTotalSistema
from config.constants import ModelConfig
#from multiprocessing import Process,Queue
import multiprocessing

def calc_scenarios_cost( G:Graph, obj:Objective, scenarios, maxIter:int, epsilon:float, algorithm:str, config: Optional[ModelConfig] = None):
	"""
	Utiliza invoca iterativamente a 'costoTotalSistema' y de esta manera
		evalua los costes de todos los escenarios
	"""
	if config is None:
		config = ModelConfig()
		
	res = []
	for scen in scenarios:
		# Calculo el costo total del escenario
		ret_val = costoTotalSistema( G.edg_subgraph(set(scen)), obj, maxIter=maxIter,epsilon=epsilon,algorithm=algorithm, config=config );
		res.append( (scen,ret_val) );
	return res;
"""
def costoTotalSistema_paral( G:Graph,obj:Objective,scen,maxIter:int,epsilon:float,algorithm:str, q:Queue ):
	
	#El unico proposito de esta funcion es retornarle a 'calc_scenarios_cost_paral' 
	#	mediante la cola de multiprocessing.Queue los datos computados en el caso
	
	ret_val = costoTotalSistema( G, obj, maxIter=maxIter,epsilon=epsilon,algorithm=algorithm );
	q.put( (scen,ret_val) );
def calc_scenarios_cost_paral( G:Graph, obj:Objective, scenarios, maxIter:int, epsilon:float, algorithm:str):
	
	#Utiliza multiprocessing para paralelizar las invocaciones a 'costoTotalSistema' y de esta manera
	#	evaluar los costes de todos los escenarios
	
	q = Queue();
	proc = []
	for scen in scenarios:
		p = Process(target = costoTotalSistema_paral, args=(G.edg_subgraph(set(scen)),obj,scen,maxIter,epsilon,algorithm,q,));
		proc.append(p)
		p.start()
	for p in proc:
		p.join()
	res = []
	while ( not q.empty() ):
		res.append( q.get() )
	return res;"""
class calc_scenarios_cost_paral:
	"""
	El unico proposito de esta clase es poder paralelizar con
		multiprocessing.pool
	Lo hago de esta manera, pues no permite paralelizar hacerlo con funciones locales
	"""
	def __init__(self, G:Graph, obj:Objective, scenarios, maxIter:int, epsilon:float, algorithm:str, config: Optional[ModelConfig] = None):
		if config is None:
			config = ModelConfig()
		self.G=G; self.obj=obj; self.scenarios=scenarios;self.maxIter=maxIter;self.epsilon=epsilon;self.algorithm=algorithm;self.config=config;
	def calc_cost(self,scen):
		ret_val=costoTotalSistema( self.G.edg_subgraph(set(scen)), self.obj, maxIter=self.maxIter,epsilon=self.epsilon,algorithm=self.algorithm, config=self.config );
		return (scen,ret_val)
	def execute(self):
		with multiprocessing.Pool() as pool:
			res=pool.map(self.calc_cost,self.scenarios)
		res=list(res)
		return res

def scenario_index( G:Graph,
					obj:Objective,
					scenarios,
					maxIter:int=int_max_size,
					epsilon:float=1e-6,
					algorithm:str="CFW",
					paral:bool=False,
					toIndex:set[str]={"transp","logi","priv"},
					allData:bool=False,
					config: Optional[ModelConfig] = None ):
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
	config : Configuration object with model constants. If None, uses default values.

	Returns
	-------
	[(Escenario,Costo)...] donde 
			Escenario := ((u,v),...) y (u,v) es una arista irrumpida por el escenario.
			Costo es el costo del escenario, relativo al sistema base(sin aristas irrumpidas).
	Notes
	-----
		* El escenario base considera todos los RehabilitationTime(rt) como 0
		* obj.dem entra en personas beneficiadas
		* obj.predem entra en autos
		* obj.delay, G.t0, G.rt entran en horas
		* G.cap entran en autos/hora
	"""
	if config is None:
		config = ModelConfig()
		
	def costoTot( costos:tuple[float, float, float] ) -> float:
		"""
		Calcula el costo total de un escenario dados los costos generados por 'costoTotalEscenario'
		"""
		res:float=0;
		if ( "transp" in toIndex ): res += costos[0];
		if ( "logi" in toIndex ): res += costos[1];
		if ( "priv" in toIndex ): res += costos[2];
		return res;

	dim = len(G.adj); edim=len(G.edg);
	demCopy = [None for _ in range(len(obj.dem))]
	for i in range(len(obj.dem)):
		demCopy[i] = obj.dem[i]
		obj.dem[i] = (obj.dem[i][0],obj.dem[i][1],obj.dem[i][2]/config.persons_per_truck,obj.dem[i][3]) ;

	tmp_rt = G.rt; # una copia, pues el escenario base asume todos los tiempos de rehabilitacion como 0
	G.rt = [0 for _ in range(edim)]
	
	# Calculo el costo Total del sistema base
	ret_val= costoTotalSistema(G, obj, maxIter=maxIter,epsilon=epsilon, algorithm=algorithm, config=config );
	costoTotSistemaBase = costoTot( ret_val )

	G.rt = tmp_rt # regreso estos datos a su lugar

	# reviso como voy a calcular los escenarios

	if(paral):
		tobjcalc=calc_scenarios_cost_paral(G,obj,scenarios,maxIter,epsilon,algorithm,config)
		cost_scenarios=tobjcalc.execute()
	else:
		cost_scenarios=calc_scenarios_cost( G, obj, scenarios, maxIter, epsilon, algorithm, config );
	
	dat = [((),(-1,ret_val[0],ret_val[1],ret_val[2]))] if allData else [];
	for scen, ret_val in cost_scenarios:
		costoTotSistemaEscenario = costoTot( ret_val )
		
		index = (costoTotSistemaEscenario-costoTotSistemaBase)/costoTotSistemaBase
		carga = (index, ret_val[0],ret_val[1],ret_val[2]) if allData else index
	# TODO: Not sure about this error
		dat.append((scen,carga))
	obj.dem = demCopy;
	dat.sort( key = lambda act: -act[1][0] if allData else -act[1] ) # para que los de ordenaditos
	return dat;
