"""
Autor: Oscar Vargas Pabon

Pongo aqui la definicion de la funcion BPR y otras dependencias asociadas a esta funcion

Aqui estan las constantes de la funcion BPR
"""
from math import comb
from typing import Optional
from utils.network import Graph
from utils.sum_master import sum_abstr
from config.constants import ModelConfig

#####################################################################################################
################################# Funcion BPR y polinomios ##########################################
#####################################################################################################

def evaluateIntBPR( f:float, t0:float, c:float, RT:float, config: Optional[ModelConfig] = None ) -> float :
	"""
	Calculo la integral de la funcion BPR evaluada en f
	"""
	if config is None:
		config = ModelConfig()
	if ( c == 0 ): return 0;
	return t0*( f + config.alpha*pow(f,config.beta+1)*pow(c,-config.beta)/(config.beta+1) ) + RT*f;

def evaluateBPR( f:float, t0:float, c:float, RT:float, config: Optional[ModelConfig] = None ) -> float :
	"""
	Calculo la funcion BPR evaluada en f
	"""
	if config is None:
		config = ModelConfig()
	if ( c == 0 ): return 0;
	return t0*(1+config.alpha*pow(f,config.beta )*pow(c,-config.beta)) + RT;

def evaluateDerBPR( f:float, t0:float, c:float,RT:float, config: Optional[ModelConfig] = None) -> float :
    """
	Calculo la derivada de la funcion BPR evaluada en f
	"""
    if config is None:
        config = ModelConfig()
    if ( c == 0 ): return 0;
    return t0*config.alpha*config.beta*pow(f,config.beta-1)*pow(c,-config.beta);

################################# calculo por polinomio ##################################


def buildBeckmannPolynomial(
		mainFlow: list[float],
		guessFlow: list[float],
		preflow: list[float],
		G: Graph,
		config: Optional[ModelConfig] = None) -> list[float]:
    """
    Construye el polinomio en gamma que representa la funcion de beckmann evaluada en xq + gamma*(pq-xq)
            donde pq es el flujo auxiliar ( guessFlow )

    Parameters
    ----------
    mainFlow : el flujo principal ( xq en las formulas )
    guessFlow : el flujo auxiliar ( pq en las formulas )
    G : el grafo. ( tiene informacion como la capacidad, el t0 y el tiempo de reparacion)
    config : Configuration object with model constants. If None, uses default values.

    Returns
    -------
    [c0,c1,...,ck] que representa el polinomio z(x) = c0 + c1*x + ... + ck * x**k
    """
    if config is None:
        config = ModelConfig()
    intPoly=[sum_abstr() for _ in range(config.beta+2)];
    # dim=len(mainFlow) Never used
    for eind in range(len(G.edg)):
        delta = guessFlow[eind] - mainFlow[eind];
        if ( G.cap[eind] == 0 ):
            continue;
        intPoly[0] += (G.t0[eind]+G.rt[eind])*(mainFlow[eind]+preflow[eind]);
        intPoly[1] += (G.t0[eind]+G.rt[eind])*delta;
        outWardConst = (G.t0[eind]*pow(G.cap[eind],-config.beta)*config.alpha)/(config.beta+1);
        for deg in range(config.beta+2):
            intPoly[deg] += outWardConst * pow(mainFlow[eind]+preflow[eind],config.beta+1-deg) * pow(delta,deg) * comb(config.beta+1,deg);
    intPoly=[act.retrieve() for act in intPoly]
    return intPoly;


def buildFirstDerivativePolynomial(
		mainFlow: list[float],
		guessFlow: list[float],
		preflow: list[float],
		G: Graph,
		config: Optional[ModelConfig] = None) -> list[float]:
    """
    Construye el polinomio en gamma que representa la primera derivada de la
    funcion de beckmann evaluada en xq + gamma*(pq-xq) donde pq es el flujo auxiliar ( guessFlow )

    Parameters
    ----------
    mainFlow : el flujo principal ( xq en las formulas )
    guessFlow : el flujo auxiliar ( pq en las formulas )
    G : el grafo. ( tiene informacion como la capacidad, el t0 y el tiempo de reparacion)
    config : Configuration object with model constants. If None, uses default values.

    Returns
    -------
    [c0,c1,...,ck] que representa el polinomio z(x) = c0 + c1*x + ... + ck * x**k
    """
    if config is None:
        config = ModelConfig()

    poly=[sum_abstr() for _ in range(config.beta+1)];
    dim = len(mainFlow);
    for eind in range(len(G.edg)):
        delta = guessFlow[eind] - mainFlow[eind];
        if ( G.cap[eind] == 0 ):
            continue;
        poly[0] += (G.t0[eind]+G.rt[eind])*delta;
        outWardConst = G.t0[eind]*delta*pow(G.cap[eind],-config.beta)*config.alpha;
        for deg in range(config.beta+1):
            poly[deg] += outWardConst * pow(mainFlow[eind]+preflow[eind],config.beta-deg) * pow(delta,deg) * comb(config.beta,deg);
    poly = [act.retrieve() for act in poly]
    return poly;


def buildSecondDerivativePolynomial(
		mainFlow: list[float],
		guessFlow: list[float],
		preflow: list[float],
		G: Graph,
		config: Optional[ModelConfig] = None) -> list[float]:
    """
    Construye el polinomio en gamma que representa la segunda derivada de la
    funcion de beckmann evaluada en xq + gamma*(pq-xq) donde pq es el flujo auxiliar ( guessFlow )

    Parameters
    ----------
    mainFlow : el flujo principal ( xq en las formulas )
    guessFlow : el flujo auxiliar ( pq en las formulas )
    G : el grafo. ( tiene informacion como la capacidad, el t0 y el tiempo de reparacion)
    config : Configuration object with model constants. If None, uses default values.

    Returns
    -------
    [c0,c1,...,ck] que representa el polinomio z(x) = c0 + c1*x + ... + ck * x**k
    """
    if config is None:
        config = ModelConfig()
    derPoly=[sum_abstr() for _ in range(config.beta)];
    dim = len(mainFlow);
    for eind in range(len(G.edg)):
        delta = guessFlow[eind] - mainFlow[eind];
        if ( G.cap[eind] == 0 ):
            continue;
        outWardConst = G.t0[eind]*(delta**2)*pow(G.cap[eind],-config.beta)*config.beta*config.alpha;
        for deg in range(config.beta):
            derPoly[deg] += outWardConst * pow(mainFlow[eind]+preflow[eind],config.beta-deg-1) * pow(delta,deg) * comb(config.beta-1,deg);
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
    for deg in range(len(polynomial)-1,-1,-1):
        res= (res+polynomial[deg])*x
    #for deg in range(len(polynomial)):
    #    res += polynomial[deg] * pow(x,deg);
    return res;

############################### calculo iterativo ##############################


def iterative_beckmann(
		mainFlow: list[float],
		guessFlow: list[float],
		preflow: list[float],
		G: Graph,
		gamma: float,
		config: Optional[ModelConfig] = None):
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
    config : Configuration object with model constants. If None, uses default values.

    Returns
    -------
    z(gamma) donde z es la funcion de beckermann
    """
    if config is None:
        config = ModelConfig()
    dim = len(mainFlow)
    intFun = sum_abstr()
    for eind in range(len(G.edg)):
        flowDelta = (guessFlow[eind]-mainFlow[eind]);
        intFun += evaluateIntBPR( mainFlow[eind]+gamma*flowDelta + preflow[eind], G.t0[eind], G.cap[eind],G.rt[eind], config )
    return intFun.retrieve()


def iterative_firstDerivative(
		mainFlow: list[float],
		guessFlow: list[float],
		preflow: list[float],
		G: Graph,
		gamma: float,
		config: Optional[ModelConfig] = None):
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
    config : Configuration object with model constants. If None, uses default values.

    Returns
    -------
    z'(gamma) donde z es la funcion de beckermann
    """
    if config is None:
        config = ModelConfig()
    dim = len(mainFlow)
    fun = sum_abstr()
    for eind in range(len(G.edg)):
        flowDelta = (guessFlow[eind]-mainFlow[eind]);
        fun += evaluateBPR( mainFlow[eind]+gamma*flowDelta + preflow[eind], G.t0[eind], G.cap[eind],G.rt[eind], config ) * flowDelta;
    return fun.retrieve()


def iterative_secondDerivative(
		mainFlow: list[float],
		guessFlow: list[float],
		preflow: list[float],
		G: Graph,
		gamma: float,
		config: Optional[ModelConfig] = None):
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
    config : Configuration object with model constants. If None, uses default values.

    Returns
    -------
    z''(gamma) donde z es la funcion de beckermann
    """
    if config is None:
        config = ModelConfig()
    dim = len(mainFlow)
    derFun = sum_abstr()
    for eind in range(len(G.edg)):
        flowDelta = (guessFlow[eind]-mainFlow[eind]);
        derFun += evaluateDerBPR( mainFlow[eind]+gamma*flowDelta + preflow[eind], G.t0[eind], G.cap[eind],G.rt[eind], config ) * (flowDelta**2);
    return derFun.retrieve()
