import os
import sys, rk, formats
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
g={"rounds":[{"code":"MA","options":["TN","MA","DZ","LY"],"level":"EASY"},
 {"code":"NG","options":["NG","NE","GH","KE"],"level":"EASY"},
 {"code":"SA","options":["AE","QA","SA","OM"],"level":"MEDIUM"},
 {"code":"SN","options":["ML","GN","CM","SN"],"level":"MEDIUM"},
 {"code":"QA","options":["BH","QA","KW","OM"],"level":"HARD"},
 {"code":"KM","options":["MU","SC","KM","MG"],"level":"EXPERT"},
 {"code":"ST","options":["CV","GW","GQ","ST"],"level":"IMPOSSIBLE"}]}
o={"rounds":[{"code":"DZ","n":4,"mode":"swap","fake":2,"level":"EASY"},
 {"code":"JO","n":6,"mode":"mirror","fake":4,"level":"MEDIUM"},
 {"code":"MZ","n":6,"mode":"mirror","fake":1,"level":"MEDIUM"},
 {"code":"EG","n":9,"mode":"shade","fake":7,"level":"HARD"},
 {"code":"MA","n":9,"mode":"shade","fake":3,"level":"EXPERT"}]}
which=sys.argv[1]; stills=sys.argv[2:] 
f,spec={"gf":(formats.guess_flag,g),"of":(formats.odd_flag,o)}[which]
d,T,s=f(spec); print("duree",round(T,1))
print(rk.rendu(d,T,s,fos.path.join(OUT, f"proto_{which}.mp4"),stills=[float(x) for x in stills] if stills else None))
