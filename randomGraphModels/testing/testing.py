"""
Autor: Oscar Vargas Pabon

Este archivo lo utilizo para visualizar los metodos que programe para los modelos de generacion
	de grafos pseudo-aleatorios

Hago pruebas de funciones de graphModels.py, fortuneAlgo.py y voronoiNetwork.py

Muchas de las visualizaciones de este archivo se realizan con matplotlib y networkX
"""

from sys import stderr
import __init__

import networkx as nx
import matplotlib.pyplot as plt
import random

from graphModels import *
from fortuneAlgo import *
from voronoiNetwork import *

################################################################################################
####################### Utilidades para visualizar las pruebas #################################
################################################################################################


def printGraph(graph:list[list[float]], lbl:bool=False) -> None:
	"""
	Usa matplotlib y networkX para hacer display del grafo

	Parameters
	----------
	graph : grafo en la representacion matricial de adyacenccia
	lbl : Indica si el grafo ha de ser mostrado con 'labels'
	"""
	G = nx.Graph()
	nodeLabel = {}
	maxi, mini = 0, 1e9
	for act in range(len(graph)):
		G.add_node(act);
		#nodeLabel[act] = act+1;

	edgeWidth=[]
	for row in range(len(graph)):
		for col in range(len(graph[row])):
			if ( graph[row][col]!=0 ):
				G.add_edge( row,col );
	#plt.title('Con UE')
	nx.draw( G, with_labels=lbl) #, labels=nodeLabel, width=edgeWidth );
	plt.show();

def displayPolygon( lst:list[Point], sh=False) -> None:
	"""
	muestra en matplotlib el poligono recibido en la entrada

	Parameters
	----------
	lst : un poligono definido como una lista de puntos
	sh : indica si se quiere mostrar la pestaña de matplotlib al concluir la funcion
	"""
	# recibe un poligono
	for u in range(len(lst)):
		v = (u+1)%len(lst)
		plt.plot( [lst[u].x,lst[v].x], [lst[u].y,lst[v].y] );
	if(sh):plt.show()
def displayArea( allPoly:list[list[Point]], sh=False) -> None:
	"""
	muestra en matplotlib un arreglo de poligonos recibido en la entrada

	Parameters
	----------
	allPoly : un arreglo en donde cada poscicion tiene un poligono definido como una lista de puntos
	sh : indica si se quiere mostrar la pestaña de matplotlib al concluir la funcion
	"""
	for poly in allPoly:
		displayPolygon( poly );
	if(sh):plt.show();

def displayVoronoiGraph(G:list[list[int]],points:list[Point], pAll:bool=False, unpack:bool=True) -> None:
	"""
	Muestra usando matplotlib el grafo de voronoi

	Parameters
	----------
	G : un grafo en representacion lista de adyacencia
	points : un arreglo con el punto que representa cada vertice del grafo
	pAll: 'True' si se quiere imprimir todos los puntos
	unnpack : 'True' si el grafo G tiene pesos vinculados con cada arista 
					G[u] = (v,w) para la arista (u,v) y el peso w
	"""
	for i in range(len(G)):
		plt.plot( points[i].x, points[i].y, "ro" );
		if(pAll):print("_______________",points[i]);
		for j in G[i]:
			if (unpack): j = j[0];
			plt.plot( [points[i].x,points[j].x], [points[i].y,points[j].y] );
			if(pAll):print("* ", points[j]);
		if(pAll):plt.show()
	plt.show();

################################################################################################
################################ Tests a graphModels ###########################################
################################################################################################


def testBarabasiAlbert(n:int,m:int,seed:int=43536) -> None:
	"""
	Hace una prueba visual de grafos generados por el metodo de Barabasi-Albert
	reviso : graphModels.barabasiAlbert()

	Parameters
	----------
	n : la cantidad de nodos
	m : la cantidad de conexiones por nodo ( las conexiones que cada nuevo nodo tratara de hacer, 
			segun lo descrito por Barabasi-Albert )
	seed : la semilla con la que se hara la prueba
	"""
	random.seed(seed)
	G = barabasiAlbert( n,m );
	printGraph(G);
def testErdosRenyi(n:int,dens:float,seed:int=34456546) -> None:
	"""
	Hace una prueba visual de los grafos generados por el metodo de Erdos-Renyi
	reviso : graphModels.erdosRenyi()

	Parameters
	----------
	n : la cantidad de nodos
	dens : La probabilidad de escoger cada arista en porcentaje dens \\in [1,100]
	seed : la semilla con la que se hara la prueba
	"""
	random.seed(seed)
	G = erdosRenyi( n,dens )
	printGraph(G);
def testVoronoiBasedNetwork( seed:int=4345, keepAllFaces:bool=False ):
	"""
	Hago una prueba visual del 'voronoiBasedNetwork'
	reviso : graphModels.voronoiBasedNetwork()
	
	Parameters
	----------
	seed : la semilla con la que se hara la pruebas
	keepAllFaces : determina si borro las caras no escojidas en cada iteracion

	Notes
	-----
		* Los parametros para el voronoiBasedNetwork() se pasan de manera global
	"""
	random.seed(seed);
	G = voronoiBasedNetwork( r,t,l,gamma,C, R, D,keepAllFaces=keepAllFaces );
	#print("graph version ", len(G))
	printGraph(G)


################################################################################################
################################ Tests a fortuneAlgo ###########################################
################################################################################################

def testFortune( n : int, seed:int=24354 ) -> None:
	"""
	Una prueba visual del algoritmo de fortune para la triangulacion delaunay
	reviso : fortuneAlgo.fortuneDelaunay()

	Parameters
	----------
	n : la cantidad de puntos generados aleatoriamente
	seed: la semilla con la que se hara la prueba
	"""
	random.seed(seed)

	down,up=0,10; # generando los puntos pseudo-aleatorios de la prueba
	points = [ Point(random.random()*up,random.random()*up) for _ in range( n ) ];
	#points = [ Point(random.randint(down,up),random.randint(down,up)) for _ in range( n ) ];

	dg = fortuneDelaunay( points );
	# muestro con matplotlib las aristas de la triangulacion utilizando la 
	#    ubicacion 2D de los puntos generados
	displayVoronoiGraph( dg, points, unpack=False )

def testDiagram( n:int, seed:int=345345 ) -> None:
	"""
	Hago una prueba visual del diagrama de voronoi que se genera dentro de un poligono objetivo.
	reviso : fortuneAlgo.voronoiInPolygon()
	
	Parameters
	----------
	n : la cantidad de puntos a generar
	seed : la semilla con la que se hara la prueba

	Notes
	-----
		* el poligono es generado dentro de esta funcion y es un rectangulo
	"""
	random.seed( seed )

	down,up=-10,10 # genero los puntos dentro del rectangulo
	points = [ Point(random.random()*(up-down)+down,random.random()*(up-down)+down) for _ in range( n ) ];
	#points = [ Point(random.randint(down,up),random.randint(down,up)) for _ in range( n ) ];
	
	dg = fortuneDelaunay( points )
	assert( len(dg) == len(points))
	
	polygon = [Point(down,down),Point(down,up),Point(up,up),Point(up,down)] # genero el rectangulo
	vd = voronoiInPolygon( points, dg, polygon );
	
	realArea = polygonArea(polygon); # para probar mas rato que el area del poligono antes y despues
	#										se mantiene
	tot = 0; # para guardar el area en la triangulacion
	# plotea los puntos
	for pt in points:
		plt.plot(pt.x,pt.y,"ro");
	# plotea  los poligonos
	for lst in vd:
		displayPolygon( lst );
		tot += polygonArea( lst )
	plt.show();
	assert( abs(realArea-tot) <= EPS ) # el area total del poligono no fue igual a la suma de los sub-poligonos

def testVoronoiGraph( n : int, seed=42435, mode:bool=False ) -> None:
	"""
	Prueba visualmente el trabajo hecho por 'createVoronoiGraph' que crea el grafo basado en los segmentos
		del diagrama de voronoi en el poligono objetivo
	revisa : fortuneAlgo.createVoronoiGraph

	Parameters
	----------
	n : la cantidad de puntos a poner
	seed: la semilla a hacer la prueba
	mode: si es verdadero, entonces muestra en matplotlib cada poligono por separado. De lo contrario, 
			muestra todos juntos al final del proceso
	Notes
	-----
		* el poligono es generado dentro de esta funcion y es un rectangulo
		* En este punto pueden haber segmentos compartidos por varios puntos
	"""
	random.seed(54576)

	down,up=-10,10 # genero los puntos pseudo-aleatoriamente
	points = [ Point(random.random()*(up-down)+down,random.random()*(up-down)+down) for _ in range( n ) ];
	#points = [ Point(random.randint(down,up),random.randint(down,up)) for _ in range( n ) ];

	# genero un poligono (rectangulo). polygon2 es solo una copia
	polygon = [Point(down,down),Point(down,up),Point(up,up),Point(up,down)]
	up+=1;down-=1;
	polygon2 = [Point(down,down),Point(down,up),Point(up,up),Point(up,down)]


	# para llegar a 'createVoronoiGraph'
	delaunayGraph = fortuneDelaunay( points );
	voronoiPolygon = voronoiInPolygon( points, delaunayGraph, polygon );
	resPoints, vg =  createVoronoiGraph( voronoiPolygon );

	# visualizar con matplotlib 
	for i in range(len(vg)):
		plt.plot( resPoints[i].x, resPoints[i].y, "ro" );
		for j in vg[i]:
			plt.plot( [resPoints[i].x,resPoints[j].x], [resPoints[i].y,resPoints[j].y] );
		if(mode):displayPolygon( polygon2, True );
	if(not mode ):plt.show();


################################################################################################
################################### voronoiNetwork #############################################
################################################################################################


def testSubdividePolygon( n:int,m:int, seed:int=23434565 ) -> None :
	"""
	prueba visualmente la subdivicion de cada poligono usando los diagramas de voronoi para el
		modelo de generacion de grafos

	Parameters
	----------
	n : la cantidad de veces a subdividir
	m : la cantidad de puntos por subdivicion

	"""
	random.seed( seed )
	D, R = UniformDistribution(1,5), UniformDistribution(0.4,2);
	down=-10;up=10;
	allPoly=[[Point(down,down),Point(down,up),Point(up,up),Point(up,down)]]
	for _ in range(n):
		# lo hallo pseudo-aleatoriamente
		ind = random.randrange( 0, len(allPoly) );
		tmp = subdividePolygon( allPoly[ind], m, D, R );

		allPoly.pop( ind );
		allPoly.extend( tmp );
	displayArea( allPoly, True );


def testRoadNetwork( seed:int=34234 ) -> None:
	"""
	Prueba el voronoiNetwork.voronoiRoadNetwork(). Esta version no considera todavia el
		graph-spanner ni el 'flatten' que le hize a eso
	Parameters
	----------
	seed : la semilla para hacer la generacion pseudo-aleatoria

	Notes
	-----
		* Los parametros para el voronoiBasedNetwork() se pasan de manera global
	"""
	random.seed(seed)

	points, vg = voronoiRoadNetwork( l, gamma,C,R,D, keepAllFaces=keepAllFaces );
	displayVoronoiGraph( vg, points, unpack=False )
	
def testVoronoiBasedNetwork2d( seed:int=32454, pAll=False ) -> None:
	"""
	Hace la prueba de voronoiNetwork.voronoiBasedNetwork() haciendo la visualizacion con 
		matplotlib

	Parameters
	----------
	seed : la semilla con la que hacer la generacion pseudo-aleatoria
	pAll : 'True' si se quieren imprimir todos los puntos que representan los vertices

	Notes
	-----
		* Los parametros para el voronoiBasedNetwork() se pasan de manera global
	"""
	random.seed(seed)
	G, points = voronoiBasedNetworkAdj( r,t,l,gamma,C, R, D,keepAllFaces=keepAllFaces,testing=True );
	#print("2d len ", len(points ) );
	displayVoronoiGraph( G, points,pAll=pAll )

################################################################################################
################################################################################################
################################################################################################


if __name__ == "__main__":
	seed= 68732168
	#seed=random.randint(0,2343654);
	r = 1.5
	t = 5;
	l = 3;
	gamma=[1,0.7,0.6]
	C = [UniformDistribution(2,7),UniformDistribution(1,5),UniformDistribution(0.5,4)]
	R = [UniformDistribution(2,4),UniformDistribution(1,2),UniformDistribution(0.5,1)]
	D = [UniformDistribution(0.5,1.5),UniformDistribution(0.5,1),UniformDistribution(0.5,2.5)]

	keepAllFaces=False
	testDiagram( 20,seed=seed );
	testVoronoiGraph( 20, seed=seed );

	testFortune( 10, seed=seed );
	testSubdividePolygon( 5, 50, seed=seed )

	testRoadNetwork( seed=seed );
	testVoronoiBasedNetwork2d( seed=seed, pAll=False );

	testBarabasiAlbert( 15,2 )
	testErdosRenyi( 15,30 );
	testVoronoiBasedNetwork( seed=seed )
	pass