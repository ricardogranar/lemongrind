// Emulador mínimo de Apple IIe Enhanced (65C02, 128K, PAL) controlado por stdin.
// No usa ROMs de Apple: las llamadas a la ROM de disco / bloque se emulan a alto nivel.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint64_t u64; typedef struct{u64 c; u16 pc,r; u8 v;} u32t;
static u8 ram[2][0x10000], lcb1[2][0x1000]; // lcb1: banco 1 de $D000
static u8 disk[143360]; static int blockdev=0;
static u8 A,X,Y,S=0xFF,P=0x34; static u16 PC; static u64 cyc=0;
static int ramrd,ramwrt,altzp,page2,hires,text=1,mixed,store80,intcx;
static int lcread=0,lcbank2=1,lcwrite=1,prew=0;
// parasitos en los botones: "ruido MEDIA ANCHO" = cada MEDIA ciclos de promedio, los dos botones a 1 durante ANCHO ciclos
static u64 rui_t=0,rui_s=88172645463325252ull; static int rui_m=0,rui_a=0;
static int ruido(u64 c){ if(!rui_m)return 0; while(c>=rui_t+rui_a){ rui_s^=rui_s<<13; rui_s^=rui_s>>7; rui_s^=rui_s<<17; rui_t+=rui_a+1+rui_s%(2*(u64)rui_m); } return c>=rui_t; }
static u8 key=0; static int held=0; static int btn[3]; static int joy[2]={127,127}; static u64 strobe=0;
static int phase_on[4], halftrack=0; static int dead=0; static int LINES=312;
static u64 *spk; static size_t nspk,cspk; static u64 spk0=0;
static u64 flips=0; static u64 *fliplog; static size_t nfl,cfl;
static unsigned hist[0x10000]; static int prof=0; // prof: instrucciones; profc: ciclos
static u64 last19=0,gap19=0; static u16 gappc=0; static unsigned hpc[0x10000]; // mayor hueco entre lecturas de $C019
static struct { u16 a,ra,b,rb; unsigned n,m; } hpar[256]; static int nhp=0; static u16 pc19=0,rt19=0; // y entre que dos sitios (instruccion y direccion de vuelta)
static u32t *trz; static size_t ntr,ctr; static int trza=-1; // traza de escrituras en una direccion de pagina cero: ciclo, PC, valor (y con dumptrazar, lo que hay en la pila: quien llama)
static u16 rast[64]; static unsigned nra;   // las ultimas instrucciones, para saber de donde viene una caida
static void rastro(void){ for(int i=64;i;i--) fprintf(stderr,"%04X ",rast[(nra-i)&63]); fprintf(stderr,"\n"); }
static int wbad=0; static u16 watch=0; static int watchon=0;
static void click(void){ if(nspk==cspk){cspk=cspk?cspk*2:65536;spk=realloc(spk,cspk*8);} spk[nspk++]=cyc; }
static u8 io(u16 a,int wr,u8 v){
  u8 lo=a&0xFF;
  switch(lo){
    case 0x00: if(wr){store80=0;} return key;
    case 0x01: if(wr)store80=1; return key;
    case 0x02: if(wr)ramrd=0; return key; case 0x03: if(wr)ramrd=1; return key;
    case 0x04: if(wr)ramwrt=0; return key; case 0x05: if(wr)ramwrt=1; return key;
    case 0x06: if(wr)intcx=0; return key; case 0x07: if(wr)intcx=1; return key;
    case 0x08: if(wr)altzp=0; return key; case 0x09: if(wr)altzp=1; return key;
    case 0x10: key&=0x7F; return (key&0x7F)|(held?0x80:0);
    case 0x13: return ramrd?0x80:0; case 0x14: return ramwrt?0x80:0;
    case 0x19: { u16 w=PC; if(PC>=0xF700) w=ram[0][0x102+S]|ram[0][0x103+S]<<8; u16 rt=ram[0][0x101+S]|ram[0][0x102+S]<<8; if(cyc-last19>7000){hpc[w]++; int i=0; while(i<nhp&&!(hpar[i].a==pc19&&hpar[i].ra==rt19&&hpar[i].b==w&&hpar[i].rb==rt)) i++; if(i<256){ if(i==nhp){nhp++;hpar[i].a=pc19;hpar[i].ra=rt19;hpar[i].b=w;hpar[i].rb=rt;hpar[i].n=hpar[i].m=0;} hpar[i].n++; if(cyc-last19>hpar[i].m) hpar[i].m=cyc-last19; } } pc19=w; rt19=rt; if(cyc-last19>gap19){gap19=cyc-last19;gappc=w;} last19=cyc; } return (cyc%(65*LINES))/65<192?0x80:0; // IIe: bit7=0 en VBL
    case 0x30: click(); return 0;
    case 0x50: text=0;return 0; case 0x51: text=1;return 0;
    case 0x52: mixed=0;return 0; case 0x53: mixed=1;return 0;
    case 0x54: case 0x55: { int n=lo&1; if(n!=page2){ if(nfl==cfl){cfl=cfl?cfl*2:4096;fliplog=realloc(fliplog,cfl*8);} fliplog[nfl++]=cyc; flips++; } page2=n; return 0;}
    case 0x56: hires=0;return 0; case 0x57: hires=1;return 0;
    case 0x61: return btn[0]||ruido(cyc)?0x80:0; case 0x62: return btn[1]||ruido(cyc)?0x80:0; case 0x63: return btn[2]?0x80:0;
    case 0x64: case 0x65: return (cyc-strobe < (u64)(joy[lo&1]*11+8))?0x80:0;
    case 0x70: strobe=cyc; return 0;
  }
  if(lo>=0x80&&lo<0x90){ lcbank2=!(lo&8); int m=lo&3; lcread=(m==0||m==3);
    if(lo&1){ if(!wr){ if(prew)lcwrite=1; prew=1; } else prew=0; } else {lcwrite=0;prew=0;} return 0; }
  if(lo>=0xE0&&lo<0xE8){ phase_on[(lo>>1)&3]=lo&1; int n=0,p=0; for(int i=0;i<4;i++)if(phase_on[i]){n++;p=i;}
    if(n==1){ int c=halftrack&3; if(((c+1)&3)==p)halftrack++; else if(((c+3)&3)==p&&halftrack>0)halftrack--; } return 0; }
  return 0;
}
static u8 rd(u16 a){
  if(a<0x200) return ram[altzp][a];
  if(a<0xC000){ return ram[ramrd][a]; }
  if(a<0xC100) return io(a,0,0);
  if(a<0xD000){ if((a&0xFF00)==0xC600){ if(blockdev) return 0; u8 l=a; return l==1?0x20:l==3?0:l==5?3:l==7?0x3C:l==0xFF?0:0xEA; }
    if((a&0xFF00)==0xC700){ if(!blockdev) return 0; u8 l=a; return l==1?0x20:l==3?0:l==5?3:l==7?0x3C:l==0xFF?0x50:0xEA; } return 0; }
  if(!lcread) return 0x60;
  if(a<0xE000&&!lcbank2) return lcb1[altzp][a-0xD000];
  return ram[altzp][a];
}
static void wr(u16 a,u8 v){
  if(watchon&&a==watch) { fprintf(stderr,"W %04X=%02X pc=%04X cyc=%llu ",a,v,PC,(unsigned long long)cyc); rastro(); }
  if(a==trza){ if(ntr==ctr){ctr=ctr?ctr*2:65536;trz=realloc(trz,ctr*sizeof*trz);} trz[ntr].c=cyc;trz[ntr].pc=PC;trz[ntr].r=ram[altzp][0x100+((S+1)&255)]|ram[altzp][0x100+((S+2)&255)]<<8;trz[ntr++].v=v; }
  if(a<0x200){ ram[altzp][a]=v; return; }
  if(a<0xC000){ ram[ramwrt][a]=v; return; }
  if(a<0xC100){ io(a,1,v); return; }
  if(a<0xD000) return;
  if(!lcwrite) return;
  if(a<0xE000&&!lcbank2) lcb1[altzp][a-0xD000]=v; else ram[altzp][a]=v;
}
#define N 0x80
#define V 0x40
#define D 8
#define I 4
#define Z 2
#define C 1
static void nz(u8 v){ P=(P&~(N|Z))|(v&N)|(v?0:Z); }
static void push(u8 v){ wr(0x100+S,v); S--; } static u8 pull(void){ S++; return rd(0x100+S); }
static void adc(u8 v){ int c=P&C;
  if(P&D){ int l=(A&15)+(v&15)+c; int h=(A>>4)+(v>>4); if(l>9){l+=6;h++;} int r0=A+v+c; P&=~(V|C); if(~(A^v)&(A^(h<<4))&0x80)P|=V; if(h>9){h+=6;} if(h>15)P|=C; (void)r0; A=(h<<4)|(l&15); nz(A); cyc++; }
  else { int r=A+v+c; P&=~(V|C); if(~(A^v)&(A^r)&0x80)P|=V; if(r>255)P|=C; A=r; nz(A);} }
static void sbc(u8 v){ int c=P&C; int r=A-v-(1-c); int ov=((A^v)&(A^r)&0x80);
  if(P&D){ int l=(A&15)-(v&15)-(1-c); int t=r; if(t<0)t-=0x60; if(l<0)t-=6; P&=~(V|C); if(ov)P|=V; if(r>=0)P|=C; A=t; nz(A); cyc++; }
  else { P&=~(V|C); if(ov)P|=V; if(r>=0)P|=C; A=r; nz(A);} }
static void cmp(u8 r,u8 v){ int t=r-v; P&=~C; if(t>=0)P|=C; nz(t); }
static const u8 CY[256]={7,6,2,1,5,3,5,5,3,2,2,1,6,4,6,5, 2,5,5,1,5,4,6,5,2,4,2,1,6,4,6,5, 6,6,2,1,3,3,5,5,4,2,2,1,4,4,6,5, 2,5,5,1,4,4,6,5,2,4,2,1,4,4,6,5,
6,6,2,1,3,3,5,5,3,2,2,1,3,4,6,5, 2,5,5,1,4,4,6,5,2,4,3,1,8,4,6,5, 6,6,2,1,3,3,5,5,4,2,2,1,6,4,6,5, 2,5,5,1,4,4,6,5,2,4,4,1,6,4,6,5,
2,6,2,1,3,3,3,5,2,2,2,1,4,4,4,5, 2,6,5,1,4,4,4,5,2,5,2,1,4,5,5,5, 2,6,2,1,3,3,3,5,2,2,2,1,4,4,4,5, 2,5,5,1,4,4,4,5,2,4,2,1,4,4,4,5,
2,6,2,1,3,3,5,5,2,2,2,3,4,4,6,5, 2,5,5,1,4,4,6,5,2,4,3,3,4,4,7,5, 2,6,2,1,3,3,5,5,2,2,2,1,4,4,6,5, 2,5,5,1,4,4,6,5,2,4,4,1,4,4,7,5};
static u16 a16(void){ u16 l=rd(PC++); return l|(rd(PC++)<<8); }
static u16 zp16(u8 z){ return rd(z)|(rd((u8)(z+1))<<8); }
static u16 ea; 
static u16 am(int m,int w){ u16 b; switch(m){
 case 0: return PC++; case 1: return rd(PC++); case 2: return (u8)(rd(PC++)+X); case 3: return (u8)(rd(PC++)+Y);
 case 4: return a16(); case 5: b=a16(); if(!w&&((b&0xFF)+X>255))cyc++; return b+X; case 6: b=a16(); if(!w&&((b&0xFF)+Y>255))cyc++; return b+Y;
 case 7: return zp16(rd(PC++)+X); case 8: b=zp16(rd(PC++)); if(!w&&((b&0xFF)+Y>255))cyc++; return b+Y; case 9: return zp16(rd(PC++)); } return 0; }
static void br(int c){ int8_t o=rd(PC++); if(c){ u16 n=PC+o; cyc++; if((n^PC)&0xFF00)cyc++; PC=n; } }
static u8 asl(u8 v){P=(P&~C)|(v>>7);v<<=1;nz(v);return v;} static u8 lsr(u8 v){P=(P&~C)|(v&1);v>>=1;nz(v);return v;}
static u8 rol(u8 v){int c=P&C;P=(P&~C)|(v>>7);v=(v<<1)|c;nz(v);return v;} static u8 ror(u8 v){int c=P&C;P=(P&~C)|(v&1);v=(v>>1)|(c<<7);nz(v);return v;}
static const int dosskew[16]={0,7,14,6,13,5,12,4,11,3,10,2,9,1,8,15};
static void readphys(int t,int s,u16 dst){ // imagen .po: sector físico -> bloque
  int half=s&1; int blk = half? 4+(s>>2) : (s>>2); int hi=(s>>1)&1; int off=t*4096+blk*512+hi*256;
  // ProDOS: bloque i -> fis 2 a 2:  0:0,2 1:4,6 2:8,10 3:12,14 4:1,3 5:5,7 6:9,11 7:13,15
  for(int i=0;i<256;i++) wr(dst+i,disk[off+i]); }
static int trap(void){
  if(!blockdev&&PC==0xC600){ readphys(0,0,0x800); for(int s=1;s<ram[0][0x800]&&s<16;s++) readphys(0,s,0x800+s*256); ram[altzp][0x2B]=0x60; ram[altzp][0x26]=0;ram[altzp][0x27]=9;ram[altzp][0x3D]=1;ram[altzp][0x41]=0; X=0x60; halftrack=0; phase_on[0]=1; PC=0x801; return 1; }
  if(!blockdev&&PC==0xC65C){ u8*z=ram[altzp]; int t=halftrack/2; if((halftrack&1)||t!=z[0x41]){ fprintf(stderr,"DISK: pista mal arm=%d/2 quiere=%d\n",halftrack,z[0x41]); dead=1; return 1;}
    if(X!=0x60||z[0x2B]!=0x60){fprintf(stderr,"DISK: X=%02X 2B=%02X\n",X,z[0x2B]);dead=1;}
    readphys(t,z[0x3D]&15,z[0x26]|(z[0x27]<<8)); cyc+=60000; z[0x27]++; z[0x3D]++; X=z[0x2B]; if(z[0x3D]<ram[0][0x800]) return 1; PC=0x801; return 1; }
  if(blockdev&&PC==0xC700){ if(disk[0]!=1){ fprintf(stderr,"BLK: la A2Pico solo arranca si el primer byte es 1\n"); dead=1; return 1; } for(int i=0;i<512;i++) wr(0x800+i,disk[i]); X=0x70; PC=0x801; return 1; }
  if(blockdev&&PC==0xC750){ u8*z=ram[altzp]; if(z[0x42]!=1||z[0x43]!=0x70){fprintf(stderr,"BLK: cmd=%02X unit=%02X\n",z[0x42],z[0x43]);dead=1;return 1;}
    int b=z[0x46]|(z[0x47]<<8); u16 d=z[0x44]|(z[0x45]<<8); for(int i=0;i<512;i++) wr(d+i,disk[b*512+i]); for(int i=0x42;i<0x48;i++) z[i]^=0xA5; /* hay firmware de A2Pico que no los conserva */ cyc+=2000; P&=~C; A=0; u16 r=pull(); r|=pull()<<8; PC=r+1; return 1; }
  return 0; }
static void step1(void){
  if(PC>=0xC600&&PC<0xC800&&trap()) return;
  if(prof==1) hist[PC]++;
  rast[nra++&63]=PC;
  u8 op=rd(PC++); cyc+=CY[op]; u8 t; u16 e;
  switch(op){
#define ALU(base,fn) case base+9: fn(rd(am(0,0)));break; case base+5: fn(rd(am(1,0)));break; case base+0x15: fn(rd(am(2,0)));break; case base+0xD: fn(rd(am(4,0)));break; case base+0x1D: fn(rd(am(5,0)));break; case base+0x19: fn(rd(am(6,0)));break; case base+1: fn(rd(am(7,0)));break; case base+0x11: fn(rd(am(8,0)));break; case base+0x12: fn(rd(am(9,0)));break;
#define ORA(v) {A|=(v);nz(A);}
#define AND(v) {A&=(v);nz(A);}
#define EOR(v) {A^=(v);nz(A);}
#define LDA(v) {A=(v);nz(A);}
#define CMPA(v) cmp(A,v)
  ALU(0x00,ORA) ALU(0x20,AND) ALU(0x40,EOR) ALU(0x60,adc) ALU(0xA0,LDA) ALU(0xC0,CMPA) ALU(0xE0,sbc)
  case 0x85: wr(am(1,1),A);break; case 0x95: wr(am(2,1),A);break; case 0x8D: wr(am(4,1),A);break; case 0x9D: wr(am(5,1),A);break; case 0x99: wr(am(6,1),A);break; case 0x81: wr(am(7,1),A);break; case 0x91: wr(am(8,1),A);break; case 0x92: wr(am(9,1),A);break;
  case 0x64: wr(am(1,1),0);break; case 0x74: wr(am(2,1),0);break; case 0x9C: wr(am(4,1),0);break; case 0x9E: wr(am(5,1),0);break;
  case 0x86: wr(am(1,1),X);break; case 0x96: wr(am(3,1),X);break; case 0x8E: wr(am(4,1),X);break;
  case 0x84: wr(am(1,1),Y);break; case 0x94: wr(am(2,1),Y);break; case 0x8C: wr(am(4,1),Y);break;
  case 0xA2: X=rd(am(0,0));nz(X);break; case 0xA6: X=rd(am(1,0));nz(X);break; case 0xB6: X=rd(am(3,0));nz(X);break; case 0xAE: X=rd(am(4,0));nz(X);break; case 0xBE: X=rd(am(6,0));nz(X);break;
  case 0xA0: Y=rd(am(0,0));nz(Y);break; case 0xA4: Y=rd(am(1,0));nz(Y);break; case 0xB4: Y=rd(am(2,0));nz(Y);break; case 0xAC: Y=rd(am(4,0));nz(Y);break; case 0xBC: Y=rd(am(5,0));nz(Y);break;
  case 0xE0: cmp(X,rd(am(0,0)));break; case 0xE4: cmp(X,rd(am(1,0)));break; case 0xEC: cmp(X,rd(am(4,0)));break;
  case 0xC0: cmp(Y,rd(am(0,0)));break; case 0xC4: cmp(Y,rd(am(1,0)));break; case 0xCC: cmp(Y,rd(am(4,0)));break;
#define RMW(base,fn) case base+6: e=am(1,1);wr(e,fn(rd(e)));break; case base+0x16: e=am(2,1);wr(e,fn(rd(e)));break; case base+0xE: e=am(4,1);wr(e,fn(rd(e)));break; case base+0x1E: e=am(5,((base)&0x80)!=0);wr(e,fn(rd(e)));break;
  RMW(0x00,asl) RMW(0x20,rol) RMW(0x40,lsr) RMW(0x60,ror)
  case 0x0A:A=asl(A);break; case 0x2A:A=rol(A);break; case 0x4A:A=lsr(A);break; case 0x6A:A=ror(A);break;
#define INC_(v) ({u8 q=(v)+1;nz(q);q;})
#define DEC_(v) ({u8 q=(v)-1;nz(q);q;})
  RMW(0xE0,INC_) RMW(0xC0,DEC_)
  case 0x1A:A++;nz(A);break; case 0x3A:A--;nz(A);break; case 0xE8:X++;nz(X);break; case 0xCA:X--;nz(X);break; case 0xC8:Y++;nz(Y);break; case 0x88:Y--;nz(Y);break;
  case 0x89: t=rd(am(0,0)); P=(P&~Z)|((A&t)?0:Z);break;
#define BIT_(m) t=rd(am(m,0)); P=(P&~(N|V|Z))|(t&0xC0)|((A&t)?0:Z);break;
  case 0x24: BIT_(1) case 0x34: BIT_(2) case 0x2C: BIT_(4) case 0x3C: BIT_(5)
  case 0x04: e=am(1,1);t=rd(e);P=(P&~Z)|((A&t)?0:Z);wr(e,t|A);break; case 0x0C: e=am(4,1);t=rd(e);P=(P&~Z)|((A&t)?0:Z);wr(e,t|A);break;
  case 0x14: e=am(1,1);t=rd(e);P=(P&~Z)|((A&t)?0:Z);wr(e,t&~A);break; case 0x1C: e=am(4,1);t=rd(e);P=(P&~Z)|((A&t)?0:Z);wr(e,t&~A);break;
  case 0xAA:X=A;nz(X);break; case 0xA8:Y=A;nz(Y);break; case 0x8A:A=X;nz(A);break; case 0x98:A=Y;nz(A);break; case 0xBA:X=S;nz(X);break; case 0x9A:S=X;break;
  case 0x48:push(A);break; case 0x68:A=pull();nz(A);break; case 0xDA:push(X);break; case 0xFA:X=pull();nz(X);break; case 0x5A:push(Y);break; case 0x7A:Y=pull();nz(Y);break; case 0x08:push(P|0x30);break; case 0x28:P=pull()|0x30;break;
  case 0x18:P&=~C;break; case 0x38:P|=C;break; case 0x58:P&=~I;break; case 0x78:P|=I;break; case 0xB8:P&=~V;break; case 0xD8:P&=~D;break; case 0xF8:P|=D;break;
  case 0x10:br(!(P&N));break; case 0x30:br(P&N);break; case 0x50:br(!(P&V));break; case 0x70:br(P&V);break; case 0x90:br(!(P&C));break; case 0xB0:br(P&C);break; case 0xD0:br(!(P&Z));break; case 0xF0:br(P&Z);break; case 0x80:br(1);cyc--;cyc++;break;
  case 0x4C:PC=a16();break; case 0x6C:e=a16();PC=rd(e)|(rd(e+1)<<8);break; case 0x7C:e=a16()+X;PC=rd(e)|(rd(e+1)<<8);break;
  case 0x20:e=a16();PC--;push(PC>>8);push(PC);PC=e;break; case 0x60:PC=pull();PC|=pull()<<8;PC++;break; case 0x40:P=pull();PC=pull();PC|=pull()<<8;break;
  case 0xEA:break;
  case 0x00: fprintf(stderr,"BRK en %04X A=%02X X=%02X Y=%02X S=%02X ramrd=%d\n",PC-1,A,X,Y,S,ramrd); 
     for(int i=1;i<13;i++)fprintf(stderr,"%02X ",ram[altzp][0x100+((S+i)&255)]); fprintf(stderr,"\n"); rastro(); dead=1;break;
  default: fprintf(stderr,"OPCODE ILEGAL %02X en %04X\n",op,PC-1); rastro(); dead=1; }
}
static void step(void){ u16 p0=PC; u64 c0=cyc; step1(); if(prof==2) hist[p0]+=cyc-c0; }
static void shot(const char*fn,int color){ // PPM 560x384
  static u8 img[384][560][3]; memset(img,0,sizeof img);
  static const u8 pal[4][3]={{40,210,30},{200,60,230},{235,110,30},{40,140,250}}; // verde, violeta, naranja, azul
  for(int y=0;y<192;y++){ u16 b=(page2?0x4000:0x2000)+((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40; u8 px[282]={0},hb[282]={0};
    for(int c=0;c<40;c++){u8 v=ram[0][b+c];for(int k=0;k<7;k++){px[1+c*7+k]=(v>>k)&1;hb[1+c*7+k]=v>>7;}}
    for(int x=0;x<280;x++){ const u8 w[3]={255,255,255}; const u8*col=0; int on=px[x+1];
      if(!color){ if(on)col=w; int o=hb[x+1]; for(int k=0;k<2;k++){int xx=x*2+k+o; if(col&&xx<560)for(int j=0;j<2;j++)memcpy(img[y*2+j][xx],col,3);} continue; }
      if(on){ if(px[x]||px[x+2])col=w; else col=pal[(hb[x+1]?2:0)+((x&1)?0:1)]; }
      else if(px[x]&&px[x+2]&&!( (x>0&&px[x-1])||(x<279&&px[x+3]) )) col=pal[(hb[x+1]?2:0)+((x&1)?1:0)];
      if(col)for(int k=0;k<2;k++)for(int j=0;j<2;j++)memcpy(img[y*2+j][x*2+k],col,3); } }
  FILE*f=fopen(fn,"wb"); fprintf(f,"P6\n560 384\n255\n"); fwrite(img,1,sizeof img,f); fclose(f); }
static void wav(const char*fn){ int sr=44100; double cps=1015625.0; if(!nspk){fprintf(stderr,"sin sonido\n");} u64 end=cyc; size_t n=(size_t)((end-spk0)/cps*sr); short*o=calloc(n+1,2); size_t i=0; int lev=1; double lp=0,hp=0,prev=0;
  while(i<nspk&&spk[i]<spk0)i++;
  for(size_t s=0;s<n;s++){ double c0=spk0+s*cps/sr,c1=c0+cps/sr,acc=0,cur=c0; while(i<nspk&&spk[i]<c1){acc+=lev*((double)spk[i]-cur);cur=spk[i];lev=-lev;i++;} acc+=lev*(c1-cur); acc/=(c1-c0); lp+=0.45*(acc-lp); hp=0.995*(hp+lp-prev); prev=lp; double q=hp*11000; if(q>32000)q=32000;if(q<-32000)q=-32000; o[s]=(short)q; }
  FILE*f=fopen(fn,"wb"); unsigned dl=n*2; unsigned h[11]={0x46464952,36+dl,0x45564157,0x20746d66,16,0x00010001,sr,sr*2,0x00100002,0x61746164,dl}; fwrite(h,4,11,f); fwrite(o,2,n,f); fclose(f); free(o); }
int main(int c,char**v){ if(c<2)return 1; FILE*f=fopen(v[1],"rb"); if(!f){perror(v[1]);return 1;} fread(disk,1,sizeof disk,f); fclose(f); if(c>2&&!strcmp(v[2],"block"))blockdev=1;
  for(int i=0;i<0x10000;i++){ram[0][i]=(i*7)^(i>>8);ram[1][i]=0xFF^(i*3);} PC=blockdev?0xC700:0xC600;
  char l[512]; while(fgets(l,sizeof l,stdin)){ char a[256]; int n,m,k;
    if(sscanf(l,"run %d",&n)==1){ u64 e=cyc+(u64)n*65*LINES; while(cyc<e&&!dead)step(); }
    else if(sscanf(l,"cyc %d",&n)==1){ u64 e=cyc+n; while(cyc<e&&!dead)step(); }
    else if(sscanf(l,"until %x %d",&n,&m)==2){ u64 e=cyc+(u64)m*65*LINES; int hit=0; do{ step(); if(PC==n){hit=1;break;} }while(cyc<e&&!dead); printf("%s\n",hit?"hit":"timeout"); }
    else if(sscanf(l,"flips %d %d",&n,&m)==2){ u64 e=flips+n, lim=cyc+(u64)m*65*LINES; while(flips<e&&cyc<lim&&!dead)step(); }
    else if(sscanf(l,"key %x",&n)==1) key=n|0x80;
    else if(sscanf(l,"hold %x",&n)==1){ held=n!=0; if(n)key=n|0x80; }
    else if(sscanf(l,"joy %d %d",&n,&m)==2){joy[0]=n;joy[1]=m;}
    else if(sscanf(l,"btn %d %d",&n,&m)==2) btn[n]=m;
    else if(sscanf(l,"ruido %d %d",&n,&m)==2){ rui_m=n; rui_a=m; rui_t=cyc; }
    else if(sscanf(l,"shotc %255s",a)==1) shot(a,1); else if(sscanf(l,"shot %255s",a)==1) shot(a,0);
    else if(sscanf(l,"wav0%c",a)==1&&l[4]=='\n') spk0=cyc; else if(sscanf(l,"wav %255s",a)==1) wav(a);
    else if(sscanf(l,"peek %x %d",&n,&m)==2){ for(k=0;k<m;k++)printf("%02X ",ram[0][(n+k)&0xFFFF]); printf("\n"); }
    else if(sscanf(l,"peekaux %x %d",&n,&m)==2){ for(k=0;k<m;k++)printf("%02X ",ram[1][(n+k)&0xFFFF]); printf("\n"); }
    else if(sscanf(l,"poke %x %x",&n,&m)==2) ram[0][n]=m;
    else if(sscanf(l,"traza %x",&n)==1){trza=n;ntr=0;}
    else if(sscanf(l,"dumptrazar %255s",a)==1){ FILE*g=fopen(a,"w"); for(size_t q=0;q<ntr;q++)fprintf(g,"%llu %04X %d %04X\n",(unsigned long long)trz[q].c,trz[q].pc,trz[q].v,trz[q].r); fclose(g); trza=-1; }
    else if(sscanf(l,"dumptraza %255s",a)==1){ FILE*g=fopen(a,"w"); for(size_t q=0;q<ntr;q++)fprintf(g,"%llu %04X %d\n",(unsigned long long)trz[q].c,trz[q].pc,trz[q].v); fclose(g); trza=-1; }
    else if(sscanf(l,"clics %255s",a)==1){ FILE*g=fopen(a,"w"); for(size_t q=0;q<nspk;q++)if(spk[q]>=spk0)fprintf(g,"%llu\n",(unsigned long long)spk[q]); fclose(g); }
    else if(sscanf(l,"pokeaux %x %x",&n,&m)==2) ram[1][n]=m;
    else if(!strncmp(l,"gap",3)){ printf("%llu %04X\n",(unsigned long long)gap19,gappc); gap19=0; }
    else if(!strncmp(l,"pares",5)){ for(k=0;k<nhp;k++) printf("%04X/%04X-%04X/%04X:%u:%u ",hpar[k].a,hpar[k].ra,hpar[k].b,hpar[k].rb,hpar[k].n,hpar[k].m); printf("\n"); nhp=0; }   // los mismos huecos, por parejas: desde/vuelta-hasta/vuelta:veces:maximo
    else if(!strncmp(l,"huecos",6)){ for(k=0;k<65536;k++) if(hpc[k]) printf("%04X:%u ",k,hpc[k]); printf("\n"); memset(hpc,0,sizeof hpc); }   // sitios donde se tarda mas de 7000 ciclos en volver a mirar $C019
    else if(!strncmp(l,"vbl",3)) printf("%llu\n",(unsigned long long)(nfl?fliplog[nfl-1]%(65*LINES):0));   // posicion en el campo del ultimo cambio de pagina
    else if(sscanf(l,"watch %x",&n)==1){watch=n;watchon=1;}
    else if(!strncmp(l,"regs",4)) printf("PC=%04X A=%02X X=%02X Y=%02X S=%02X P=%02X cyc=%llu flips=%llu dead=%d\n",PC,A,X,Y,S,P,(unsigned long long)cyc,(unsigned long long)flips,dead);
    else if(!strncmp(l,"prof",4)){ prof=l[4]=='c'?2:1; memset(hist,0,sizeof hist);} 
    else if(sscanf(l,"dumpprof %255s",a)==1){ FILE*g=fopen(a,"w"); for(k=0;k<65536;k++)if(hist[k])fprintf(g,"%04X %u\n",k,hist[k]); fclose(g);} 
    else if(sscanf(l,"dumpmem %255s",a)==1){ FILE*g=fopen(a,"wb"); fwrite(ram,1,sizeof ram,g); fwrite(lcb1,1,sizeof lcb1,g); fclose(g); } // principal, auxiliar y los dos bancos 1 de $D000
    fflush(stdout); }
  return dead?3:0; }
