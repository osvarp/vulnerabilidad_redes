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
from utils.network import Graph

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

def read_nodeTntp(fileName:str, dim:int, tope:float=1000) -> list[tuple[float]]:
	"""
	para leer de https://github.com/bstabler/TransportationNetworks
	Esto lee archivos _node.tntp que contienen la poscicion de los nodos en el plano

	Parameters
	----------
	fileName : el nombre del archivo _node.tntp
	dim : las dimensiones de la red
	tope : un numero que representa las dimensiones del cuadrado a  llenar
	
	Notes
	-----
		* El parsing no es nada robusto
		* La funcion escala los puntos para que llenen un recuadro de topeXtope
	"""
	f = open(fileName,'r')
	act = f.readline().split()
	res = [None for _ in range(dim)]
	for _ in range(dim):
		act = f.readline().split()
		node, x, y = int(act[0]), float(act[1]), float(act[2])
		res[node-1] = (x,y)
	mx,my,mnx,mny=float("-inf"),float("-inf"),float("inf"),float("inf")
	for x, y in res:
		mx = max( mx, x )
		mnx = min(mnx,x)
		my= max(my,y)
		mny=min(mny,y)
	mdif = max(abs(mx-mnx),abs(my-mny))
	ratio = tope/mdif
	res = list(map(lambda tp: (tp[0]*ratio,tp[1]*ratio),res))
	return res;
def myReadLine_ccc(f):
	act = f.readline()
	if ( act == '' ): act = None;
	else : act = act.strip().split()
	return act
def read_tripsTntp( fname:str ):
	with open(fname+"_trips.tntp","r") as f:
		ln = lambda : myReadLine_ccc(f)
		act = ln()
		while ( act != None and ( len(act)<1 or act[0] != "<NUMBER" ) ):
			act = ln()
		dim:int=int(act[3]);
		matrizOD = [[0 for _ in range(dim)] for _ in range(dim)]
		while (act != None and (len(act)<1 or act[0] != "Origin" )  ):
			act = ln()
		while ( act != None ):
			node:int=int(act[1])-1
			act = ln()
			while ( act != None and (len(act)==0 or act[0] != "Origin" )):
				refin=[]
				isNum = lambda char : ord('0')<=ord(char) and ord(char) <= ord('9')
				for cad in act:
					if ( isNum(cad[0]) ):
						if ( isNum(cad[-1]) ):
							refin.append(cad)
						else:
							refin.append(cad[:-1])
				for ind in range(0,len(refin),2):
					matrizOD[node][int(refin[ind])-1] = float(refin[ind+1])
				act = ln()
				while (act!=None and len(act) == 0):
					act = ln()
	return matrizOD

def read_flowTntp( fname:str, dim:int ):
	with open(fname+"_flow.tntp","r") as f:
		ln = lambda : myReadLine_ccc(f)
		act = ln() # la que no tiene nada
		act = ln()
		flow=[[0 for _ in range(dim)] for _ in range(dim)]
		while ( act != None ):
			flow[int(act[0])-1][int(act[1])-1] = float(act[2])
			act = ln()
	return flow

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

def stdoutDatOutput2( dat:list[tuple] ) -> None:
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

def stdoutDatOutput( dat:list[tuple] ) -> None:
	"""
	Imprime a stdout los resultados del modelo (indices, costos, escenarios). Funciona como
		una interfaz a 'printTable'
	"""
	assert(len(dat)>0)
	if ( type(dat[0][1]) == tuple ):
		ref_dat = [ (convertPathString(act[0]),act[1][0],act[1][1],act[1][2],act[1][3]) for act in dat ]
		myfun = lambda act: "%.8f"%(act) if type(act)!=str else act;
		printTable( [("Scenario",15),("Index",20),("Transport Cost",20),("Logistic Cost",20),("Privation Cost",20)],
					ref_dat, title="Resultados modelo", fun = myfun);
	else:
		myfun = lambda act: "%.8f"%(act) if type(act)==float else convertPathString(act)
		printTable([("Scenario",15),("Index",20)], dat, title="Resultados modelo",fun=myfun)

def printTable( metaData:list[tuple], data:list[tuple], numerated:bool=False, title:str="", fun=lambda c:c.__str__() ) -> None:
	"""
	Imprime una tabla ascii que muestra ciertos datos.

	Parameters
	----------
	metaData : Informacion sobre los encabezados de la tabla. Vienen en el formato (cad,len) donde 
				cad es el titulo del encabezado y len es la cantidad de caracteres que tiene la columna.
	data : los datos organizados en [f1,f2,...,fk] donde fi son los datos referentes a una fila de la
				tabla.
	numerated : toma valor 'True' si se quiere tener una columna que enumere las filas
	title : El titulo de la tabla
	fun : La funcion con la que se va a convertir a cadena los datos en 'data'
	"""
	assert(len(data) >0 )
	assert( len(metaData) == len(data[0]) ) # esta condicion se debe cumplir para todo i valido
	myPad = lambda cad,width: ' '*((width-len(cad))//2)+cad+' '*((width-len(cad)+1)//2)
	# construyo la linea separadora
	line = ['+']
	if ( numerated ):
		line.append( '-'*5 );
		if ( title != '' ):
			print(line[-1],end='-');
		line.append('+');
	for name,length in metaData:
		line.append( '-'*length );
		if ( title!='' ):
			print(line[-1],end='-')
		line.append('+');
	line = "".join(line);
	# imprimo el titulo
	if ( title ):
		print('-')
		print("|%s|" % ( myPad(title,len(line)-2) ));
	print( line );

	# imprimo los encabezados
	print('|',end='');
	if ( numerated ):
		print( "%s" %(myPad('#',5)),end='|' )
	for name,length in metaData:
		print( "%s" %(myPad(name,length)) ,end= '|' );
	print()
	print(line);
	
	# imprimo los datos
	for row in range(len(data)):
		print('|',end='');
		if ( numerated ):
			print( "%s"%(myPad(str(row+1),5)),end='|' );
		for ind in range(len(data[row])):
			pnt = fun(data[row][ind]);
			print("%s"%(myPad(pnt,metaData[ind][1])),end='|');
		print()
		print(line);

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
	names = ["scenario","index","transport cost", "logistic cost", "privation cost"]
	for it in range(len(dat)):
		raw_pth,value=dat[it]
		str_pth = convertPathString( raw_pth );
		worksheet.write( it, 0, str_pth )
		if ( type(value) == tuple ):
			for i in range(len(value)):
				worksheet.write(it,i+1,value[i] if value[i] != float("inf") else "INF")
			cnt=len(names)
		else:
			worksheet.write( it, 1, value );
			cnt =2
	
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


def writeTable( fileName:str, dat:list[list[str]], strt:tuple[int,int],sheetName:str="_",tableName:str="",indexation:bool=False ) -> None:
	"""
	Escribe la tabla 'tableName' con los datos en 'dat', en la sheet 'sheetName' y el archivo 'fileName'.
		Todo esto lo comienza desde (strt[0],strt[1]) siendo la esquina superior derecha de la tabla
	"""
	workbook = openpyxl.load_workbook( fileName );
	worksheet = workbook[sheetName]
	worksheet[openpyxl.utils.get_column_letter(strt[0])+str(strt[1])] = tableName;
	if ( indexation ):
		for i in range(len(dat)+1):
			worksheet[openpyxl.utils.get_column_letter( strt[0] )+str(strt[1]+i+1)] = "[%d]"%(i)
		for j in range(len(dat[0])+1):
			worksheet[openpyxl.utils.get_column_letter( strt[0]+j )+str(strt[1]+1)] = "[%d]"%(j)
		strt=(strt[0]+1,strt[1]+1);
	
	for i in range(len(dat)):
		for j in range(len(dat[i])):
			worksheet[openpyxl.utils.get_column_letter( strt[0]+j )+str(strt[1]+i+1)] = dat[i][j] if dat[i][j] != float("inf") else "INF";
	
		

	workbook.save( fileName );


#########################################################################################################
############################################ on pyvis ###################################################
#########################################################################################################
def displayFromMat( dataMat:list[list[float]], matrizOD:list[list[float]], G=None, filePrefix="-_-" ):
	dim = len(dataMat)
	dat = []
	for i in range(len(dataMat)):
		for j in range(len(dataMat)):
			if ( dataMat[i][j]!=0 or ( G!=None and G[i][j] != 0 ) ):
				dat.append(([(i,j)],dataMat[i][j]))
	displayFromDat( dat, matrizOD, dim, filePrefix=filePrefix)

node_position:list[tuple[float]]=[]
def update_nodePosition( nd:list[tuple[float]] ) -> None:
	global node_position
	node_position=nd;
def displayFromDat( dat:list[tuple], matrizOD:list[list[float]], dim:int, ind:int=0, filePrefix:str="outFiles\\tmpFile", openPyvis:bool=True ):
	"""
	Muestra en pyvis el grafo. Asume que cada escenario en 'dat' es unicamente de una arista.

	documentacion pyvis:
	https://readthedocs.org/projects/pyvis/downloads/pdf/latest/

	Nota: 'node_position' puede estar fallando si le metemos algo malo
	"""
	global node_position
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
			myCol = "grey"; myVal = 0;
		if ( len(node_position) == dim ):
			net.add_node(act,shape="circle", label=str(act+1) , title=str(myVal), color=myCol,x=node_position[act][0],y=node_position[act][1],physics=False );
		else:
			net.add_node(act,shape="circle", label=str(act+1) , title=str(myVal), color=myCol );
	# encuentro los limites
	maxi = 0
	for edge, val in dat:
		if ( type(val) == tuple ): val = val[0];

		maxi = max( maxi, val )
	dat.sort(key=lambda pt: pt[1] )
	used = set()
	# añado las aristas
	for edge, val in dat:
		if ( edge == () or (val<=0 and (edge[0][1],edge[0][0]) in used) ): continue; # caso allData, escenario vacio
		if ( type(val) == tuple ): val = val[0]; # caso allData
		u,v = edge[0]
		wg = val/maxi*10 if (maxi>0) else 0;
		used.add(edge[0])
		net.add_edge( u, v, color="red" if val > 0 else "black", label="%.2f"%(val) if val > 0 else "", title=val, width=wg )#,value=val );
	#net.show_buttons(filter_=['physics'])
	file_name = filePrefix+str(ind)+".html";
	net.toggle_physics( len(node_position)!=dim )
	if ( openPyvis ):
		net.show(file_name,notebook=False);
	else:
		net.write_html( file_name,notebook=False,local=True )