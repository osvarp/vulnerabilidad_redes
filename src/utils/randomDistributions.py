"""
Autor: Oscar Vargas Pabon

Aqui tengo distribuciones y generadores de puntos aleatorios.

Clase BIT:
	operacion loadArr, update, query y binLift

Clase Distribution:
	* Clase UniformDistribution(a,b)      : Genera números uniformemente en el rango [a,b]
	* Clase ExponentialDistribution(lamb) : Genera números que siguen una distribucion exponencial 
												con lambda=lamb
	* Clase RandomRadialPoint(Point,r)    : Genera puntos a distancia r del punto dado en el constructor
	* Clase PolygonRandomPoint(Polygon)   : Genera puntos uniformemente dentro del poligono

Notes
-----
	* La clase BIT la estoy usando para hacer 'sampling' de distribuciones dado el 'peso' de cada elemento.
		Si el evento i tiene probabilidad prob[i], entonces creo un BIT con el vector prob, genero 
		números aleatorios en el rango [0,sum(prob)] y obtengo su respectivo indice en O(lg n) con la
		funcion binLift
"""
from utils.geometryPrimitives import *
import random, math

class BIT():
	"""
	Binary Indexed Tree implementado con indexacion en 1. Soporta numeros (float, int) y el arbol esta 
		implementado sobre la suma +.

	Attributes
	----------
	__tree : contiene la información del arbol
	"""
	def __init__( self, n:int=0 ):
		self.__tree = [ 0.0 for _ in range( n+1 ) ]
	def loadArr( self, arr:list ) -> None:
		"""
		Carga un arreglo en tiempo O(n) donde n:=len(arr). Esto cambia las dimensiones de __tree
		"""
		self.__tree = [ 0.0 for _ in range(len(arr)+1) ];
		for i in range(1,len(arr)+1):
			self.__tree[i] += arr[i-1];
			nxt:int = i + (i&(-i));
			if ( nxt <= len(arr) ):
				self.__tree[nxt] += self.__tree[i];
	def update( self, pos:int, value:float ) -> None:
		"""
		Actualiza el valor en 'pos' a arr[pos] += value;
		"""
		assert(pos > 0);
		while ( pos < len(self.__tree) ):
			self.__tree[pos] += value;
			pos += (pos&(-pos));
	def binLift( self, value ) -> int:
		"""
		Retorna el indice tal que pref[ind] < val y pref[ind+1]>=val

		La idea la saque de: https://codeforces.com/blog/entry/61364
		"""
		res = 0;
		for e in range( len(self.__tree).bit_length()-1, -1, -1 ):
			act = (1<<e);
			if ( (res|act) < len(self.__tree) and self.__tree[res|act] < value ):
				value -= self.__tree[res|act];
				res |= act;
		return res;
	def query( self, pos:int ): 
		"""
		Retorna arr[1]+arr[2]+...+arr[pos]
		"""
		res=0
		assert( pos < len(self.__tree));
		while ( pos > 0 ):
			res += self.__tree[pos];
			pos -= (pos&(-pos));
		return res;
	def __repr__(self) -> str:
		return " , ".join( list(map(str,self.__tree)) );

# esta trata de ser como una clase virtual, pero no supe como hacerla bien
class Distribution():
	def __init__( self ):
		pass
	def gen( self ):
		pass

class UniformDistribution(Distribution):
	"""
	Una distribucion uniforme sobre [a,b]. Cada punto tiene 1/(b-a) probabilidad de generarse.

	Attributes
	----------
	__range : el rango de numeros a generarse (b-a)
	__offset : con __range se generan numeros de [0,__range], este __offset acomoda este rango a [a,b]
	"""
	def __init__( self, a:float, b:float ):
		self.__range = (b-a);
		self.__offset = a;
	def gen( self ) -> float:
		"""
		Genera un numero aleatorio entre [a,b]
		"""
		return random.random()*self.__range + self.__offset;
class ExponentialDistribution(Distribution):
	"""
	Una distribucion exponencial con parametro lambda (renombrado en el codigo a 'lamb').
		Esta definida como lambda*EXP(-lambda*x).

	Attributes
	----------
	__lamb : el lambda que caracteriza la distribucion exponencial
	__threshold : se le puede asignar un valor no nulo para mover el punto inicial de la distribucion
					(para que ya no inicie en 0, sino en __threshold)
	"""
	def __init__( self, lamb:float, threshold:float=0.0 ):
		self.__lamb = lamb; self.__threshold = threshold;
		assert( lamb != 0 )
	def gen( self ) -> float :
		"""
		Para calcular segun la distribucion, tengo la funcion de distribucion (acumulativa) F.
			Luego genero un numero aleatorio entre [0,1] y hallo x tal que F(x)=y.
		F(x) = 1-exp(-lambda*x), x = ln(1-F(x))/lambda
		"""
		y = random.random(); # en y==1 nos salimos de los limites de 'log'
		while ( y == 1 ): y = random.random();

		res:float = -math.log(1-y)/self.__lamb;
		res += self.__threshold;
		return res;

class RandomRadialPoint(Distribution):
	"""
	Genera un numero aleatorio sobre el circulo de radio 'r' y centro en 'pt'

	Attributes
	----------
	__pt : el centro del circulo
	__r : el radio del circulo
	__angleGen : una distribucion que genera un angulo aleatorio (en radianes) con igual probabilidad
	"""
	def __init__( self, pt:Point, r:float ):
		self.__pt = pt; self.__r = r;
		self.__angleGen=UniformDistribution(0, 2*math.pi);
	def gen( self )->Point:
		"""
		Genera el numero aleatorio. Esto lo hace hallando el punto que esta a __r unidades de la direccion que
			genere __angleGen.
		"""
		angle = self.__angleGen.gen();
		co = self.__r*math.cos( angle ); #cateto opuesto
		ca = self.__r*math.sin( angle ); #cateto adyacente
		return Point( self.__pt.x+ca, self.__pt.y+co );

class PolygonRandomPoint(Distribution):
	"""
	Genera puntos aleatorios que yacen dentro de un poligono. Cada punto es equiprobable de ser generado.
	Esto lo hago descomponiendo el poligono en triangulos. Cada triangulo es tan probable de ser escogido
		como el área que encierra dentro del poligono. Luego de escoger uno de los triangulos, escojo
		un punto aleatorio dentro de este.

	Attributes
	----------
	__polygon : hago una copia del poligono para evitar compartir la misma lista e instancias. Esto porque
					alguna parte del programa podría querer modificar el poligono, resultando en errores 
					muy dificiles de debuggear.
	__bit : un BIT con las areas de los triangulos
	__randomTriangleChooser : Una distribucion uniforme que me permite escojer un triangulo del __bit.
	"""
	@staticmethod
	def triangleRandomPoint( p1:Point, p2:Point,p3:Point ) -> Point:
		"""
		Dado p1,p2,p3 que representan un triangulo, computo un punto aleatorio que llace dentro.

		Mi idea es generar el punto aleatorio para un rectangulo, luego transformarlo a un paralelogramo,
			para despues convertirlo en un triangulo y finalmente rotarlo y trasladarlo a la poscicion 
			original del triangulo dado.
		
		Notes
		-----
			* Las rotaciones de los puntos las saque de: https://academo.org/demos/rotation-about-point/

		"""
		# mejorar los criterios para ordenar puntos
		pa = Point(p2.x-p1.x, p2.y-p1.y); pb = Point(p3.x-p1.x,p3.y-p1.y);

		if ( pa.x*pb.x + pa.y*pb.y < 0 ): return PolygonRandomPoint.triangleRandomPoint( p3,p1,p2 );

		h = math.sqrt( pa.x**2 + pa.y**2 ); # hipotenusa del triangulo generado por el vector pa
		cos = pa.x/h; sen = pa.y/h;
		
		# hago una rotacion de -teta ( donde teta es el angulo de p1-p2)
		width = pa.x*cos - pa.y*(-sen);
		height = pb.y*cos + pb.x*(-sen);
		cut = pb.x*cos - pb.y*(-sen);

		# en este caso se buguea la implementacion mia
		if ( cut > width ): return PolygonRandomPoint.triangleRandomPoint( p3, p1, p2 );
		assert ( width >= cut ); assert( cut >= 0 );

		# puntos del rectangulo 
		x = random.random()*width; y = random.random()*height;		

		# lo vuelvo un paralelogramo
		ln:Line = calcLine( Point(0,0), Point(cut, height) );
		#print(ln, "width: ", width, " - cut : ", cut, " - height: ", height) # si width < cut o cut < 0 se chotea
		if ( (ln.eval( x )-y)*ln.eval(width) < 0 ): 
			x += width;
		
		# lo vuelvo un triangulo
		ln:Line = calcLine( Point(width,0), Point(cut,height) );
		if ( ( (ln.eval(x)-y)*ln.eval( 0 ) < 0 ) or ( math.isinf(ln.m) and (ln.b-x)*ln.b ) < 0 ):
			y = height-y;
			x = width-(x-cut) + cut;
			x -= cut;

		# lo roto en teta
		x,y = x*cos-y*sen, y*cos+x*sen;

		return Point( x+p1.x, y+p1.y );
	def __init__( self, polygon:list[Point] ):
		assert(len(polygon)>=3); # para que sea efectivamente un polinomio
		self.__polygon = [pt.copy() for pt in polygon]; # por si acaso lo copio

		# para poder elegir un triangulo en tiempo O(lgn)
		self.__bit = BIT();
		toLoad = [ polygonArea( [polygon[0],polygon[i-1],polygon[i]] ) for i in range(2,len(polygon)) ]
		self.__bit.loadArr( toLoad );

		# para escoger el triangulo
		tope:float = sum(toLoad);
		self.__randomTriangleChooser = UniformDistribution(0,tope);
	def gen( self ) -> Point:
		"""
		genero el punto aleatorio
		"""
		triangleDist:float = self.__randomTriangleChooser.gen();
		triangleInd = self.__bit.binLift( triangleDist );
		return PolygonRandomPoint.triangleRandomPoint( self.__polygon[0], self.__polygon[triangleInd+1],self.__polygon[triangleInd+2] );
