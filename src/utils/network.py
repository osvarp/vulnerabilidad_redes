"""
Autor: Oscar Vargas Pabon

second generation (the adjacency list era)
"""
from typing import Optional

class Graph():
	def __init__( self, dim:int ):
		self.adj = [[] for _ in range(dim)] # stores the edge index
		self.edg = [] # stores the node the edge goes to : forall_i v:=edg[adj[u][i]] represents (u,v) in direction u->v
		self.t0 = []
		self.rt = []
		self.dist = []
		self.cap = []
	def add_dedge( self, u:int, v:int, t0:float=0,rt:float=0,dist:float=0,cap:float=1800 ) -> None:
		self.adj[u].append( len(self.edg) )
		self.edg.append( v )
		self.t0.append( t0 )
		self.rt.append( rt )
		self.dist.append( dist )
		self.cap.append( cap )
	def add_edge( self, u:int, v:int, t0:float=0,rt:float=0,dist:float=0,cap:float=1800 ) -> None:
		for _ in range(2):
			self.add_dedge(u,v,t0=t0,rt=rt,dist=dist,cap=cap)
			u,v=v,u
	def edg_subgraph( self, to_del:set[tuple[int,int]]):
		### crea un nuevo grafo con las aristas de 'to_del' borradas
		res = Graph( len(self.adj) )
		for u in range(len(self.adj)):
			for vind in self.adj[u]:
				v = self.edg[vind]
				if ( (u,v) not in to_del ):
					res.add_dedge( u, v, t0=self.t0[vind], rt=self.rt[vind], dist=self.dist[vind], cap=self.cap[vind] )
		return res;
	def find_eind( self, u:int, v:int ):
		##### por favor no usar esto (es una mierda). debo inventarme desde la interfaz vuln.py
		####		una manera de hacerlo mejor
		for eind in self.adj[u]:
			if ( self.edg[eind] == v ): return eind;
		return -1;
	def update_dedge( self,
                 	  u: int,
                      v: int,
                      eind: Optional[int] = None,
					  t0: Optional[float] = None,
					  rt: Optional[float] = None,
					  dist: Optional[float] = None,
					  cap: Optional[float] = None):
		if ( eind==None ): eind = self.find_eind( u, v )
		if ( t0 != None ): self.t0[eind] = t0
		if ( rt != None ): self.rt[eind] = rt
		if ( dist != None ): self.dist[eind] = dist
		if ( cap != None ): self.cap[eind] = cap

class Objective:
	def __init__( self ) :
		self.dem = [] # OD del flujo
		# dem = [  (O,D,demand, delay) ]
		self.predem = [] # OD del preflujo
		# predem = [(O,D,demand)]
		self.ordered = True; # para saber si esta ordenado (es necesario para la correctitud de algunos metodos/funciones)
	def add_trip( self, O:int, D:int, demand:float, delay:float=0 ):
		self.dem.append( (O,D,demand,delay) )
		self.ordered = False;
	def add_pretrip( self, O:int, D:int, demand:float ):
		self.predem.append( (O,D,demand) )
		self.ordered = False;
	def order( self ):
		if ( not self.ordered ):
			self.predem.sort()
			self.dem.sort()
		self.ordered = True
	def copy( self ):
		cp = Objective()
		cp.dem = self.dem.copy()
		cp.predem = self.predem.copy()
		return cp;
