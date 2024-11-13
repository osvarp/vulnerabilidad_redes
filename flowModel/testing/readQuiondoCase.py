"""
Autor: Oscar Vargas Pabon

Este archivo se encarga de leer los datos del dato de aplicacion de Quiondio que 
	obtuve de Luis Macea.


"""

import __init__
from visualization import *
from randomDistributions import *
from preflowMaker import preflow_maker
from sys import stderr
import vulnerability_allCombination

def readApplicationCase( filename:str="testFiles\\casoAplicacionQuiondio.xlsx", sheetname:str="Matrices" ):
	dim:int = 29;
	distancias = readExcelMat( filename, dim, (2,3), sheetname );
	tiempos_t0 = readExcelMat( filename, dim, (2,35), sheetname );
	matrizOD = readExcelMat( filename, dim, (2,67), sheetname );

	matrizCapacidad = [ [1800 for _ in range(dim)] for _ in range(dim) ]

	return distancias, tiempos_t0, matrizOD, matrizCapacidad

def testCase( preflowIter:int, maxIter:int=float("inf"), epsilon:float=1e-6, update:bool=False,outfile:str="quiondoTestCase.xlsx" ):
	distanceCost, mImpedanciaT0, matrizOD, mCapacidad = readApplicationCase()
	cantArcos = 1;
	for i in range(preflowIter+1):

		if ( update ): print( "Procesando el preflujo . . . [%d/%d]"%(preflowIter, i), file=stderr )
		if ( i == preflowIter ):
			preflowOD = [[0 for _ in range(len(distanceCost))] for _ in range(len(distanceCost))]
		else:
			preflowOD = preflow_maker( distanceCost, UniformDistribution( 100,200 ) , epsilon = epsilon );
		totalFlow = sum( list(map( lambda act: sum(act) , preflowOD )) )
		dat = vulnerability_allCombination.vulnerabilityAllCombination( mImpedanciaT0, mCapacidad, matrizOD, cantArcos, distanceCost, preFlowMatOD=preflowOD, maxIter=maxIter, epsilon=epsilon )

		refined_dat = list(map(lambda pr: (convertPathString(pr[0]), pr[1] ), dat ));
		
		sheetname = "preflujo_%d"%i if i < preflowIter else "sinPreflujo"

		create_clean_xlsx( outfile, sheetname )
		writeTable( outfile, refined_dat, (0,0), tableName="indicador con preflujo", sheetName=sheetname )
		if ( i != preflowIter ):
			writeTable( outfile, preflowOD, (5,0), tableName="preflujo", sheetName=sheetname )
		if ( cantArcos == 1 ):
			displayFromDat(dat, matrizOD, len(matrizOD), filePrefix="outFiles\\"+sheetname+".html", openPyvis=False)

		
def printMat( tmp ):
	dim = len(tmp)
	for i in range(dim):
		for j in range(dim):
			print( "%4.1f" % ( tmp[i][j] ), end = " " );
		print()
def test_reading():
	dst, t0, od, cap = readApplicationCase();
	print("_____________________distance routes")
	printMat( dst )
	print("______________________ time on free-flow ")
	printMat( t0 )
	print("_______________________ demand matrix")
	printMat( od )
	#printMat( cap ) # comentado porque  por el momento es puro 1800

if __name__ == "__main__":
	testCase( 2 )
	#test_reading()

	pass;
	

