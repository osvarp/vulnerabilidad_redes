"""
Autor: Oscar Vargas Pabon

Has algorithms on paths that are used in many parts
	Shortest-path -> dijkstra
	All-Pairs Shortest-Path -> Floyd-Warshall
	find the sum of all simple paths between 'u' and 'v' -> pathSumBetween
"""

from heapq import heappush, heappop
# https://docs.python.org/3/library/heapq.html


def dijkstra( G:list[list[float]], s : int, obj:set[int]={-1} ) -> tuple[list[float],list[int]]:
	"""
	Parameters
	----------
	G : un grafo en representacion de matriz de adyacencia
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

	pi = [ None for _ in range(len(G)) ];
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

			for edge in range(len(G[node])):
				if ( G[node][edge] > 0 and distNode + G[node][edge] < dist[edge] ):
					dist[edge] = distNode + G[node][edge];
					pi[edge] = node;
					depth[edge] = depth[node]+1;
					heappush( pq, (dist[edge],edge) );
	return dist,pi, depth;


def floydWarshal( G:list[list[float]] ) -> list[list[float]]:
	"""
	Calcula el all-pairs shortest path para el grafo G en representacion matricial

	Parameters
	----------
	G: grafo en representacion matriz de adyacencia

	Returns
	-------
	list[list[float]] : una matriz donde dist[u][v] es la distancia minima de 'u' a 'v'
	"""
	dist = [[ 0 for _ in range(len(G))] for _ in range(len(G))]
	for i in range(len(G)): # Genero la matriz con los valores iniciales
		for j in range(len(G)):
			if ( i == j ): dist[i][j] = 0;
			elif ( G[i][j] != 0 ): dist[i][j] = G[i][j];
			elif ( G[i][j] == 0 ): dist[i][j] = float("inf");
	# Calculo floyd-warshall
	for k in range(len(G)):
		for u in range(len(G)):
			for v in range(len(G)):
				dist[u][v] = min(dist[u][v], dist[u][k] + dist[k][v] );
	return dist;

def matToAdj( G:list[list[float]] ) -> list[list[int]]:
	"""
	Transforma un grafo de representacion matriz de adyacencia a lista de adyacencia
	"""
	dim:int = len(G)
	adj = [[] for _ in range(dim)]
	for u in range(dim):
		for v in range(dim):
			if ( G[u][v] > 0 ):
				adj[u].append( v )
	return adj;

def pathSumBetween( G : list[list[int]], w : list[list[int]], source : int , destiny : int ) -> list[float]:
	"""
	Parameters
	----------
	G : un grafo en su representacion de listas de adyacencia
	w : una matriz que contiene en w[u][v] los pesos de la arista (u,v)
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
		if ( node == destiny ):
			res.append( actVal );
		else:
			posible[node] = False;
			for edge in G[node]:
				if ( posible[edge] ):
					recursivePath( edge, actVal+w[node][edge] );
			posible[node] = True;
	recursivePath( source, 0 );
	return res;
