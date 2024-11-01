"""
Autor: Oscar Vargas Pabon

Aqui tengo el codigo que me permite construir el grafo descrito en "Synthetic Road Networks" de Bauer et al.
	Este modulo se apoya de 'geometryPrimitives', 'randomDistributions' y 'fortuneAlgo'
"""

import __init__
from fortuneAlgo import fortuneDelaunay, voronoiInPolygon, createVoronoiGraph
from geometryPrimitives import *
from randomDistributions import *
import random, math

from heapq import heappush, heappop
# https://docs.python.org/3/library/heapq.html

# set union-find de toda la vida
class UnionFind():
	def __init__(self, n:int):
		self.__pi = [ i for i in range(n) ];
		self.__sz = [ 1 for _ in range(n) ];
	def findRoot( self, v:int ) -> int:
		res:int;
		if ( self.__pi[v] == v ):
			res = v;
		else:
			res = self.findRoot(self.__pi[v]);
			self.__pi[v] = res;
		return res;
	def join( self, u:int, v:int ) -> None:
		u, v = self.findRoot(u), self.findRoot(v);
		if ( u != v ):
			if ( self.__sz[u] < self.__sz[v] ): u,v=v,u;
			self.__sz[u] += self.__sz[v];
			self.__pi[v] = u;
	def sameSet( self, u:int, v:int ) -> bool:
		u, v = self.findRoot(u), self.findRoot(v);
		return (u==v);


def subdividePolygon( polygon:list[Point], n:int, D:Distribution, R:Distribution ) -> list[list[Point]]:
	"""
	Esta funcion subdivide el poligono de la manera descrita en "Synthetic Road Networks"

	Parameters
	----------
	polygon : el poligono que encierra el area a subdividir
	n : la cantidad de 'site' a generar
	D : la distribucion con la que se hallara la densidad alrededor de cada 'site'
	R : la distribucion con la que se hallara el radio de los puntos alrededor de cada 'site'

	Returns
	-------
	list[list[Point]] : una lista de poligonos ( que representan el diagrama de voronoi alrededor de 
							cada punto generado )
	"""
	points:list[Point]=[]

	if ( len(polygon) < 3 ): print(polygon);
	assert( len(polygon) >= 3 );
	
	siteGenerator = PolygonRandomPoint( polygon );
	for _ in range(n):
		site = siteGenerator.gen();
		alpha = D.gen();
		r = R.gen();
		m = math.ceil( pow(r,alpha) );

		points.append( site );
		radPointGen = RandomRadialPoint( site, r )
		for _ in range(m):
			pt = radPointGen.gen();
			if ( pointInPolygon(polygon,pt) ):
				points.append( pt );
	dg = fortuneDelaunay( points ); # dg -> delaunay graph
	vp = voronoiInPolygon( points, dg, polygon ); # vp -> voronoi polygons
	return vp;

def voronoiRoadNetwork( l:int, gamma:list[float], C:list[Distribution],R:list[Distribution],D:list[Distribution], probAssign=lambda f: polygonArea(f), width:float=10,height:float=10,keepAllFaces:bool=False ) -> tuple[list[Point],list[list[int]]]:
	"""
	Genera el voronoiGraph de la manera descrita en "Synthetic Road Networks". La unica diferencia es que
		preferi darle una probabilidad a cada cara, en vez de escoger las 'm' de menor tamaño.

	Parameters
	----------
	l : cantidad de iteraciones (subdiviciones a los poligonos)
	gamma : proporcion de caras a escojer por iteracion
	C : lista de distribuciones que determina la cantidad de 'sites' por cada subdivicion en cada iteracion
	R : lista de distribuciones que determinan el rango alrededor de cada 'site' en el que se generaran puntos
	D : lista de distribuciones que determinan la densidad alrededor de cada 'site'
	probAssign : Una funcion que asigna la probabilidad de elegir una cara
	width : ancho del rectangulo inicial
	height : altura del rectangulo inicial
	keepAllFaces : determina si borro las caras no escojidas en cada iteracion

	Returns
	-------
	(points, voronoiGraph)
		points : los puntos asociados a los nodos del grafo de voronoi
		voronoiGraph : el grafo de voronoi
	"""
	assert( l <= len(gamma) and l <= len(C) and l <= len(R) and l <= len(D) );
	allPolygon = [ [Point(0,0),Point(0,height),Point(width,height),Point(width,0)] ]
	bit=BIT();
	for i in range(l):
		m = math.ceil(gamma[i]*len(allPolygon));

		# calculo la probabilidad total
		allProb = [ probAssign(face) for face in allPolygon ] # allProb -> toda la probabilidad de cada cara
		totProb = sum(allProb); # totProb ->  la suma de toda la probabilidad

		bit.loadArr( allProb ) # contruyo mi bit

		elements=[]
		# este ciclo funciona en O(k+m*lgk) donde k:=len(allPolygon)
		for _ in range(m):
			search = random.random()*totProb; # genero el valor a buscar
			ind = bit.binLift( search ); # lo busco

			# actualizo mi bit
			bit.update( len(allPolygon), -allProb[-1] );
			bit.update( ind+1, allProb[-1]-allProb[ind] );

			totProb -= allProb[ind]; # actualizo mi probabilidad total
			elements.append( allPolygon[ind] ); # lo añado a los elementos a subdividir

			# quito el poligono de mi probabilidad y de mis poligonos
			allPolygon[ind] = allPolygon[-1]; allPolygon.pop()
			allProb[ind] = allProb[-1]; allProb.pop();


		# realizo el proceso de subdivision de los poligonos seleccionados
		newPolygonSet=[]
		for face in elements:
			n = math.ceil( C[i].gen() );
			actvp = subdividePolygon( face, n, D[i], R[i] );
			newPolygonSet.extend( actvp );

		# por si no quiero perder las posibilidades
		if( keepAllFaces ): 
			newPolygonSet.extend(allPolygon);
		allPolygon = newPolygonSet

	points, voronoiGraph = createVoronoiGraph( allPolygon );
	return points, voronoiGraph;

def dijkstra( G:list[list[(int,float)]], s:int, d:int ) -> float :
	"""
	Retorna el camino de minimo costo entre los vertices 's' y 'd'

	Parameters
	----------
	G : un grafo ponderado en representacion de listas de adyacencia
	s : el nodo de origen
	d : el nodo de destino
	"""
	vis={}
	vis[s] = 0; vis[d] = float("inf");
	act = s;
	pq = [ (0,s) ];
	while ( act != d and len(pq) > 0 ):
		cost,act = heappop( pq );
		if ( cost <= vis[act] ):
			for edge, weight in G[act]:
				if ( edge not in vis or vis[edge] > cost+weight ):
					heappush( pq, (cost+weight,edge) );
					vis[edge] = cost+weight;
	return vis[d];
def greedyGraphSpanner( G:list[tuple[float]],dim:int, t:float ) -> list[list[(int,float)]]:
	"""
	Realiza un t-spanner como descrito en el paper "Synthetic Road Networks" de Bauer et al.

	parameters
	----------
	G: un grafo en representacion de lista de aristas
	dim: la cantidad de nodos del grafo
	t : la tolerancia minima para construir el graph-spanner

	Returns
	-------
	list[list[(u:int,w:float)]] : un grafo ponderado en representacion de lista de adyacencia
									en donde G[u] = [ (v1, w1), ... , (vk,wk) ]
									y cada vi representa (u,vi) con costo wi.
	"""
	SG = [[]for _ in range(dim)];
	G.sort( key=lambda x:-x[2]); # ordeno por el peso de la arista en orden creciente
	uf = UnionFind( dim );
	for u,v,w in G:
		if ( not uf.sameSet( u, v ) or dijkstra( SG, u, v ) > t*w ):
			SG[u].append( (v, w) );
			uf.join( u, v );
	return SG;

def flattenEdges( points:list[Point], voronoiGraph:list[list[int]] ) -> list[list[int]]:
	"""
	Esta funcion resuelve el problema de que al subdividir los poligonos, nos encontremos con que subdividimos
	dos poligonos que compartian el segmento A-B. Esto genera que se generen las aristas (A,C) y (A,D) por mas
	de que C y D formen parte del mismo segmento.
	segmento -> |- A - C - D - B |
	Se podria decir que esta funcion lo 'corrige'

	Parameters
	----------
	points : los puntos que forman parte del grafo de voronoi
	voronoiGraph : el grafo de voronoi a 'corregir'

	Returns
	-------
	voronoiGraph : el grafo ya 'corregido'

	Notes
	-----
	Para tratar de hacerlo eficiente, ordeno las aristas del 'voronoiGraph[node]' segun el angulo que 
		forman los puntos. Esto me permite hacer busqueda binaria sobre el angulo. Sin embargo, ahora que 
		reflexiono, el grafo de voronoi tiene un grado muy bajo.
	"""
	oposingEdge = lambda x : x-math.pi if x >= math.pi else x+math.pi;

	def binSearch( node:int, val:float ) -> int :
		"""
		Hace busqueda binaria sobre el angulo en la lista de los adyacentes a 'node'.
		Funciona en O(lgk) donde k:=len(voronoiGraph[node]). Esto porque cada arista solo puede ser visitada dos
			veces: una en el ciclo principal y la otra en la recursion de 'getCollinearElements'

		Parameters
		----------
		node : el nodo que identifica la lista de adyacentes que busco
		val : el valor del angulo que estoy buscando

		Returns
		-------
		-1 -> si no hay ninguna arista que de el angulo deseado
		opt -> donde opt es el 'lower_bound' sobre el angulo
		"""
		myFun = lambda mid: findAngle( points[node], points[voronoiGraph[node][mid]] )-val;#notar '-val'
		l = 0; r = len(voronoiGraph[node])-1; opt = -1;
		while ( l <= r ):
			mid = (l+r)//2;
			if ( abs( myFun( mid ) ) <= EPS ):
				opt = mid; r = mid-1;
			elif ( myFun(mid) > 0 ):
				r = mid-1;
			elif ( myFun(mid) < 0 ):
				l = mid+1;
		return opt;
	def getCollinearElements( node:int,teta:float, allPoints:list[int] )->None:
		"""
		Halla recursivamente los puntos que se encuentran en un segmento. Estos los identifico por el angulo
			que generan.
		
		Parameters
		----------
		node : el nodo sobre el que estamos buscando mas aristas colineales
		teta : el angulo que identifica el segmento
		allPoints : los puntos hallados

		Notes
		-----
			* Los puntos encontrados los retorno de manera implicita en 'allPoints'
			* teta y points[node] son los que realmente identifican el segmento
		"""
		actInd = binSearch( node, teta );
		if ( actInd == -1 ): return;
		act = voronoiGraph[node][actInd]
		assert( abs(findAngle(points[node],points[act])-teta) <= EPS ); # aseguro el binSearch
		
		# dejo vivo a 'act' porque ahi es donde voy mas rato a sobreescribir el segmento
		allPoints.append( act );
		getCollinearElements( act, teta, allPoints );
		while ( actInd+1 < len(voronoiGraph[node]) and abs(findAngle( points[node], points[voronoiGraph[node][actInd+1]] )-teta) <= EPS ):
			nxt = voronoiGraph[node].pop(actInd+1);
			allPoints.append( nxt );
			getCollinearElements( nxt, teta, allPoints );
	def distributeOnEdge( node:int, act:int ) -> None:
		"""
		(node,voronoiGraph[node][act]) representa el inicio de un segmento. Lo que hace la funcion
			es tratar de encontrar todos los puntos del segmento y reorganizarlos de manera que se representen
			como un camino dentro del grafo

		Parameters
		----------
		node : el nodo de inicio del segmento
		act : el indice de la arista que representa el segundo punto del segmento
		"""
		allPoints = [];
		teta = findAngle( points[node], points[voronoiGraph[node][act]] );
		
		getCollinearElements( node, teta, allPoints );
		allPoints.sort( key= lambda x: euclideanDistance( points[node], points[x] ) )
		
		for ind in range(1,len(allPoints)):
			# no poner esto genera bugs raros
			if ( allPoints[ind]==allPoints[ind-1] ):continue;
			vgInd = binSearch( allPoints[ind-1], teta );
			voronoiGraph[allPoints[ind-1]][vgInd] = allPoints[ind];

	for act in range(len(voronoiGraph)):
		# recordar que el primer parametro de 'findAngle' fija el punto sobre el que se calculara el angulo
		voronoiGraph[act].sort( key= lambda x : findAngle( points[act], points[x] ) );
	for node in range(len(voronoiGraph)):
		act = 0; # hago este ciclo asi porque el tamaño de los adyacentes de 'voronoiGraph[node]' puede cambiar
		while ( act < len(voronoiGraph[node]) ):
			## checks if it is the last point on the segment
			if ( binSearch( node, oposingEdge( findAngle( points[node],points[voronoiGraph[node][act]] ) ) ) == -1 ):
				distributeOnEdge( node, act );
			act += 1;
	return voronoiGraph;

def voronoiBasedNetworkAdj( r:float, t:float, l:int,gamma:list[float], C:list[Distribution],R:list[Distribution],D:list[Distribution], width:float=10,height:float=10, keepAllFaces:bool=False, testing:bool=False ):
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
	width : ancho del rectangulo inicial
	height : altura del rectangulo inicial
	keepAllFaces : determina si borro las caras no escojidas en cada iteracion
	testing : determina si retorna tambien los puntos

	Returns
	-------
	if ( testing ) -> (points, G). else -> G
		points : los puntos del grafo
		G : un grafo ponderado en representacion de listas de adyacencia
	"""
	# La idea tras esta funcion es la de "Random road networks: the quadtree model"
	myProbAssign=lambda face:pow(r,polygonArea(face));
	
	points,voronoiGraph = voronoiRoadNetwork( l,gamma, C, R, D, width=width, height=height,probAssign=myProbAssign, keepAllFaces=keepAllFaces );
	# para 'unificar' los segmentos que pertenecen a dos polinomios que fueron subdivididos
	voronoiGraph = flattenEdges( points, voronoiGraph );

	# lo transformo a representacion lista de aristas para utilizar 'greedyGraphSpanner'
	edgeRepr=[]
	for u in range(len(voronoiGraph)):
		for v in voronoiGraph[u]:
			edgeRepr.append( (u, v, euclideanDistance(points[u], points[v])) );
	G = greedyGraphSpanner( edgeRepr, len(voronoiGraph), t );

	# para poder dibujarlo en 2D si lo necesito/quiero
	res = (G,points) if testing else G;
	return res;