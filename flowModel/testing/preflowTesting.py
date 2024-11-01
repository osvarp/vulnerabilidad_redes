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

import __init__

from visualization import *

import inputOutput
from sys import stdin, stderr
import vulnerability_allCombination, numericalMethodsAndFunctions

def stressTest( statusPrint:bool=False, maxIter:int=float("inf"), epsilon:float=1e-6, displayGraph:bool=False ) -> None:
	testType = stdin.readline().strip();
	if ( testType == ".txt" ):
		dim,cantArcos = map(int,stdin.readline().split());
		mImpedanciaT0 = inputOutput.readMatrix( dim );
		distanceCost = inputOutput.readMatrix( dim );
		mCapacidad=[[1800 for _ in range(dim)] for _ in range(dim) ]
	elif ( testType == ".tntp"):
		cantArcos = int(stdin.readline().strip());
		fileName = stdin.readline().strip();
		mImpedanciaT0,distanceCost,mCapacidad = inputOutput.readFile( fileName );
		dim = len(mImpedanciaT0);
	matrizOD = inputOutput.readDisperseOD( dim );

	# leer y sacar las precargas
	testAmount = int(inputOutput.myGetLine()[0]);
	inFile, inSheet = inputOutput.myGetLine();
	outFile, outSheet = inputOutput.myGetLine();
	create_clean_xlsx( outFile, outSheet )
	for testInd in range(testAmount):
		if ( statusPrint ): print( "Progreso [%d/%d]" % ( testInd+1, testAmount ), file = stderr );
		testName, strtX, strtY = inputOutput.myGetLine()
		strt = ( int(strtX), int(strtY) );
		preFlowMatOD = readPreflowMat( inFile, dim, strt=strt, sheetName = inSheet );
		dat = vulnerability_allCombination.vulnerabilityAllCombination( mImpedanciaT0, mCapacidad, matrizOD, cantArcos, distanceCost, preFlowMatOD=preFlowMatOD, maxIter=maxIter, epsilon=epsilon )

		# transformo dat a cadenas
		refined_dat = list(map(lambda pr: (inputOutput.convertPathString(pr[0]), pr[1] ), dat ));

		# escribo en el excel
		writeTable( outFile, refined_dat, (testInd*3, 0), tableName=testName, sheetName=outSheet );
		if ( displayGraph ):
			inputOutput.displayFromDat( dat, matrizOD, dim, filePrefix="outFiles\\"+outSheet+"_"+testName, openPyvis=False )
	# para llevar registro de las constantes
	writeTable( outFile, [("Cantidad de arcos", cantArcos), 
		("Alpha", numericalMethodsAndFunctions.alpha), ("Beta", numericalMethodsAndFunctions.beta),
		("Tonelada por Camion", vulnerability_allCombination.toneladaPorCamion ), 
		("Costo por Tonelada por Kilometro", vulnerability_allCombination.costoPorToneladaPorKm),
		("Funcion de Privación", vulnerability_allCombination.identificadorFuncionActual)],
		(testAmount*3,0), sheetName=outSheet, tableName="Constantes" );
	writeTable( outFile, mImpedanciaT0, (testAmount*3+3,0), sheetName=outSheet, tableName="Matriz de tiempo a flujo libre");
	writeTable( outFile, distanceCost , (testAmount*3+4+dim,0),sheetName=outSheet, tableName="Matriz de distancias" )
	writeTable( outFile, mCapacidad, (testAmount*3+5+2*dim,0), sheetName=outSheet, tableName="Matriz de capacidad" );
	writeTable( outFile, matrizOD,      (testAmount*3+6+3*dim,0),sheetName=outSheet, tableName="Matriz de demanda (en personas)")

if __name__ == "__main__":
	stressTest(statusPrint=True,maxIter=float("inf"), epsilon=1e-6, displayGraph=True );


