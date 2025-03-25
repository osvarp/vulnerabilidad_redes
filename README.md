# vulnerabilidad_redes

Hola,

  _
_| |_
(-_-)

Tengo entendido que todo el codigo que se quiera importar debe estar en src/.
No he terminado de hacer el pyproject.toml
Hace falta mirar una licencia.

# Mejoras posibles para el codigo
*  En utils\visualization.py estoy usando dos librerias distintas para hacer la interfaz con excel. Debo quedarme con solo una porque eso esta raro.
* Debo??, eventualmente????, generar una representacion de lista de aristas del grafo. Esto porque los grafos con los que trabajaremos casi siempre seran poco densos [E=O(n) porque usualmente seran grafos planares ]
* ¿Hacer pruebas unitarias de lo que ocurre en utils\pathAlgorithms.py?
* Me parece un poco extraño el funcionamiento del argumento 'obj' de 'dijkstra' en utils\pathAlgorithm.py
* Agregar documentacion para flowModel\conjFrankWolfe.py, testing\convergence_testing.py, inputOutput.py
* Lo de la carpeta caseGeneration/ todavia no esta bien documentado
* Lo que me invente con utils\visualization.node_position puede generar situaciones extrañas si el mismo script se usa para testear varios grafos (con topologias distintas).
* A ratos el algoritmo gravitacional en caseGeneration\gravitationalAlgo.py falla en la linea 32 por una division entre 0 (cuando las demandas estan muy estresados)
* No tengo programado casos en donde la constante 'beta' no sea entero.
* El test que hago en tests\convergence_testing.py para evaluar la validez de frank-wolfe ante grafos pseudo-aleatorios no me parece muy coherente
* No hay un test para comparar el calculo del indice paralelo vs. iterativo
* Ya no me parece adecuado tener el calculo del indice y el de los costes en model/networkCost_model.py
* Tengo serias dudas sobre dejar los atributos de vuln.Data como publicos (no se como hacer que vuln.model pueda leerlos)
* Inclui metodos para modificar las constantes usadas por el modelo, pero todavia no hay nada que las 'carge'
* Repeti algunos asertos (_node_assert y _edge_assert) entre vuln.Data y vuln.Model
* Me falta incluir la interfaz para casos en donde no se quiera especificar los escenarios (donde los generamos todos)
* No se como incluir (o si incluir) los metodos de visualizacion (pyvis, stdout, excel) para la API
* Hay constantes en vuln.Model que no estan traducidas al ingles
* No he probado nada de lo que esta en vuln.py
* Deberia separar los metdos para leer tntps de visualization ?????????

# Dependencias

random :
	* tests\utils_testing.py
	* utils\randomDistributions.py
	* tests\numerical_testing.py
	* tests\testing_utilities.py
	* model\vulnerability_randomCombination.py
	* caseGeneration\comp_maker.py
	
time :
	* tests\numerical_testing.py
	* tests\convergence_testing.py
	
scipy : 
	* tests\numerical_testing.py
	

matplotlib:
	* tests\utils_testing.py

math:
	* utils\geometryPrimitives.py
	* utils\randomDistributions.py
	* utils\visualization.py
	* model\networkCost_model.py
	* model\numericalMethodsAndFunctions.py
	* caseGeneration\comp_maker.py


itertools:
	* model\operational_allCombination.py
	* model\vulnerability_allCombination.py

heapq:
	* utils\pathAlgorithm.py

pyvis:
	* utils\visualization.py
	
xlsxwriter:
	* utils\visualization.py
	
openpyxl:
	* utils\visualization.py

os:
	* Muchos de los __init__.py (para añadir cosas al path)
	* inputOutput.py
	
sys:
	* Muchos de los __init__.py (para añadir cosas al path)
	* utils\visualization.py
	* tests\numerical_testing.py
	* tests\convergence_testing.py


# Constantes
*********** model\networkCost_model.py
toneladaPorCamion
costoPorToneladaPorKm
personaPorCamion
equivalenciaCamionAuto
dolar_pesos (creo que ya no la uso para nada)
VSTV
DeprivationFunction (es una funcion, pero pues nada)
identificadorFuncionActual (creo que ya no lo uso para nada)
*********** model\numericalMethodsAndFunctions.py
alpha
beta

# Cosas no-procesadas aun para el modo 'libreria'
- caseGeneration\batch_tester.py : Creo que este no debería estar en una version final, pues es un metodo que use yo para generar casos de experimentacion.
- initialModel
- otherModel
- randomGraphModels

* Mi implementacion de Fortune's Algorithm (for Delaunay Triangulation) tiene algunos problemas cuando dos puntos tienen el mismo 'y'.
* Mi implementacion de 'createVoronoiGraph' puede tener bugs si dos elementos tienen |p1.y-p2.y| <= EPS
* Repeti codigo en utils\testing\testing.py y flowModel\testing\testing.py (la funcion 'randomMatrix' ), tambien entre randomGraphModels\testing\testing.py y utils\testing\testing.py (displayPolygon)
* En randomGraphModels\voronoyNetwork.py hay otra implementacion de Dijkstra y hay un disjoint set union-find(DSU)
* Simplificar la interfaz hacia la implementacion de mi voronoi-based-network en randomGraphModels\