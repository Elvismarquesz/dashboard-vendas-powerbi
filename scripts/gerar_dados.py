"""Gera dados sintéticos de vendas (2024-2025) para o dashboard Power BI."""
import random, csv, json, datetime as dt, os
from collections import defaultdict
random.seed(42)
OUT = os.path.join(os.path.dirname(__file__), "..", "data")

CATS = {
 "Eletrônicos": ["Smartphone X1","Fone Bluetooth","Smart TV 50\"","Caixa de Som","Smartwatch","Tablet 10\"","Carregador Turbo","Câmera Action"],
 "Informática": ["Notebook Pro","Monitor 27\"","Teclado Mecânico","Mouse Gamer","SSD 1TB","Webcam HD","Headset USB","Roteador Wi-Fi 6"],
 "Casa": ["Air Fryer","Aspirador Robô","Cafeteira","Liquidificador","Ventilador","Panela Elétrica","Purificador","Luminária LED"],
 "Esporte": ["Tênis Corrida","Bicicleta Aro 29","Esteira","Halteres 10kg","Bola Futsal","Mochila Trilha","Garrafa Térmica","Relógio GPS"],
 "Moda": ["Jaqueta","Camiseta Premium","Calça Jeans","Mochila Urbana","Óculos de Sol","Boné","Tênis Casual","Relógio Clássico"],
}
MARG = {"Eletrônicos":.28,"Informática":.32,"Casa":.38,"Esporte":.42,"Moda":.55}
PRECO = {"Eletrônicos":(150,3200),"Informática":(120,6500),"Casa":(80,1200),"Esporte":(60,2800),"Moda":(50,600)}
REG = {"Sudeste":[("SP",.5),("MG",.25),("RJ",.2),("ES",.05)],"Sul":[("PR",.4),("SC",.3),("RS",.3)],
       "Nordeste":[("BA",.4),("PE",.35),("CE",.25)],"Centro-Oeste":[("DF",.5),("GO",.5)],"Norte":[("AM",.5),("PA",.5)]}
REG_W = {"Sudeste":.45,"Sul":.2,"Nordeste":.2,"Centro-Oeste":.1,"Norte":.05}
SEG = ["Varejo","Corporativo","Premium"]; CANAIS = ["E-commerce","Loja Física","Marketplace","App"]
VEND = ["Ana Souza","Bruno Lima","Carla Dias","Diego Rocha","Elisa Prado","Felipe Nunes","Gabi Torres","Hugo Matos"]
pick = lambda opts: random.choices([o[0] for o in opts],[o[1] for o in opts])[0]

prods=[]; pid=1
for c,ns in CATS.items():
    lo,hi=PRECO[c]
    for n in ns:
        p=round(random.uniform(lo,hi),2); prods.append(dict(id_produto=pid,produto=n,categoria=c,preco=p,custo=round(p*(1-MARG[c]*random.uniform(.85,1.15)),2))); pid+=1
nomes=["Silva","Santos","Oliveira","Pereira","Costa","Almeida","Ribeiro","Carvalho","Gomes","Martins"]
cli=[]
for i in range(1,301):
    r=random.choices(list(REG_W),list(REG_W.values()))[0]
    cli.append(dict(id_cliente=i,cliente=f"Cliente {i:03d} {random.choice(nomes)}",segmento=random.choices(SEG,[.65,.2,.15])[0],regiao=r,estado=pick(REG[r])))

def w_prod(): return random.choices(prods,[1/(p["preco"]**.35) for p in prods])[0]
rows=[]; sid=1; d=dt.date(2024,1,1)
while d<=dt.date(2025,12,31):
    base=10+(d.year-2024)*2.2
    sea={11:1.7,12:1.5,5:1.15,6:1.1,1:.85,2:.8}.get(d.month,1)
    if d.weekday()>=5: sea*=1.15
    for _ in range(max(1,int(random.gauss(base*sea,2.5)))):
        c=random.choice(cli); p=w_prod()
        q=random.choices([1,2,3,4,5],[.55,.22,.12,.07,.04])[0]
        if c["segmento"]=="Corporativo": q*=random.randint(2,6)
        desc=random.choices([0,.05,.1,.15,.2],[.5,.2,.15,.1,.05])[0]
        if d.month==11: desc=min(.3,desc+.1)
        rows.append(dict(id_venda=sid,data=d.isoformat(),id_cliente=c["id_cliente"],id_produto=p["id_produto"],quantidade=q,
            preco_unitario=p["preco"],custo_unitario=p["custo"],desconto=desc,canal=random.choices(CANAIS,[.4,.25,.25,.1])[0],vendedor=random.choice(VEND))); sid+=1
    d+=dt.timedelta(1)

def wr(name,data):
    with open(os.path.join(OUT,name),"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
wr("fato_vendas.csv",rows); wr("dim_produto.csv",prods); wr("dim_cliente.csv",cli)

# agregados p/ prévia HTML
P={p["id_produto"]:p for p in prods}; C={c["id_cliente"]:c for c in cli}
agg={}
for y in ("2024","2025"):
    agg[y]=dict(rec=0,luc=0,ped=0,mes=[0]*12,lmes=[0]*12,cat=defaultdict(float),reg=defaultdict(float),prod=defaultdict(float),canal=defaultdict(float),seg=defaultdict(float))
for r in rows:
    y=r["data"][:4]; m=int(r["data"][5:7])-1; a=agg[y]; p=P[r["id_produto"]]; c=C[r["id_cliente"]]
    rev=r["quantidade"]*r["preco_unitario"]*(1-r["desconto"]); lu=rev-r["quantidade"]*r["custo_unitario"]
    a["rec"]+=rev;a["luc"]+=lu;a["ped"]+=1;a["mes"][m]+=rev;a["lmes"][m]+=lu
    a["cat"][p["categoria"]]+=rev;a["reg"][c["regiao"]]+=rev;a["prod"][p["produto"]]+=rev;a["canal"][r["canal"]]+=rev;a["seg"][c["segmento"]]+=rev
for a in agg.values():
    a["prod"]=dict(sorted(a["prod"].items(),key=lambda x:-x[1])[:8])
    for k in ("cat","reg","canal","seg"): a[k]=dict(sorted(a[k].items(),key=lambda x:-x[1]))
json.dump(agg,open("/home/claude/agg.json","w"),ensure_ascii=False)
print(len(rows),"vendas;",{y:round(a["rec"]) for y,a in agg.items()})
