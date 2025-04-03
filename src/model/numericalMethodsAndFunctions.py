"""
Autor: Oscar Vargas Pabon

Pongo aqui la definicion de la funcion BPR y otras dependencias asociadas a esta funcion

Tambien algunos metodos numericos que intente para minimizar la funcion de beckmann

Aqui estan las constantes de la funcion BPR
"""

from math import comb
from utils.network import Graph

#####################################################################################################
################################# Funcion BPR y polinomios ##########################################
#####################################################################################################

# constantes de las funciones BPR
alpha = 0.15;
beta = 4;

def evaluateIntBPR( f:float, t0:float, c:float, RT:float ) -> float :
	"""
	Calculo la integral de la funcion BPR evaluada en f
	"""
	if ( c == 0 ): return 0;
	return t0*( f + alpha*pow(f,beta+1)*pow(c,-beta)/(beta+1) ) + RT*f;
def evaluateBPR( f:float, t0:float, c:float, RT:float ) -> float :
	"""
	Calculo la funcion BPR evaluada en f
	"""
	if ( c == 0 ): return 0;
	return t0*(1+alpha*pow(f,beta )*pow(c,-beta)) + RT;
def evaluateDerBPR( f:float, t0:float, c:float,RT:float) -> float :
	"""
	Calculo la derivada de la funcion BPR evaluada en f
	"""
	if ( c == 0 ): return 0;
	return t0*alpha*beta*pow(f,beta-1)*pow(c,-beta);

################################# calculo por polinomio ##################################

def buildBeckmannPolynomial( mainFlow:list[list[float]],guessFlow:list[list[float]], preflow:list[list[float]],G:Graph )->list[float]:
	"""
	Construye el polinomio en gamma que representa la funcion de beckmann evaluada en xq + gamma*(pq-xq)
		donde pq es el flujo auxiliar ( guessFlow )
	
	Parameters
	----------
	mainFlow : el flujo principal ( xq en las formulas )
	guessFlow : el flujo auxiliar ( pq en las formulas )
	G : el grafo. ( tiene informacion como la capacidad, el t0 y el tiempo de reparacion)

	Returns
	-------
	[c0,c1,...,ck] que representa el polinomio z(x) = c0 + c1*x + ... + ck * x**k
	"""
	intPoly=[0 for _ in range(beta+2)];
	dim=len(mainFlow)
	for rowInd in range(dim):
		for colInd in range(dim):
			delta = guessFlow[rowInd][colInd] - mainFlow[rowInd][colInd];
			if ( G.cap[rowInd][colInd] == 0 ):
				continue;
			intPoly[0] += (G.t0[rowInd][colInd]+G.rt[rowInd][colInd])*(mainFlow[rowInd][colInd]+preflow[rowInd][colInd]);
			intPoly[1] += (G.t0[rowInd][colInd]+G.rt[rowInd][colInd])*delta;
			outWardConst = (G.t0[rowInd][colInd]*pow(G.cap[rowInd][colInd],-beta)*alpha)/(beta+1);
			for deg in range(beta+2):
				intPoly[deg] += outWardConst * pow(mainFlow[rowInd][colInd]+preflow[rowInd][colInd],beta+1-deg) * pow(delta,deg) * comb(beta+1,deg);
	return intPoly;

def buildFirstDerivativePolynomial(mainFlow:list[list[float]],guessFlow:list[list[float]],preflow:list[list[float]],G:Graph)->list[float]:
	"""
	Construye el polinomio en gamma que representa la primera derivada de la 
	funcion de beckmann evaluada en xq + gamma*(pq-xq) donde pq es el flujo auxiliar ( guessFlow )
	
	Parameters
	----------
	mainFlow : el flujo principal ( xq en las formulas )
	guessFlow : el flujo auxiliar ( pq en las formulas )
	G : el grafo. ( tiene informacion como la capacidad, el t0 y el tiempo de reparacion)

	Returns
	-------
	[c0,c1,...,ck] que representa el polinomio z(x) = c0 + c1*x + ... + ck * x**k
	"""
	poly=[0 for _ in range(beta+1)];
	dim = len(mainFlow);
	for rowInd in range(dim):
		for colInd in range(dim):
			delta = guessFlow[rowInd][colInd] - mainFlow[rowInd][colInd];
			if ( G.cap[rowInd][colInd] == 0 ):
				continue;
			poly[0] += (G.t0[rowInd][colInd]+G.rt[rowInd][colInd])*delta;
			outWardConst = G.t0[rowInd][colInd]*delta*pow(G.cap[rowInd][colInd],-beta)*alpha;
			for deg in range(beta+1):
				poly[deg] += outWardConst * pow(mainFlow[rowInd][colInd]+preflow[rowInd][colInd],beta-deg) * pow(delta,deg) * comb(beta,deg);
	return poly;
	
def buildSecondDerivativePolynomial( mainFlow:list[list[float]], guessFlow:list[list[float]],preflow:list[list[float]],G:Graph )->list[float]:
	"""
	Construye el polinomio en gamma que representa la segunda derivada de la 
	funcion de beckmann evaluada en xq + gamma*(pq-xq) donde pq es el flujo auxiliar ( guessFlow )
	
	Parameters
	----------
	mainFlow : el flujo principal ( xq en las formulas )
	guessFlow : el flujo auxiliar ( pq en las formulas )
	G : el grafo. ( tiene informacion como la capacidad, el t0 y el tiempo de reparacion)

	Returns
	-------
	[c0,c1,...,ck] que representa el polinomio z(x) = c0 + c1*x + ... + ck * x**k
	"""
	derPoly=[0 for _ in range(beta)];
	dim = len(mainFlow);
	for rowInd in range(dim):
		for colInd in range(dim):
			delta = guessFlow[rowInd][colInd] - mainFlow[rowInd][colInd];
			if ( G.cap[rowInd][colInd] == 0 ):
				continue;
			outWardConst = G.t0[rowInd][colInd]*(delta**2)*pow(G.cap[rowInd][colInd],-beta)*beta*alpha;
			for deg in range(beta):
				derPoly[deg] += outWardConst * pow(mainFlow[rowInd][colInd]+preflow[rowInd][colInd],beta-deg-1) * pow(delta,deg) * comb(beta-1,deg);
	return derPoly;

def evaluatePolynomial( x : float, polynomial : list[float] ):
	"""
	Evalua un polinomio en x

	Parameters
	----------
	x : numero por el que vamos a evaluar el polinomio
	polynomial : polinomio en su representacion por coeficientes
				( polynomial[0]*(x**0) + ... + polynomial[i]*(x**i) + ... )
	"""
	res = 0
	for deg in range(len(polynomial)):
		res += polynomial[deg] * pow(x,deg);
	return res;

############################### calculo iterativo ##############################

def iterative_beckmann( mainFlow:list[list[float]], guessFlow:list[list[float]], preflow:list[list[float]],G:Graph, gamma:float ):
	"""
	Calcula z(gamma) para algun gamma particular y z es el polinomio de beckmann.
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
	z(gamma) donde z es la funcion de beckermann
	"""
	dim = len(mainFlow)
	intFun = 00
	for rowInd in range(dim):
		for colInd in range(dim):
			flowDelta = (guessFlow[rowInd][colInd]-mainFlow[rowInd][colInd]);
			intFun += evaluateIntBPR( mainFlow[rowInd][colInd]+gamma*flowDelta + preflow[rowInd][colInd], G.t0[rowInd][colInd], G.cap[rowInd][colInd],G.rt[rowInd][colInd] )
	return intFun
def iterative_firstDerivative( mainFlow:list[list[float]], guessFlow:list[list[float]], preflow:list[list[float]],G:Graph, gamma:float ):
	"""
	Calcula z'(gamma) para algun gamma particular y z es el polinomio de beckmann.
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
	z'(gamma) donde z es la funcion de beckermann
	"""
	dim = len(mainFlow)
	fun = 0
	for rowInd in range(dim):
		for colInd in range(dim):
			flowDelta = (guessFlow[rowInd][colInd]-mainFlow[rowInd][colInd]);
			fun += evaluateBPR( mainFlow[rowInd][colInd]+gamma*flowDelta + preflow[rowInd][colInd], G.t0[rowInd][colInd], G.cap[rowInd][colInd],G.rt[rowInd][colInd] ) * flowDelta;
	return fun
def iterative_secondDerivative( mainFlow:list[list[float]], guessFlow:list[list[float]], preflow:list[list[float]],G:Graph, gamma:float ):
	"""
	Calcula z''(gamma) para algun gamma particular y z es el polinomio de beckmann.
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
	z''(gamma) donde z es la funcion de beckermann
	"""
	dim = len(mainFlow)
	derFun = 0
	for rowInd in range(dim):
		for colInd in range(dim):
			flowDelta = (guessFlow[rowInd][colInd]-mainFlow[rowInd][colInd]);
			derFun += evaluateDerBPR( mainFlow[rowInd][colInd]+gamma*flowDelta + preflow[rowInd][colInd], G.t0[rowInd][colInd], G.cap[rowInd][colInd],G.rt[rowInd][colInd] ) * (flowDelta**2);
	return derFun

#####################################################################################################
##################################### Metodos numericos #############################################
#####################################################################################################

def newtonRaphtonMethod( fun, derFun, epsilon:float=1e-6, maxIter:int=float('inf') ) -> float:
	"""
	Aplica el metodo Newton-Raphton para minimizar la funcion de beckmann (hallando un
	cero en su derivada y aprovechandose que esta es convexa).

	Parameters
	----------
	fun : Una función fun:float->float que vamos a encontrar la raiz
	derFun : Una función derFun:float->float tal que fun'=derFun
	epsilon : Representa la precicion a la que se va a calcular la respuesta. Esta funcion utiliza
				este valor para evaluar cuando el criterio de convergencia es suficiente.
	maxIter : El tope a las iteraciones del metodo numerico
	"""
	prevGamma, gamma =100, 1;
	counter = 0;
	while ( prevGamma-gamma >= epsilon and gamma >= 0 and gamma <= 1 and counter < maxIter ):
		val = fun(gamma);
		derVal = derFun(gamma);
		prevGamma = gamma;
		if ( val == 0 ):
			convergences = True;
		else:
			assert (derVal != 0);
			gamma = gamma - val/derVal;
		counter += 1;
	# para asegurar que se encuentra entre los limites de la funcion [0,1]
	gamma = max( min( gamma, 1 ), 0 );
	return gamma;

def bisectionMethod( fun, epsilon:float=1e-6, maxIter:int=float('inf') ) -> float :
	"""
	Aplica el metodo de la biseccion para minimizar la funcion de beckmann (hallando un
	cero en su derivada y aprovechandose que esta es convexa).

	Parameters
	----------
	fun : Una función fun:float->float que vamos a encontrar la raiz
	epsilon : Representa la precicion a la que se va a calcular la respuesta. Esta funcion utiliza
				este valor para evaluar cuando el criterio de convergencia es suficiente.
	maxIter : El tope a las iteraciones del metodo numerico
	"""
	lowerBound,upperBound=0,1;
	counter = 0;
	while ( upperBound-lowerBound >= epsilon and counter < maxIter ):
		mid = (upperBound+lowerBound)/2;
		tmp = fun( mid );
		if ( tmp == 0 ) :
			lowerBound, upperBound = mid, mid;
		elif ( tmp * fun( upperBound ) <= 0 ):
			lowerBound = mid;
		else:
			upperBound = mid;
		counter += 1;
	gamma = (upperBound+lowerBound)/2;
	return gamma;

def ternarySearch( fun:list[float], epsilon:float=1e-6, maxIter:int=float('inf') ) -> float:
	"""
	Aplica el metodo de la busqueda ternaria para minimizar la funcion de beckmann.

	Parameters
	----------
	fun : Una función fun:float->float que vamos a minimizar
	epsilon : Representa la precicion a la que se va a calcular la respuesta. Esta funcion utiliza
				este valor para evaluar cuando el criterio de convergencia es suficiente.
	maxIter : El tope a las iteraciones del metodo numerico
	"""
	lowerBound,upperBound=0,1;
	counter = 0;
	while ( upperBound-lowerBound >= epsilon and counter < maxIter ):
		firstThird =  lowerBound + (upperBound-lowerBound)/3;
		secondThird = upperBound - (upperBound-lowerBound)/3;
		# calculando las funciones 
		firstValue = fun( firstThird);
		secondValue = fun( secondThird);
		# reduciendo el rango
		if ( firstValue <= secondValue ): upperBound=secondThird;
		if ( secondValue <= firstValue ): lowerBound = firstThird;
		counter += 1;
	gamma = (upperBound+lowerBound)/2;
	return gamma;

def minimizeMerge( mainFlow:list[list[float]], guessFlow:list[list[float]], preflow:list[list[float]],G:Graph, epsilon:float=1e-6, maxIter:int=float("inf") ) -> float:
	"""
	Encuentra gamma usando uno de los metodos numericos definidos

	Parameters
	----------
	mainFlow : el flujo principal  
	guessFlow : el flujo auxiliar
	G : el grafo. ( tiene informacion como la capacidad, el t0 y el tiempo de reparacion)
	epsilon : la tolerancia a usar en los metodos numericos
	maxIter : El tope a las iteraciones del metodo numerico
	"""
	if ( type(beta)==int ):
		poly = buildFirstDerivativePolynomial( mainFlow, guessFlow, preflow, G );
		derPoly=buildSecondDerivativePolynomial( mainFlow, guessFlow, preflow, G );
		#intPoly = buildBeckmannPolynomial( mainFlow, guessFlow, preflow, G )
		fun = lambda gamma: evaluatePolynomial( gamma, poly )
		derFun = lambda gamma: evaluatePolynomial( gamma, derPoly )
		#intFun = lambda gamma: evaluatePolynomial( gamma, intPoly )
	else:
		fun = lambda gamma: iterative_firstDerivative( mainFlow, guessFlow, preflow,G, gamma )
		derFun = lambda gamma: iterative_secondDerivative( mainFlow, guessFlow, preflow,G, gamma )
		intFun = lambda gamma: iterative_beckmann( mainFlow, guessFlow, preflow,G, gamma )
	
	#gamma = bisectionMethod( fun, epsilon, maxIter );
	gamma = newtonRaphtonMethod( fun, derFun, epsilon, maxIter );
	#gamma = ternarySearch( intFun, epsilon,maxIter );
	return gamma