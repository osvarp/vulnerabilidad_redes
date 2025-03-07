"""
Autor: Oscar Vargas Pabon

Esta es una implementacion del algoritmo de Fortune para hallar la 'delaunay triangulation' en O(nlgn)

Esta implementacion esta inspirada en la presentada en el siguiente blog
https://codeforces.com/blog/entry/85638

Tengo algunas dudas sobre la implementacion que estoy usando para la 'beachLine', pues la libreria
	'sortedcontainers' me parecio como extraña. Es de la complejidad O(lgn) de las operaciones de
	"SortedList" que depende la cota O(nlgn)

Mi implementacion del algoritmo de Fortune a veces falla cuando dos puntos tienen el mismo y. Sin embargo,
	esto es muy improbable que ocurra si trabajo con punto flotante.
Mi implementacion de 'createVoronoiGraph' puede fallar si hay dos puntos tales que |p1.y-p2.y| <= EPS
"""
import __init__

from sortedcontainers import SortedList
# https://grantjenks.com/docs/sortedcontainers/sortedlist.html

from heapq import heappush, heappop
# https://docs.python.org/3/library/heapq.html

import math
from geometryPrimitives import *

def multiGraphToGraph( G:list[list[int]] ) -> list[list[int]]:
	"""
	Quita las aristas redundantes de un grafo (repetidas y autociclos).
	Funciona en tiempo O(V+E)

	Parameters
	----------
	G : un grafo en representacion listas de adyacencia

	Returns
	-------
	list[list[int]] : el mismo grafo pero sin aristas repetidas o autociclos

	Notes
	-----
	lo pongo aqui porque varias implementaciones tienden a poner arcos muchas veces
	"""
	dim = len(G);
	vis = [-1 for _ in range(dim)];
	res=[[]for _ in range(dim)]
	for u in range(dim):
		vis[u]=u; # para prevenir self-edges
		for v in G[u]:
			if ( vis[v]!=u ):
				res[u].append( v );
				vis[v] = u;
	return res;

def findQuadIntersect( p1:Point, p2:Point, directrix:float ) -> Point:
	"""
	Halla la interseccion de las parabolas delimitadas por p1,p2 y directrix. Como pueden haber dos,
		retorna la interseccion dada por el arco que comienza en p1 y termina en p2.

	Parameters
	----------
	p1, p2 : los puntos que dan origen a las parabolas
	directrix : la directriz de la parabola

	Returns
	-------
	Point : el punto donde el arco de p1 termina en p2
	"""
	if ( p1.y==p2.y ): return Point( (p1.x+p2.x)/2, p1.y );
	elif ( p1.y == directrix ): return Point( p1.x, p2.y );
	elif ( p2.y == directrix ): return Point( p2.x, p1.y );
	# hallo las formulas de las parabolas
	f1 = findQuadFormula( p1, directrix ); f2 = findQuadFormula( p2, directrix );
	a = f1[0]-f2[0]; b = f1[1]-f2[1]; c = f1[2]-f2[2];# igualo en 'y' las parabolas y reorganizo los terminos

	root = math.sqrt( b**2 - 4 * a * c );# hallo las dos soluciones
	sol1 = (-b-root)/(2*a);
	sol2 = (-b+root)/(2*a);

	#print("tengo opciones: ", Point(sol1,evalPolynomial(f1,sol1)), " <-> ", Point(sol2,evalPolynomial(f1,sol2)) );
	res:float;# escojo entre las respuestas
	if ( p1.y < p2.y ): res=max(sol1,sol2);
	else: res = min(sol1,sol2);

	return Point( res, evalPolynomial(f1, res) );

class Arc:
	"""
	Representa un arco activo de mi 'beachLine'. Esta clase solo puede ser usada para manejar a la vez
		un solo 'fortuneDelaunay'. Esto porque la manera en la que le doy acceso a info como 'sweepline' y
		los puntos, es mediante variables globales dentro de la clase. No sé si esto afecte algo

	Attributes
	----------
		global
	sweepline : la poscicion en 'y' de la 'sweepline'. Lo necesito para calcular el orden de los arcos
	allPoints : una referencia a los puntos usados
	"""
	sweepLine:float=float("nan");
	allPoints:list[Point]=[]

	def findXvalue( obj, actSweepline:float ) -> float:
		"""
		Halla el punto donde el arco termina. Delimito el arco como obj.p que termina en obj.q
		"""
		res:float;
		if ( obj.p==-1 ): res=obj.q;
		else: res=findQuadIntersect( Arc.allPoints[obj.p], Arc.allPoints[obj.q], actSweepline ).x;
		return res;

	def __init__(self,p:int,q:int):
		self.p = p; self.q = q;
		self.myId = 0;
	def __lt__(self,other) -> bool:
		res:bool; # edge cases
		if ( self.q==-1 or other.q==-1 ): res=(other.q==-1);
		elif ( math.isinf(self.q) or math.isinf(other.q) ): res = self.q < other.q;
		elif ( math.isinf(self.p) or math.isinf(other.p) ): res = self.p < other.p;
		else:
			# hallo y comparo los x
			r1 = Arc.findXvalue( self, Arc.sweepLine ); r2 = Arc.findXvalue( other, Arc.sweepLine );
			res = r1 < r2;
		return res;
	def __eq__(self,other) -> bool:
		res = self.p==other.p and self.q==other.q;
		return res;
	def __repr__(self)->str:
		return "("+str(self.p)+", "+str(self.q)+" -> "+str(self.myId)+")";



def fortuneDelaunay( points:list[Point] ) -> list[list[int]]:
	"""
	Mi burda implementacion del algoritmo de Steven Fortune para realizar la triangulacion de delaunay.
	Esta fuertemente inspirada en la implementacion en: https://codeforces.com/blog/entry/85638
	Si 'SortedList' permite (la documentacion de eso dice que si), funciona en O(lgn)

	Parameters
	----------
	points : la lista de puntos sobre los que quiero generar la triangulacion de delaunay

	Returns
	-------
	delaunayGraph : un grafo en donde (u,v) : E representa un segmento de un triangulo entre u y v
						en la triangulacion de los puntos
	"""
	dim = len(points)

	Arc.sweepLine=0;
	Arc.allPoints=points;
	
	delaunayGraph = [[] for _ in range(dim)];

	beachLine = SortedList();
	beachLine.add( Arc(float("inf"),-1) ); beachLine.add(Arc(float("-inf"),float("-inf")));

	pq = []

	def updArc( ind:int ) -> None :
		"""
		Actualiza el evento de borrado del arco actual. Hace falta observar que un arco solo puede tener
			un evento de borrado activo a la vez.

		Parameters
		----------
		ind : el indice en el 'beachline' del arco a actualizarse
		"""
		p1 = beachLine[ind-1].p;
		p2,p3 = beachLine[ind].p,beachLine[ind].q;
		#print("*********updating arc ", beachLine[ind] )
		beachLine[ind].myId += 1;

		if ( p1 < 0 or p1 >= dim or p2 < 0 or p2 >= dim or p3 < 0 or p3 >= dim ): return;
		pt = calcCenter(points[p1],points[p2],points[p3])

		pt.y = pt.y-math.sqrt( (pt.x-points[p1].x)**2 + (pt.y-points[p1].y)**2 );

		# not posible to generate Arc
		if ( math.isnan(pt.x) or pt.y >= Arc.sweepLine+EPS or Arc.findXvalue(beachLine[ind],pt.y)>Arc.findXvalue(beachLine[ind-1],pt.y)+EPS ):return;
		#print("circle ",p1,p2,p3, " due to ",pt)
		heappush( pq, ( pt,(p1,p2,p3), beachLine[ind].myId ) );

	def addPoint( ind:int ) -> None :
		"""
		maneja el evento de añadir un punto a mi "beachLine"
		
		Parameters
		----------
		ind : el indice del punto a añadirse
		"""
		# find y-arc in beachline
		#print("start of addPoint ", points[ind] );
		act = beachLine.bisect_left( Arc(-1,points[ind].x) );

		# debo tener mucho cuidado con el add porque en este momento frst==scnd y debo asegurar que frst
		# se ingrese antes que scnd
		frst, scnd = Arc( beachLine[act].p, ind ), Arc(ind,beachLine[act].p)
		if ( beachLine[act].q != -1 and points[ind].y!=points[frst.p].y ):
			beachLine.add( frst ); updArc( act )
			act += 1;

		beachLine.add( scnd );

		updArc( act+1 );
		#print( "beach ", beachLine, Arc.sweepLine )

	def delArc( p1:int,p2:int,p3:int,eventId:int,yIntersect:float ) -> bool:
		"""
		maneja el evento de borrar un arco de mi 'beachLine'

		Parameters
		----------
		p1, p2, p3 : los puntos que forman los arcos involucrados en el evento.
						El arco a borrarse es el delimitado por (p2,p3)
		eventId : el identificador del evento (para saber si es valido)
		yIntersect : el 'y' del evento

		Returns
		-------
		True -> si borra el arco. False -> si no borra el arco (evento invalido).
		"""
		act = beachLine.bisect_left(Arc(p2,p3));
		#print( "trying del ", p1,p2,p3, " id ", eventId, beachLine)
		Arc.sweepLine = yIntersect;


		# check if it is still valid
		if ( Arc(p2,p3) != beachLine[act] or beachLine[act].myId != eventId ): return False;
		#print("circle event ",p1,p2,p3)

		# update beachLine
		beachLine.pop( act );
		beachLine[act-1].q=p3;
		
		# update affected arcs
		updArc( act-2 ); updArc( act-1 ); updArc( act );

		# add all edges
		delaunayGraph[p1].append(p2); delaunayGraph[p2].append(p1);
		delaunayGraph[p2].append(p3); delaunayGraph[p3].append(p2);
		delaunayGraph[p1].append(p3); delaunayGraph[p3].append(p1);
		#print(beachLine);
		return True;

	for i in range(dim):
		heappush( pq, (points[i],i,-1) )
	while ( len(pq) > 0 ):
		pt, ind, eventId = pq[0];
		heappop( pq );
		#print( "__________________________Event starts at ", pt.y );
		if ( eventId == -1 ):
			Arc.sweepLine = pt.y;
			addPoint( ind );
		else:
			tmp = Arc.sweepLine;
			# dejo un espacio entre los eventos para poder hacer la busqueda binaria en mi beachLine, 
			# muy cerca del evento se jode un toque por el error al hacer los calculos
			Arc.sweepLine = (Arc.sweepLine+pt.y)/2;
			validEvent = delArc( ind[0], ind[1], ind[2], eventId, pt.y );

			# esto porque en ocasiones se duplica el evento, lo que jode un toque el espacio que dejo para
			# poder hacer la busqueda en la beachLIne
			if ( not validEvent ): Arc.sweepLine=tmp;
	# esto lo hago porque una arista puede repetirse varias veces
	delaunayGraph = multiGraphToGraph( delaunayGraph );
	return delaunayGraph;

def voronoiInPolygon( points:list[Point], delaunay:list[list[int]], polygon:list[Point] ) -> list[list[Point]]:
	"""
	Computa el diagrama de voronoi dentro de un poligono convexo.

	Parameters
	----------
	points : los puntos de los cuales se derivo la triangulacion de delaunay
	delaunay : el grafo que representa la triangulacion de delaunay
	polygon : el poligono que encierra el area del diagrama

	Returns
	-------
	voronoiDiagram : una lista de poligonos que representan el diagrama de voronoi
	"""
	voronoiDiagram=[None for _ in range(len(points))];
	for ind in range(len(points)):
		act = polygon.copy();
		for x in range(len(delaunay[ind])):
			# reduzco el poligono segun las aristas de la triangulacion
			bs:Line = calcMediator( points[delaunay[ind][x]], points[ind] );
			op1, op2 = stabPolygon( act, bs );

			# veo en cual de los lados está mi punto
			if ( pointInPolygon(op1, points[ind] ) ):
				act = op1;
			else:
				act = op2;
		voronoiDiagram[ind] = act;
	return voronoiDiagram;


def createVoronoiGraph( vp:list[list[Point]] ) -> tuple[list[Point],list[list[int]]]:
	"""
	crea el denominado grafo de voronoi a partir de los poligonos que representan las caras de voronoi
	Funciona en tiempo O(klgk) donde k es la suma de los puntos en todos los poligonos

	Parameters
	----------
	vp : una lista de poligonos que representan las caras del diagrama de voronoi

	Returns
	-------
	(ind_point, voronoiGraph)
		ind_point : guarda la informacion de los puntos que forman parte del grafo de voronoi
		voronoiGraph: un grafo en representacion por lista de adyacencia donde (u,v) representa un
						segmento entre ind_point[u] y ind_point[v] en el diagrama de voronoi.
	"""
	# vp -> voronoi polygons
	point_ind:map[Point,int] = {}; ind_point:list[Point] = [];
	voronoiGraph = []

	# para poder buscar los puntos (falla si dos puntos tienen un 'y' muy cercano)
	voronoiPoints = SortedList();
	voronoiPoints.add( Point(float("-inf"),float("-inf")) ); voronoiPoints.add( Point( float("inf"),float("inf") ) );
	for face in vp:
		for ind in range(len(face)):
			# buscamos si el punto ya esta catalogado.
			vind:int = voronoiPoints.bisect_right( face[ind] );
			if ( voronoiPoints[vind] == face[ind] ):
				# es importante asignar, pues el == es aproximado por EPS
				face[ind] = voronoiPoints[vind];
			elif ( voronoiPoints[vind-1] == face[ind] ):
				# es importante asignar, pues el == es aproximado por EPS
				face[ind] = voronoiPoints[vind-1];
			else:
				# creamos el nuevo punto y actualizamos
				voronoiPoints.add( face[ind] );
				point_ind[face[ind]] = len(ind_point);
				ind_point.append( face[ind] );
				voronoiGraph.append( [] );
		# recorro el poligono para poner las aristas que corresponden a sus segmentos
		for ind in range(len(face)):
			nxt = (ind+1)%len(face);
			u,v = point_ind[face[ind]], point_ind[face[nxt]];
			voronoiGraph[u].append( v ); voronoiGraph[v].append( u );
	# para evitar auto-ciclos y que se repita la misma arista
	voronoiGraph = multiGraphToGraph( voronoiGraph );	
	return (ind_point, voronoiGraph);
