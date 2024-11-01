"""
Autor: Oscar Vargas Pabon

Estoy probando los archivos en utils

-_-_- terminar luego -_-_-
"""
import __init__
from geometryPrimitives import *
from randomDistributions import *
from scenarioSampling import *

import matplotlib.pyplot as plt
import random

def randomMatrix( dim:int, density:float, topeInferior:int=1, topeSuperior:int=10 ) -> list[list[float]]:
	"""
	crea una matriz/grafo aleatoria bajo el modelo erdos-renyi

	Parameters
	----------
	dim : el tamaño de la matriz/grafo
	density : un numero entre [0,100] que representa el porcentaje de aristas a tomar
 	topeInferior : el menor valor posible a asignar en el peso
 	topeSuperior : el mayor valor posible a asignar en el peso

 	Notes
 	-----
 	La matriz cumple que mat[i][i] = 0 para cualquier i valido
 	La matriz cumple que mat[u][v] == 0 o topeInferior <= mat[u][v] <= topeSuperior
	"""
	mat = [ [ 0 for _ in range(dim) ] for _ in range(dim) ];
	for row in range(dim):
		for col in range(dim):
			if ( random.random()*100 < density ):
				mat[row][col] = random.uniform(topeInferior, topeSuperior);
	# me aseguro que no hay autociclos
	for ind in range(dim):
		mat[ind][ind] = 0;
	return mat;

def displayPolygon( lst:list[Point], sh=False):
	# recibe un poligono
	for u in range(len(lst)):
		v = (u+1)%len(lst)
		plt.plot( [lst[u].x,lst[v].x], [lst[u].y,lst[v].y] );
	if(sh):plt.show()
def displayPoints( points:list[Point], sh=False):
	# recibe un arreglo de puntos
	for pt in points:
		plt.plot( pt.x, pt.y, "ro");
	if(sh):plt.show();


def testRandomPolygonPoint( n,seed=455678 ):
	random.seed( seed )
	unpack = lambda x: Point(x[0],x[1])
	ppoint=[(7.917926989913669, 9.359868259105607), (8.543367231806709, 10.0), (8.976261411741666, 10.0), (8.477225484085094, 6.700970373964495), (8.19378064912964, 6.709994306384756), (8.037069378506498, 6.800256492388712)]
	polygon = list(map(unpack,ppoint));
	#polygon=[Point(6.969184715269699, -8.664119967037744),Point(10, -8.945603982327711), Point(10, -10), Point(5.845726663765095, -10.0)]
	i=2
	#polygon=[polygon[0],polygon[i],polygon[i+1]];
	
	
	#polygon=[Point(-7,2),Point(-3,10),Point(5,10),Point(10,5),Point(9,-3),Point(2,-5)];
	down=-10;up=10;
	#polygon=[Point(down,down),Point(down,up),Point(up,up),Point(up,down)]

	displayPolygon( polygon )
	myRand = PolygonRandomPoint( polygon );
	for i in range(n):
		pt = myRand.gen();
		plt.plot( pt.x, pt.y, "ro" );
	plt.show();
def testRadialPoint( p:Point, r:float, n:int, seed=35354 ):
	random.seed( seed )
	gen=RandomRadialPoint( p, r )

	for _ in range(n):
		pt = gen.gen()
		plt.plot( pt.x, pt.y, "ro" );
	plt.show();

def testExponentialDistribution( lamb:float, threshold:float=0 ):
	# codigo sacado de: https://matplotlib.org/stable/gallery/statistics/hist.html
	N_points = 100000
	n_bins = 200
	generator = ExponentialDistribution( lamb, threshold=threshold )

	# Generate two normal distributions
	dist1 = [generator.gen() for _ in range(N_points)]

	plt.hist(dist1, bins=n_bins)

	plt.show()

def bitTest( dim:int, query:int, tope:int=1e4,seed:int=23253543 ):
	random.seed( seed )
	dist = lambda tp: random.randint( 0, tp );
	arr:float=[ dist(tope) for _ in range(dim) ];
	bit = BIT()
	bit.loadArr( arr )
	suma = sum(arr)
	for _ in range(query):
		op = random.randint(0,3)
		if ( op == 0 ):
			# un update
			pos = dist(dim-1)+1
			value = dist(tope)
			bit.update( pos,value );
			arr[pos-1] += value
			suma += value
		elif ( op == 1 ):
			# un query
			pos = dist(dim-1)+1
			assert( bit.query( pos ) == sum(arr[:pos]) );
		else :
			# un binLift
			value = dist(suma);
			pos = bit.binLift( value );
			assert( bit.query( pos) < value and bit.query( pos+1 ) >= value );
	print( "Paso el test del BIT" )

def testIntegerScenarioCoding( iterations:int, dim:int, density:float, tope:int, seed:int=None, updates:bool=False ):
	if ( seed != None ): random.seed( seed );
	for it in range(iterations):
		if ( updates ): print( "progreso polinomios: [%d/%d]" % ( it+1, iterations ), file=stderr )
		mImpedancia = randomMatrix( dim, density );
		coding = EdgeCoding( mImpedancia );
		tmp = lambda : random.randrange( 0, 2**coding.edgeAmount() );
		for i in range(tope):
			act = tmp();
			assert( act == coding.encode(coding.decode(act)))
			for u,v in coding.decode(act):
				assert( mImpedancia[u][v] > 0 );
	print( "Por parte del integer-coding: Estamos bien" );


if __name__=="__main__":
	seed = 334535435;
	#testRandomPolygonPoint( 500, seed=seed );
	#testRadialPoint( Point( 10,-10 ), 2, 1000,seed=seed );

	#testExponentialDistribution(1,threshold=10)
	#bitTest( 10**4, 10**4,seed=seed )
	testIntegerScenarioCoding( iterations=100, dim=10, density=50, tope=100, seed=seed )