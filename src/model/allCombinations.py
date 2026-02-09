"""
Autor: Oscar Vargas Pabon

Interfaces que permiten pre-generar todas las combinaciones 
"""
# This commit is really not that big, it looks big just because the format for the 
# functions parameters
from sys import maxsize as int_max_size
from itertools import combinations
# https://docs.python.org/3/library/itertools.html#itertools.combinations

from model.networkIndex_model import scenario_index
from utils.network import Graph, Objective
from typing import Union, Optional
from config.constants import ModelConfig

def vulnerability_allCombination(
    G: Graph,
    obj: Objective,
    cantArcos: int,
    maxIter: int = int_max_size,
    epsilon: float = 1e-6,
    allData: bool = False,
    algorithm:str="CFW",
    toIndex: set[str] = {"priv", "logi"},
    paral: bool = True,
    config: Optional[ModelConfig]=None):
    """
    Calcula el indice para todas las combinaciones de 'canArcos' aristas del grafo.

    Parameters
    ----------
    G : el grafo. ( tiene informacion como la capacidad, el t0, el tiempo de reparacion y la distancia)
    obj: los objetivos. Esto tiene la demanda del flujo, del preflujo y el delay para cada OD.
    cantArcos : la cantidad de arcos que debe tener cada escenario.
    maxIter: La cantidad maxima de iteraciones a ejecutar en cada subproblema de Equilibrio de Usuario
    epsilon: La precicion a calcular el subproblema de Equilibrio de Usuario

    Returns
    -------
    [(Escenario,Costo)...] donde
                    Escenario := ((u,v),...) y (u,v) es una arista irrumpida por el escenario.
                    Costo es el costo del escenario, relativo al sistema base(sin aristas irrumpidas).
    """
    if config is None:
        config = ModelConfig()
    dim = len(G.adj)
    # Calculo las combinatoria de las aristas de cada escenario
    allEdges=[]
    for u in range(dim):
        for eind in G.adj[u]:
            allEdges.append( (u,G.edg[eind]) );
    allComb = combinations( allEdges, cantArcos );

    dat = scenario_index( G, obj, allComb, 
        maxIter=maxIter, epsilon=epsilon,allData=allData, 
        toIndex=toIndex, algorithm=algorithm,paral=paral,
        config=config );
    return dat;


def operational_allCombination(
    G: Graph,
    obj: Objective,
    scenario: list[tuple],
    cantArcos: int,
    maxIter: int = int_max_size,
    epsilon: float = 1e-6,
    allData: bool = False,
    algorithm:str="CFW",
    toIndex: set[str] = {"priv", "logi"},
    paral: bool = True,
    config: Optional[ModelConfig]=None):
    """
    Parameters
    ----------
    G : el grafo. ( tiene informacion como la capacidad, el t0, el tiempo de reparacion y la distancia)
    obj: los objetivos. Esto tiene la demanda del flujo, del preflujo y el delay para cada OD.
    scenario : ((u,v),...(u_k,v_k)) donde (u_i,v_i) representa una arista irrumpida
    cantArcos : la cantidad de arcos que se pueden arreglar
    maxIter: La cantidad maxima de iteraciones a ejecutar en cada subproblema de Equilibrio de Usuario
    epsilon: La precicion a calcular el subproblema de Equilibrio de Usuario

    Returns
    -------
    [(Escenario,Costo)...] donde
                    Escenario := ((u,v),...) y (u,v) es una arista arregladas en el escenario.
                    Costo es el costo del escenario, relativo al sistema base(sin aristas irrumpidas).
    Notes
    -----
            * G.t0, G.rt, obj.delay en horas
            * G.dist en kilometros
            * G.cap en (vehiculos/hora)
            * obj.dem en personas
            * obj.predem en vehiculos
    """
    if config is None:
        config = ModelConfig()
    # Calculo las combinatoria de las aristas de cada escenario
    allComb = combinations( scenario, cantArcos );
    dat = scenario_index( G, obj, allComb, maxIter=maxIter, 
        epsilon=epsilon,allData=allData, toIndex=toIndex, 
        algorithm=algorithm, paral=paral,config=config);
    return dat;
