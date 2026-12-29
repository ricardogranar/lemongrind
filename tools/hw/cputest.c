// Banco del 65C02: lee casos por stdin (cputest.py) y compara registros, memoria, nº de ciclos y bus.
//   clang -O2 -o cputest cputest.c            prueba cpu65c02.h
//   clang -O2 -DEMU -o cputest_emu cputest.c  prueba el nucleo de tools/emu.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#ifdef EMU
#define main emu_main
#include "../emu.c"
#undef main
static uint32_t nb; static u8 *M(u16 a){ return &ram[0][a]; } static int ilegal;
static void prep(void){ cyc=0; dead=0; altzp=ramrd=ramwrt=0; lcread=lcwrite=lcbank2=1; }
static void una(void){ step(); nb=cyc; ilegal=dead; }
#else
#include "cpu65c02.h"
static u8 mem[0x10000]; static uint32_t nb,bus[64]; static int ilegal;
static u8 *M(u16 a){ return &mem[a]; }
static u8 rd(u16 a){ if(nb<64)bus[nb]=a|mem[a]<<16; nb++; return mem[a]; }
static void wr(u16 a,u8 v){ if(nb<64)bus[nb]=a|v<<16|1u<<24; nb++; mem[a]=v; }
static void cpu_ilegal(u8 op,u16 pc,const char*q){ ilegal=1; (void)op;(void)pc;(void)q; }
static void prep(void){ nb=0; ilegal=0; }
static void una(void){ cpu_step(); }
#endif
// caso binario (u16 LE): op, 6 regs ini (pc s a x y p), nr, nr*(dir,val), 6 regs fin, nf, nf*(dir,val), nc, nc*(dir,val|w<<8)
static int g(void){ int a=getchar(); if(a<0)return -1; return a|getchar()<<8; }
#ifndef EMU
static int dormann(const char*fn,int ini,int fin){ FILE*f=fopen(fn,"rb"); if(!f||fread(mem,1,65536,f)<1){perror(fn);return 2;} fclose(f); PC=ini; u16 u; u64 n=0;
  do{ u=PC; nb=0; cpu_step(); n+=nb; if(ilegal){ printf("%s: ilegal en %04X\n",fn,u); return 1; } }while(PC!=u);
  printf("%s: fin en %04X (%s), %llu ciclos\n",fn,PC,PC==fin?"OK":"FALLO",(unsigned long long)n); return PC!=fin; }
#endif
int main(int c,char**v){
#ifndef EMU
  if(c==4) return dormann(v[1],strtol(v[2],0,16),strtol(v[3],0,16));
#endif
  (void)c;(void)v; static int n[256],bad[256][5],nil[256]; int op;
  while((op=g())>=0){ int r[6],q[6],k; for(k=0;k<6;k++)r[k]=g(); int nr=g(); prep(); while(nr--){int a=g(),b=g();*M(a)=b;}
    PC=r[0];S=r[1];A=r[2];X=r[3];Y=r[4];P=r[5]; una(); for(k=0;k<6;k++)q[k]=g(); int nf=g(),m=0; while(nf--){int a=g(),b=g(); if(*M(a)!=b)m=1;}
    int nc=g(),bb=0; for(k=0;k<nc;k++){ int a=g(),b=g(); 
#ifndef EMU
      if((unsigned)k<nb&&bus[k]!=((uint32_t)a|(uint32_t)b<<16)) bb=1;
#endif
      (void)a;(void)b; }
    n[op]++; if(ilegal)nil[op]++;
    int regs=PC!=q[0]||S!=q[1]||A!=q[2]||X!=q[3]||Y!=q[4], fl=((P^q[5])&0xCF)!=0; bad[op][0]+=regs; bad[op][1]+=fl; bad[op][2]+=m; bad[op][3]+=(int)nb!=nc; bad[op][4]+=bb; }
  int tot=0,mal=0; for(op=0;op<256;op++){ tot+=n[op]; int k=0; for(int j=0;j<5;j++)k+=bad[op][j]; if(k){ mal++; printf("%02X%s n=%d regs=%d flags=%d mem=%d ciclos=%d bus=%d\n",op,nil[op]?" (ilegal)":"",n[op],bad[op][0],bad[op][1],bad[op][2],bad[op][3],bad[op][4]); } }
  printf("%d casos, %d opcodes con diferencias\n",tot,mal); return 0; }
