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
def displayFromDat2( dat:list[tuple], matrizOD:list[list[float]], dim:int, ind:int=0, filePrefix:str="outFiles\\tmpFile", openPyvis:bool=True ):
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