"""
Autor: Oscar Vargas Pabon

Archivo de tests

Pruebo 5 cosas distintas:
	* que la funcion 'frank_wolfe' genere resultados coherentes
	* que los metodos numericos implementados para minimizar la funcion de Beckmann convergan 
		de manera decente ( comparado con metodos de la libreria scipy )
	* que las formulas utilizadas para generar polinomios de la funcion de Beckmann ( y derivadas )
		sean estables y validas ( comparado con una evaluacion iterativa )
	* que la funcion 'getPathCost' encuentre un camino.
"""
import __init__

from sys import stderr

import random
import time

from vulnerability_allCombination import *
from frank_wolfe import *
from numericalMethodsAndFunctions import *
from vulnerability_randomCombination import *
from network import Graph, Objective
from pathAlgorithm import *
from conjFrankWolfe import *

# testing utilities
meinInf=1;meinTope =10;
def randomMatrix( dim:int, density:float, topeInferior:int=meinInf, topeSuperior:int=meinTope ) -> list[list[float]]:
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

def randomCopy( mat:list[list[float]], lower:float=meinInf,upper:float=meinTope ) -> list[list[float]]:
	"""
	Hago una matriz en donde los elementos no-nulos de mat tienen valores flotantes distintos.

	Parameters
	----------
	mat : la matriz de referencia para hacer la 'copia aleatoria'
	lower : el tope inferior para generar los numeros
	upper : el tope superior para generar los numeros

	Notes
	-----
		* Los números son generados sobre el rango [lower,upper] segun una distribucion uniforme
	"""
	res = [[0 for _ in range(len(mat))] for _ in range(len(mat))];
	for i in range(len(mat)):
		for j in range(len(mat)):
			if ( mat[i][j] > 0 ):
				res[i][j] = random.uniform( lower, upper );
	return res;

def randomGraph( dim:int, density:float, lower:float=meinInf, upper:float=meinTope ) -> Graph:
	G = Graph( dim )
	G.t0 = randomMatrix( dim, density, topeInferior=lower, topeSuperior=upper )
	G.rt = randomCopy( G.t0, lower=lower, upper=upper )
	G.dist =randomCopy( G.t0, lower=lower, upper=upper )
	G.cap = randomCopy( G.t0, lower=lower, upper=upper )
	return G;

def printTable( metaData:list[tuple], data:list[tuple], numerated:bool=False, title:str="", fun=lambda c:c.__str__() ) -> None:
	"""
	Imprime una tabla ascii que muestra ciertos datos.

	Parameters
	----------
	metaData : Informacion sobre los encabezados de la tabla. Vienen en el formato (cad,len) donde 
				cad es el titulo del encabezado y len es la cantidad de caracteres que tiene la columna.
	data : los datos organizados en [f1,f2,...,fk] donde fi son los datos referentes a una fila de la
				tabla.
	numerated : toma valor 'True' si se quiere tener una columna que enumere las filas
	title : El titulo de la tabla
	fun : La funcion con la que se va a convertir a cadena los datos en 'data'
	"""
	assert(len(data) >0 )
	assert( len(metaData) == len(data[0]) ) # esta condicion se debe cumplir para todo i valido
	myPad = lambda cad,width: ' '*((width-len(cad))//2)+cad+' '*((width-len(cad)+1)//2)
	# construyo la linea separadora
	line = ['+']
	if ( numerated ):
		line.append( '-'*5 );
		if ( title != '' ):
			print(line[-1],end='-');
		line.append('+');
	for name,length in metaData:
		line.append( '-'*length );
		if ( title!='' ):
			print(line[-1],end='-')
		line.append('+');
	line = "".join(line);
	# imprimo el titulo
	if ( title ):
		print('-')
		print("|%s|" % ( myPad(title,len(line)-2) ));
	print( line );

	# imprimo los encabezados
	print('|',end='');
	if ( numerated ):
		print( "%s" %(myPad('#',5)),end='|' )
	for name,length in metaData:
		print( "%s" %(myPad(name,length)) ,end= '|' );
	print()
	print(line);
	
	# imprimo los datos
	for row in range(len(data)):
		print('|',end='');
		if ( numerated ):
			print( "%s"%(myPad(str(row+1),5)),end='|' );
		for ind in range(len(data[row])):
			pnt = fun(data[row][ind]);
			print("%s"%(myPad(pnt,metaData[ind][1])),end='|');
		print()
		print(line);

#######################################################################################################
##################### probamos la funcion que retorna verifica frank-wolfe ############################
#######################################################################################################

maxMinCostDif=[] # xd
def checkMaxMinCost( flowMat:list[list[float]], G:Graph, listOD:list[tuple] ) -> tuple[float]:
	"""
	Parameters
	----------
	flowMat : La matriz de flujo
	mImpedanciaT0 : La matriz de impedancia a flujo libre
	mCapacidad : La matriz con las capacidades de cada arco
	listOD : la lista con todos los (O,D,demand)

	Returns
	-------
	(a,b) donde
		a := el costo del camino de menor costo entre O y D ( de los que tienen flujo )
		b := el costo del camino de mayor costo entre O y D ( de los que tienen flujo )
	"""
	dim = len(flowMat)
	costMat= getCostMatrix( G, flowMat, [[0 for _ in range(dim)] for _ in range(dim)] );
	# construyo la lista de adyacencia
	adjG = matToAdj( flowMat )
	allMini,allMaxi=[],[]
	for O, D, _ in listOD:
		# calculo todos los caminos posibles
		costPth= pathSumBetween( adjG, costMat, O, D )
		foundCost = getPathCost( flowMat, costMat, O, D );

		# encuentro el camino de menor y mayor costo
		if ( len(costPth)>0 ):
			mini,maxi = min( costPth ), max(costPth);
		else:
			mini,maxi=-1,-1
		allMini.append(mini); allMaxi.append(maxi);
		maxMinCostDif.append( (mini,foundCost,maxi) );
	return allMini,allMaxi;


def printAllMaxMinCostDif():
	"""
	Imprime los caminos minimos, maximos y el encontrado por 'getPathCost' en todas las invocaciones
		de 'checkMaxMincost'
	"""
	tmp = lambda x: "%.16f"%(x);
	printTable([("minimal cost path",25),("found by 'getPathCost'",25), ("maximal cost path",25)],maxMinCostDif,title="Resultados 'getPathCost'",fun= tmp);


#######################################################################################################
############################# probamos la convergencia de frank-wolfe #################################
#######################################################################################################

def checkFrankWolfeRandom( seed:int, iterations:int, dim : int, density:float, densOD:float, epsilon:float=0.0000001, updates:bool=False, maxIter:int=float('inf') ):
	"""
	Compara mi implementacion de Frank-Wolfe con las de ZhengLi95 y mateobettini

	Parameters
	----------
	seed : La semilla pasada a random.seed para generar numeros pseudo-aleatorios.
	iterations : Los distintos casos/matrices de impedancia a evaluar.
	dim : El tamaño de las matrices de impedancia a crear
	density : real entre [0,100] que representa la probabilidad (en porcentaje) de crear una arista (u,v)
	densOD : la densidad (con mismos requerimientos que 'density') aplicada a la creación de la matriz OD
	epsilon : la tolerancia/precision a tomar en cuenta para los algoritmos de Frank-Wolfe
	updates : Toma valor 'True' si se quiere imprimir a stderr el progreso del computo
	maxIter : La cantidad máxima de iteraciones de Frank-Wolfe a realizar.
	"""
	random.seed( seed );
	data = []; tData=[];
	for it in range(iterations):
		G = randomGraph( dim, density );
		obj = Objective( dim )
		obj.dem = randomMatrix( dim, densOD, topeSuperior=10 );
		listOD = sparseMat( obj.dem )
		if ( updates ): print( "Progreso Frank-wolfe [%d/%d]" % ( it+1,iterations ), file=stderr );

		# calculo mi version
		start_time = time.time()
		matFlow, myIterations = frank_wolfe( G, listOD, epsilon=epsilon, testing = True, maxIter=maxIter );
		myTime = time.time() - start_time;

		mini, maxi = checkMaxMinCost( matFlow, G, listOD );

		start_time = time.time()
		cflow, cIterations =conjugate_frankWolfe(G, listOD, epsilon=epsilon,maxIter=maxIter,testing=True)
		myTime_conj = time.time() -start_time
		
		cmini, cmaxi = checkMaxMinCost( cflow, G, listOD )

		# guardo los datos
		for i in range(len(listOD)):
			rel_fun = lambda x,y: (x-y)/y
			dif = -1 if maxi[i] == 0 else rel_fun(maxi[i],mini[i]);
			cdif = -1 if cmaxi[i]==0 else rel_fun(cmaxi[i],cmini[i]);
			data.append( (it+1, dif, (mini[i],maxi[i]), cdif, (cmini[i],cmaxi[i]) ) );
		tData.append((myIterations,myTime,cIterations,myTime_conj));

	# imprimo las tablas para ver los datos bonitos
	tmp = lambda x: "%.10f"%(x) if type(x)==float else ("%.6f _ %.6f"%(x[0],x[1])if type(x)==tuple else str(x))
	printTable( [("run",8),("FW diff",20),("FW bounds",35),("CFW diff",20),("CFW bounds",35)], data, title="Resultados convergencia (conjugate)frank-wolfe",fun=tmp,numerated=False )
	print()
	printTable([("FW iter",20),("FW time",22),("CFW iter",20),("CFW time",22)],tData,title="Tiempos (conjugate)Frank-Wolfe",numerated=True)
	print()


########################################################################################################
#################### probando la funcion 'minimizeMerge' (Newton-Raphthon) #############################
########################################################################################################

from scipy import optimize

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
		gammaCheck=[bisectionMethod( poly, epsilon ),newtonRaphtonMethod( poly, derPoly, epsilon ),ternarySearch( intPoly, epsilon )]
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
	checkFrankWolfeRandom( seed=seed, iterations=5, dim=20, density=40,densOD=5, epsilon=epsilon, updates=updates, maxIter=500 );
	#checkMinimizeMergeRandom( seed=seed, iterations=10, dim=50,density=50, epsilon=epsilon, updates=updates );
	#comparingPolynomialValuesToIterativeCalculation( seed=seed, iterations=10, perPoly=20, matSz=100, density=50, updates=updates,doMax=True );
	#printAllMaxMinCostDif()
	pass

if __name__ == "__main__":
	main();
