
from render import frame,here,Image
root=here/'work'
out=here.parent
views=[
 ('acropolis_overview',-19,34,(2720,1640),None,550,(207,9,197)),
 ('acropolis_summit',-23,36,(2580,1340),None,309,(181,33,204)),
 ('monastiraki_square',177,10,(2580,1250),None,222,(205,35,113)),
 ('south_theatres',-6,43,(2600,1050),None,416,(207,12,311)),
 ('parthenon',-46,25,(2280,1190),None,129,(194,49,212)),
 ('plaka',162,32,(2200,1250),None,139,(112,13,51)),
]
def run(v):
    name,a,e,size,crop,span,ctr=v
    im=frame(root,out/(name+'.png'),a,e,size,crop,span,ctr)
    im.thumbnail((1130,680));im.save(root/(name+'.jpg'),quality=94)
if __name__=='__main__':
    import sys
    for v in views:
        if len(sys.argv)==1 or v[0] in sys.argv[1:]:run(v)
