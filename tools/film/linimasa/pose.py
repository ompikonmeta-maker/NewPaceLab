"""Running poses of stick.py as KERJA/pose.json: python pose.py KERJA"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from stick import *
P=[pose(i/48) for i in range(48)]; J=list(P[0]); json.dump(dict(joints=J,pose=[[round(float(v)*1000) for j in J for v in p[j]] for p in P]),open(sys.argv[1]+'/pose.json','w'),separators=(',',':')); print(J)
