# run-cycle loop: camera travels with the runners, floor marks pass at the true running speed
import sys; from stick import *
w,h,spp,out=args(); i0,i1,n=int(sys.argv[5]),int(sys.argv[6]),36
for i in range(i0,i1):
    t=i/n; s=reset(w,h,spp,exp=.4); g=mat('g',Base__Color='#c4c2bb',Roughness=.55); l=mat('l',Base__Color='#8f8d86',Roughness=.6)
    q=lambda x0,x1,y0,y1,z,m:mesh('q',[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]],np.array([[0,1,2,3]]),m); q(-60,60,-60,60,0,g)
    for k in range(-14,15): y=(k-t)*STRIDE; q(-1.15,1.35,y-.02,y+.02,.001,l)
    a=make('taofik',t); b=make('reza',t+.36); a.root.location=(-.35,.62,0); b.root.location=(.55,-.62,0)
    W=N(s.world.node_tree); W.t.links.new(W('ShaderNodeBackground',Color=hexc('#d8d6d0'),Strength=.7).outputs[0],W('ShaderNodeOutputWorld').inputs[0])
    light('SUN',3.2,(1,.92,.82),d=(.75,-.35,-.8),size=.12); cam((-7.4,1.9,1.25),(.1,.38,.88),66); bloom(s,9,0,vig=.12,grain=0); go(s,out%i)
