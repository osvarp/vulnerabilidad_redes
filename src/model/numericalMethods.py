"""
Autor: Oscar Vargas Pabon

Pongo aqui los metodos numericos usados para optimizar la funcion de beckmann
"""
from sys import maxsize as int_max_size
from model.functionsAndFormulas import *
from config.constants import ModelConfig

#####################################################################################################
##################################### Metodos numericos #############################################
#####################################################################################################

def newtonRaphtonMethod(fun, derFun, epsilon:float=1e-6, maxIter:int=int_max_size) -> float:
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

def bisectionMethod( fun, epsilon:float=1e-6, maxIter:int=int_max_size ) -> float :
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

def ternarySearch( fun, epsilon:float=1e-6, maxIter:int=int_max_size ) -> float:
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
        firstValue = fun(firstThird);
        secondValue = fun(secondThird);
        # reduciendo el rango
        if ( firstValue <= secondValue ): upperBound=secondThird;
        if ( secondValue <= firstValue ): lowerBound = firstThird;
        counter += 1;
    gamma = (upperBound+lowerBound)/2;
    return gamma;


def minimizeMerge(
		mainFlow: list[float],
		guessFlow: list[float],
		preflow: list[float],
		G: Graph,
		epsilon: float = 1e-6,
		maxIter: int = int_max_size,
		config: Optional[ModelConfig] = None
		) -> float:
    """
    Encuentra gamma usando uno de los metodos numericos definidos

    Parameters
    ----------
    mainFlow : el flujo principal
    guessFlow : el flujo auxiliar
    G : el grafo. ( tiene informacion como la capacidad, el t0 y el tiempo de reparacion)
    epsilon : la tolerancia a usar en los metodos numericos
    maxIter : El tope a las iteraciones del metodo numerico
    config : Configuration object with model constants. If None, uses default values.
    """

    if config is None:
        config = ModelConfig()
	# TODO: I am not sure if this 'manejamiento' of config att is the best for this use,
	#       probably there is a better option

    if (type(config.beta)==int):
        poly = buildFirstDerivativePolynomial( mainFlow, guessFlow, preflow, G,config );
        fun = lambda gamma: evaluatePolynomial( gamma, poly )
        #derPoly=buildSecondDerivativePolynomial( mainFlow, guessFlow, preflow, G,config );
        #derFun = lambda gamma: evaluatePolynomial( gamma, derPoly )
        #intPoly = buildBeckmannPolynomial( mainFlow, guessFlow, preflow, G,config )
        #intFun = lambda gamma: evaluatePolynomial( gamma, intPoly )
    else:
        fun = lambda gamma: iterative_firstDerivative( mainFlow, guessFlow, preflow,G, gamma,config )
        derFun = lambda gamma: iterative_secondDerivative( mainFlow, guessFlow, preflow,G, gamma,config )
        intFun = lambda gamma: iterative_beckmann( mainFlow, guessFlow, preflow,G, gamma,config )

    gamma = bisectionMethod( fun, epsilon, maxIter );
    #gamma = newtonRaphtonMethod( fun, derFun, epsilon, maxIter );
    #gamma = ternarySearch( intFun, epsilon,maxIter );
    return gamma
