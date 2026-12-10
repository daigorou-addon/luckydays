import sxtwl, json, sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import jpcal
from datetime import date, timedelta
RK=["大安","赤口","先勝","友引","先負","仏滅"]   # (旧暦月+旧暦日)%6
PAIRS={1:(1,6),2:(9,2),3:(0,3),4:(3,4),5:(5,6),6:(9,6),7:(0,7),8:(3,8),9:(9,6),10:(9,10),11:(11,0),12:(3,0)}
TENSHA={"spring":(4,2),"summer":(0,6),"autumn":(4,8),"winter":(0,0)}
def season(n): return "spring" if n<=3 else "summer" if n<=6 else "autumn" if n<=9 else "winter"
FUJO={1:(3,11,19,27),7:(3,11,19,27),2:(2,10,18,26),8:(2,10,18,26),3:(1,9,17,25),9:(1,9,17,25),
      4:(4,12,20,28),10:(4,12,20,28),5:(5,13,21,29),11:(5,13,21,29),6:(6,14,22,30),12:(6,14,22,30)}
SANRIN={1:11,4:11,7:11,10:11,2:2,5:2,8:2,11:2,3:6,6:6,9:6,12:6}   # 節月→三隣亡の十二支（亥/寅/午）
Y0,Y1=2000,2060
LU,SM=jpcal.build(Y0,Y1)
def info(d):
    s=sxtwl.fromSolar(d.year,d.month,d.day); lm,ld=LU(d)
    g=s.getDayGZ(); n=SM(d)   # 節月（日本時間の節入りで切り替え）
    f=0
    if g.dz in PAIRS[n]: f|=1                       # 一粒万倍日
    if (g.tg,g.dz)==TENSHA[season(n)]: f|=2        # 天赦日
    if g.dz==2: f|=4                                # 寅の日
    if (g.tg,g.dz)==(5,5): f|=8                     # 己巳の日
    if ld in FUJO[lm]: f|=16                          # 不成就日（旧暦の月日）
    if g.dz==SANRIN[n]: f|=32                         # 三隣亡（節月）
    return (lm+ld)%6,f
out=[]; table={}
for y in range(Y0,Y1+1):
    d=date(y,1,1); s=""
    while d.year==y:
        r,f=info(d); table[d]=(r,f); s+=str(r)+"%02X"%f; d+=timedelta(days=1)
    out.append(s)
open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"..","data.js"),"w").write("var LD_Y0=%d;var LD_DATA=%s;\n"%(Y0,json.dumps(out)))
# ---- 検証（実在の暦サイトの日付） ----
def days(y,m=None,bit=1,rk=None):
    return [d for d,(r,f) in table.items() if d.year==y and (m is None or d.month==m) and ((f&bit) if rk is None else r==rk)]
ok=True
def chk(name,got,exp):
    global ok; g=sorted(got); e=sorted(exp); res=g==e; ok&=res; print("OK " if res else "NG ",name, "" if res else (g,e))
D=lambda y,m,dd:date(y,m,dd)
chk("2027天赦日",days(2027,bit=2),[D(2027,2,28),D(2027,4,29),D(2027,5,15),D(2027,7,14),D(2027,9,26),D(2027,12,11)])
print("   2027 万倍日",len(days(2027)),"(期待60) 寅",len(days(2027,bit=4)),"(30) 己巳",len(days(2027,bit=8)),"(6)")
print("   2026 万倍日",len(days(2026)),"(期待64)  2025 万倍日",len(days(2025)),"(62)")
chk("2026-07万倍",days(2026,7),[D(2026,7,x) for x in(6,7,10,19,22,31)])
chk("2026-07天赦",days(2026,7,2),[D(2026,7,19)])
chk("2026-07寅",days(2026,7,4,),[D(2026,7,x) for x in(3,15,27)])
chk("2026-07大安",days(2026,7,rk=0),[D(2026,7,x) for x in(3,9,19,25,31)])
chk("2026-07己巳なし",days(2026,7,8),[])
chk("2026-08万倍",days(2026,8),[D(2026,8,x) for x in(3,13,18,25,30)])
chk("2026-08寅",days(2026,8,4),[D(2026,8,8),D(2026,8,20)])
chk("2026-08己巳",days(2026,8,8),[D(2026,8,23)])
chk("2026-08天赦なし",days(2026,8,2),[])
chk("2026-10万倍",[d for d in days(2026,10) if d.day in(1,14,23,26)],[D(2026,10,x) for x in(1,14,23,26)])
chk("2026-10天赦",days(2026,10,2),[D(2026,10,1)])
chk("2026-10寅（12日周期:7,19,31）",days(2026,10,4),[D(2026,10,7),D(2026,10,19),D(2026,10,31)])
chk("2026-12天赦",days(2026,12,2),[D(2026,12,16)])
chk("2025-01万倍",days(2025,1),[D(2025,1,x) for x in(7,10,19,22,31)])
chk("2025-02万倍",days(2025,2),[D(2025,2,x) for x in(6,13,18,25)])
chk("2025-03万倍",days(2025,3),[D(2025,3,x) for x in(2,5,10,17,22,29)])

chk("2026-11不成就",days(2026,11,16),[D(2026,11,x) for x in(4,12,20,28)])
chk("2026-07不成就",days(2026,7,16),[D(2026,7,x) for x in(5,13,19,27)])
chk("2026-10-27不成就",[d for d in days(2026,10,16) if d.day==27],[D(2026,10,27)])
chk("2026-10三隣亡(10/11,10/23,11/4)",[d for d in days(2026,bit=32) if d in(D(2026,10,11),D(2026,10,23),D(2026,11,4))],[D(2026,10,11),D(2026,10,23),D(2026,11,4)])
print("不成就 年間",[len(days(y,bit=16)) for y in(2025,2026,2027)],"(期待47〜50)  三隣亡 年間",[len(days(y,bit=32)) for y in(2025,2026,2027)])
print("ALL OK" if ok else "MISMATCH"); import os; print(os.path.getsize("data.js"),"bytes")
