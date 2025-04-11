"""
Autor: Oscar Vargas Pabon

Este archivo busca realizar el I/O de 'vulnerability_allCombination.py' para hacer las pruebas

	Entradas y Salidas que soporta:

Input:
	un .txt que tiene las siguientes partes:
	<dim> <cantArcos>
	1. lectura grafo ( .tntp, .xlsx, .txt )
	2. lectura estrategia distribucion ( .xlsx, .txt )
	3. lectura preflujo (.xlsx, null)
	4. (para el caso operacional) lectura escenario (.txt)

	Los .xlsx los lee en el siguiente formato:
	<row> <column> <sheet-name>
		- en donde se asume que 'row' y 'column' especifican la esquina superior izquierda de una 
			matrix de 'dim'X'dim' en el archivo de excel

	Los .txt los lee en el mismo archivo
	
	El .txt de (1) lo lee como 
	<matriz t0>
	<matriz dist>

	el .txt de (2) lo lee como
	<k>
	<O_1> <D_1> <demanda_1> <delay_1>
	...
	<O_k> <D_k> <demanda_k> <delay_k>

	El .txt de (3) lo lee como
	<matriz preflujo>

	El .txt de (4) lo lee como
	<k>
	<u_1> <v_1> <rehabilitation-time_1>
	...
	<u_k> <v_k> <rehabilitation-time_k>



Output:
	* stdout: Imprime por cada caso las aristas irrumpidas seguido del valor/indice asociado

	* pyvis: Muestra el grafo visualizado en pyvis. Cada arco esta escalado (en grosor) segun
				el peso relativo del indice/valor y permite visualizar esta cantidad al poner el mouse.
	
	* excel (.xlsx): usando xlsxwriter imprimo las aristas irrumpidas en una columna y el valor/indice
						en otra.
			

Notas: 
	* la visualización por grafo solo está bien definida para casos en donde los escenarios solo constan
		de una arista.
	* Un repositorio con varios archivos .tntp disponibles esta en:
		https://github.com/bstabler/TransportationNetworks

"""

import os
from sys import path
# https://stackoverflow.com/questions/5137497/find-the-current-directory-and-files-directory
dir_path = os.path.dirname(os.path.realpath(__file__))
"""path.insert(0, dir_path+'\\src' );
from model.vulnerability_allCombination import *
from model.vulnerability_randomCombination import *
from model.operational_allCombination import *
"""
path.insert(0, dir_path+'\\src' );
from model.allCombinations import *
# añado \\utils al path para poder llamarlo

from sys import stdin, stderr, argv

from utils.network import Graph, Objective


from utils.visualization import *

def createDatOp( dat,G:Graph ) :
	assert False, "NOt done yet"
	# perdon por esta busqueda lineal. Me da pereza hacerlo mejor
	dim = len(G.t0)
	dat2 = []
	for u in range(dim):
		for v in range(dim):
			if ( G.t0[u][v]>0 ):
				dat2.append( ([(u,v)],-1) )
	for edge, val in dat:
		if ( edge == () ) : continue; # caso allData, scenario = ()
		if ( type(val) == tuple ): val = val[0]; # caso allData

		for ind in range(len(dat2)):
			if ( edge[0] == dat2[ind][0][0] ):
				dat2[ind] = (edge,val)
	return dat2;

def read_graph( fname:str, dim:int ) -> Graph:
	G = Graph( dim )
	if ( ".tntp" in fname ):
		G=readFile( fname );
	elif( ".xlsx" in fname ):
		assert False, "Not corrected yet"
		st,en,sheetname = myGetLine()
		G.t0 = readExcelMat( fname, dim , (int(st),int(en)) ,sheetname )

		st,en,sheetname = myGetLine()
		G.dist = readExcelMat( fname, dim , (int(st),int(en)) ,sheetname )
	elif ( ".txt" in fname ):
		assert False, "Not corrected yet"
		G.t0 = readMatrix( dim )
		G.dist = readMatrix( dim )
	else:
		print("Error: no se sabe leer el grafo")
	return G

def read_distStrat( fname:str, dim:int ) -> Objective:
	obj = Objective()
	if ( ".tntp" in fname ):
		print("Error: todavia no pongo esto de leer de un .tntp a la estrategia")
	elif( ".xlsx" in fname ):
		st,en,sheetname = myGetLine()
		obj.dem = readExcelMat( fname, dim , (int(st),int(en)) ,sheetname )
	elif ( ".txt" in fname ):
		n = int(myGetLine()[0])
		for _ in range(n):
			ln = myGetLine()
			u,v=map(int,ln[:2])
			demand,delay=map(float,ln[2:])
			u-=1; v-=1; # cambiar la indexacion
			obj.add_trip( u,v,demand=demand,delay=delay )
	else:
		print("Error: no se sabe leer la estrategia")
	return obj

def read_preflow( fname:str, dim:int, obj:Objective ) -> list[list[float]]:
	if( ".xlsx" in fname ):
		assert False, "NOt done yet"
		st,en,sheetname = myGetLine()
		pref = readExcelMat( fname, dim , (int(st),int(en)) ,sheetname )
	elif ( ".txt" in fname ):
		assert False, "NOt done yet"
		pref = readMatrix( dim )
	elif ( "disperse" in fname ):
		n = int(myGetLine()[0]);
		for _ in range(n):
			u,v,demand=map(int,myGetLine());
			obj.add_pretrip( u, v, demand )
	elif ( fname == "null"):
		pass
	else:
		print("Error: no se sabe leer el preflujo")

def read_scenario( fname:str, dim:int ):
	rt = [[0 for _ in range(dim)] for _ in range(dim)]
	if ( ".txt" in fname ):
		n = int(myGetLine()[0])
		
		scenario=[]
		for _ in range(n):
			u,v,reh_time = myGetLine()
			u=int(u)-1; v=int(v)-1; reh_time=float(reh_time)
			rt[u][v] = reh_time
			scenario.append( (u,v) )
	else:
		print("Error: no se sabe leer el escenario:",fname)
	return scenario, rt

def main( maxIter:int=float("inf"),paral:bool=True,epsilon:float=1e-6,prnt:int=1,allData:bool=False,model:int=0 ):
	dim, cantArcos = map(int,myGetLine());

	fname = myGetLine()[0]
	G = read_graph( fname, dim )
	fname = myGetLine()[0]
	obj = read_distStrat( fname, dim )
	fname = myGetLine()[0]
	read_preflow( fname, dim, obj )

	"""
	# nota: esta parte es para hacer las pruebas de bajarle al preflujo un toque
	tot:float = 0
	for u in range(dim):
		for v in range(dim):
			obj.predem[u][v] = obj.predem[u][v]/8;
			tot += obj.predem[u][v]
	print("lo hacemos con un total de",tot)
	"""

	#G.cap = [ [2000 for _ in range(dim) ] for _ in range(dim) ] #por si quiero limitar las aristas

	if ( model == 0):
		fname = myGetLine()[0]
		scenario, rt = read_scenario( fname,dim )
		for u in range(dim):
			for v in range(dim):
				if ( rt[u][v]>0 ):
					G.update_dedge( u, v, rt = rt )

	g_disp:bool=False
	if ( model == 0 ):
		print("aplicamos el modelo operacional")
		dat = operationalAllCombination( G, obj, scenario, cantArcos, maxIter=maxIter, epsilon=epsilon,allData=allData,paral=paral )
		"""
		# para el caso de experimento 1 (social vs. logistic)
		v1 = [ (dat[i][0],dat[i][1][0]) for i in range(len(dat)) ]
		v2 = [ (dat[i][0],dat[i][1][3]) for i in range(len(dat)) ]
		v1.sort( key = lambda x: x[1] );
		v2.sort( key = lambda x: x[1] );
		is_eq=True
		for i in range(len(v1)):
			is_eq = is_eq and v1[i][0] == v2[i][0];
		print( "is_eq", is_eq )
		if ( not is_eq ):
			print( v1 ); print(v2);
		"""

		g_disp = cantArcos==1
	elif ( model == 1 ):
		print("aplicamos el modelo de vulnerabilidad")
		dat = vulnerabilityAllCombination( G, obj, cantArcos,maxIter=maxIter,epsilon=epsilon,allData=allData,paral=paral)
		g_disp = cantArcos==1
	elif ( model == 2 ):
		print("aplicamos el modelo de vulnerabilidad con escenarios pseudo-aleatorios")
		#dat= vulnerabilityRandomCombination( cantArcos, G, obj,maxIter=maxIter,epsilon=epsilon,allData=allData )
		g_disp = False
	else:
		print("Error: no se sabe que modelo aplicar")
	dat.sort( key = lambda act: -act[1][0] if type(act[1]) == tuple else -act[1] )
	if (prnt&1==1): stdoutDatOutput( dat )
	if (prnt&2==2 and g_disp ): 
		displayFromDat(createDatOp( dat,G ) if model==0 else dat,obj.dem,dim)
	if (prnt&4==4):excelDatOutput(dat)



if __name__ == "__main__":
	epsilon=1e-20
	maxIter=float("inf")
	maxIter=10000
	allData = True
	paral = True

	thePrnt=0  ######### thePrnt codigos
	thePrnt|=1 # el 2^0 = 1 para imprimir en stdout
	#thePrnt|=2 # el 2^1 = 2 para visualizar en pyvis
	#thePrnt|=4 # el 2^2 = 4 para imprimir en excel

	update_nodePosition( read_nodeTntp( "data\\graph\\SiouxFalls_node.tntp", 24) )


	
	if ( len(argv)>=2 ): thePrnt=int(argv[1]);

	theModel = 0;
	if ( len(argv) >= 3 ): theModel=int(argv[2]);

	main(epsilon=epsilon,maxIter=maxIter,allData=allData,paral=paral,model=theModel,prnt=thePrnt)
