"""Lee la memoria del juego en Xenia (nuestro propio proceso), solo lectura.
python sonda.py SEGUNDOS SALIDA : registra cambios de estado de la carga"""
import os,ctypes as C,struct,subprocess,sys,time
k=C.WinDLL('kernel32',use_last_error=True);k.OpenProcess.restype=C.c_void_p
k.ReadProcessMemory.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_size_t,C.c_void_p]
def abre():
    """Xenia o, con JUEGO=thecrew en el entorno, la version de PC: las dos ponen la memoria del juego en 0x100000000"""
    n=os.environ.get('JUEGO','xenia_canary');o=subprocess.run(['tasklist','/fi','imagename eq %s.exe'%n,'/fo','csv','/nh'],capture_output=True,text=True).stdout
    if n not in o:return None
    return k.OpenProcess(0x410,False,int(o.split('","')[1]))
B=0x100000000;PC=os.environ.get('JUEGO','').startswith('thecrew')
class M:
    def __init__(s):
        global B
        s.h=abre()  # la base suele ser 0x100000000; si esta ocupada, ReXGlue usa la siguiente potencia de dos
        for x in range(32,40):
            B=1<<x
            if not s.h or s.r(0x82000000,2)==b'MZ':break
        else:B=0x100000000
    def r(s,a,n):
        if a>=0xE0000000 and not PC:a+=0x1000  # Xenia desplaza esta vista una pagina; ReXGlue no
        b=C.create_string_buffer(n);l=C.c_size_t()
        return b.raw if k.ReadProcessMemory(s.h,B+a,b,n,C.byref(l)) and l.value==n else None
    def u(s,a):
        d=s.r(a,4);return struct.unpack('>I',d)[0] if d else 0
    def busca(s,val,ini=0x40000000,fin=0x70000000):
        p=struct.pack('>I',val);res=[]
        for a in range(ini,fin,0x10000):
            d=s.r(a,0x10000)
            if d:
                i=d.find(p)
                while i>=0:
                    if i%4==0:res.append(a+i)
                    i=d.find(p,i+1)
        return res
if __name__=='__main__':
    fin=time.time()+float(sys.argv[1]);f=open(sys.argv[2],'w');ini=time.time()
    VT=int(sys.argv[3],16);m=None;fs=None;ant=None
    def log(*x):print('%6.1f'%(time.time()-ini),*x,file=f,flush=True)
    while time.time()<fin:
        if not m or not m.h:
            m=M()
            if not m.h:time.sleep(2);continue
            log('proceso abierto')
        if not m.u(0x82000000):m=None;time.sleep(2);continue
        if fs is None or m.u(fs)!=VT:
            c=[x for x in m.busca(VT)+m.busca(VT,0xA0000000,0xC0000000) if m.u(x+8)<0x40];
            if not c:time.sleep(4);continue
            fs=c[0];log('FSM en','%08X'%fs,'candidatos',['%08X'%x for x in c])
        sub=m.u(fs+0x6c);e=(m.u(fs+8),m.u(fs+0xc),m.u(fs+0x44),m.u(sub+8) if sub else -1,m.u(0x83BD2BF8+4)>>24)
        if e!=ant:log('estado %X prox %X modo %d | sub %X | red %d'%e);ant=e
        time.sleep(.25)
    if len(sys.argv)>4 and m and m.h:  # volcado final para analizarlo sin el juego
        with open(sys.argv[4],'wb') as g:
            for ini2,fin2 in ((0x40000000,0x50000000),(0x82000000,0x84000000)):
                for a in range(ini2,fin2,0x10000):g.write(m.r(a,0x10000) or bytes(0x10000))
        log('volcado')
