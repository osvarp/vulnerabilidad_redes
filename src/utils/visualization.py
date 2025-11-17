"""
Autor: Oscar Vargas Pabon

Realiza la entrada de:
	* un archivo .tntp
	* un archivo de texto plano (en stdin)
	* un archivo de excel (con openpyxl)
Realiza la salida con:
	* a stdout 
	* con excel
	* A un dibujo del grafo con openPyvis
"""
from sys import stdin

# para manejar distintos tipos de output
from pyvis.network import Network

import openpyxl # para excel

from utils.network import Graph, Objective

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
########################################## on .tntp files ###############################################
#########################################################################################################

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

	G = Graph( dim )

	act = f.readline().split();
	for _ in range(links):
		while ( len(act) < 10 or '~' in act[0] ): act = f.readline().split();
		initNode,termNode=list(map(int,act[:2]))
		capacity,length,freeFlowTime,b,power,speed,toll,linkType=list(map(float,act[2:10]))
		
		initNode -= 1; termNode -= 1; # porque están indexados en 1 en el .tntp
		G.add_dedge( initNode,termNode,t0=freeFlowTime,dist=length,cap=capacity )

		act = f.readline().split()
	return G

def read_nodeTntp(fileName:str, dim:int, tope:float=1000) -> list[tuple[float, float]]:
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
	res: list[tuple[float, float] | None] = [None for _ in range(dim)]
	for _ in range(dim):
		act = f.readline().split()
		node, x, y = int(act[0]), float(act[1]), float(act[2])
		res[node-1] = (x,y)
	mx,my,mnx,mny=float("-inf"),float("-inf"),float("inf"),float("inf")
	for item in res:
		if item is None:
			continue
		x, y = item
		mx = max( mx, x )
		mnx = min(mnx,x)
		my= max(my,y)
		mny=min(mny,y)
	mdif = max(abs(mx-mnx),abs(my-mny))
	ratio = tope/mdif
	res = [ (tp[0]*ratio, tp[1]*ratio) for tp in res if tp is not None ]
	return res

def myReadLine_ccc(f):
	act = f.readline()
	if ( act == '' ): act = None;
	else : act = act.strip().split()
	return act
def read_tripsTntp( fname:str ):
	with open(fname,"r") as f:
		ln = lambda : myReadLine_ccc(f)
		act = ln()
		while ( act != None and ( len(act)<1 or act[0] != "<NUMBER" ) ):
			act = ln()
		dim:int=int(act[3]);
		listOD = []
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
					listOD.append( (node, int(refin[ind])-1, float(refin[ind+1]) ) );
				act = ln()
				while (act!=None and len(act) == 0):
					act = ln()
	return listOD

def read_flowTntp( fname:str, dim:int ):
	with open(fname,"r") as f:
		ln = lambda : myReadLine_ccc(f)
		act = ln() # la que no tiene nada
		act = ln()
		flow=[[0 for _ in range(dim)] for _ in range(dim)]
		while ( act != None ):
			flow[int(act[0])-1][int(act[1])-1] = float(act[2])
			act = ln()
	return flow

#########################################################################################################
######################################### on standard input #############################################
#########################################################################################################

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

#########################################################################################################
######################################## on standard output #############################################
#########################################################################################################

def stdoutDatOutput( dat:list[tuple],title:str="Resultados modelo" ) -> None:
	"""
	Imprime a stdout los resultados del modelo (indices, costos, escenarios). Funciona como
		una interfaz a 'printTable'
	Esta mas actualizada la de abajo (creo). No recuerdo porque hay dos funciones de esto
	"""
	assert(len(dat)>0)
	if ( type(dat[0][1]) == tuple ):
		ref_dat = [ (convertPathString(act[0]),act[1][0],act[1][1],act[1][2],act[1][3]) for act in dat ]
		myfun = lambda act: "%.8f"%(act) if type(act)!=str else act;
		printTable( [("Scenario",15),("Index",20),("Transport Cost",20),("Logistic Cost",20),("Privation Cost",20)],
					ref_dat, title=title, fun = myfun);
	else:
		myfun = lambda act: "%.8f"%(act) if type(act)==float else convertPathString(act)
		printTable([("Scenario",15),("Index",20)], dat, title=title,fun=myfun)

def stdoutOutput( raw_dat:list[tuple[list[tuple],dict[str,float]]],title="Model results" ) -> None:
	"""
	Esta funcion esta hecha para imprimir a stdout segun el formato de vuln.py
	"""
	key =       ["index",        "transp",         "logi",         "priv"]
	prettyStr = ["Index","Transport Cost","Logistic Cost","Privation Cost"]

	mxScen = len("Scenario")+2;

	data = []
	for i in range(len(raw_dat)):
		raw_scen, vals = raw_dat[i];
		scen = convertPathString(raw_scen)
		mxScen = max( mxScen, len(scen) );

		act_rw = [scen]
		for j in range(len(key)):
			if ( key[j] in vals ):
				act_rw.append("%.8f"%(vals[key[j]]))
		data.append(act_rw)
	metaData = [("Scenario",mxScen)]
	for j in range(len(key)):
		if ( key[j] in raw_dat[0][1] ):
			metaData.append( (prettyStr[j],20) )
	printTable(metaData,data,title=title);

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


def writeTable( fileName:str, dat:list[list[int]], strt:tuple[int,int],sheetName:str="_",tableName:str="",indexation:bool=False ) -> None:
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

def excelDatOutput( data:list[tuple], fileName:str="excel_res.xlsx",sheetname:str="model_results" ) -> None:
	"""
	Imprime a excel los indices/valores con sus respectivos escenarios
	        A          |           B
	-------------------+----------------------
	aristas irrumpidas | indice/valor asociado
	"""
	key =       ["index",        "transp",         "logi",         "priv"]
	prettyStr = ["Index","Transport Cost","Logistic Cost","Privation Cost"]
	us = []
	for i in range(len(key)):
		if ( key[i] in data[0][1] ): us.append(i);
	mat = [["Case"]]
	for i in us:
		mat[-1].append(prettyStr[i])
	for it in range(len(data)):
		raw_pth,value=data[it]
		str_pth = convertPathString( raw_pth );
		mat.append([str_pth])	
		for i in us:
			mat[-1].append( value[key[i]] )
	create_clean_xlsx( fileName,sheetname )
	writeTable(fileName,mat,(1,1),sheetname,tableName="Model results")

#########################################################################################################
############################################ on pyvis ###################################################
#########################################################################################################

def displayPyvis( raw_data:list[tuple[list[tuple],dict[str,float]]], G:Graph, Obj:Objective, node_position:list[tuple]=[], displayElement:str='index', fileName:str="pyvisFile.html", openPyvis:bool=False ):
	"""
	Shows the costs in a 2D render using pyvis. This function assumes all scenarios are
		1 - edged ones.

	pyvis docs:
	https://readthedocs.org/projects/pyvis/downloads/pdf/latest/
	
	Parameters
	----------
	raw_data: A list with [Scenario,key -> value] where key is 'index','transp','logi' or 'priv'
	G  : a Graph
	Obj : the objectives of the graph
	node_position : [(x_1,y_1),...(x_n,y_n)] where (x_i,y_i) specifies the coordinates of
						the ith node of the graph
	displayElement: a value of {'index','transp','logi','priv'} that specifies the element
						appearing on the edges
	fileName : specifies the .html file that pyvis will create for the render.
	openPyvis: True if it's wanted to popup the pyvis render as soon as its finished.
	"""
	dim:int = len(G.adj)
	net = Network(height='600px', width='100%', directed=True) # clase de pyvis
	inDemand = [0 for _ in range(dim)]
	outDemand = [ 0 for _ in range(dim)];
	for O,D,am,_ in Obj.dem:
		inDemand[D] += am
		outDemand[O] += am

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
	data = [ (act[0],act[1][displayElement]) for act in raw_data]
	data.sort(key=lambda x: -x[1])
	maxi = data[0][1] # para normalizar el valor del peso de las aristas
	used = set()
	# añado las aristas
	for edge, val in data:
		u,v = edge[0]
		if ( edge == () or (val<=0 and ((u,v) in used or (v,u) in used) ) ): continue; # caso escenario vacio - base
		wg = val/maxi*10 if (maxi>0) else 0;
		used.add(edge[0])
		net.add_edge( u, v, color="red" if val > 0 else "black", label="%.2f"%(val) if val > 0 else "", title=val, width=wg )#,value=val );
	for u in range(dim):
		for e in G.adj[u]:
			v = G.edg[e];
			if ( (u,v) in used or (v,u) in used ): continue;
			used.add((u,v))
			net.add_edge(u,v,color="grey")
	#net.show_buttons(filter_=['physics'])
	net.toggle_physics( len(node_position)!=dim )
	if ( openPyvis ):
		net.show(fileName,notebook=False);
	else:
		net.write_html( fileName,notebook=False,local=True )
