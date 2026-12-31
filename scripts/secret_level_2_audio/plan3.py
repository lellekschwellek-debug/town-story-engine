import json
B='/home/user/town-story-engine/bounce/clips/secret_level_2/'
tm=json.load(open(B+'timings_v1.json'));W,TT=tm['words'],tm['times'];S=[];c=[]
for i,w in enumerate(W):
    c.append(i)
    if w.strip('"”')[-1] in '.!?':S.append(c);c=[]
F=dict(panic=(1.05,.3,.85),fear=(.85,.3,.8),shock=(.95,.3,.8),dread=(.7,.35,.75),cool=(.5,.5,.7),hype=(.95,.35,.8),system=(.35,.5,.6),alarm=(.7,.45,.7),sad=(.65,.35,.7),anger=(.95,.35,.8),awe=(.7,.35,.75),nervous=(.7,.35,.75),mayor=(.7,.45,.7))
G=[(0,1,'panic'),(2,3,'panic'),(4,4,'awe'),(5,7,'alarm'),(8,9,'nervous'),(10,10,'nervous'),(11,11,'system'),(12,12,'shock'),(13,13,'panic'),(14,16,'nervous'),(17,17,'cool'),(18,19,'hype'),(20,21,'system'),(22,22,'panic'),(23,23,'cool'),(24,25,'system'),(26,26,'fear'),(27,27,'hype'),(28,30,'hype'),(31,32,'hype'),(33,34,'hype'),(35,35,'hype'),(36,36,'awe'),(37,38,'sad'),(39,39,'cool'),(40,41,'shock'),(42,43,'cool'),(44,44,'hype'),(45,45,'cool'),(46,46,'cool'),(47,48,'awe'),(49,49,'cool'),(50,50,'fear'),(51,53,'alarm'),(54,54,'nervous'),(55,56,'awe'),(57,57,'shock'),(58,59,'fear'),(60,62,'shock'),(63,64,'sad'),(65,66,'anger'),(67,67,'fear'),(68,68,'panic'),(69,69,'dread'),(70,70,'dread'),(71,72,'fear'),(73,73,'fear'),(74,75,'mayor'),(76,77,'panic'),(78,79,'panic'),(80,80,'shock'),(81,81,'fear'),(82,83,'dread'),(84,84,'hype')]
assert [n for a,b,_ in G for n in range(a,b+1)]==list(range(len(S)))
P={2:"But I can't run!",3:"The monster's giant claw is already falling straight toward me!",13:"Its claw smashes into the empty street!",22:"It roars and spits a wall of fire!",57:"Every single one... has a name on it!",60:"And then... I find mine.",63:"My core was never broken...",64:"It was stolen!",66:"Someone makes us weak!",67:"Then I hear footsteps...",70:"I hold my breath...",68:"It's the mayor! The only level one hundred in town!",77:"My system starts screaming!",79:"Second player detected!",80:"And right in front of the mayor, a golden window opens!",19:"It flies through three buildings!",44:"The crowd goes wild!",34:"One swing!",33:"One jump!"}
def text(g):
    r=[]
    for n in range(g[0],g[1]+1):r.append(P.get(n) or ' '.join(W[i] for i in S[n]).replace('"','').replace('S-rank','S rank').replace('Part 3.','part three!'))
    return ' '.join(r)
