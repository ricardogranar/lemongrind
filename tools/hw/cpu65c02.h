// Nucleo 65C02 (NCR/GTE del Apple IIe Enhanced) ciclo a ciclo: cada rd()/wr() es UN ciclo de bus,
// lecturas fantasma incluidas, asi que los ciclos salen solos y cada acceso a E/S cae en su ciclo real.
// Quien lo incluye define rd(), wr() y cpu_ilegal(). Verificado con cputest.py (SingleStepTests + Dormann).
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64;
static u8 A,X,Y,S=0xFF,P=0x34; static u16 PC;
enum{fN=0x80,fV=0x40,f1=0x20,fB=0x10,fD=8,fI=4,fZ=2,fC=1};
static u8 rd(u16 a); static void wr(u16 a,u8 v); static void cpu_ilegal(u8 op,u16 pc,const char*q);

static void nz(u8 v){ P=(P&~(fN|fZ))|(v&fN)|(v?0:fZ); }
static void setc(int c){ P=(P&~fC)|(c?fC:0); }
static void setv(int v){ P=(P&~fV)|(v?fV:0); }
// --- modos de direccionamiento: devuelven la direccion efectiva
static u16 a_abs(void){ u16 l=rd(PC++); return l|rd(PC++)<<8; }
static u16 a_zpi(u8 r){ u8 z=rd(PC++); rd(z); return (u8)(z+r); }
// Indexado: si cruza pagina, el 65C02 relee el ultimo byte de la instruccion. Si no cruza y es escritura
// (fijo=1), lee antes la propia direccion efectiva: el doble acceso que necesita el Disk II (STA $C08D,X).
static u16 idx(u16 b,u8 r,int fijo){ u16 e=b+r; if((b^e)&0xFF00) rd(PC-1); else if(fijo) rd(e); return e; }
static u16 a_absi(u8 r,int fijo){ u16 b=a_abs(); return idx(b,r,fijo); }
static u16 zp16(u8 z){ u16 l=rd(z); return l|rd((u8)(z+1))<<8; }
static u16 a_izp(void){ return zp16(rd(PC++)); }
static u16 a_izx(void){ u8 z=rd(PC++); rd(z); return zp16(z+X); }
static u16 a_izy(int fijo){ u16 b=zp16(rd(PC++)); return idx(b,Y,fijo); }
// --- pila
static void push(u8 v){ wr(0x100|S,v); S--; }
static u8 pull(void){ S++; return rd(0x100|S); }
// --- operaciones
static void o_ora(u8 v){ nz(A|=v); } static void o_and(u8 v){ nz(A&=v); } static void o_eor(u8 v){ nz(A^=v); }
static void o_lda(u8 v){ nz(A=v); }
static void cmp(u8 r,u8 v){ setc(r>=v); nz(r-v); } static void o_cmp(u8 v){ cmp(A,v); }
static void o_adc(u8 v){ int c=P&fC;
  if(P&fD){ int l=(A&15)+(v&15)+c; if(l>9) l=((l+6)&15)+16; int r=(A&0xF0)+(v&0xF0)+l, s=(int8_t)(A&0xF0)+(int8_t)(v&0xF0)+l;
    setv(s<-128||s>127); if(r>=0xA0) r+=0x60; setc(r>255); nz(A=r); rd(PC); }  // decimal: un ciclo mas, N y Z validos
  else { int r=A+v+c; setv(~(A^v)&(A^r)&0x80); setc(r>255); nz(A=r); } }
static void o_sbc(u8 v){ int b=!(P&fC), r=A-v-b; setv((A^v)&(A^r)&0x80); setc(r>=0);
  if(P&fD){ int l=(A&15)-(v&15)-b; if(r<0) r-=0x60; if(l<0) r-=6; nz(A=r); rd(PC); } else nz(A=r); }
static void o_bit(u8 v){ P=(P&~(fN|fV|fZ))|(v&0xC0)|((A&v)?0:fZ); }
static u8 m_asl(u8 v){ setc(v>>7); v<<=1; nz(v); return v; }
static u8 m_lsr(u8 v){ setc(v&1); v>>=1; nz(v); return v; }
static u8 m_rol(u8 v){ int c=P&fC; setc(v>>7); v=v<<1|c; nz(v); return v; }
static u8 m_ror(u8 v){ int c=P&fC; setc(v&1); v=v>>1|c<<7; nz(v); return v; }
static u8 m_inc(u8 v){ nz(++v); return v; } static u8 m_dec(u8 v){ nz(--v); return v; }
static u8 m_tsb(u8 v){ P=(P&~fZ)|((A&v)?0:fZ); return v|A; } static u8 m_trb(u8 v){ P=(P&~fZ)|((A&v)?0:fZ); return v&~A; }
static void rmw(u16 e,u8(*f)(u8)){ u8 v=rd(e); rd(e); wr(e,f(v)); }  // el 65C02 lee dos veces y escribe una
static void br(int c){ int8_t o=rd(PC++); if(c){ u16 n=PC+o; rd(PC); if((n^PC)&0xFF00) rd((PC&0xFF00)|(n&0xFF)); PC=n; } }

static void cpu_step(void){ u16 pc0=PC; u8 op=rd(PC++);
  switch(op){
#define ALU(b,f) case b+9:f(rd(PC++));break; case b+5:f(rd(rd(PC++)));break; case b+0x15:f(rd(a_zpi(X)));break; case b+0xD:f(rd(a_abs()));break; \
  case b+0x1D:f(rd(a_absi(X,0)));break; case b+0x19:f(rd(a_absi(Y,0)));break; case b+1:f(rd(a_izx()));break; case b+0x11:f(rd(a_izy(0)));break; case b+0x12:f(rd(a_izp()));break;
  ALU(0x00,o_ora) ALU(0x20,o_and) ALU(0x40,o_eor) ALU(0x60,o_adc) ALU(0xA0,o_lda) ALU(0xC0,o_cmp) ALU(0xE0,o_sbc)
  case 0x85:wr(rd(PC++),A);break; case 0x95:wr(a_zpi(X),A);break; case 0x8D:wr(a_abs(),A);break; case 0x9D:wr(a_absi(X,1),A);break;
  case 0x99:wr(a_absi(Y,1),A);break; case 0x81:wr(a_izx(),A);break; case 0x91:wr(a_izy(1),A);break; case 0x92:wr(a_izp(),A);break;
  case 0x64:wr(rd(PC++),0);break; case 0x74:wr(a_zpi(X),0);break; case 0x9C:wr(a_abs(),0);break; case 0x9E:wr(a_absi(X,1),0);break;
  case 0x86:wr(rd(PC++),X);break; case 0x96:wr(a_zpi(Y),X);break; case 0x8E:wr(a_abs(),X);break;
  case 0x84:wr(rd(PC++),Y);break; case 0x94:wr(a_zpi(X),Y);break; case 0x8C:wr(a_abs(),Y);break;
  case 0xA2:nz(X=rd(PC++));break; case 0xA6:nz(X=rd(rd(PC++)));break; case 0xB6:nz(X=rd(a_zpi(Y)));break; case 0xAE:nz(X=rd(a_abs()));break; case 0xBE:nz(X=rd(a_absi(Y,0)));break;
  case 0xA0:nz(Y=rd(PC++));break; case 0xA4:nz(Y=rd(rd(PC++)));break; case 0xB4:nz(Y=rd(a_zpi(X)));break; case 0xAC:nz(Y=rd(a_abs()));break; case 0xBC:nz(Y=rd(a_absi(X,0)));break;
  case 0xE0:cmp(X,rd(PC++));break; case 0xE4:cmp(X,rd(rd(PC++)));break; case 0xEC:cmp(X,rd(a_abs()));break;
  case 0xC0:cmp(Y,rd(PC++));break; case 0xC4:cmp(Y,rd(rd(PC++)));break; case 0xCC:cmp(Y,rd(a_abs()));break;
  // ASL/ROL/LSR/ROR abs,X: 6 ciclos + 1 si cruza pagina; INC/DEC abs,X: siempre 7
#define RMW(b,f,fijo) case b+6:rmw(rd(PC++),f);break; case b+0x16:rmw(a_zpi(X),f);break; case b+0xE:rmw(a_abs(),f);break; case b+0x1E:rmw(a_absi(X,fijo),f);break;
  RMW(0x00,m_asl,0) RMW(0x20,m_rol,0) RMW(0x40,m_lsr,0) RMW(0x60,m_ror,0) RMW(0xE0,m_inc,1) RMW(0xC0,m_dec,1)
  case 0x04:rmw(rd(PC++),m_tsb);break; case 0x0C:rmw(a_abs(),m_tsb);break; case 0x14:rmw(rd(PC++),m_trb);break; case 0x1C:rmw(a_abs(),m_trb);break;
  case 0x89:P=(P&~fZ)|((A&rd(PC++))?0:fZ);break; case 0x24:o_bit(rd(rd(PC++)));break; case 0x34:o_bit(rd(a_zpi(X)));break; case 0x2C:o_bit(rd(a_abs()));break; case 0x3C:o_bit(rd(a_absi(X,0)));break;
#define IMP(op,e) case op:rd(PC);e;break;
  IMP(0x0A,A=m_asl(A)) IMP(0x2A,A=m_rol(A)) IMP(0x4A,A=m_lsr(A)) IMP(0x6A,A=m_ror(A)) IMP(0x1A,nz(++A)) IMP(0x3A,nz(--A))
  IMP(0xE8,nz(++X)) IMP(0xCA,nz(--X)) IMP(0xC8,nz(++Y)) IMP(0x88,nz(--Y)) IMP(0xAA,nz(X=A)) IMP(0xA8,nz(Y=A)) IMP(0x8A,nz(A=X)) IMP(0x98,nz(A=Y)) IMP(0xBA,nz(X=S)) IMP(0x9A,S=X)
  IMP(0x18,P&=~fC) IMP(0x38,P|=fC) IMP(0x58,P&=~fI) IMP(0x78,P|=fI) IMP(0xB8,P&=~fV) IMP(0xD8,P&=~fD) IMP(0xF8,P|=fD) IMP(0xEA,)
  IMP(0x48,push(A)) IMP(0xDA,push(X)) IMP(0x5A,push(Y)) IMP(0x08,push(P|f1|fB))
#define PUL(op,e) case op:rd(PC);rd(0x100|S);e;break;
  PUL(0x68,nz(A=pull())) PUL(0xFA,nz(X=pull())) PUL(0x7A,nz(Y=pull())) PUL(0x28,P=pull()|f1|fB)
  PUL(0x60,PC=pull();PC|=pull()<<8;rd(PC);PC++) PUL(0x40,P=pull()|f1|fB;PC=pull();PC|=pull()<<8)
  case 0x10:br(!(P&fN));break; case 0x30:br(P&fN);break; case 0x50:br(!(P&fV));break; case 0x70:br(P&fV);break;
  case 0x90:br(!(P&fC));break; case 0xB0:br(P&fC);break; case 0xD0:br(!(P&fZ));break; case 0xF0:br(P&fZ);break; case 0x80:br(1);break;
  case 0x4C:PC=a_abs();break;
  case 0x6C:{ u16 e=a_abs(),l=rd(e); l|=rd(e+1)<<8; rd(e+1); PC=l; break; }           // 6 ciclos, sin el fallo de $xxFF del NMOS
  case 0x7C:{ u16 e=a_abs()+X; rd(PC-2); u16 l=rd(e); PC=l|rd(e+1)<<8; break; }
  case 0x20:{ u16 l=rd(PC++); rd(0x100|S); push(PC>>8); push(PC); PC=l|rd(PC)<<8; break; }
  case 0x00:rd(PC++); push(PC>>8); push(PC); push(P|f1|fB); P=(P|fI)&~fD; PC=rd(0xFFFE); PC|=rd(0xFFFF)<<8; break;
  default: cpu_ilegal(op,pc0,(op&15)==7?"RMB/SMB (Rockwell/WDC)":(op&15)==15?"BBR/BBS (Rockwell/WDC)":op==0xCB?"WAI (WDC)":op==0xDB?"STP (WDC)":"NOP sin documentar");
    // si quien llama decide seguir, se comporta como el NCR/GTE: un NOP de 1, 2 o 3 bytes (los $x7, $xF, $CB y $DB tambien lo son en ese chip)
    if((op&15)==2) rd(PC++); else if(op==0x44) rd(rd(PC++)); else if((op&15)==4) rd(a_zpi(X)); else if((op&15)==12){ rd(a_abs()); if(op==0x5C)for(int i=0;i<4;i++)rd(0xFFFF); } }
}
