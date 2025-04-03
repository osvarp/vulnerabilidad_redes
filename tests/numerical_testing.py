"""
Autor: Oscar Vargas Pabon

Archivo de tests

Pruebo 3 cosas distintas:
	* que la funcion 'frank_wolfe' genere resultados coherentes
	* que los metodos numericos implementados para minimizar la funcion de Beckmann convergan 
		de manera decente ( comparado con metodos de la libreria scipy )
	* que las formulas utilizadas para generar polinomios de la funcion de Beckmann ( y derivadas )
		sean estables y validas ( comparado con una evaluacion iterativa )
"""
from sys import stderr

import random
import time
from scipy import optimize

import __init__

from model.frank_wolfe import *
from model.numericalMethodsAndFunctions import *
from utils.network import Graph, Objective

from model.conjFrankWolfe import *
from utils.visualization import printTable
from testing_utilities import *

########################################################################################################
#################### probando la funcion 'minimizeMerge' (Newton-Raphthon) #############################
########################################################################################################

def checkMinimizeMergeRandom( seed:int, iterations:int, dim : int, density:float, epsilon:float=0.0000001, updates:bool=False ):
	"""
	Compara mis metodos numericos con los de la libreria scipy para minimizar la funcion de Beckmann.

	Parameters
	----------
	seed : La semilla pasada a random.seed para generar numeros pseudo-aleatorios.
	iterations : Los distintos casos/matrices de impedancia a evaluar.
	dim : El tamaño de las matrices de impedancia a crear
	density : real entre [0,100] que representa la probabilidad (en porcentaje) de crear una arista (u,v)
	epsilon : la tolerancia/precision a tomar en cuenta para los metodos numericos
	updates : Toma valor 'True' si se quiere imprimir a stderr el progreso del computo
	"""
	random.seed( seed );
	allData=[]
	for it in range(iterations):
		if ( updates ): print( "minimize merge progress: [%d/%d]"%(it+1,iterations), file=stderr );
		G = randomGraph( dim, density );
		mainFlow = randomCopy( G.t0 );
		guessFlow = randomCopy( G.t0 );
		preflow = randomCopy( G.t0 );

		gamma = minimizeMerge( mainFlow, guessFlow, preflow, G, epsilon );
		poly = buildFirstDerivativePolynomial( mainFlow, guessFlow, preflow, G )
		derPoly=buildSecondDerivativePolynomial( mainFlow, guessFlow, preflow, G )
		intPoly = buildBeckmannPolynomial( mainFlow, guessFlow, preflow, G )
		#check with my methods
		gammaCheck=[bisectionMethod( lambda x: evaluatePolynomial(x,poly), epsilon ),newtonRaphtonMethod( lambda x: evaluatePolynomial(x,poly), lambda x: evaluatePolynomial(x,derPoly), epsilon ),ternarySearch( lambda x: evaluatePolynomial(x,intPoly), epsilon )]
		#check with scipyMethods
		allMinimizeOptimizers=['Nelder-Mead','Powell','L-BFGS-B','TNC','COBYLA','SLSQP']
		for opt in allMinimizeOptimizers:
			gammaCheck.append(optimize.minimize( lambda x : evaluatePolynomial(x[0],intPoly), method=opt, x0=[0.0], bounds=[(0.0,1.0)], tol=epsilon ).x[0])
		allRootScalar=['bisect','brentq','brenth','ridder','toms748','newton','secant']
		for opt in allRootScalar:
			# este condicional porque los metodos de scipy retornan error si el cero no se encuentra en el rango
			if ( evaluatePolynomial(0,intPoly)*evaluatePolynomial(1,intPoly) > 0 ): continue;
			gammaCheck.append( optimize.root_scalar( lambda x: evaluatePolynomial(x, poly ), method=opt, x0=[0.5], bracket=(0, 1), xtol=epsilon ).root )
		bestGamma,bestVal=1,evaluatePolynomial(1,intPoly)
		for gc in gammaCheck:
			actVal = evaluatePolynomial( gc, intPoly )
			if ( actVal < bestVal ): bestGamma,bestVal=gc,actVal
		allData.append( ( abs(gammaCheck[0]-bestGamma), abs(gammaCheck[1]-bestGamma), abs(gammaCheck[2]-bestGamma), abs(gamma-bestGamma) ) );
	printTable( [("bisection",20),("newtonRaphton",20),("ternarySearch",20),("minimizeMerge",20)], allData, title="resultados metodos numericos", fun= lambda x:"%.16f"%(x),numerated=False);

#######################################################################################################
######################### probamos la parte del polinomio que construýo ###############################
#######################################################################################################

def calcIterativeZ( mainFlow:list[list[float]], guessFlow:list[list[float]], preflow:list[list[float]],G:Graph, gamma:float ):
	"""
	Calcula z, z' y z'' para algun gamma
	Esto lo hace de manera iterativa

	Parameters
	----------
	mainFlow : el flujo principal
	guessFlow : el flujo auxiliar
	preflow : el flujo previo
	mImpedanciaT0 : la matriz de impedancia
	mCapacidad : La matriz con las capacidades de cada arco
	gamma : el valor a evaluar la funcion

	Returns
	-------
	(a,b,c) donde
	 a := z(gamma)
	 b := z'(gamma)
	 c := z''(gamma)
	y z es la funcion de beckermann
	"""
	dim = len(mainFlow)
	intFun,fun, derFun = 0, 0,0
	for rowInd in range(dim):
		for colInd in range(dim):
			flowDelta = (guessFlow[rowInd][colInd]-mainFlow[rowInd][colInd]);
			fun += evaluateBPR( mainFlow[rowInd][colInd]+gamma*flowDelta + preflow[rowInd][colInd], G.t0[rowInd][colInd], G.cap[rowInd][colInd],G.rt[rowInd][colInd] ) * flowDelta;
			derFun += evaluateDerBPR( mainFlow[rowInd][colInd]+gamma*flowDelta + preflow[rowInd][colInd], G.t0[rowInd][colInd], G.cap[rowInd][colInd],G.rt[rowInd][colInd] ) * (flowDelta**2);
			intFun += evaluateIntBPR( mainFlow[rowInd][colInd]+gamma*flowDelta + preflow[rowInd][colInd], G.t0[rowInd][colInd], G.cap[rowInd][colInd],G.rt[rowInd][colInd] )
	return intFun,fun,derFun

def comparingPolynomialValuesToIterativeCalculation( seed:int, iterations:int, perPoly:int, matSz:int, density:float, updates:bool=False, doMax:bool=False ):
	"""
	Genera flujos y matrices de impedancia t0 para contrastar el calculo de la funcion de Beckmann ( y
		sus derivadas) entre el metodo por polinomios y el iterativo

	Parameters
	----------
	seed : La semilla pasada a random.seed para generar numeros pseudo-aleatorios.
	iterations : Los distintos casos/matrices de impedancia a evaluar.
	perPoly : Las iteraciones por cada caso/matriz de impedancia.
	matSz : El tamaño de las matrices de impedancia a crear
	density : real entre [0,100] que representa la probabilidad (en porcentaje) de crear una arista (u,v)
	updates : Toma valor 'True' si se quiere imprimir a stderr el progreso del computo
	doMax : Toma valor 'True' si se quiere tomar el mayor de las diferencias como indicador del caso,
				de lo contrario se dara el promedio
	"""
	random.seed( seed );
	difData,timeData=[],[]

	for flowNum in range(iterations):
		if ( updates ): print( "progreso polinomios: [%d/%d]" % ( flowNum+1, iterations ), file=stderr )
		# genero los datos aleatoriamente
		G = randomGraph( matSz, density )
		mainFlow = randomCopy( G.t0 )
		guessFlow = randomCopy( G.t0 );
		preflow = randomCopy( G.t0 );

		# construyo los polinomios
		buildTime = time.time()
		intPoly = buildBeckmannPolynomial( mainFlow, guessFlow, preflow, G )
		poly = buildFirstDerivativePolynomial( mainFlow, guessFlow, preflow, G )
		derPoly = buildSecondDerivativePolynomial( mainFlow, guessFlow, preflow, G )
		buildTime = time.time() - buildTime

		totItTime, totPolyTime = 0, 0
		totDifIntFun, totDifFun, totDifDerFun = 0,0,0

		for gammaNum in range(perPoly):
			gamma = random.random();

			# evaluo los polinomios
			polyTime = time.time()
			intFun1 = evaluatePolynomial( gamma, intPoly )
			fun1 = evaluatePolynomial( gamma, poly );
			derFun1 = evaluatePolynomial( gamma, derPoly );
			polyTime = time.time() - polyTime
			totPolyTime += polyTime

			# calculo iterativamente
			itTime = time.time()
			intFun2,fun2, derFun2 = calcIterativeZ( mainFlow, guessFlow, preflow, G, gamma );
			itTime = time.time() - itTime
			totItTime += itTime;
			
			## el calculo iterativo que uso cuando tengo un beta no entero
			intFun3 = iterative_beckmann( mainFlow, guessFlow, preflow,G, gamma )
			fun3 = iterative_firstDerivative( mainFlow, guessFlow, preflow,G, gamma )
			derFun3 = iterative_secondDerivative( mainFlow, guessFlow, preflow,G, gamma )
			assert( intFun3 == intFun2 ), "El caso 3 y el 2 los calculo igual."
			assert( fun3 == fun2 ), "El caso 3 y el 2 los calculo igual."
			assert( derFun3 == derFun2 ), "El caso 3 y el 2 los calculo igual."
			
			# calculo las diferencias relativas
			difIntFun = abs((intFun1-intFun2)/intFun2);
			difFun = abs( (fun1-fun2)/fun2 );
			difDerFun = abs( (derFun1-derFun2)/derFun2 );
			if ( doMax ):
				totDifIntFun = max( totDifIntFun, difIntFun )
				totDifFun = max( totDifFun, difFun )
				totDifDerFun = max( totDifDerFun, difDerFun )
			else:
				totDifIntFun += difIntFun
				totDifFun += difFun
				totDifDerFun += difDerFun
		# guardo los datos
		if ( doMax ):
			difData.append((totDifIntFun,totDifFun,totDifDerFun))
		else:
			difData.append((totDifIntFun/perPoly,totDifFun/perPoly,totDifDerFun/perPoly))
		timeData.append((buildTime, totPolyTime, polyTime+buildTime, totItTime));
	# imprimo las tablas
	tmp = lambda x: "%.16f" %(x)
	theTitle = "Maxima Diferencia relativa polinomios" if doMax else "promedio Diferencia relativa polinomios"
	printTable([("funcion Beckmann",20),("Primera Derivada",20),("segunda Derivada",20)],difData,title=theTitle,fun=tmp );
	tmp = lambda x: "%.13f" %(x);
	printTable( [("Tiempos generar polinomio",30), ("Tiempos evaluar polinomio",30),("Polinomio total amortizado",30),("Tiempos iterativo",30)],timeData,title="Diferencia en tiempos polinomio vs. iterativo", fun=tmp )

############################################################################################################
############################################################################################################


def main():
	epsilon = 1e-12
	updates = True
	seed = 2165468
	checkMinimizeMergeRandom( seed=seed, iterations=10, dim=50,density=50, epsilon=epsilon, updates=updates );
	comparingPolynomialValuesToIterativeCalculation( seed=seed, iterations=10, perPoly=20, matSz=100, density=50, updates=updates,doMax=True );
	pass

if __name__ == "__main__":
	main();
