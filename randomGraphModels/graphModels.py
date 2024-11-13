"""
Autor: Oscar Vargas Pabon

Estas son implementaciones de grafos pseudo-aleatorios

Cuento con:
	* Erdos-Renyi
	* Barabasi-Albert
	* voronoiBased
"""

import random
from randomDistributions import *
from voronoiNetwork import voronoiBasedNetworkAdj

def barabasiAlbert( n:int, m:int, Wd:Distribution=UniformDistribution(1,1) )->list[list[int]]:
	"""
	Genera un grafo segun el modelo barabasi-albert. El grafo resultante es no-direccionado

	Parameters
	----------
	n : la cantidad de nodos del grafo
	m : la cantidad de conexiones que genera cada nodo
	Wd : la distribucion sobre la que se escogeran los pesos de cada arco

	Returns
	-------
	Un grafo en representacion matricial
	"""
	bit = BIT( n );
	tope = 0;
	graph=[[0 for _ in range(n)] for _ in range(n)];
	for i in range( n ):
		cnt = 0;
		for _ in range( m ):
			randomElement = random.randrange( 0, tope+1 );
			edge = bit.binLift( randomElement );
			if ( graph[i][edge]==0 and edge!=i ):
				graph[i][edge] = Wd.gen();
				graph[edge][i]=graph[i][edge];
				tope += 1; cnt += 1;
				bit.update( edge+1, 1 );
		tope += cnt;
		bit.update(i+1,cnt);
	assert( bit.query( n ) == tope );
	return graph

def erdosRenyi( n:int, dens:float, Wd:Distribution=UniformDistribution(1,1) ) -> list[list[int]]:
	"""
	Genera un grafo segun el modelo erdos-renyi. El grafo resultante es no-direccionado

	Parameters
	----------
	n : la cantidad de nodos del grafo
	dens : la probabilidad de escoger cada arista en porcentaje (rango de [0,100] )
	Wd : la distribucion sobre la que se escogeran los pesos de cada arco

	Returns
	-------
	Un grafo en representacion matricial
	"""
	graph=[[0 for _ in range(n)] for _ in range(n)];
	edgeProb = UniformDistribution( 0, 100 );
	for i in range(n):
		for j in range(i+1,n):
			if ( edgeProb.gen() <= dens ):
				graph[i][j]= Wd.gen();
				graph[j][i]= graph[i][j];
	return graph;
def voronoiBasedNetwork( r:float, t:float, l:int,gamma:list[float], C:list[Distribution],R:list[Distribution],D:list[Distribution], keepAllFaces:bool=False ):
	"""
	Computa el grafo segun descrito en "Synthetic Road Networks" de Bauer et al.

	Parameters
	----------
	r : el parametro para la funcion que asigna las probabilidades a las caras
	t : el parametro para el graph spanner
	l : cantidad de iteraciones (subdiviciones a los poligonos)
	gamma : proporcion de caras a escojer por iteracion
	C : lista de distribuciones que determina la cantidad de 'sites' por cada subdivicion en cada iteracion
	R : lista de distribuciones que determinan el rango alrededor de cada 'site' en el que se generaran puntos
	D : lista de distribuciones que determinan la densidad alrededor de cada 'site'
	keepAllFaces : determina si borro las caras no escojidas en cada iteracion

	Returns
	-------
	G : un grafo ponderado en representacion matricial
	"""
	Gadj = voronoiBasedNetworkAdj( r, t, l, gamma, C, R, D, keepAllFaces=keepAllFaces );
	n = len(Gadj);
	G = [[0 for _ in range(n)] for _ in range(n)]
	# lo transformo a matriz
	for u in range(n):
		for v, w, in Gadj[u]:
			 G[u][v] = w;
	return G