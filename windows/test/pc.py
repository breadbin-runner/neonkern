import json,sys
GB=1<<30; d=dict(arch="AMD64",art="UEFI",stil="GPT",gross=475*GB,frei=0,min=190*GB,linux=False,bitlocker=0,schnellstart=1,dauer=300,kaputt=False,ruhe=1,pause="")
for a in sys.argv[2:]:
    k,v=a.split("="); d[k]=eval(v,{"GB":GB}) if k not in("arch","art","stil") else v
json.dump(d,open(sys.argv[1],"w"))
