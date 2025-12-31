"""
Autor: Oscar Vargas Pabon

Has algorithms on paths that are used in many parts
	Shortest-path -> dijkstra
	All-Pairs Shortest-Path -> Floyd-Warshall
	find the sum of all simple paths between 'u' and 'v' -> pathSumBetween
"""

from typing import Optional 
from utils.network import Graph
from heapq import heappush, heappop
# https://docs.python.org/3/library/heapq.html



def dijkstra(
	G: list[list[int]],
	edg: list[int],
	w: list[float],
	s: int,
	obj: set[int] = {-1}) -> tuple[list[float], list[Optional[tuple[int, int]]], list[int]]:
	"""
	Parameters
	----------
	G : un grafo en representacion de lista de adyacencia (mi special mix)
	edg: indica la incidencia del arco identificado por edg[e]
	w : indica el peso del arco identificado por edg[e]
	s : el nodo de origen
	obj : un conjunto que contiene todos los destinos de interes

	Returns
	-------
	(dist,pi,depth) : donde
					dist[d] : la distancia más corta de 's' a 'd'
					pi[d] : el predecesor en el arbol generado por el dijkstra
					depth[d] : la profundidad en el arbol generado por el dijkstra
	
	Nota
	----
		* Si d no es alcanzable desde s, entonces dist[d]=float("inf")
		* Si d no tiene predecesor, entonces pi[d] = None
	"""
	if ( type(obj) == int ): obj = {obj}; # para que funcione tambien con enteros

	pi: list[Optional[tuple[int, int]]] = [ None for _ in range(len(G)) ];
	dist = [ float("inf") for _ in range(len(G)) ];
	depth = [0 for _ in range(len(G))];
	dist[s] = 0;
	pq = [];
	heappush( pq, (0,s) );
	found_elements = 0;
	# realizo dijkstra con cola de prioridad
	while ( len(pq)>0 and found_elements < len(obj) ):
		distNode, node = heappop( pq );
		if ( distNode <= dist[node] ):
			if ( node in obj ): found_elements += 1; # solo entro una vez por nodo

			for eind in G[node]:
				edge = edg[eind]
				weight = w[eind]
				if ( distNode + weight < dist[edge] ):
					dist[edge] = distNode + weight;
					pi[edge] = (node,eind);
					depth[edge] = depth[node]+1;
					heappush( pq, (dist[edge],edge) );
	return dist,pi,depth;

# TODO: I am guessing that there is a typo and edg, w are a missing parameters (?) As the 
# 		documentation implies
def floydWarshal(G: Graph, edg, w ) -> list[list[float]]:
	"""
	Calcula el all-pairs shortest path para el grafo G

	Parameters
	----------
	G : un grafo en representacion de lista de adyacencia (mi special mix)
	edg: indica la incidencia del arco identificado por edg[e]
	w : indica el peso del arco identificado por edg[e]

	Returns
	-------
	list[list[float]] : una matriz donde dist[u][v] es la distancia minima de 'u' a 'v'
	"""
	dim = len(G.adj)
	dist = [[float("inf") for _ in range(dim)] for _ in range(dim)]
	for u in range(dim):
		for eind in G.adj[u]:
			v = edg[eind]
			dist[u][v] = w[eind]
	return floydWarshal_block(dist)

def floydWarshal_block( raw_dist ):
	dim:int = len(raw_dist)
	dist = [[raw_dist[i][j] if (raw_dist[i][j]!=0) else float("inf") for j in range(dim)] for i in range(dim)]
	for i in range(dim):
		dist[i][i]=0;
	# Calculo floyd-warshall
	for k in range(dim):
		for u in range(dim):
			for v in range(dim):
				dist[u][v] = min(dist[u][v], dist[u][k] + dist[k][v] );
	return dist;

def pathSumBetween( G : list[list[int]], edg:list[int], w : list[float], source : int , destiny : int ) -> list[float]:
	"""
	Parameters
	----------
	G : un grafo en representacion de lista de adyacencia (mi special mix)
	edg: indica la incidencia del arco identificado por edg[e]
	w : indica el peso del arco identificado por edg[e]
	source : vertice de inicio
	destiny : vertice de destino

	Returns
	-------
	list[float]
				Una lista que contiene la suma de los pesos de todos los caminos simples entre 'source'
				y 'destiny'.
	"""
	res = [];
	posible = [ True for _ in range(len(G)) ];
	def recursivePath( node : int, actVal : float ):
		"""
		Parameters
		----------
		node : nodo a visitar
		actVal : suma del camino actual
		"""
		nonlocal G, destiny, w, edg
		if ( node == destiny ):
			res.append( actVal );
		else:
			posible[node] = False;
			for eind in G[node]:
				edge = edg[eind]
				if ( posible[edge] ):
					recursivePath( edge, actVal+w[eind] );
			posible[node] = True;
	recursivePath( source, 0 );
	return res;
