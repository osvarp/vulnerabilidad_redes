"""
Autor: Oscar Vargas Pabon

Realiza la entrada de:
	* un archivo .tntp
	* un archivo de texto plano (en stdin)
	* un archivo de excel (con xlsxwriter)
Realiza la salida con:
	* a stdout 
	* con excel
	* A un dibujo del grafo con openPyvis
"""
from network import Graph

# para manejar distintos tipos de output
from pyvis.network import Network
import xlsxwriter #para excel
import openpyxl # para escribir en excel

from sys import stdin
import math

def convertPathString( raw_pth:list[tuple[int,int]] ) -> str :
	"""
	Convierte un escenario representado en una lista de tuplas -> [(u1,v1),...,(uk,vk)]
		a una cadena.

	Notes
	-----
		* Se asume que las ui, vi en la entrada estan indexadas en 0, y la salida esta
			indexada en 1.
	"""

	str_pth = []
	for u, v in raw_pth:
		str_pth.append( "(%d-%d)" % ( u+1, v+1 ) )
	str_pth = "".join(str_pth)
	return str_pth;

#########################################################################################################
######################################### on standard input #############################################
#########################################################################################################

## .tntp

def readFile( name:str ) -> Graph:
	"""
	para leer de https://github.com/bstabler/TransportationNetworks
	Esto lee archivos .tntp
	
	Nota: el parsing no es nada robusto
	"""
	f = open( name, "r" );
	dim =-1; links = -1;
	# read metadata
	act = f.readline().strip();
	while ( "<END OF METADATA>" not in act ):
		if ( "<NUMBER OF NODES>" in act ):
			dim = int(act.split()[3])
		elif ( "<NUMBER OF LINKS>" in act ):
			links = int(act.split()[3])
		act = f.readline().strip();
	assert( dim!=-1 and links!=-1 );

	mImpedanciaT0=[[0 for _ in range(dim)] for _ in range(dim)];
	distanceCost =[[0 for _ in range(dim)] for _ in range(dim)];
	mCapacity = [[1800 for _ in range(dim)] for _ in range(dim)]; # el 1800 solo es una medida estandar que puse


	act = f.readline().split();
	for _ in range(links):
		while ( len(act) < 10 or '~' in act[0] ): act = f.readline().split();
		initNode,termNode=list(map(int,act[:2]))
		capacity,length,freeFlowTime,b,power,speed,toll,linkType=list(map(float,act[2:10]))
		
		initNode -= 1; termNode -= 1; # porque están indexados en 1 en el .tntp

		mImpedanciaT0[initNode][termNode] = freeFlowTime
		distanceCost[initNode][termNode] = length
		mCapacity[initNode][termNode] = capacity;

		act = f.readline().split()
	G = Graph(dim)
	G.t0 = mImpedanciaT0
	G.dist = distanceCost
	G.cap = mCapacity
	return G

### stdin

def myGetLine():
	"""
	Returns
	-------
	list[str]
				una lista de caracteres correspondiente a la primera linea no vacia de 'stdin'
	"""
	res = stdin.readline().strip().split();
	while ( len( res) == 0 or res[0][0]=='#' ):
		res = stdin.readline().strip().split();
	return res;

def readMatrix( dim : int ):
	"""
	Parameters
	----------
	dim : las dimensiones de la matriz

	Returns
	-------
	list[list[float]]
					Una matriz de dimXdim leida de stdin
	"""
	mat = [ [] for _ in range(dim) ];
	for i in range(dim):
		mat[i] = list(map(float,myGetLine()));
		assert( len(mat[i]) == dim )
	return mat;

def readDisperseOD( dim:int ) -> list[list[float]] : 
	"""
	Lee segmentos de stdin de la forma:
				p
				O1 D1 Demanda1
				...
				Op Dp Demandap
	y retorna la matrizOD

	Parameters
	----------
	dim : las dimensiones de la matriz OD resultante
	"""
	paresOD = int(myGetLine()[0]);
	matrizOD = [[0 for _ in range(dim)] for _ in range(dim)]
	for _ in range(paresOD):
		O,D,Demanda = myGetLine()
		O, D, Demanda = int(O)-1, int(D)-1, float(Demanda)
		matrizOD[O][D] = Demanda;
	return matrizOD;

### stdout

def stdoutDatOutput( dat:list[tuple] ) -> None:
	"""
	Imprime a stdout los indices/valores con sus respectivos escenearios
	dat:[
		( aristas irrumpidas,  indice/valor asociado )
	]
	"""
	def printAValue(value):
		if ( value == float("inf") ):
			print( " Inf",end="" );
		elif ( math.isnan( value ) ):
			print( " NaN",end="" );
		else:
			print( " %f" %( value ),end="" );
	print("scenario _ index",end="")
	if (type(dat[0][1])==tuple): print( "_ socialCost _ transportCost _ logisticCost _ privationCost ",end="" )
	print()
	for pth, value in dat:
		print( convertPathString( pth ), end="" );
		if ( type(value) == tuple ):
			for act in value:
				printAValue( act )
		else:
			printAValue(value)
		print()
		
	print();

#########################################################################################################
########################################## on excel files ###############################################
#########################################################################################################

### input

def readExcelMat( fileName:str, dim:int, strt:tuple[int,int]=(0,0), sheetName:str=None ) -> list[list[float]] : 
	"""
	Lee del archivo .xlsx filename en el sheet(pestaña) sheetname, la matriz de preflujo entre el cuadrado:
		   (strt[0],strt[1])  - - -   (strt[0]+dim,strt[1])
		        -                              -
		        -                              -
		(strt[0],strt[1]+dim) - - - (strt[0]+dim,strt[1]+dim)
	
	strt[0] -> columna
	strt[1] -> fila
	"""
	matOD = [[0 for _ in range(dim)] for _ in range(dim)];
	workbook = openpyxl.load_workbook( fileName, data_only=True );
	worksheet = workbook.active if sheetName==None else workbook[sheetName];
	for i in range(dim):
		for j in range(dim):
			matOD[i][j] = float(worksheet[openpyxl.utils.get_column_letter(j+strt[0])+str(i+strt[1])].value );
	return matOD;

### output

def excelDatOutput( dat:list[tuple], ind:int=0 ) -> None:
	"""
	Imprime a excel los indices/valores con sus respectivos escenarios
	        A          |           B
	-------------------+----------------------
	aristas irrumpidas | indice/valor asociado
	"""
	workbook = xlsxwriter.Workbook("respuesta"+str(ind)+".xlsx")
	worksheet = workbook.add_worksheet()

	cnt=1
	for it in range(len(dat)):
		raw_pth,value=dat[it]
		str_pth = convertPathString( raw_pth );
		worksheet.write( it, 0, str_pth )
		if ( type(value) == tuple ):
			for i in range(len(value)):
				worksheet.write(it,i+1,value[i])
			cnt=6
		else:
			worksheet.write( it, 1, value );
			cnt =2
	names = ["scenario","index","social cost", "transport cost", "logistic cost", "privation cost"]
	for i in range(cnt):
		worksheet.write(len(dat),i,names[i])

	workbook.close();

def create_clean_xlsx( fileName:str, sheetName:str ) :
	"""
	Se asegura que existe un archivo .xlsx con nombre 'fileName' y que existe un sheet de este
		con nombre 'sheetName' que esta vacia
	"""
	try:
		workbook = openpyxl.load_workbook( fileName );
	except:
		workbook = openpyxl.Workbook();

	# La vacia si ya esta, esto para evitar que celdas de anteriores ejecuciones queden con datos
	if ( sheetName in workbook.sheetnames ): workbook.remove( workbook[sheetName] );
	workbook.create_sheet(sheetName) # la crea
	workbook.save( fileName ); # guarda el workbook


def writeTable( fileName:str, dat:list[list[str]], strt:tuple[int,int],sheetName:str="_",tableName:str="" ) -> None:
	"""
	Escribe la tabla 'tableName' con los datos en 'dat', en la sheet 'sheetName' y el archivo 'fileName'.
		Todo esto lo comienza desde (strt[0],strt[1]) siendo la esquina superior derecha de la tabla
	"""
	strt=(strt[0]+1,strt[1]+1); # esta indexado en 1
	workbook = openpyxl.load_workbook( fileName );
	worksheet = workbook[sheetName]
	worksheet[openpyxl.utils.get_column_letter(strt[0])+str(strt[1])] = tableName;
	for i in range(len(dat)):
		for j in range(len(dat[i])):
			worksheet[openpyxl.utils.get_column_letter( strt[0]+j )+str(strt[1]+i+1)] = dat[i][j];
		#print()
	workbook.save( fileName );


#########################################################################################################
############################################ on pyvis ###################################################
#########################################################################################################

def displayFromDat( dat:list[tuple], matrizOD:list[list[float]], dim:int, ind:int=0, filePrefix:str="outFiles\\tmpFile", openPyvis:bool=True ):
	"""
	Muestra en pyvis el grafo. Asume que cada escenario en 'dat' es unicamente de una arista.

	documentacion pyvis:
	https://readthedocs.org/projects/pyvis/downloads/pdf/latest/
	"""
	net = Network(height='600px', width='100%', directed=True)

	inDemand = [0 for _ in range(dim)]
	outDemand = [ 0 for _ in range(dim)];
	for i in range(dim):
		for j in range(dim):
			inDemand[j] += matrizOD[i][j]
			outDemand[i] += matrizOD[i][j]

	# agrego los nodos
	for act in range(dim):
		myCol:str; myVal:float;
		if ( inDemand[act]>0 ): # es destino
			myCol = "red"; myVal = inDemand[act];
		elif ( outDemand[act] > 0 ): # es origen
			myCol = "green"; myVal = outDemand[act];
		else: # no es ninguna de las anteriores
			myCol = "blue"; myVal = 0;
		net.add_node(act,shape="circle", label="" if myVal == 0 else str(myVal) , title=str(act+1), color=myCol);
	# encuentro los limites
	maxi = 0
	for edge, val in dat:
		if ( type(val) == tuple ): val = val[0];

		maxi = max( maxi, val )
	# añado las aristas
	for edge, val in dat:
		if ( edge == () ): continue; # caso allData, escenario vacio
		if ( type(val) == tuple ): val = val[0]; # caso allData

		u,v = edge[0]
		wg = val/maxi*10 if (maxi>0) else 0;
		net.add_edge( u, v, label="%.2f"%(val) if val > 0 else "", title=val, width=wg )#,value=val );
	#net.show_buttons(filter_=['physics'])
	file_name = filePrefix+str(ind)+".html";
	if ( openPyvis ):
		net.show(file_name,notebook=False);
	else:
		net.write_html( file_name,notebook=False,local=True )