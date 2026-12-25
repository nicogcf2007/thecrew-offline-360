"""Ejecuta la rutina de recompensas en un emulador de CPU con la tabla real: python prueba_recompensas.py"""
import sys,struct,os
from unicorn import *;from unicorn.ppc_const import *
sys.argv=['x','H'];g={};exec(open('herramientas/parches.py',encoding='utf-8').read().split('G=[int(x,16)')[0],g);W=g['recompensas']()
T='herramientas/tabla_xp.bin'
if not os.path.exists(T):
    sys.path.insert(0,'herramientas');from sonda import M
    m=M();d=m.r(m.u(m.u(0x83AFE088)+0x15F8),0x720);assert d and struct.unpack_from('>I',d,0x128)[0]==50;open(T,'wb').write(d)
sys.path.insert(0,'herramientas');import ppc;JUEGO=lambda a,n:bytes(ppc.d[a-0x82000000:][:n])
UMBRAL=(1000,9500,16000,24000)   # puntos para bronce, plata, oro y platino
tab=open(T,'rb').read();I=lambda v:struct.pack('>I',v&0xFFFFFFFF)
def corre(nivel,xp,din,cc,medalla,da,maxn,regalo=0,regcc=0,mision=True,tipo=True):
    u=Uc(UC_ARCH_PPC,UC_MODE_PPC32|UC_MODE_BIG_ENDIAN)
    for a,n in((0x82624000,0x1000),(0x83AFE000,0x1000),(0x10000,0x10000),(0x82667000,0x1000),(0x829C8000,0x1000),(0x8292D000,0x3000),(0x8295C000,0x1000),(0x83B1F000,0x2000)):u.mem_map(a,n)
    for a,v in W[1:]:u.mem_write(a,I(v))
    APP,TAB,MIS,JUG,RES=0x10000,0x12000,0x13000,0x14000,0x15000
    FIC=0x16000;u.mem_write(FIC+0x84,I(1 if tipo else 4)+I(0))   # de historia o sin medallas
    u.mem_write(0x8295CB60,JUEGO(0x8295CB60,0x70));u.mem_write(0x83B1F590+36,I(4));u.mem_write(0x83B1FC50,I(1))   # sus tablas las llena el juego al arrancar
    u.mem_write(0x82667118,I(0x3C600001)+I(0x60636000)+I(0x4E800020))           # ficha de la mision
    u.mem_write(0x8292D5E8,I(0x38600001)+I(0x4E800020))                         # se puede sacar platino
    u.mem_write(0x829C8170,JUEGO(0x829C8170,0x1C));u.mem_write(0x8292F228,JUEGO(0x8292F228,204).replace(I(0xFBE1FFF0),I(0x93E1FFF0)).replace(I(0xEBE1FFF0),I(0x83E1FFF0)))  # sin std/ld: el emulador va a 32 bits
    for i,v in enumerate(UMBRAL[::-1]):u.mem_write(MIS+0x364+4*i,I(v))   # +0x364 platino... +0x370 bronce
    u.mem_write(0x83AFE088,I(APP));u.mem_write(APP+0x15F8,I(TAB));u.mem_write(TAB,tab)
    u.mem_write(MIS+0x320,I(maxn));u.mem_write(MIS+0x32C,bytes([da]));u.mem_write(MIS+0x394,I(regalo));u.mem_write(MIS+0x398,I(regcc))
    for o,v in((0x20,nivel),(0x10,xp),(0x68,din),(0x7C,cc),(0x4D0,7)):u.mem_write(JUG+o,I(v))
    u.reg_write(UC_PPC_REG_MSR,1<<13)
    for r,v in((UC_PPC_REG_3,MIS if mision else 0),(UC_PPC_REG_26,RES+0x10),(UC_PPC_REG_27,medalla),(UC_PPC_REG_29,JUG),(UC_PPC_REG_1,0x1F000),(UC_PPC_REG_LR,0x82624FF0)):u.reg_write(r,v)
    u.emu_start(g['MED'],g['HAB'],count=5000);assert u.reg_read(UC_PPC_REG_PC)==g['HAB'] and u.reg_read(UC_PPC_REG_1)==0x1F000 and u.reg_read(UC_PPC_REG_LR)==0x82624FF0 and u.reg_read(UC_PPC_REG_27)==medalla;assert u.reg_read(UC_PPC_REG_28)==(MIS if mision else 0) and u.reg_read(UC_PPC_REG_3)==(MIS if mision else 0)
    return struct.unpack('>5I',u.mem_read(RES+0x28,20))
F=lambda o:struct.unpack_from('>f',tab,o)[0];N=lambda n:struct.unpack_from('>I',tab,0x128+4*n)[0]
def espera(nivel,xp,din,cc,medalla,da,maxn,regalo=0,regcc=0,mision=True,tipo=True):
    medalla=max(0,sum(medalla>=x for x in UMBRAL)-1) if tipo else 0
    p=7
    if mision:
        din+=regalo;cc+=regcc
        if da:
            l=min(nivel,maxn) if maxn else nivel;k=(1,1.05,1.1,1.15)[medalla&3]
            xp+=int(F(0x1F8+4*l)*150*k+1e-4);din+=int(F(0x2C0+4*l)*150*k+1e-4)
            while xp>=N(nivel):
                if nivel>=50:xp=N(50);break
                xp-=N(nivel);nivel+=1;p+=1
    return(nivel,xp,din,cc,p)
# nivel, experiencia, dinero, creditos, puntos, da experiencia, nivel maximo, regalos, con mision, con medallas
C=[(1,0,0,0,999,1,1),(1,0,0,0,1000,1,1),(1,0,0,0,2765,1,10),(1,0,0,0,9499,1,10),(1,0,0,0,9500,1,10),(1,0,0,0,13682,1,10),(1,0,0,0,16000,1,10),(1,0,0,0,24000,1,1),(1,400,1050,0,0,1,10),
   (1,0,0,0,0,0,10,54000,100000),(1,499,5,6,9600,1,50),(10,1900,0,0,25000,1,10),(20,3900,0,0,0,1,0),(49,17900,0,0,30000,1,50),(50,19000,9,9,30000,1,50),(50,20000,9,9,0,1,50),
   (5,1,2,3,0,1,10,0,0,False),(1,3000,0,0,0,1,10),(9,0,0,0,4,1,3),(1,0,0,0,24000,1,10,0,0,True,False)]
mal=0
for c in C:
    a,b=corre(*c),espera(*c);ok=a[0]==b[0] and a[4]==b[4] and all(abs(x-y)<=1 for x,y in zip(a,b));mal+=not ok;print('OK ' if ok else 'MAL',c,'->',a,'' if a==b else 'esperado %s'%(b,))
print('fallos:',mal);sys.exit(mal>0)
