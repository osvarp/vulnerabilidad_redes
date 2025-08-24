#from src.utils.network import *
import os

def change( inname:str, outname:str ):
	"""
	para leer de https://github.com/bstabler/TransportationNetworks
	Esto lee archivos .tntp
	
	Nota: el parsing no es nada robusto
	"""
	f = open( inname, "r" );
	dim =-1; links = -1;
	# read metadata
	act = f.readline().strip();
	while ( "<END OF METADATA>" not in act ):
		if ( "<NUMBER OF NODES>" in act ):
			dim = int(act.split()[3])
		elif ( "<NUMBER OF LINKS>" in act ):
			links = int(act.split()[3])
		#print(act);
		if(act==""):break;
		act = f.readline().strip();
	assert( dim!=-1 and links!=-1 );
	with open(outname,"w") as out:
		mess1="""<NUMBER OF ZONES> 24											
<NUMBER OF NODES> 24											
<FIRST THRU NODE> 1											
<NUMBER OF LINKS> 76	
<ORIGINAL HEADER>~ 	Init node 	Term node 	Capacity 	Length 	Free Flow Time 	B	Power	Speed limit 	Toll 	Type	;
<END OF METADATA>											



~ 2000 vehiculosPorHoraCarril - capacidad
~ 1 carril por sentido ( 2000 capacidad )

~	init_node	term_node	capacity	length	free_flow_time	b	power	speed	toll	link_type	;
			"""
		mess2="""<NUMBER OF ZONES> 1
<NUMBER OF NODES> 9
<FIRST THRU NODE> 1						
<NUMBER OF LINKS> 28
<ORIGINAL HEADER>
<END OF METADATA>
~ 	Init node 	Term node 	Capacity 	Length 	Free Flow Time 	B	Power	Speed limit 	Toll 	Type;"""
		print(mess1,file=out)

		act = f.readline().split();
		for _ in range(links):
			while ( len(act) < 10 or '~' in act[0] ): act = f.readline().split();
			initNode,termNode=list(map(int,act[:2]))
			capacity,length,freeFlowTime,b,power,speed,toll,linkType=list(map(float,act[2:10]))
			#freeFlowTime /= 100;
			#print("%2d %2d"%(initNode,termNode),"->","%.8f"%(freeFlowTime*0.15/(capacity**4)))			
			#capacity/=100;
			length = freeFlowTime*60# asumo 60 (km/h) * (h) = km
			print("%2d %2d %f %f %f %f %f %f %f %f ;"%(
				initNode,termNode,capacity,length,freeFlowTime,b,power,speed,toll,linkType
				),file=out)
			
			
			#print(initNode,termNode)
			act = f.readline().split()
change(os.path.join("data", "graph", "SiouxFalls_net.tntp"), os.path.join("data", "graph", "corr_siouxFalls_net.tntp"))
#change(os.path.join("data", "graph", "grid_3x3_net.tntp"), os.path.join("data", "graph", "grid_3x3_net.tntp"))
