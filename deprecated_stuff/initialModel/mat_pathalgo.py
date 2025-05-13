from heapq import heappop, heappush

def dijkstra( G:list[list[int]], s : int, obj:set[int]={-1} ) -> tuple[list[float],list[int]]:
	"""
	Parameters
	----------
	G : un grafo en representacion de matriz de adyacencia. Se asumen los mayores a 0
		como los arcos del grafo, y su valor es el peso de la arista
	s : el nodo de origen 
	obj : un conjunto que contiene todos los destinos de interes
	"""
	if ( type(obj) == int ): obj = {obj}; # para que funcione tambien con entero
	pi = [ None for _ in range(len(G)) ];
	dist = [ float("inf") for _ in range(len(G)) ];
	depth = [0 for _ in range(len(G))];
	dist[s] = 0;
	pq = []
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

def pathSumBetween( G : list[list[int]], edg:list[int], w : list[float], source : int , destiny : int ) -> list[float]:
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
		nonlocal G, destiny, w, edg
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