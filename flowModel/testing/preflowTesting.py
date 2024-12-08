"""
Autor: Oscar Vargas Pabon

Este archivo busca hacer pruebas con varios preflujos(en batch)

Lee archivos de la forma:
	* basado en .txt: lee un archivo compuesto por
				.txt
				
				<dim> <cantArcos>
				<Matriz de impedanciaT0>
				<Matriz de distancia>
				<Matriz OD>

				tA
				<in_fileName> <in_sheetName>
				<out_fileName> <out_sheetName>

				<testName>_1 <strtX>_1 <strtY>_1
				...
				<testName>_tA <strtX>_tA <strtY>_tA



	* basado en .tntp: lee un archivo compuesto por 
				.tntp
				<cantArcos>
				<filename>.tntp

				<Matriz OD>

				tA
				<in_fileName> <in_sheetName>
				<out_fileName> <out_sheetName>

				<testName>_1 <strtX>_1 <strtY>_1
				...
				<testName>_tA <strtX>_tA <strtY>_tA

	donde <Matriz OD>:
				p
				O1 D1 Demanda1
				...
				Op Dp Demandap
"""
from sys import stdin, stderr

import __init__

from visualization import *
import inputOutput
import vulnerability_allCombination, numericalMethodsAndFunctions
from network import Graph, Objective

def stressTest( statusPrint:bool=False, maxIter:int=float("inf"), epsilon:float=1e-6, displayGraph:bool=False ) -> None:
	testType = stdin.readline().strip();
	if ( testType == ".txt" ):
		dim,cantArcos = map(int,stdin.readline().split());
		G = Graph( dim )
		G.t0 = readMatrix( dim );
		G.dist = readMatrix( dim );
	elif ( testType == ".tntp"):
		cantArcos = int(stdin.readline().strip());
		fileName = stdin.readline().strip();
		G = readFile( fileName );
		dim = len(G.t0);
	obj = Objective( dim )
	obj.dem = readDisperseOD( dim );

	# leer y sacar las precargas
	testAmount = int(myGetLine()[0]);
	inFile, inSheet = myGetLine();
	outFile, outSheet = myGetLine();
	create_clean_xlsx( outFile, outSheet )
	for testInd in range(testAmount):
		if ( statusPrint ): print( "Progreso [%d/%d]" % ( testInd+1, testAmount ), file = stderr );
		
		testName, strtX, strtY = myGetLine()
		strt = ( int(strtX), int(strtY) );
		obj.predem = readExcelMat( inFile, dim, strt=strt, sheetName = inSheet );
		dat = vulnerability_allCombination.vulnerabilityAllCombination( G, obj, cantArcos, maxIter=maxIter, epsilon=epsilon )

		# transformo dat a cadenas
		refined_dat = list(map(lambda pr: (convertPathString(pr[0]), pr[1] ), dat ));

		# escribo en el excel
		writeTable( outFile, refined_dat, (testInd*3, 0), tableName=testName, sheetName=outSheet );
		if ( displayGraph ):
			displayFromDat( dat, obj.dem, dim, filePrefix="outFiles\\"+outSheet+"_"+testName, openPyvis=False )
	# para llevar registro de las constantes
	writeTable( outFile, [("Cantidad de arcos", cantArcos), 
		("Alpha", numericalMethodsAndFunctions.alpha), ("Beta", numericalMethodsAndFunctions.beta),
		("Tonelada por Camion", vulnerability_allCombination.toneladaPorCamion ), 
		("Costo por Tonelada por Kilometro", vulnerability_allCombination.costoPorToneladaPorKm),
		("Funcion de Privación", vulnerability_allCombination.identificadorFuncionActual)],
		(testAmount*3,0), sheetName=outSheet, tableName="Constantes" );
	writeTable( outFile, G.t0, (testAmount*3+3,0), sheetName=outSheet, tableName="Matriz de tiempo a flujo libre");
	writeTable( outFile, G.dist , (testAmount*3+4+dim,0),sheetName=outSheet, tableName="Matriz de distancias" )
	writeTable( outFile, G.cap, (testAmount*3+5+2*dim,0), sheetName=outSheet, tableName="Matriz de capacidad" );
	writeTable( outFile, obj.dem,      (testAmount*3+6+3*dim,0),sheetName=outSheet, tableName="Matriz de demanda (en personas)")

if __name__ == "__main__":
	stressTest(statusPrint=True,maxIter=float("inf"), epsilon=1e-15, displayGraph=True );


