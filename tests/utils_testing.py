"""
Autor: Oscar Vargas Pabon

Estoy probando los archivos en src\\utils

* randomDistributions
	+ pruebo el BIT
	+ pruebo el PolygonRandomPoint
	+ pruebo el RandomRadialPoint
	+ pruebo el ExponentialDistribution
	- me falta probar el UniformDistribution
* scenarioSampling
	+ pruebo el EdgeCoding
* pathAlgorithm
	- me falta probar pathSumBetween
	- me falta probar dijkstra
	- me falta probar floydWarshal
* geometryPrimitives : probado indirectamente en randomGraphs_testing.py
* visualization : lo pruebo cada que trato de visualizar las pruebas
"""
import matplotlib.pyplot as plt
import random
import time
from typing import Optional
from sys import stderr

import __init__
from utils.geometryPrimitives import *
from utils.randomDistributions import *
from utils.scenarioSampling import *
from testing_utilities import *
from utils.sum_master import *
from utils.visualization import printTable


#################################################################################################
#################################### Testing utilities ##########################################
#################################################################################################

def displayPolygon( lst:list[Point], sh=False) -> None :
	"""
	visualiza con matplotlib un poligono

	Parameters
	----------
	lst : un poligono representado como una lista de puntos
	sh : 'True' si queremos mostrar el 'plot' apenas terminemos
	"""
	# recibe un poligono
	for u in range(len(lst)):
		v = (u+1)%len(lst)
		plt.plot( [lst[u].x,lst[v].x], [lst[u].y,lst[v].y] );
	if(sh):plt.show()
def displayPoints( points:list[Point], sh=False) -> None :
	"""
	visualiza con matplotlib un conjunto de puntos

	Parameters
	----------
	points : los puntos a visualizar
	sh : 'True' si queremos mostrar el 'plot' apenas terminemos
	"""
	# recibe un arreglo de puntos
	for pt in points:
		plt.plot( pt.x, pt.y, "ro");
	if(sh):plt.show();

#################################################################################################
############################ tests de randomDistributions #######################################
#################################################################################################

def testRandomPolygonPoint( n:int,seed:int=455678 ) -> None:
	"""
	Prueba la generacion de puntos aleatorios dentro de un poligono 
		randomDistributions.PolygonRandomPoint()

	Parameters
	----------
	n : la cantidad de puntos a generar
	seed: la semilla para la generacion pseudo-aleatoria

	Notes
	-----
		* El poligono esta definido dentro de la funcion
	"""
	random.seed( seed )

	unpack = lambda x: Point(x[0],x[1]) # para poder copiar y pegar poligonos que fallan desde la terminal
	ppoint=[(7.917926989913669, 9.359868259105607), (8.543367231806709, 10.0), (8.976261411741666, 10.0), (8.477225484085094, 6.700970373964495), (8.19378064912964, 6.709994306384756), (8.037069378506498, 6.800256492388712)]
	polygon = list(map(unpack,ppoint));

	#polygon=[Point(6.969184715269699, -8.664119967037744),Point(10, -8.945603982327711), Point(10, -10), Point(5.845726663765095, -10.0)]
	i=2 # para seleccionar un triangulito del poligono
	#polygon=[polygon[0],polygon[i],polygon[i+1]];
	# unused poligons
	#polygon=[Point(-7,2),Point(-3,10),Point(5,10),Point(10,5),Point(9,-3),Point(2,-5)];
	down=-10;up=10;
	#polygon=[Point(down,down),Point(down,up),Point(up,up),Point(up,down)]

	displayPolygon( polygon ) # muestro el poligono
	myRand = PolygonRandomPoint( polygon );
	for i in range(n):
		pt = myRand.gen(); # genero los puntos
		plt.plot( pt.x, pt.y, "ro" );
	plt.show();

def testRadialPoint( p:Point, r:float, n:int, seed:int=35354 ) -> None:
	"""
	Prueba la generacion de puntos aleatorios a un radio de un punto dado
		randomDistributions.RandomRadialPoint()

	Parameters
	----------
	p : el punto inicial
	r : el radio sobre el cual se deben generar los puntos
	n : la cantidad de puntos a generar
	seed: la semilla para la generacion pseudo-aleatoria
	"""
	random.seed( seed )
	gen=RandomRadialPoint( p, r )

	for _ in range(n):
		pt = gen.gen()
		plt.plot( pt.x, pt.y, "ro" );
	plt.show();

def testExponentialDistribution( lamb:float, threshold:float=0 ):
	"""
	Prueba visualmente la distribucion exponencial en randomDistributions

	Parameters
	----------
	lamb : el lambda que parametriza la distribucion exponencial
	threshold : mueve la distribucion 'threshold' unidades
	
	Notes
	-----
		* Este codigo fue inspirado en:
			https://matplotlib.org/stable/gallery/statistics/hist.html
	"""
	N_points = 100000
	n_bins = 200
	generator = ExponentialDistribution( lamb, threshold=threshold )

	# Generate two normal distributions
	dist1 = [generator.gen() for _ in range(N_points)]

	plt.hist(dist1, bins=n_bins)

	plt.show()

def bitTest( dim:int, query:int, tope:int=10000,seed:int=23253543 ) -> None :
	"""
	Pruebo el BIT (Binary Indexed Tree) implementado en randomDistributions.py
	Esto lo hago generando queries aleatorias y revisando que para
		bit.update() -> nada 
		bit.query() -> esto retorne lo mismo que la suma en O(n)
		bit.binLift() -> que el indice retornado efectivamente cumpla las propiedades
							ind := bit.binLift(value) => bit.query(ind) < value and bit.query(ind+1) >=value

	Parameters
	----------
	dim : el tamaño del arreglo desde el cual se generaran las pruebas
	query : la cantidad de queries a generar
	tope : el tope de los enteros a generar para el arreglo
	seed : la semilla para generar numeros pseudo-aleatorios
	"""
	random.seed( seed )
	dist = lambda tp: random.randint( 0, tp );
	arr: list[int] = [ dist(tope) for _ in range(dim) ]; # valores iniciales
	
	bit = BIT() # cargo el BIT
	bit.loadArr( arr )

	suma = sum(arr) # suma indica el tope de 'value' para el binLift

	for _ in range(query):
		op = random.randint(0,3)
		if ( op == 0 ):
			# un update
			pos = dist(dim-1)+1
			value = dist(tope)

			# modifico el BIT
			bit.update( pos,value );
			# modifico mi arreglo y 'suma'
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

#################################################################################################
################################## lo de scenarioSampling #######################################
#################################################################################################
def testIntegerScenarioCoding( iterations:int, dim:int, density:float, tope:int, seed:Optional[int]=None, updates:bool=False ) -> None:
	"""
	Pruebo el EdgeCoding de scenarioSampling.py
	Esto lo hago generando grafos aleatorios (con randomMatrix()) y revisando si
		decodificar un escenario codificado dan lo mismo.

	Parameters
	----------
	iterations : la cantidad de grafos generados
	dim : las dimensiones del grafo en vertices
	density : la densidad de las aristas del grafo comparado con el total posible de aristas (n^2)
	tope : la cantidad de pruebas por grafo generado
	seed : la semilla con la que hacer la generacion pseudo-aleatoria
	updates: 'True' si queremos que se imprima a stderr el progreso del computo
	"""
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

def test_sum(n, seed=None):
	if ( seed != None ): random.seed( seed );
	summ = [random.uniform(-2,11) for _ in range(n)];
	import math
	summ = [(-1)**i/(2*i+1) for i in range(n)]
	neut = neutral_sum(); tree = tree_sum(); kah = kahan_sum();
	tn = time.time()
	for act in summ: neut.add(act);
	tn = time.time()-tn

	tt = time.time()
	for act in summ: tree.add(act);
	tt = time.time()-tt

	tk = time.time()
	for act in summ: kah.add(act);
	tk = time.time()-tk
	#import dis
	#dis.dis(kah.add)
	#print(neut.retrieve()==kah.retrieve())
	printTable([("Metodo",12),("valor",24),("tiempo",22)],
		[("Neutral","%.18f"%(neut.retrieve()),float(tn)),
		("Tree","%.18f"%(tree.retrieve()),float(tt)),
		("Kahan","%.18f"%(kah.retrieve()),float(tk)),
		("fsum","%.18f"%(math.fsum(summ)),"?")],title="Comparacion metodos sumatorias",numerated=False)

if __name__=="__main__":
	seed = 3234;
	test_sum(10**6, seed=seed)	

	testRandomPolygonPoint( 500, seed=seed );
	testRadialPoint( Point( 10,-10 ), 2, 1000,seed=seed );
	testExponentialDistribution(1,threshold=10)
	bitTest( 10**4, 10**4,seed=seed )
	
	testIntegerScenarioCoding( iterations=100, dim=10, density=50, tope=100, seed=seed )
	pass;