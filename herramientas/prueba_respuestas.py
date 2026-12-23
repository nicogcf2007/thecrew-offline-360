"""Ejecuta las rutinas de respuestas() y habilidades(): python prueba_respuestas.py. unicorn no trae PowerPC de 64 bits, asi que se interpretan aqui"""
import struct,sys
g={};exec(open('herramientas/parches.py',encoding='utf-8').read().split('G=[int(x,16)')[0],g);W=dict(g['respuestas']());W.update(g['habilidades']());tab=open('herramientas/tabla_xp.bin','rb').read()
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
            elif op==31 and x==339:r[t]=s.lr
            elif op==31 and x==467:
                if b or a==9:s.ctr=r[t]
                else:s.lr=r[t]
            elif op==31 and x==23:r[t]=s.rd(ra+r[b]&0xFFFFFFFF,4)
            elif op==24:r[a]=r[t]|w&0xFFFF
            elif op==18:
                d=w&0x3FFFFFC;s.lr=sig if w&1 else s.lr;sig=pc+d-(0x4000000 if d&0x2000000 else 0)
            elif op==16:
                assert t in(12,4) and a in(24,26);si=(s.cr<0 if a==24 else s.cr==0)==(t==12);sig=pc+(w&0xFFFC) if si else sig
            elif op==21:
                n,mb,me=b,w>>6&31,w>>1&31;v=r[t]&0xFFFFFFFF;v=(v<<n|v>>32-n)&0xFFFFFFFF if n else v;r[a]=v&sum(1<<31-i for i in range(mb,me+1))
            elif op==30:assert b==0 and w&2==0;mb=(w>>6&31)|(w>>5&1)<<5;r[a]=r[t]&(1<<64-mb)-1
            elif op==31 and x==266:r[t]=r[a]+r[b]&M64
            elif op==31 and x==40:r[t]=r[b]-r[a]&M64
            elif op==31 and x==444:r[a]=r[t]|r[b]
            elif op==31 and x==32:u,v=r[a]&0xFFFFFFFF,r[b]&0xFFFFFFFF;s.cr=(u>v)-(u<v)
            elif op==31 and x==27:r[a]=r[t]<<(r[b]&127)&M64
            elif op==31 and x==21:r[t]=s.rd(ra+r[b]&0xFFFFFFFF,8)
            elif op==31 and x==149:s.wr(ra+r[b]&0xFFFFFFFF,8,r[t])
            else:raise Exception('%08X: %08X op %d/%d'%(pc,w,op,x))
            pc=sig
        raise Exception('no termina')
JUG,REQ,RES,APP,TAB,BITS=0x40010000,0x40020000,0x40030000,0x40040000,0x40050000,0x40060000
def nueva(nivel,xp,din,num=0,ident=0):
    c=CPU();c.wr(0x83AFE088,4,APP);c.wr(APP+0x15F8,4,TAB)
    for i,b in enumerate(tab):c.mem[TAB+i]=b
    for o,v in((0x20,nivel),(0x10,xp),(0x68,din),(0x7C,33),(0x4D0,5),(0x4C4,BITS)):c.wr(JUG+o,4,v)
    c.wr(REQ+0x30,2,num);c.wr(REQ+0x38,8,ident);return c
mal=0
def ve(n,ok):
    global mal;mal+=not ok;print('OK ' if ok else 'MAL',n)
for nivel,xp,din,num,esp in((1,0,0,0,(1,25,2000)),(1,490,10,63,(2,15,2010)),(1,0,5,64,(1,25,2005)),(50,19990,0,1279,(50,20000,2000)),(9,999,7,700,(10,24,2007))):
    c=nueva(nivel,xp,din,num);c.wr(BITS+num//64*8,8,c.rd(BITS+num//64*8,8)|1<<(num+1)%64);c.r[3],c.r[4],c.r[5]=JUG,REQ,RES;fin=c.corre(0x8263A35C)
    b=c.rd(BITS+num//64*8,8);ve('lugar %d nivel %d'%(num,nivel),fin==0x82A57EB0 and c.r[3]==JUG and c.r[4]==RES and (c.rd(RES+0x70,1),c.rd(RES+0x74,4),c.rd(RES+0x78,4))==esp and c.rd(RES+0x7C,2)==5+esp[0]-nivel and b==(1<<num%64|1<<(num+1)%64))
c=nueva(7,123,456,ident=0x2000000007865E94);c.r[3],c.r[4],c.r[11],c.r[5]=JUG,RES,REQ,2;fin=c.corre(g['RES'])
ve('habilidad',fin==0x82A59B38 and c.r[3]==JUG and c.r[4]==RES and c.r[5]==2 and c.rd(RES+0x18,8)==0x2000000007865E94 and [c.rd(RES+o,4) for o in(0x20,0x24,0x28,0x2C)]==[7,123,456,5])
for f,l in((0x82A4F398,0x480),(0x82A4F3A8,0x49C)):
    c=nueva(1,0,0,77);c.r[3],c.r[4]=JUG,REQ;fin=c.corre(f);ve('lista %X'%l,fin==0x8289DC30 and c.r[3]==JUG+l and c.r[4]==77)
c=nueva(1,0,888);c.r[3]=JUG;ve('elogios',c.corre(0x82A54C78)==0x82A54C7C and c.r[4]==888)
def habil(ids,previas,aviso=1,mision=True):
    c=nueva(1,0,0);MIS,LIS,OBJ=0x40070000,0x40071000,0x40072000;pal=sum(1<<i for i in previas);av=[]
    for i,n in enumerate(ids):
        o=OBJ+32*i;c.wr(LIS+4*i,4,o if n is not None else 0);c.wr(o,4,o+16);c.wr(o+16+0xC,4,0x90000000+(n or 0))
        c.fuera[0x90000000+(n or 0)]=lambda n=n:c.r.__setitem__(3,n)
    c.wr(MIS+0x3A0,4,LIS);c.wr(MIS+0x3A4,4,len(ids)<<14|len(ids));c.wr(JUG+0x45C,1,aviso);c.wr(0x83AFE088,4,APP);M=[pal]
    def prueba():assert c.r[3]==JUG+0x448;c.r[3]=0xAB00|M[0]>>c.r[4]&1
    def pon():assert c.r[3]==JUG+0x448;M[0]|=1<<c.r[4];c.r[3]=0;c.r[11]=c.r[10]=7
    def avisa():assert c.r[3]==APP+0x2D60 and c.r[5]==1;av.append(c.r[4]);c.r[3]=c.r[11]=9
    c.fuera.update({0x8289DCB0:prueba,0x8289DC30:pon,0x82842038:avisa})
    c.r[1]=0x40080000;c.r[3]=c.r[28]=MIS if mision else 0;c.r[29]=JUG;c.r[30]=0x1111;c.r[31]=0x2222;c.lr=0x82A56C40
    fin=c.corre(g['HAB']);bien=fin==0x82A56C40 and c.r[1]==0x40080000 and c.r[3]==c.r[28]==(MIS if mision else 0) and c.r[29]==JUG and c.r[30]==0x1111 and c.r[31]==0x2222
    return bien,M[0],av
ID=[21,1,47,49,52,55,43]
ve('habilidades de la segunda mision',habil(ID,[])==(True,sum(1<<i for i in ID),ID))
ve('habilidad repetida: no avisa otra vez',habil([52,43],[52])==(True,1<<52|1<<43,[43]))
ve('sin aviso',habil([64,65],[],0)==(True,3<<64,[]))
ve('ninguna (70), hueco vacio y lista vacia',habil([70,None,3],[])==(True,8,[3]) and habil([],[5])==(True,32,[]))
ve('sin mision',habil([1],[],1,False)==(True,0,[]))
print('fallos:',mal);sys.exit(mal>0)
