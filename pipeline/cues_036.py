import json,sys; sys.path.insert(0,'/home/claude/orbit-gossip-videos/pipeline'); import render_036 as R
w,S=R.wt,R.ST; d=S[5]-S[4]; P=lambda n:S[4]+(n-.72)/2.62*d
H=[["thump",.40,.55],["gulp",w(0,8),.5],["thump",w(0,8),.45]]+[["blip",w(2,5)+.17*j,.10] for j in range(3)]+[["gulp",S[3]+.36+.33*j,.5] for j in range(3)]
H+=[["pass",P(n),.35] for n in (1,2,3)]+[["thump",P(n),.35] for n in (1,2,3)]+[["pass",S[6]+(1-.34)*(S[7]-S[6]),.3],["powerdown",w(7,5)-.05,.5],["crickets",w(9,1)+.42,.13],["thump",w(10,1),.4],["thump",w(13,3),.35],["rise",R.SPEECH-1.15,.3],["thump",R.SPEECH-.02,.5]]
json.dump({"total":R.TOTAL,"silence":[[w(7,5),w(10,1)]],"hits":H},open("cues.json","w"))
