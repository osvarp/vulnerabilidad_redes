"""
Autor: Oscar Vargas Pabon

API
"""
from utils.network import Graph, Objective
from utils.visualization import read_nodeTntp, readFile as read_netTntp, read_tripsTntp
from model.networkIndex_model import scenario_index
from model.networkCost_model import costoTotalSistema
import model.allCombinations as allComb
class Data:
	""" This class englobes all the system data required by the model.
	It includes data related to the Graph, the product Demand and the systems preDemand.
	It also has data related to the vertex positioning on a 2D plane, as it's used
		by some visualization methods (pyvis)
	It works 0-indexed
	"""
	def __init__( self, size:int=0 ):
		"""Constructor method

		:param size: indicates the number of nodes of the road system
		:type size: int, optional
		"""
		self._to_eind:dict[tuple[int,int],int] = {}; #para hallar rapido el indice de la arista en G
		self._to_tind:dict[tuple[int,int],int] = {}; #para hallar rapido el indice del par OD de la strategia
		self._to_pind:dict[tuple[int,int],int] = {}; #para hallar rapido el indice del par OD de la precarga
		self.G = Graph( size );
		self.Obj = Objective();
		self.nodePosition = []

	############################### utilities and asserts ###########################

	def _node_assert( self, nd:int ):
		""" Verifies if the value nd represents a valid node

		:param nd: A node of the graph
		:type nd: int
		"""
		assert ( nd >= 0 and nd < len(self.G.t0) ), "The vertex %d is an invalid index (not in the range [0,%d))." % (nd, len(self.G.t0))
	def _edge_assert( self, u:int,v:int ):
		""" Verifies if the (u,v) edge represents a valid edge

		:param u: A node of the graph
		:type u: int
		:param v: A node of the graph
		:type v: int
		"""
		self._node_assert( u );
		self._node_assert( v );
	def _prevAddition_assert( struct:dict[tuple[int,int],int], u:int, v:int, str_name:str="dict" ):
		assert (u,v) in struct, "Error: %s -> (%d,%d) isn't in the data." %(str_name,u,v)
	################################# .tntp interfaces ####################################
	def read_netTntp( self, filename:str ):
		"""
		Reads from a  *_net.tntp file and saves all the graph data relevant to this library.
			This method will 'erase' all previous data loaded into the graph.
		This method leaves as 0 the rehabilitation (rt) time of the edges.

		:param filename: The route to the _net.tntp file
		:type filename: str
		"""
		rt = self.G.rt;
		self.G = read_netTntp( filename )

		self._to_eind= {} # update to_eind
		for u in range(len(self.G.adj)):
			for e in self.G.adj[u]:
				v = self.G.edg[e]
				self._to_eind[u,v] = e
	def read_tripsTntp( self, filename:str, demand:bool=True ):
		"""
		Reads from a *_trips.tntp file and saves it as the product demand or systems predemand.
			It overwrites all data previously added.
		
		:param filename: The route to the _trips.tntp file.
		:type filename: str
		:param demand: Indicates if the trips information is a product demand (True) or 
						a systems predemand (False).
		:type demand: bool, optional
		"""
		dem = read_tripsTntp( filename )
		if ( demand ):
			self.Obj.dem = [(act[0],act[1],act[2],0) for act in dem ]
			self._to_tind = {}
			for i in range(len(self.Obj.dem)):
				self._to_tind[self.Obj.dem[i][0],self.Obj.dem[i][1]] = i
		else:
			self.Obj.predem=dem;
			self._to_pind = {}
			for i in range(len(self.Obj.dem)):
				self._to_pind[self.Obj.predem[i][0],self.Obj.predem[i][1]] = i
	def read_nodeTntp( self, filename:str, limit:float=1000 ):
		""" Reads from a *_node.tntp file and saves it.
		This information is'nt used on the model, only on certain outputs (the pyvis one).
			The reading method generates a limit X limit square where it maps all points 
			read from the _node.tntp file

		:param filename: The route to the _node.tntp file
		:type filename: str
		:param limit: The size of the square where it reads its data
		:type limit: float, optional
		"""
		self.nodePosition = read_nodeTntp( filename, len(self.G.t0), tope=limit )
	############################## manually inserted stuff ##################################
	# graph
	def add_dedge( self, u:int, v:int, t0:float = 1, dist:float = 1, cap:float = 1800, rt:float = 0 ):
		"""Adds directed edge (u,v) and all information related to it.
		It only adds the edge in the u->v direction. In this version (0.0.1), it will overwrite 
			all data previously on the (u,v) edge.
		
		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param t0: The free-flow time of the (u,v) edge.
		:type t0: float, optional
		:param dist: The distance of the (u,v) edge.
		:type dist: float, optional
		:param cap: The capacity (vehicles/time) of the (u,v) edge.
		:type cap: float, optional
		:param rt: The time needed for the (u,v) edge to be restablished.
		:type rt: float, optional
		"""
		self._edge_assert( u, v );
		assert ( cap != 0 ), "The capacity of the edge can't be 0.";
		self._to_eind[u,v] = len(self.G.edg)
		self.G.add_dedge( u, v, t0=t0,dist=dist,cap=cap,rt=rt )
	def add_edge( self, u:int, v:int, t0:float = 1, dist:float = 1, cap:float = 1800, rt:float = 0 ):
		"""Adds undirected edge (u,v) and all information related to it.
		It adds the edge in both the u->v direction and the v->u direction.
			In this version (0.0.1), it will overwrite all data previously on the (u,v) edge.
		
		:param u: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param v: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param t0: The free-flow time of the (u,v) edge.
		:type t0: float, optional
		:param dist: The distance of the (u,v) edge.
		:type dist: float, optional
		:param cap: The capacity (vehicles/time) of the (u,v) edge.
		:type cap: float, optional
		:param rt: The time needed for the (u,v) edge to be restablished.
		:type rt: float, optional
		"""
		self.add_dedge( u,v,t0=t0,dist=dist,cap=cap,rt=rt );
		self.add_dedge( v,u,t0=t0,dist=dist,cap=cap,rt=rt );
	def updd_t0( self, u:int, v:int, t0:float ):
		""" Updates the free-flow time (t0) of the directed edge (u,v).
		This function assumes the (u,v) edge is already added. However, in this version (0.0.1) 
			that's not important.
		
		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param t0: The free-flow time of the (u,v) edge.
		:type t0: float
		"""
		self._edge_assert( u,v )
		Data._prevAddition_assert( self._to_eind, u, v, "edge/route")
		eind = self._to_eind[u,v]
		self.G.t0[eind] = t0;
	def upd_t0( self, u:int, v:int, t0:float ):
		""" Updates the free-flow time (t0) of the undirected edge (u,v).
		This function assumes the (u,v) edge is already added. However, in this version (0.0.1) 
			that's not important.
		
		:param u: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param v: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param t0: The free-flow time of the (u,v) edge.
		:type t0: float
		"""
		self.updd_t0( u, v, t0 )
		self.updd_t0( v, u, t0 )
	def updd_dist( self, u:int, v:int, dist:float ):
		""" Updates the distance (dist) of the directed edge (u,v).
		This function assumes the (u,v) edge is already added. However, in this version (0.0.1) 
			that's not important.
		
		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param dist: The distance of the (u,v) edge.
		:type dist: float, optional
		"""
		self._edge_assert( u,v )
		Data._prevAddition_assert( self._to_eind, u, v, "edge/route")
		eind = self._to_eind[u,v]
		self.G.dist[eind] = dist;
	def upd_dist( self, u:int, v:int, dist:float ):
		""" Updates the distance (dist) of the undirected edge (u,v).
		This function assumes the (u,v) edge is already added. However, in this version (0.0.1) 
			that's not important.
		
		:param u: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param v: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param dist: The distance of the (u,v) edge.
		:type dist: float, optional
		"""
		self.updd_dist( u, v, dist )
		self.updd_dist( v, u, dist )
	def updd_cap( self, u:int, v:int, cap:float ):
		""" Updates the capacity (vehicles/time) of the directed edge (u,v).
		This function assumes the (u,v) edge is already added. However, in this version (0.0.1) 
			that's not important.
		
		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param cap: The capacity (vehicles/time) of the (u,v) edge.
		:type cap: float, optional
		"""
		self._edge_assert( u,v )
		Data._prevAddition_assert( self._to_eind, u, v, "edge/route")
		assert ( cap != 0 ), "The capacity of the edge can't be 0.";
		eind = self._to_eind[u,v]
		self.G.cap[eind] = cap;
	def upd_cap( self, u:int, v:int, cap:float ):
		""" Updates the capacity (vehicles/time) of the undirected edge (u,v).
		This function assumes the (u,v) edge is already added. However, in this version (0.0.1) 
			that's not important.
		
		:param u: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param v: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param cap: The capacity (vehicles/time) of the (u,v) edge.
		:type cap: float, optional
		"""
		self.updd_cap( u, v, cap )
		self.updd_cap( v, u, cap )
	def updd_rt( self, u:int, v:int, rt:float ):
		""" Updates the rehabilitation time (rt) of the directed edge (u,v).
		This function assumes the (u,v) edge is already added. However, in this version (0.0.1) 
			that's not important.
		
		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param rt: The time needed for the (u,v) edge to be restablished.
		:type rt: float, optional
		"""
		self._edge_assert( u,v )
		Data._prevAddition_assert( self._to_eind, u, v, "edge/route")
		eind = self._to_eind[u,v]
		self.G.rt[eind] = rt;
	def upd_rt( self, u:int, v:int, rt:float ):
		""" Updates the rehabilitation time (rt) of the undirected edge (u,v).
		This function assumes the (u,v) edge is already added. However, in this version (0.0.1) 
			that's not important.
		
		:param u: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param v: One of the vertex endpoints.
		:type u: int, [0,graph_size)
		:param rt: The time needed for the (u,v) edge to be restablished.
		:type rt: float, optional
		"""
		self.updd_rt( u, v, rt )
		self.updd_rt( v, u, rt )
	# Objective
	def add_trip( self, u:int, v:int, dem:float=0, delay:float=0 ):
		""" Adds a trip going from node u to node v (u~>v). This data models
				the distribution strategy.

		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param dem: The amount of product demanded on u~>v.
		:type dem: float, optional
		:param delay: The delay on the distribution strategy for the trip u~>v.
		:type delay: float, optional
		"""
		self._edge_assert( u, v )
		self._to_tind[u,v] = len(self.Obj.dem)
		self.Obj.add_trip( u, v, demand=dem,delay=delay)	
	def add_pretrip( self, u:int,v:int,predem:float ):
		"""
		Adds a pretrip going from node u to node v (u~>v). It's understood as
			the vehicles already using the network.


		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param predem: The vehicles on the system predemand on the trip u~>v.
		:type predem: float, optional
		"""
		self._edge_assert( u, v );
		self._to_pind[u,v] = len(self.Obj.predem)
		self.Obj.add_pretrip( u, v, predem )
	def upd_dem( self, u:int, v:int, dem:float ):
		""" Updates the product demand (dem) of the trip from node u to node v (u~>v).
		This function assumes the (u~>v) trip is already added. However, in this version (0.0.1) 
			that's not important.

		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param dem: The amount of product demanded on u~>v.
		:type dem: float, optional
		"""
		self._edge_assert( u, v );
		Data._prevAddition_assert( self._to_tind, u, v, "trip")
		tind = self._to_tind[u,v]
		self.Obj.dem[tind] = ( self.Obj.dem[tind][0], self.Obj.dem[tind][1], dem, self.Obj.dem[tind][3] );
	def upd_delay( self, u:int, v:int, delay:float ):
		""" Updates the delay of the trip from node u to node v (u~>v).
		This function assumes the (u~>v) trip is already added. However, in this version (0.0.1) 
			that's not important.

		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param delay: The delay on the distribution strategy for the trip u~>v.
		:type delay: float, optional
		"""
		self._edge_assert( u, v );
		Data._prevAddition_assert( self._to_tind, u, v, "trip")
		tind = self._to_tind[u,v]
		self.Obj.dem[tind] = ( self.Obj.dem[tind][0], self.Obj.dem[tind][1], self.Obj.dem[tind][2], delay );
	def upd_predem( self, u:int, v:int, predem:float ):
		""" Updates the vehicle pre-demand of the system on the trip from node u to node v (u~>v).
		This function assumes the (u~>v) trip is already added. However, in this version (0.0.1) 
			that's not important.

		:param u: The starting vertex.
		:type u: int, [0,graph_size)
		:param v: The ending vertex.
		:type u: int, [0,graph_size)
		:param predem: The vehicles on the system predemand on the trip u~>v.
		:type predem: float, optional
		"""
		self._edge_assert( u, v );
		Data._prevAddition_assert( self._to_tind, u, v, "pretrip")
		pind = self._to_pind[u,v]
		self.Obj.predem[pind] = ( self.Obj.predem[pind][0], self.Obj.predem[pind][1], predem);		
	# node position
	def upd_position( self, nd:int, x:float, y:float ):
		""" Updates the position of the node.
		It's only used on certain outputs (pyvis).

		:param nd: The node index.
		:type nd: int, [0,graph_size)
		:param x: The x position in a 2D plane.
		:type x: float
		:param y: The y position in a 2D plane.
		:type y: float
		"""
		self._node_assert( nd );
		if ( self.nodePosition == [] ):
			self.nodePosition = [(0,0) for _ in range(len(self.G.t0))]
		self.nodePosition[nd] = (x,y)

class Model():
	""" This class is the interface with the model.
	It allows to calculate the cost of a scenario, calculate the index of a set of scenarios
		and change the models constants.
	It works 0-indexed
	.. todo::
		* Constants from model.networkCost_model and model.numericalMethodsAndFunctions
			are currently unused
		* Some of the model.networkCost_model constants are'nt yet translated
		* the stuff on model.allCombinations has no interface yet
	"""
	def __init__( self, system_data:Data, algorithm:str="CFW",maxIter:int=float("inf") ,epsilon:float=1e-6,paralel:bool=False, costTypes:set[str] = {"transp","logi","priv"}, allData:bool=False):
		""" Constructor method

		:param system_data: Has all the information on the graph and objectives.
		:type system_data: Data
		:param algorithm: Specifies the algorithm used to solve User Equilibrium(UE)
		:type algorithm: str, An element of {"CFW","FW","min-dist"}
		:param maxIter: Specifies the amount of iterations of the methods
							that depend on convergence.
		:type maxIter: int
		:param epsilon: Specifies the accuracy of the methods that require convergence
		:type epsilon: float
		:param paralel: Specifies if it's wanted to run in paralel the systems cost
							calculations.
		:type paralel: bool
		:param costTypes: Specifies the cost types that are to be used for the index
							calculation.
		:type costTypes: set[str] subset of {"transp","logi","priv"}
		:param allData: True if it's wanted for the model to output all calculated costs
		:type allData: bool
		"""
		self._sdata:Data = system_data
		self._algorithm:str = algorithm
		self._maxIter:int = maxIter
		self._epsilon:float = epsilon
		self._paralel:bool = paralel
		self._costTypes:set[str] = costTypes
		self._allData:bool = allData

		for act in costTypes:
			assert (act in {"transp","logi","priv"}),"Error: The cost type '%s' is not identified."%(act)

		# tomados como en model.networkCost_model
		self._DeprivationFunction = lambda t : (0.0216255*(t**2) + 0.052425*t + 0.8272)*45
		self._VSTV = 9000/4366.47
		self._equivalenciaCamionAuto = 2.5
		self._personaPorCamion = 28000/45
		self._costoPorToneladaPorKm = 0.5
		self._toneladaPorcamion = 28
		# tomados como en model.numericalMethodsAndFunctions
		self._alpha = 0.15;
		self._beta = 4;
	############################## utilities and asserts ##############################
	def _filter_costType( val, costTypes:set[str]={"transp","logi","priv"} ):
		""" Filters all elements not included in costTypes and builds the answer.
		It assumes that val is either (scenario,(index,transp,logi,priv)) or that val is
			(transp,logi,priv). It leaves both scenario and index untouched on it's case,
			it filters the costs not appearing in costTypes.
		
		:param val: The raw output of the model.
		:type val: tuple
		:param costTypes: The types that won't be filtered from the answer.
		:type costTypes: set[str], optional
		"""
		if ( len(val) == 2 ):
			res = (val[0], Model._filter_costType( val[1], costTypes ))
		else:
			res = {}
			ind = 0
			if ( len(val) == 4 ):
				res["index"] = val[ind]
				ind += 1
			if ( "transp" in costTypes ):
				res["transp"] = val[ind]
			ind += 1
			if ( "logi" in costTypes ):
				res["logi"] = val[ind]
			ind += 1
			if ( "priv" in costTypes ):
				res["priv"] = val[ind]
			assert( ind == len(costTypes) ), "Error: the value that entered Data._filter_costType is weird."
		return res;
	def _node_assert( self, nd:int ):
		""" Verifies if the value nd represents a valid node

		:param nd: A node of the graph
		:type nd: int
		"""
		assert ( nd >= 0 and nd < len(self._sdata.G.t0) ), "The vertex %d is an invalid index (not in the range [0,%d))." % (nd, len(self._sdata.G.t0))
	def _edge_assert( self, u:int,v:int ):
		""" Verifies if the (u,v) edge represents a valid edge

		:param u: A node of the graph
		:type u: int
		:param v: A node of the graph
		:type v: int
		"""
		self._node_assert( u );
		self._node_assert( v );
	def _scenario_assert( self, scenario:list[tuple[int,int]] ):
		""" Verifies that the scenario is a valid one
		Assumes the scenario is a list of directed edges such as
			[(u_1,v_1),...,(u_k,v_k)]

		:param scenario: A list of directed edges to be disrupted.
		:type scenario: list[tuple[int,int]]
		"""
		prev = set()
		for edge in scenario:
			assert( edge not in prev ), "The edge (%d,%d) of the scenario is repeated." %(edge[0],edge[1])
			self._edge_assert( edge[0], edge[1] )
			prev.add( edge )
	def _scenarios_assert( self, scenarios:list[list[tuple[int,int]]] ):
		""" Verifies all scenarios are valid
		Assumes scenarios is a list [scenario_1,...,scenario_k], where each
			scenario_i is as described in self._scenario_assert()

		:param scenarios: A list of scenarios to be tested.
		:type scenarios: list[list[tuple[int,int]]]
		"""
		for scenario in scenarios:
			self._scenario_assert( scenario )
	def _refine_values( self, raw_val:list[tuple] ):
		""" Transforms from a list of values as the model's function drops the answers
				to a dictionary based output
		:param raw_val: The output as the model returns it [(scenario,index,transp,logi,priv),...]
							or [(scenario,transp,logi,priv),...] (depending on the index calculation)
		:type raw_val: list[tuple]
		:return: The output in which each scenario identifies it's logistic, privation,
					transport and index costs by keys in a dictionary
		:rtype: list[tuple[list[tuple],dict[str,float]]]
		"""
		val = [ None for _ in range(len(raw_val)) ]
		for ind in range(len(raw_val)):
			if ( self._allData ):
				val[ind] = Model._filter_costType( raw_val[ind] );
			else:
				val[ind] = Model._filter_costType( raw_val[ind], costTypes=self._costTypes )
		return val;

	################################# model interface ###########################################

	def calculate_scenarioCost( self, scenario:list[tuple] ) -> dict[str,float]:
		""" Calculates the costs of the scenario.
		In the case allData is False, it will filter all costs not in costTypes.
			Assumes scenario to be a list of directed edges [(u_1,v_1),...,(u_k,v_k)].
		
		:param scenario: A list of the edges to be disrupted.
		:type scenario: list[tuple]
		:return: A dictionary that maps the cost tag {'transp'->,'logi'->,'priv'->) to it's value.
		:rtype: dict[str,float]
		"""
		self._scenario_assert(scenario)
		raw_val = costoTotalSistema( self._sdata.G.edg_subgraph(set(scenario)), self._sdata.Obj, maxIter=self._maxIter, 
							epsilon=self._epsilon, algorithm=self._algorithm, allData=True );
		return self._refine_values([raw_val]);
	def calculate_scenarioIndex( self, scenario:list[list[tuple]] ):
		""" Calculates the index of multiple scenarios.
		In the case allData is False, it will filter all costs not in costTypes.
			Assumes scenario to be a list of scenarios. Each scenario is assumed to be a
			list of directed edges [(u_1,v_1),...,(u_k,v_k)] to be disrupted.

		:param scenario: A list of scenarios to evaluate.
		:type scenario: list[list[tuple]]
		:return: A structure ( scenario, {'index'->,'transp'->,'logi'->,'priv'->} ).
		:rtype: tuple[list[tuple[int,int]],dict[str,float]]
		"""
		self._scenarios_assert(scenario)
		person_dem = self._sdata.Obj.dem
		self._sdata.Obj.dem = list(map(lambda x: (x[0],x[1],x[2]/self._personaPorCamion,x[3])))
		raw_val = scenario_index( self._sdata.G, self._sdata.Obj, scenario, maxIter=self._maxIter, 
							epsilon=self._epsilon, algorithm=self._algorithm, 
							paral=self._paralel, toIndex=self._costTypes, allData = True );
		self._sdata.Obj.dem = person_dem
		
		return self._refine_values( raw_val );
	def operational_allCombination( self,scenario:list[tuple],arc_am:int=1 ):
		""" Generates all combinations of 'arc_am' edges restricted to the
				ones presented in 'scenario'.
		
		:param scenario: A list of edges to assume disrupted by the scenario
		:type scenario: list[tuple[int,int]], in other words, [(u_1,v_1),...,(u_k,v_k)]
		:return: A structure ( X, {'index'->,'transp'->,'logi'->,'priv'->} )
					for each X subset of scenario such that |X|=arc_am
		:rtype: tuple[list[tuple[int,int]],dict[str,float]]
		"""
		self._scenario_assert(scenario)
		raw_val = allComb.operational_allCombination( self._sdata.G, self._sdata.Obj, scenario, arc_am,
				maxIter=self._maxIter,epsilon=self._epsilon,algorithm=self._algorithm,toIndex=self._costTypes,paral=self._paralel,allData=True )
		return self._refine_values( raw_val );
	def vulnerability_allCombination( self,arc_am:int=1 ):
		""" Generates all combinations of 'arc_am' edges restricted to all
				edges on the graph.
		
		:return: A structure ( X, {'index'->,'transp'->,'logi'->,'priv'->} )
					for each X subset of the edges such that |X|=arc_am
		:rtype: tuple[list[tuple[int,int]],dict[str,float]]
		"""
		raw_val = allComb.vulnerability_allCombination( self._sdata.G, self._sdata.Obj, scenario, arc_am,
				maxIter=self._maxIter,epsilon=self._epsilon,algorithm=self._algorithm,toIndex=self._costTypes,paral=self._paralel,allData=True )
		return self._refine_values( raw_val );
	def UE_assignment( self, scenario:list[tuple[int,int]] ) -> list[int]:
		""" Assigns the vehicle flow (trucks are transformed to automobiles).
		Note: I'm not sure if this should stay in the interface, though ill use
				it for some tests.

		:return: A list representing on the ith position the flow of the ith edge
					(according to the order on the graph on Data)
		:rtype: list[float]
		"""
		from model.frank_wolfe import frank_wolfe
		from model.conjFrankWolfe import conjugate_frankWolfe
		from model.networkCost_model import demand_joiner
		if ( self._algorithm == "FW" ): UE_solver = lambda G,od: frank_wolfe(G,od,maxIter=self._maxIter,epsilon=self._epsilon)
		elif( self._algorithm == "CFW" ): UE_solver= lambda G, od: conjugate_frankWolfe(G,od, maxIter=self._maxIter,epsilon=self._epsilon)
		elif ( self._algorithm == "min-dist"): UE_solver=lambda G,od: frank_wolfe(G,od,maxIter=-1)
		else: assert False, "Algorithm not recognized: %s" %(algorithm)
		# Nota: joinedDemand transforms to autos the demand of obj.dem

		truck_dem = []; # I need to transform from person to truck
		for O, D, demand, delay in self._sdata.Obj.dem:
			truck_dem.append((O,D,demand/self._personaPorCamion,delay))
		Gtmp = self._sdata.G.edg_subgraph(set(scenario))
		flow = UE_solver( Gtmp, demand_joiner( truck_dem, self._sdata.Obj.predem ) )
		return flow,Gtmp
	############################################ constants ########################################
	def set_algorithm( self, algorithm:str ):
		""" Sets the algorithm to solve the User Equilibrium (UE) subproblem.
		Currently on version (0.0.1), the available algorithms are:
			* 'FW' : to solve with Frank-Wolfe algo
			* 'CFW' : to solve with Conjugate Frank-Wolfe algo
			* 'min-dist' : to solve using a minimum distance approach, disregarding the 
							BPR's function increment in edge time.

		:param algorithm: The string code of the algorithm.
		:type algorithm: str, {'FW','CFW',min-dist}
		"""
		assert ( algorithm in {"FW","CFW","min-dist"} ), "El algoritmo '%s' no es reconocido." %(algorithm)
		self._algorithm = algorithm;
	def set_epsilon( self, epsilon:float ):
		""" Sets the tolerance to be used when solving the User Equilibrium (UE) subproblem.
		It's used to determine when it converges
		"""
		self._epsilon = epsilon;
	def set_maxIter( self, maxIter:int ):
		""" Sets the maximum amount of iterations to solve the User Equilibrium (UE) subproblem.
		It's only used in cases where the UE algorithm hasn't converged in at least maxIter
			iterations.

		:param maxIter: The maximum amount of iterations to solve UE.
		:type maxIter: int
		"""
		self._maxIter = maxIter;
	def set_paralel( self, paralel:bool ):
		""" Determines whether to paralelize the system cost computations.
		It's only used when we are computing the index of multiple scenarios.

		:param paralel: To paralelize system cost computations (True is yes).
		:param paralel: bool
		"""
		self._paralel = paralel
	def set_costTypes( self, costTypes:set[str] ):
		""" Determines the costs to be returned and used on the scenario index.
		Must be a subset of {"transp","logi","priv"} where each string means:
			* 'transp': Transportation cost must be considered on the index.
			* 'logi' : Logistic cost must be considered on the index.
			* 'priv' : Privation cost must be considered on the index.

		:param costTypes: Costs to use on the scenario index.
		:type costTypes: set[str], \\subseteq {"transp","logi","priv"}
		"""
		self._costTypes = costTypes;
	def set_allData( self, allData:bool ):
		""" Determines if it should return all costs computed.
		
		:param allData: True for it to return all costs computed.
		:type allData: bool
		"""
		self._allData = allData;
	# de model.networkCost_model
	def set_DeprivationFunction( self, DeprivationFunction ):
		""" Sets the deprivation function to be used by the model.
		The deprivation function (df) is df:Time->($/Person). It estimates the 
			cost per person generated by a delay on the arrival of the humanitarian
			help (product).

		:param DeprivationFunction: Function that estimates cost per person due to humanitarian delay.
		:type DeprivationFunction: float->float, Time->($/Person)
		"""
		self._DeprivationFunction = DeprivationFunction
	def set_VSTV( self, VSTV:float ):
		""" Sets the subjective value of the travel time constant.
		It's a constant in ($/vehicle) that tries to estimate the subjective cost of 
			the travel time of a vehicle.

		:param VSTV: The Subjective Value of the Travel Time
		:type VSTV: float, ($/vehicle)
		"""
		self._VSTV = VSTV
	def set_equivalenciaCamionAuto( self, equivalenciaCamionAuto:float ) :
		""" Sets the equivalence between a truck and a vehicle constant.
		It's a constant that represents 1 Truck = ? Vehicles.

		:param equivalenciaCamionAuto: Equivalence between a truck and a vehicle.
		:type equivalenciaCamionAuto: float, 1 Truck = ? Vehicles
		"""
		self._equivalenciaCamionAuto = equivalenciaCamionAuto;
	def set_personaPorCamion( self, personaPorCamion:float ):
		""" Sets the amount of people benefited by a truck constant.
		It's a constant in (Person/Truck) that represent the amount of people
			in need of humanitarian help (Product) whoose need is fulfilled
			by the arrival of 1 (full) truck.

		:param personaPorCamion: People benefited by a truck.
		:type personaPorCamion: float, (Person/Truck)
		"""
		self._personaPorCamion = personaPorCamion;
	def set_costoPorToneladaPorKm( self, costoPorToneladaPorKm:float ):
		""" Sets the constant cost of moving 1 Ton of product per 1 Km.
		It's a constant in ($/(Ton*Km)) that represents the cost of transporting
			1 Ton of the humanitarian help for 1 kilometer. Observe that the distance
			unit used in this constant should be the same distance unit used to 
			describe the distance of an edge in the Graph.

		:param costoPorToneladaPorKm. Cost of moving 1 Ton of product for 1 km.
		:type costoPorToneladaPorKm: float, ($/(Ton*Km))
		"""
		self._costoPorToneladaPorKm = costoPorToneladaPorKm;
	def set_toneladaPorcamion( self, toneladaPorcamion:float ):
		""" Sets the capacity in tons per truck constant.
		It's a constant in (Ton/Truck) that models the weight that each
			truck of the strategy can transport. This implementation assumes
			all trucks have the same capacity. Observe that in the case a
			different weight unit is used, it must use the same as the
			($/(Ton*Km)) constant.

		:param toneladaPorcamion: The tons that each truck can carry.
		:type toneladaPorcamion: float, (Ton/Truck)
		"""
		self._toneladaPorcamion = toneladaPorcamion;
	# de model.numericalMethodsAndFunctions
	def set_alpha( self, alpha:float ):
		""" Modifies the constant alpha of the BPR function.
		For reference, we are using BPR(f) = t0*( 1 + alpha*(f/cap)**beta ) + rt
		
		:param alpha: The alpha constant of the BPR function.
		:type alpha: float
		"""
		self._alpha = alpha;
	def set_beta( self, beta:int ):
		""" Modifies the constant beta of the BPR function.
		For reference, we are using BPR(f) = t0*( 1 + alpha*(f/cap)**beta ) + rt.
			On this version (0.0.1), the model may malfunction with a decimal beta.

		
		:param beta: The beta constant of the BPR function.
		:type beta: int
		"""
		self._beta = beta;
