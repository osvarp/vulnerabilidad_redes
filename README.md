# vulnerabilidad_redes

Hola,

Creo que asi es una mejor manera de entregar/manejar el codigo.

  _
_| |_
(-_-)

# Mejoras posibles para el codigo
* Todavia no he integrado el algoritmo que genera los preflujos a algun modelo (esta parte falta discutirla).
* En utils\visualization.py estoy usando dos librerias distintas para hacer la interfaz con excel. Debo quedarme con solo una porque eso esta raro.
* Mi implementacion de Fortune's Algorithm (for Delaunay Triangulation) tiene algunos problemas cuando dos puntos tienen el mismo 'y'.
* Mi implementacion de 'createVoronoiGraph' puede tener bugs si dos elementos tienen |p1.y-p2.y| <= EPS
* Debo??, eventualmente????, generar una representacion de lista de aristas del grafo. Esto porque los grafos con los que trabajaremos casi siempre seran poco densos [E=O(n) porque usualmente seran grafos planares ]
* Repeti codigo en utils\testing\testing.py y flowModel\testing\testing.py (la funcion 'randomMatrix' ), tambien entre randomGraphModels\testing\testing.py y utils\testing\testing.py (displayPolygon)
* ¿Hacer pruebas unitarias de lo que ocurre en utils\pathAlgorithms.py?
* Me parece un poco extraño el funcionamiento del argumento 'obj' de 'dijkstra' en utils\pathAlgorithm.py
* En randomGraphModels\voronoyNetwork.py hay otra implementacion de Dijkstra y hay un disjoint set union-find(DSU)
* Simplificar la interfaz hacia la implementacion de mi voronoi-based-network en randomGraphModels\
* Agregar documentacion para flowModel\conjFrankWolfe.py, flowModel\testing\convergenceTntpComparisonTest.py, flowModel\testing\inputOutput.py
* Lo de la carpeta caseGeneration/ todavia no esta bien documentado
* Lo que me invente con utils\visualization.node_position puede generar situaciones extrañas si el mismo script se usa para testear varios grafos (con topologias distintas).