"""Ejecuta compra() (compra normal, primer coche y kit del taller) y el desvio de 834756C0: python prueba_compra.py. unicorn no trae PowerPC de 64 bits, asi que se interpretan aqui"""
import struct,sys,re
T={int(a,16):int(b,16) for a,b in re.findall(r'address = (0x\w+)\s+value = (0x\w+)',open('xenia/patches/555308CB - The Crew.patch.toml').read())}
DESVIO=[T[0x834756C0+4*i] for i in range(10)]
g={};exec(open('herramientas/parches.py',encoding='utf-8').read().split('G=[int(x,16)')[0],g);W=dict(g['compra']());COM=g['COM'];W.update({0x834756C0+4*i:v for i,v in enumerate(DESVIO)});tab=open('herramientas/tabla_xp.bin','rb').read()
M64=2**64-1
class CPU:
    def __init__(s):s.r=[0]*32;s.mem={};s.cr=None;s.lr=s.ctr=0;s.fuera={}
    def rd(s,a,n):return int.from_bytes(bytes(s.mem.get(a+i,0) for i in range(n)),'big')
    def wr(s,a,n,v):
        for i,b in enumerate((v&(1<<8*n)-1).to_bytes(n,'big')):s.mem[a+i]=b
    def corre(s,pc):
        """devuelve la direccion fuera del parche a la que salta"""
        for _ in range(2000):
            if pc in s.fuera:s.fuera[pc]();pc=s.lr;continue       # funcion del juego simulada
            if pc not in W:return pc
            w=W[pc];op=w>>26;t,a,b=w>>21&31,w>>16&31,w>>11&31;im=(w&0xFFFF)-(w&0x8000)*2;ra=s.r[a] if a else 0;ea=ra+im&0xFFFFFFFF;r=s.r;x=w>>1&1023;sig=pc+4
            if op==14:r[t]=ra+im&M64
            elif op==15:r[t]=ra+(im<<16)&M64
            elif op in(32,40,34):r[t]=s.rd(ea,{32:4,40:2,34:1}[op])
            elif op in(36,44,38):s.wr(ea,{36:4,44:2,38:1}[op],r[t])
            elif op==58:r[t]=s.rd(ra+(im&~3)&0xFFFFFFFF,8)
            elif op==62:s.wr(ra+(im&~3)&0xFFFFFFFF,8,r[t])
            elif op==37:s.wr(ea,4,r[t]);r[a]=ea
            elif op==10:u=r[a]&0xFFFFFFFF;s.cr=(u>w&0xFFFF)-(u<w&0xFFFF)
            elif w==0x4E800421:s.lr=sig;sig=s.ctr
            elif w==0x4E800020 or w==0x4D9A0020:sig=s.lr if w==0x4E800020 or s.cr==0 else sig
            elif w==0x4C9A0020:sig=sig if s.cr==0 else s.lr
            elif op==31 and x==339:r[t]=s.lr
            elif op==31 and x==467:
                if b or a==9:s.ctr=r[t]
                else:s.lr=r[t]
            elif op==31 and x==23:r[t]=s.rd(ra+r[b]&0xFFFFFFFF,4)
            elif op==24:r[a]=r[t]|w&0xFFFF
            elif op==18:
                d=w&0x3FFFFFC;s.lr=sig if w&1 else s.lr;sig=pc+d-(0x4000000 if d&0x2000000 else 0)
            elif op==16:
                assert t in(12,4) and a in(24,26);si=(s.cr<0 if a==24 else s.cr==0)==(t==12);sig=pc+(w&0xFFFC)-(w&0x8000)*2 if si else sig
            elif op==21:
                n,mb,me=b,w>>6&31,w>>1&31;v=r[t]&0xFFFFFFFF;v=(v<<n|v>>32-n)&0xFFFFFFFF if n else v;r[a]=v&sum(1<<31-i for i in range(mb,me+1))
            elif op==30:assert b==0 and w&2==0;mb=(w>>6&31)|(w>>5&1)<<5;r[a]=r[t]&(1<<64-mb)-1
            elif op==31 and x==266:r[t]=r[a]+r[b]&M64
            elif op==31 and x==40:r[t]=r[b]-r[a]&M64
            elif op==31 and x==444:r[a]=r[t]|r[b]
            elif op==31 and x==32:k=M64 if w>>21&1 else 0xFFFFFFFF;u,v=r[a]&k,r[b]&k;s.cr=(u>v)-(u<v)
            elif op==31 and x==27:r[a]=r[t]<<(r[b]&127)&M64
            elif op==31 and x==21:r[t]=s.rd(ra+r[b]&0xFFFFFFFF,8)
            elif op==31 and x==149:s.wr(ra+r[b]&0xFFFFFFFF,8,r[t])
            else:raise Exception('%08X: %08X op %d/%d'%(pc,w,op,x))
            pc=sig
        raise Exception('no termina')
assert all(T.get(a)==v for a,v in W.items()),'el TOML instalado no lleva esta rutina'
SVC=0x40200000;MAN=SVC+0x8290;_,OBJ,REQ,RES,APP,JUG,DEA,FIC,GES=[0x40000000+0x10000*i for i in range(1,10)]
mal=0
def ve(n,ok):
    global mal;mal+=not ok;print('OK ' if ok else 'MAL',n)
def compra(crc=0xB11F578E,moneda=1,dinero=55050,cred=100000,precio=48000,ccp=9000,modelo=0x2000000000ABCDEF,rebaja=0,falla=0,pos=2,n=5,mision=0):
    c=CPU();c.wr(0x83AFE088,4,APP);c.wr(APP+0x1554,4,DEA);c.wr(APP+0x1514,4,GES);c.wr(GES+0x474,4,JUG);c.wr(APP+0x1510,4,SVC)
    c.wr(DEA+0x200,4,FIC);c.wr(DEA+0x204,4,n<<14|n)
    for i in range(n):c.wr(FIC+i*0xD8+8,8,modelo if i==pos else 0x3000000000ABCDEF+i);c.wr(FIC+i*0xD8+0x30,8,0x77);c.wr(FIC+i*0xD8+0xBC,4,ccp if i==pos else 1);c.wr(FIC+i*0xD8+0xC1,1,rebaja if i==pos else 0)
    for o,v in((0x68,dinero),(0x7C,cred),(0x84,7)):c.wr(JUG+o,4,v)
    c.wr(MAN+0x10,4,crc);c.wr(OBJ+0x88,4,REQ);c.wr(OBJ+0x8C,4,RES);c.wr(REQ+(0x68 if mision else 0x40),8,modelo);c.wr(REQ+0x38,1,moneda);c.wr(RES+0x30,4,dinero);c.wr(RES+0xE0,8,M64);ev=[]
    inv=MAN+0x910
    for k,(o,f) in enumerate(((RES,0x90000000),(inv+0x10,0x90000100),(inv+0x344,0x90000200))):
        c.wr(o,4,0x400F0000+0x100*k);c.wr(0x400F0000+0x100*k+0x18,4,f)
    def vres():
        assert c.r[3]==RES
        for o,v in((8,1),(0xC,0),(0x10,0),(0x14,0)):c.wr(RES+o,4,v)
        ev.append('res');c.r[0]=c.r[4]=c.r[5]=c.r[11]=c.r[12]=0xDEAD
    def vcar():assert c.r[3]==inv+0x10;ev.append('coches')
    def vmas():assert c.r[3]==inv+0x344;ev.append('mascaras')
    def mas():assert c.r[3]==inv+0x344;ev.append('m');c.r[3]=c.r[11]=c.r[10]=0xBAD
    def orig():
        assert (c.r[4],c.r[5],c.r[6],c.r[8],c.r[9])==(modelo,REQ+(0x78 if mision else 0x48),inv,RES+(0xC8 if mision else 0x18),0) and c.r[1]<c.r[7]<c.r[1]+0xA0;ev.append('compra');c.r[3]=falla;falla or c.wr(c.r[8]+0x18,8,0x51)
        for k in(0,4,5,6,7,8,9,10,11,12):c.r[k]=0xDEAD
    def prec():
        assert c.r[3]==FIC+pos*0xD8;c.r[3]=precio
        for k in(0,4,5,6,7,8,9,10,11,12):c.r[k]=0xDEAD
    def reb():
        for k in(4,5):c.wr(c.r[k],4,c.rd(c.r[k],4)*8//10)
        ev.append('rebaja')
    c.fuera={0x90000000:vres,0x90000100:vcar,0x90000200:vmas,0x823C05D8:mas,0x834717F8:orig,0x827EF780:prec,0x823D5308:reb}
    c.r[1]=0x40100000;guard={k:0x1000+k for k in range(14,32)}
    for k,v in guard.items():c.r[k]=v
    if mision:
        c.r[29],c.r[30],c.r[31]=REQ,JUG,RES;guard.update({29:REQ,30:JUG,31:RES});fin=c.corre(0x82A5A6B4)
        assert fin==0x82A5A6B8 and c.r[3]==JUG and c.r[1]==0x40100000 and all(c.r[k]==v for k,v in guard.items()),'%08X'%fin
        return c.rd(RES+0x30,4),c.rd(RES+0xE0,8),ev
    c.r[3],c.r[4]=MAN,OBJ;c.lr=0x834707E4;fin=c.corre(0x834756C0)
    assert fin==0x834707E4 and c.r[1]==0x40100000 and all(c.r[k]==v for k,v in guard.items()),('%08X'%fin,'%08X'%c.r[1],['r%d=%X'%(k,c.r[k]) for k,v in guard.items() if c.r[k]!=v],ev[-1:])
    return c.r[3],c.rd(RES+8,4),c.rd(RES+0xC,4),c.rd(RES+0x10,4),c.rd(RES+0x14,4),ev
BIEN=['res','coches','mascaras']+['m']*0x78+['compra']
ve('con dolares',compra()==(1,0,7050,100000,7,BIEN))
ve('con creditos',compra(moneda=2)==(1,0,55050,91000,7,BIEN))
ve('con rebaja',compra(rebaja=1)==(1,0,55050-38400,100000,7,['res','rebaja']+BIEN[1:]))
ve('dinero justo',compra(dinero=48000)==(1,0,0,100000,7,BIEN))
ve('sin dinero: error y no cobra',compra(dinero=47999)[1:4]==(1,0,0))
ve('sin creditos',compra(moneda=2,cred=8999)[1:4]==(1,0,0))
ve('con fichas: rechazada',compra(moneda=4)[1:4]==(1,0,0))
ve('la logica original falla',compra(falla=1)[1:4]==(1,0,0))
ve('modelo que no esta en la tienda',compra(pos=9)[1:4]==(1,0,0) and compra(n=0,pos=9)[1:4]==(1,0,0))
ve('primera y ultima ficha',compra(pos=0)[1]==0 and compra(pos=4)[1]==0)
r=compra(crc=0x0D0AE2E9);ve('otra peticion: igual que antes',r[0]==1 and r[1]==0x01000000 and r[5]==[])
r=compra(crc=0x5EAA0000);ve('crear jugador: igual que antes',r[0]==1 and r[1]==0x01000000 and r[5]==[])
F=BIEN[1:];M=lambda **k:compra(mision=1,precio=22500,**k)
ve('primer coche: lo entrega y lo cobra',M()==(32550,0x51,F))
ve('primer coche con rebaja',M(rebaja=1)==(55050-18000,0x51,F+['rebaja']))
ve('mision sin coche: no toca nada',M(modelo=M64)==(55050,M64,[]) and M(modelo=0)==(55050,M64,[]))
ve('primer coche: si falla no cobra',M(falla=1)==(55050,M64,F))
ve('primer coche sin ficha: lo entrega gratis',M(pos=9)==(55050,0x51,F))
ve('primer coche: el dinero no baja de 0',M(dinero=100)==(0,0x51,F))
def kit(moneda=1,oferta=0,dinero=32550,cred=100,fich=7,precio=(9000,60,3),falla=0,coches=1,kits=1,ventana=1,lleno=0):
    c=CPU();UI,CAR,D,E,N1,N2=[0x40300000+0x4000*i for i in range(6)];c.wr(0x83AFE088,4,APP);c.wr(APP+0x1514,4,GES);c.wr(GES+0x474,4,JUG);c.wr(APP+0x1510,4,SVC);MK=SVC+0x8000;inv=MK+0x8E8;ev=[]
    for o,v in((0x68,dinero),(0x7C,cred),(0x84,fich)):c.wr(JUG+o,4,v)
    c.wr(MK+0x10,4,0xF70D87D3);c.wr(OBJ+0x88,4,REQ);c.wr(OBJ+0x8C,4,RES);c.wr(REQ+0x30,1,moneda);c.wr(REQ+0x3C,4,coches);c.wr(REQ+0x48,4,CAR);c.wr(CAR+0x20,4,kits);c.wr(CAR+0x2C,4,D);c.wr(D+0x10,8,0x2000000001234567)
    c.wr(SVC+0x7EB0,4,N1);c.wr(N1+0x14,4,0x8263BDC8);c.wr(N1+4,4,N2 if ventana else 0);c.wr(N2+0x14,4,0x82BCBE28);c.wr(N2+0x10,4,UI);c.wr(UI+0x2472,1,oferta)
    for o,v in zip((0x2A50,0x2A54,0x2A58),precio):c.wr(UI+o,4,v)
    for k,(o,f) in enumerate(((RES,0x90000000),(inv+0x10,0x90000100),(inv+0x344,0x90000200))):
        c.wr(o,4,0x400F0000+0x100*k);c.wr(0x400F0000+0x100*k+0x18,4,f)
    def sucio():
        for k in(0,4,5,6,7,8,9,10,11,12):c.r[k]=0xDEAD
    def vres():
        assert c.r[3]==RES
        for o,v in((8,1),(0xC,0),(0x10,0),(0x14,0)):c.wr(RES+o,4,v)
        ev.append('res');sucio()
    def v2(q,n):
        def f():assert c.r[3]==q;ev.append(n);sucio()
        return f
    def mas():assert c.r[3]==inv+0x344;ev.append('m');sucio()
    def nuevo():assert c.r[3]==RES+0x18;ev.append('nuevo');sucio();c.r[3]=0 if lleno else E
    def orig():
        assert (c.r[3],c.r[4],c.r[5],c.r[6],c.r[8],c.r[9])==(inv,0x2000000001234567,D+0x18,inv,E,0) and c.r[1]<c.r[7]<c.r[1]+0xA0;ev.append('compra');sucio();c.r[3]=falla
    c.fuera={0x90000000:vres,0x90000100:v2(inv+0x10,'coches'),0x90000200:v2(inv+0x344,'mascaras'),0x823C05D8:mas,0x834717F8:orig,0x823CD060:nuevo}
    c.r[1]=0x40100000;guard={k:0x1000+k for k in range(14,32)}
    for k,v in guard.items():c.r[k]=v
    c.r[3],c.r[4]=MK,OBJ;c.lr=0x834707E4;fin=c.corre(0x834756C0)
    assert fin==0x834707E4 and c.r[1]==0x40100000 and c.r[3]==1 and all(c.r[k]==v for k,v in guard.items())
    return tuple(c.rd(RES+o,4) for o in(8,0xC,0x10,0x14)),ev
K=['res','nuevo','coches','mascaras']+['m']*0x78+['compra'];NO=((1,0,0,0),['res'])
ve('kit pagado por Zoe: gratis',kit(oferta=1)==((0,32550,100,7),K))
ve('kit con dolares',kit()==((0,23550,100,7),K))
ve('kit con creditos',kit(moneda=2)==((0,32550,40,7),K))
ve('kit con fichas',kit(moneda=4)==((0,32550,100,4),K))
ve('kit sin saldo',kit(dinero=8999)==NO and kit(moneda=2,cred=59)==NO and kit(moneda=4,fich=2)==NO and kit(dinero=9000)[0]==(0,0,100,7))
ve('kit: peticion vacia, sin ventana u otra moneda',kit(coches=0)==NO and kit(kits=0)==NO and kit(ventana=0)==NO and kit(moneda=3)==NO)
ve('kit: si falla no cobra y deja la respuesta vacia',kit(falla=1)==((1,0,0,0),K+['res']) and kit(lleno=1)==((1,0,0,0),['res','nuevo']))
print('fallos:',mal);sys.exit(mal>0)
