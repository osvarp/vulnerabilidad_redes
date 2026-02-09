#### some example of the usage idea 

import Graph, StratDistr, SL, Model
G = Graph.read_tntp( "archivo" )

SD = StratDistr.read()

PD = SL.create(24) # crear vacio
for _ in range(n):
	
	PD.add_pair( (1,5,100) )
# 1 -> 5 se envia 100

info = Data( G, SD, PD )
info.solve( escenario )


Model.solve( G, SD, PD, escenario )
Model.solve( G, SD, escenario )

