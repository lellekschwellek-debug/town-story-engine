import sys,json;sys.path.insert(0,'/tmp/claude-0/s/706690698919/scratchpad');from plan3 import *
def w(q,k=0):
    h=[i for i in range(len(W)-len(q.split())+1) if [z.strip('".,!?:').lower() for z in W[i:i+len(q.split())]]==q.split()];return TT[h[k]][0]
SYN={'rumble','thunder','dread','air_raid','stinger','siren','sparkle'}
s=[[e[0],e[1],e[2]*(.55 if e[1] in SYN else 1),*e[3:]] for e in json.load(open(B+'sfx.json')) if e[1]!='monster_roar']
X=[(0,'monster_roar',1.0),(w('claw'),'sword_swing',.8),(w('everything freezes')+.4,'singing_bowl',.6),(w('blink'),'sword_swing',.9),(w('smashes'),'debris_explosion',1.2),(w('smashes')+.05,'big_impact',.9),
(w('finger'),'energy_impact',1.1),(w('flies'),'shockwave',.9),(w('three buildings'),'debris_explosion',1.1),(w('roars'),'monster_roar2',1.2),(w('spits'),'fire_whoosh',1.2),(w('swings'),'sword_swing',1.1),(w('catch'),'energy_impact',.8),(w('spin'),'sword_swing',.9),(w('throw'),'sword_swing',1.1),(w('sky'),'shockwave',1.0),
(w('level fifty reached'),'magic_sparkle',.8),(w('golden blade'),'magic_sparkle',.7),(w('one jump'),'sword_swing',1.0),(w('one swing'),'sword_swing',1.3),(w('boss splits')+.25,'energy_blast',1.3),(w('million'),'magic_explosion',.9),(w('slams'),'big_impact',1.3),
(w('goes wild')-.1,'crowd_cheer',.9),(w('secret staircase'),'footsteps_stairs',.6),(w('i see them'),'singing_bowl',.7),(w('stolen'),'big_impact',.9),(w('and smiles'),'evil_chuckle',.7),(w('second player'),'energy_impact',.8),(w('eliminate leo'),'big_impact',1.2),(w('eliminate leo')+.9,'energy_blast',.7)]
s+=[[round(a,3),b,g,None] for a,b,g in X];s.sort(key=lambda e:e[0]);json.dump(s,open(B+'sfx.json','w'));print(len(X),'real sounds')
