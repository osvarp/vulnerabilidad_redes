"""
Autor: Oscar Vargas Pabon

Este archivo contiene implementaciones de funciones sobre puntos, lineas y polinomios

* Class Point(): representa un punto con 'x' y 'y'
* Class Line() : representa una raya de la forma 'y=m*x+b'
* euclideanDistance() : la formula para hallar la distancia en O(1)
* findAngle() : el angulo formado entre dos puntos en radianes O(1)
* calcMediator() : calcula la mediatriz entre dos puntos O(1)
* calcLine() : calcula la linea que pasa por dos puntos en O(1)
* calcPerpendicular() : calcula la perpendicular a una linea que pasa por un punto en O(1)
* calcIntersect() : calcula la interseccion entre dos lineas en O(1)
* calcCenter() : calcula el centro de un circulo que pasa por tres puntos dados en O(1)
* findQuadFormula() : calcula la formula cuadratica dado un punto y una directriz en O(1)
* evalPolynomial() : evalua un polinomio en un valor 'x' en O(degree)
* segmentIntersectLine() : calcula la interseccion entre una recta y un segmento en O(1)
* pointInPolygon() : verifica si un punto se encuentra dentro de un poligono en O(n)
* stabPolygon() : separa el poligono dado segun una recta en O(n) 

Creo que puedo mejorar pointInPolygon (a O(lg n), notas en la funcion) y stabPolygon (no se como)
"""
import math

EPS = pow(10,-9)

class Point:
	"""
	representa un punto en el plano 2D

	Attributes
	----------
	x : la coordenada en x
	y : la coordenada en y

	Notes
	-----
		* Notar que la sobrecarga de '<' ordena primero en orden ascendente en y y luego en x.
			Esto porque no supe hacerlo mejor para la Priority Queue del algoritmo de Fortune
		* Notar que la sobrecarga de '==' considera dos puntos iguales si el error en 'x' y 'y'
			es menor a EPS.
	"""
	def __init__( self, x:float, y:float ):
		self.x = x;
		self.y = y;
	def __lt__( self, other ) -> bool:
		return (self.y > other.y ) if (self.y!=other.y) else (self.x > other.x);
	def __eq__( self, other ) -> bool:
		return abs(self.x-other.x)<=EPS and abs(self.y-other.y)<=EPS;
	def __hash__( self ):
		return (self.x,self.y).__hash__();
	def __repr__(self) -> str:
		return "("+str(self.x)+", "+str(self.y)+")";
	def copy(self) :
		return Point(self.x,self.y);

class Line:
	"""
	Representa una recta.

	Attributes
	----------
	m : la pendiente de la recta
	b : el corte en y de la recta

	Notes
	-----
		* Estoy representando la recta x=c (para c constante) como m:=float("inf") y b:=c
	"""
	def __init__(self,b:float,m:float):
		self.m = m;
		self.b = b;
	def eval( self, x:float ):
		"""
		Evalua la funcion en x.
		"""
		return float("nan") if math.isinf(self.m) else (self.m*x+self.b);
	def invEval( self, y:float ):
		"""
		Evalua en 'y'. En otras palabras retorna el x tal que f(x) = y
		"""
		return ((y-self.b)/self.m) if (self.m != 0) else float("nan");
	def __str__(self) -> str:
		return "y = "+str(self.m)+"*x + "+str(self.b);

def euclideanDistance( p1:Point, p2:Point ) -> float :
	"""
	Calcula la distancia euclidiana entre p1 y p2
	"""
	res = math.sqrt( (p1.x-p2.x)**2 + (p1.y-p2.y)**2 );
	return res;

def findAngle( p1:Point, p2:Point ) -> float:
	"""
	devuelve el angulo de p1 -> p2 en radianes

	Notes
	-----
		* el angulo parte desde p1 (p1 es como el 'origen')
	"""
	res = math.atan2( (p2.y-p1.y), (p2.x-p1.x) );
	res += math.pi;
	return res;

def calcMediator( p1:Point, p2:Point ) -> Line:
	"""
	Calcula la mediatriz entre p1 y p2
	"""
	# edge case
	if ( p1.x == p2.x ): return Line( (p1.y+p2.y)/2,0 );
	elif ( p1.y == p2.y ): return Line( (p1.x+p2.x)/2,float("inf") );

	# calculate the line gradient between the two points
	m = (p2.y-p1.y)/(p2.x-p1.x);

	# calculate the line gradient and a point of the bisectrix
	m_inv = -1/m;
	mid_p = Point( (p1.x+p2.x)/2, (p1.y+p2.y)/2 )

	b = mid_p.y - m_inv*mid_p.x;
	res = Line( b, m_inv );
	return res;

def calcLine( p1:Point, p2:Point ) -> Line:
	"""
	Calcula la recta que pasa por p1 y p2
	"""
	if ( p1.x == p2.x ): return Line( p1.x,float("inf") );

	m = (p2.y-p1.y)/(p2.x-p1.x);
	b = p1.y - m*p1.x;
	return Line( b, m );

def calcPerpendicular( l:Line, p:Point ) -> Line:
	"""
	Calcula la recta perpendicular a 'l' que pasa por 'p'
	"""
	if ( l.m == 0 ): return Line( p.x, float("inf") );
	elif( math.isinf(l.m) ): return Line( p.y, 0 );
	m = -1/l.m;
	b = p.y - m*p.x;
	return Line( b, m );

def calcIntersect( l1:Line, l2:Line ) -> Point:
	"""
	Calcula la interseccion entre las rectas 'l1' y 'l2'

	Note
	----
		* retorna (nan,nan) si no hay ninguna o hay infinitas intersecciones
	"""
	# edge case
	if ( l1.m == l2.m ): return Point( float("nan"), float("nan") );
	elif ( math.isinf(l1.m) or math.isinf(l2.m) ):
		if ( math.isinf(l2.m) ): l1, l2 = l2, l1;
		return Point( l1.b, l2.eval(l1.b) );
	x = (l1.b-l2.b)/(l2.m-l1.m)
	return Point(x,l1.eval(x));

def calcCenter( p1:Point, p2:Point, p3:Point ) -> Point:
	"""
	Calcula el centro del circulo generado por p1,p2,p3
	"""
	l1 = calcMediator( p1,p2 ); l2 = calcMediator( p2, p3 );
	if ( l1.m == float("inf") ): l1 = calcMediator( p1,p3 );
	elif ( l2.m == float("inf") ): l2 = calcMediator( p1, p3 );
	res = calcIntersect( l1,l2 );
	return res;

def findQuadFormula( p:Point, directrix:float ) -> list[float]:
	"""
	Calcula la formula de la parabola dado un punto 'p' y una directriz
	"""
	den = 2*(p.y-directrix);
	return [ 1/den, -2*p.x/den, (p.x**2 + p.y**2 - directrix**2)/den ];
def evalPolynomial( poly:list[float], x:float ) -> float :
	"""
	Evalua un polinomio 'poly' en 'x'
	"""
	res = 0;
	for i in range(len(poly)):
		res += poly[i]*pow(x,i);
	return res;

def segmentIntersectLine( p1:Point, p2:Point, kn:Line ) -> Point :
	"""
	Calcula la interseccion entre la linea 'kn' y el segmento dado por 'p1'-'p2'

	Notes
	-----
		* si no se intersectan retorna (nan,nan)
	"""
	ln:Line = calcLine( p1, p2 );
	pt:Point = calcIntersect( ln, kn );

	# trato de organizar las cosas para no saturar la condicion más rato
	if ( math.isinf(ln.m) ):
		o1, o2 = p1.y, p2.y;
		comp = pt.y;
	else:
		o1,o2 = p1.x, p2.x;
		comp = pt.x;
	if ( o1 > o2 ): o1,o2=o2,o1;

	if ( not math.isnan(comp) and o1 <= comp and comp <= o2 ):
		res = pt;
	else:
		res = Point(float("nan"), float("nan"));
	return res;

def pointInPolygon( polygon:list[Point], point:Point ) -> bool:
	"""
	Verifica si el punto 'point' esta dentro del poligono 'polygon'. Esto lo hago con el algoritmo del 'rayo'

	Parameters
	----------
	polygon : un poligono dado segun una lista ordenada de sus vertices. No importa si es clockwise o counter-clockwise
	point : el punto a verificar

	Returns
	-------
	True -> si 'point' esta dentro de 'polygon'. False -> de lo contrario.

	Notes
	-----
		* Puedo mejorar su complejidad a O(lgk) segun : 
			https://cp-algorithms.com/geometry/point-in-convex-polygon.html
	"""
	cnt:int = 0;
	ray:Line = Line( point.y, 0 );
	for ind in range(len(polygon)):
		nxt:int = (ind+1)%len(polygon);
		pt:Point = segmentIntersectLine( polygon[ind], polygon[nxt], ray );
		if ( not math.isnan( pt.x ) and point.x < pt.x ):
			#print("segment ", polygon[ind], polygon[nxt] );
			cnt +=1;
	res:bool = cnt%2 == 1;
	return res;

def stabPolygon( polygon:list[Point], knife:Line ) -> tuple[list[Point], list[Point]] :
	"""
	Computa los dos poligonos resultantes de 'cortar' 'polygon' por la recta 'knife'

	¿tal vez se pueda mejorar?

	Notes
	-----
		* si 'knife' nunca se intersecta con 'polygon', retorna (polygon,[])
	"""
	res=[[],[]]
	mode = 0;
	for ind in range(len(polygon)):
		nxt:int = (ind+1)%len(polygon);
		pt:Point = segmentIntersectLine( polygon[ind], polygon[nxt], knife )
		res[mode].append( polygon[ind] );
		if ( not math.isnan(pt.x) ):
			res[0].append( pt ); res[1].append( pt );
			mode = (mode^1);
	return (res[0], res[1]);

def polygonArea( polygon:list[Point], absArea:bool=True ) -> float:
	"""
	Calcula el area de un poligono.
	Esto lo hace en tiempo O(k) con k:len(polygon)
	
	La formula la saque de: https://en.wikipedia.org/wiki/Shoelace_formula

	"""
	res:float=0;
	for ind in range(len(polygon)):
		nxt = (ind+1)%len(polygon);
		res += polygon[ind].x*polygon[nxt].y - polygon[ind].y*polygon[nxt].x;
	res /= 2;
	if ( absArea ): res = abs(res);
	return res;