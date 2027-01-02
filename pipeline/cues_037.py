import json,sys; sys.path.insert(0,'/home/claude/orbit-gossip-videos/pipeline'); import render_037 as R
w,S=R.wt,R.ST; c=lambda t,a=.30:[["shutter",t,a],["shutter",t+.13,a*.55]]
H=[["thump",.34,.5]]+c(.36)+c(.95,.22)+c(1.62,.25)+c(w(1,3),.22)+c(w(5,4)+.22)+c(w(5,4)+.46,.2)+c(w(9,10)+.05,.28)+c(w(9,12)+.1,.2)+c(w(13,4)+.25)+c(w(13,4)+.45,.25)+c(w(13,4)+.68,.3)+c(S[15]+.25,.25)
H+=[["pass",S[3]+.9,.28],["thump",w(5,0)+.15,.5],["powerdown",w(5,0)+.15,.22],["pass",w(7,4)+.25,.45],["thump",w(7,4),.35],["roar",S[9],.34],["thump",w(9,8)-.05,.45],["pass",w(11,3)-.1,.45],["thump",w(11,3),.3],["thump",w(13,0),.5],["thump",w(14,3)-.05,.3],["rise",R.SPEECH-1.0,.18]]
room=[[0,S[3]],[w(5,4)-.06,S[7]],[S[8],S[9]],[w(9,8)-.06,S[10]],[S[12],S[14]],[S[15],R.SPEECH]]
json.dump({"total":R.TOTAL,"silence":[[w(5,3)+.45,S[6]],[w(9,12)+.3,S[11]]],"hits":H,"room":room},open("cues.json","w"))
