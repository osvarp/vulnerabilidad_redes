"""
Autor: Oscar Vargas Pabon

Pongo aqui la definicion de la funcion BPR y otras dependencias asociadas a esta funcion

Aqui estan las constantes de la funcion BPR
"""
from math import comb
from utils.network import Graph
from utils.sum_master import sum_abstr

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
	intPoly=[sum_abstr() for _ in range(beta+2)];
	dim=len(mainFlow)
	for eind in range(len(G.edg)):
		delta = guessFlow[eind] - mainFlow[eind];
		if ( G.cap[eind] == 0 ):
			continue;
		intPoly[0] += (G.t0[eind]+G.rt[eind])*(mainFlow[eind]+preflow[eind]);
		intPoly[1] += (G.t0[eind]+G.rt[eind])*delta;
		outWardConst = (G.t0[eind]*pow(G.cap[eind],-beta)*alpha)/(beta+1);
		for deg in range(beta+2):
			intPoly[deg] += outWardConst * pow(mainFlow[eind]+preflow[eind],beta+1-deg) * pow(delta,deg) * comb(beta+1,deg);
	intPoly=[act.retrieve() for act in intPoly]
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
	poly=[sum_abstr() for _ in range(beta+1)];
	dim = len(mainFlow);
	for eind in range(len(G.edg)):
		delta = guessFlow[eind] - mainFlow[eind];
		if ( G.cap[eind] == 0 ):
			continue;
		poly[0] += (G.t0[eind]+G.rt[eind])*delta;
		outWardConst = G.t0[eind]*delta*pow(G.cap[eind],-beta)*alpha;
		for deg in range(beta+1):
			poly[deg] += outWardConst * pow(mainFlow[eind]+preflow[eind],beta-deg) * pow(delta,deg) * comb(beta,deg);
	poly = [act.retrieve() for act in poly]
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
	derPoly=[sum_abstr() for _ in range(beta)];
	dim = len(mainFlow);
	for eind in range(len(G.edg)):
		delta = guessFlow[eind] - mainFlow[eind];
		if ( G.cap[eind] == 0 ):
			continue;
		outWardConst = G.t0[eind]*(delta**2)*pow(G.cap[eind],-beta)*beta*alpha;
		for deg in range(beta):
			derPoly[deg] += outWardConst * pow(mainFlow[eind]+preflow[eind],beta-deg-1) * pow(delta,deg) * comb(beta-1,deg);
	derPoly = [ act.retrieve() for act in derPoly]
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
	intFun = sum_abstr()
	for eind in range(len(G.edg)):
		flowDelta = (guessFlow[eind]-mainFlow[eind]);
		intFun += evaluateIntBPR( mainFlow[eind]+gamma*flowDelta + preflow[eind], G.t0[eind], G.cap[eind],G.rt[eind] )
	return intFun.retrieve()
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
	fun = sum_abstr()
	for eind in range(len(G.edg)):
		flowDelta = (guessFlow[eind]-mainFlow[eind]);
		fun += evaluateBPR( mainFlow[eind]+gamma*flowDelta + preflow[eind], G.t0[eind], G.cap[eind],G.rt[eind] ) * flowDelta;
	return fun.retrieve()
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
	derFun = sum_abstr()
	for eind in range(len(G.edg)):
		flowDelta = (guessFlow[eind]-mainFlow[eind]);
		derFun += evaluateDerBPR( mainFlow[eind]+gamma*flowDelta + preflow[eind], G.t0[eind], G.cap[eind],G.rt[eind] ) * (flowDelta**2);
	return derFun.retrieve()
