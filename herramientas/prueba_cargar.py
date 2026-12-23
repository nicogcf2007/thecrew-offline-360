"""Ejecuta tipo_kit() con el interprete de prueba_compra.py: python prueba_cargar.py"""
import sys,re
src=open('herramientas/prueba_compra.py',encoding='utf-8').read().split('MAN,OBJ,')[0].rsplit('assert all',1)[0]
sys.argv=['x'];exec(src);import runpy
W.clear();W.update({k:v for k,v in g['tipo_kit']() if k!=0x82C2E208});TIPO=g['TIPO'];gancho=dict(g['tipo_kit']())[0x82C2E208]
assert all(T.get(a)==v for a,v in {**W,0x82C2E208:gancho}.items()),'el TOML instalado no lleva esta rutina'
assert 0x82C2E208+((gancho&0x3FFFFFC)-(0x4000000 if gancho&0x2000000 else 0))==TIPO
TT=[(a,b) for a,b in re.findall(r'address = (0x\w+)\s+value = (0x\w+)',open('xenia/patches/555308CB - The Crew.patch.toml').read())]
JUG,LIS,APP,SVC,ESP=[0x40000000+0x10000*i for i in range(1,6)];mal=0
def carga(garaje,servicio=1):
    """garaje: lista de coches, cada uno lista de (id, tipo ya puesto)"""
    c=CPU();c.wr(0x83AFE088,4,APP);c.wr(APP+0x170C,4,SVC if servicio else 0);c.wr(JUG+0xA0,4,LIS);c.wr(JUG+0xA4,4,len(garaje)<<14|9);D={}
    for i,q in enumerate(garaje):
        o=LIS+0x100+0x20*i;k=0x40080000+0x4000*i;c.wr(LIS+4*i,4,o);c.wr(o+0x10,4,k);c.wr(o+0x14,4,len(q)<<14|3)
        for n,(d,t) in enumerate(q):c.wr(k+0x1C8*n+0x140,8,d);c.wr(k+0x1C8*n+0x148,4,t);D[i,n]=k+0x1C8*n+0x148
    def consulta():
        assert c.r[3]==SVC;d=c.rd(c.r[4],8)
        for r in(0,4,5,6,7,8,9,10,11,12):c.r[r]=0xDEAD
        c.r[3]=ESP+0x200*d if d<9 else 0
    for d in range(9):c.wr(ESP+0x200*d+0x144,4,0xA0+d)
    c.fuera={0x827D2768:consulta};c.r[1]=0x40700000;G={r:0x1000+r for r in range(14,32)};G[29]=JUG
    for r,v in G.items():c.r[r]=v
    c.lr=0x82C2E20C;f=c.corre(TIPO);assert f==0x82C2E20C and c.r[1]==0x40700000 and c.r[3]==0x40700070 and all(c.r[r]==v for r,v in G.items())
    return [[c.rd(D[i,n],4) for n in range(len(q))] for i,q in enumerate(garaje)]
def ve(n,ok):
    global mal;mal+=not ok;print('OK ' if ok else 'MAL',n)
ve('un coche con dos kits',carga([[(1,0),(2,0)]])==[[0xA1,0xA2]])
ve('varios coches, uno sin kits',carga([[(1,0)],[],[(3,0),(4,0),(5,0)]])==[[0xA1],[],[0xA3,0xA4,0xA5]])
ve('no toca los que ya tienen tipo',carga([[(1,7),(2,0)]])==[[7,0xA2]])
ve('kit desconocido se queda a cero',carga([[(99,0),(2,0)]])==[[0,0xA2]])
ve('sin coches',carga([])==[])
ve('sin servicio no falla',carga([[(1,0)]],0)==[[0]])
print('fallos:',mal);sys.exit(mal>0)
