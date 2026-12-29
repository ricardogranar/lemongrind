// Emulador fiel de Apple IIe Enhanced PAL (128K, ROM real, Disk II por flujo, cassette analogico) mandado por stdin.
// Superconjunto de tools/emu.c. Uso y ordenes: tools/hw/README.md. Las ROM salen de tools/hw/getroms.py (build/hw/).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include "cpu65c02.h"
#include "disk2.h"
#include "tape.h"
#define LINEAS 312
#define CUADRO (65*LINEAS)
static u64 cyc=0; static int dead=0;
static u8 ram[2][0x10000], lcb1[2][0x1000], rom[0x4000], p5a[256], basura[0x4000]; // lcb1: banco 1 de $D000; basura: escrituras a ROM
static struct { int ramrd,ramwrt,altzp,page2,hires,text,mixed,store80,intcx,slotc3,altchar,col80,an3,intc8,lcread,lcbank2,lcwrite,prew; } sw;
static u8 *rp[256],*wp_[256];
static u8 key=0; static int held=0; static u64 trep=0; static u8 cola[4096]; static int c0=0,c1=0; static u64 tcola=0; // cola: orden type
// parasitos en los botones: "ruido MEDIA ANCHO" = cada MEDIA ciclos de promedio, los dos botones a 1 durante ANCHO ciclos
static u64 rui_t=0,rui_s=88172645463325252ull; static int rui_m=0,rui_a=0;
static int ruido(u64 c){ if(!rui_m)return 0; while(c>=rui_t+rui_a){ rui_s^=rui_s<<13; rui_s^=rui_s>>7; rui_s^=rui_s<<17; rui_t+=rui_a+1+rui_s%(2*(u64)rui_m); } return c>=rui_t; }
static int btn[3], joy[4]={127,127,127,127}; static u64 pad[4];
static u8 blk[33554432]; static u32 blkn=0;                   // dispositivo de bloques en la ranura 7 (alto nivel, como la A2Pico)
static u64 *spk,spk0=0; static size_t nspk,cspk; static u64 flips=0;
static unsigned hist[0x10000]; static int prof=0,watchon=0,rmon=0; static u16 watch=0;

static void mapa(void){ // recalcula las 256 paginas segun los conmutadores de la MMU
  for(int p=0;p<256;p++){ int r,w; if(p<2)r=w=sw.altzp; else if(p<0xC0){ r=sw.ramrd; w=sw.ramwrt; if(sw.store80&&((p>=4&&p<8)||(sw.hires&&p>=0x20&&p<0x40)))r=w=sw.page2; } else r=w=sw.altzp;
    if(p>=0xC0&&p<0xD0){ rp[p]=wp_[p]=0; continue; }
    u8*b=(p>=0xD0&&p<0xE0&&!sw.lcbank2)?lcb1[r]+(p-0xD0)*256:ram[r]+p*256; rp[p]=p<0xC0||sw.lcread?b:rom+(p-0xC0)*256;
    wp_[p]=p<0xC0?ram[w]+p*256:sw.lcwrite?b:basura; } }
static u8 video(void){ // bus flotante: el byte que lee el escaner de video en este ciclo (Sather, cap. 5; en PAL V va de 200 a 511)
  int c=cyc%65, l=(cyc%CUADRO/65+(c>=40))%LINEAS, h=(c+25)%65, v=l<256?256+l:l-56; if(h)h--;       // 40 ciclos de imagen + 25 de borrado
  int v34=v>>6&3, suma=(0xD+(h>>3)+(v34<<2|v34))&15, p2=sw.page2&&!sw.store80, a=(h&7)|suma<<3|(v>>3&7)<<7;
  if(sw.hires&&!sw.text&&!(sw.mixed&&(v&0xA0)==0xA0)) a|=(p2?0x4000:0x2000)|(v&7)<<10; else a|=p2?0x800:0x400;
  return ram[0][a]; }
static void click(void){ if(nspk==cspk){cspk=cspk?cspk*2:65536;spk=realloc(spk,cspk*8);} spk[nspk++]=cyc; }
static void teclado(void){ // cola de "type" y autorrepeticion (~0,66 s y luego cada 4 cuadros)
  if(c0<c1&&!(key&0x80)&&cyc>=tcola){ key=cola[c0++]|0x80; tcola=cyc+30000; if(c0==c1)c0=c1=0; }
  if(held&&cyc>=trep){ key|=0x80; trep+=4*CUADRO; if(trep<cyc)trep=cyc+4*CUADRO; } }
static u8 io(u16 a,int w,u8 v){ u8 lo=a, f=video();
#define S(x) do{ if(sw.x!=n){sw.x=n;mapa();} }while(0)
  int n=lo&1;
  switch(lo>>4){
    case 0: teclado(); if(w)switch(lo>>1){ case 0:S(store80);break; case 1:S(ramrd);break; case 2:S(ramwrt);break; case 3:S(intcx);break; case 4:S(altzp);break; case 5:sw.slotc3=n;break; case 6:sw.col80=n;break; case 7:sw.altchar=n;break; } return key;
    case 1: { teclado(); if(lo==0x10||w){ key&=0x7F; return key|(held?0x80:0); }
      int b=0; switch(lo&15){ case 1:b=sw.lcbank2;break; case 2:b=sw.lcread;break; case 3:b=sw.ramrd;break; case 4:b=sw.ramwrt;break; case 5:b=sw.intcx;break; case 6:b=sw.altzp;break; case 7:b=sw.slotc3;break; case 8:b=sw.store80;break;
        case 9:b=(cyc%CUADRO)/65<192;break; /* IIe: bit 7 = 0 durante el borrado vertical */ case 10:b=sw.text;break; case 11:b=sw.mixed;break; case 12:b=sw.page2;break; case 13:b=sw.hires;break; case 14:b=sw.altchar;break; case 15:b=sw.col80;break; } return (key&0x7F)|(b?0x80:0); }
    case 3: click(); return f;
    case 5: switch(lo>>1&7){ case 0:sw.text=n;break; case 1:sw.mixed=n;break; case 2: if(sw.page2!=n)flips++; S(page2);break; case 3:S(hires);break; case 7:sw.an3=n;break; } return f;
    case 6: { int b; switch(lo&7){ case 0:b=t_nivel(cyc);break; case 1:case 2:b=btn[(lo&7)-1]||ruido(cyc);break; case 3:b=btn[2];break; default:b=cyc<pad[lo&3];break; } return (f&0x7F)|(b?0x80:0); }
    case 7: for(int i=0;i<4;i++) if(cyc>=pad[i]) pad[i]=cyc+(u64)(joy[i]*11.12+4); return f;   // el 558 no se redispara mientras cuenta
    case 8: { int m=lo&3; sw.lcbank2=!(lo&8); sw.lcread=(m==0||m==3); if(!(lo&1)){sw.lcwrite=0;sw.prew=0;} else if(w)sw.prew=0; else { if(sw.prew)sw.lcwrite=1; sw.prew=1; } mapa(); return f; }
    case 14: return d_io(cyc,lo&15,w,v,f); }
  return f; }
static u8 cx(u16 a){ // $C100-$CFFF
  if((a&0xFF00)==0xC300&&!sw.slotc3) sw.intc8=1;
  u8 r; if(sw.intcx||((a&0xFF00)==0xC300&&!sw.slotc3)||(a>=0xC800&&sw.intc8)) r=rom[a-0xC000];
  else if((a&0xFF00)==0xC600) r=p5a[a&255];
  else if((a&0xFF00)==0xC700&&blkn){ static const u8 id[8]={0xEA,0x20,0xEA,0,0xEA,3,0xEA,0x3C}; r=(a&255)<8?id[a&7]:(a&255)==0xFF?0x50:0xEA; }
  else r=video();
  if(a==0xCFFF) sw.intc8=0;
  return r; }
static inline void vivo(u8 v){ if(dc.q7&&dc.q6) d_run(cyc*2+2,v); cyc++; } // cargando en escritura, el 74LS323 ve el bus de cada ciclo
static u8 rd(u16 a){ u8*p=rp[a>>8]; u8 v=p?p[a&255]:a<0xC100?io(a,0,0):cx(a); if(rmon&&!p&&a<0xC100)fprintf(stderr,"IO R %04X=%02X pc=%04X cyc=%llu\n",a,v,PC,(unsigned long long)cyc); vivo(v); return v; }
static void wr(u16 a,u8 v){ if(watchon&&a==watch) fprintf(stderr,"W %04X=%02X pc=%04X cyc=%llu\n",a,v,PC,(unsigned long long)cyc);
  u8*p=wp_[a>>8]; if(p)p[a&255]=v; else if(a<0xC100)io(a,1,v); else cx(a); vivo(v); }
static int laxo=0; // orden "lax 1": avisar de los opcodes no garantizados pero seguir como el chip NCR/GTE
static void cpu_ilegal(u8 op,u16 pc,const char*q){ static int n=0; if(!laxo||n++<20)fprintf(stderr,"OPCODE ILEGAL %02X en %04X: %s\n",op,pc,q); if(!laxo)dead=1; }

static int bloque(void){ // ranura 7: arranque y lectura/escritura de bloques ProDOS a alto nivel
  if(sw.intcx||!blkn) return 0;
  if(PC==0xC700){ for(int i=0;i<512;i++)wp_[8+(i>>8)][i&255]=blk[i]; X=0x70; PC=0x801; return 1; }
  if(PC==0xC750){ u8*z=ram[sw.altzp]; u32 b=z[0x46]|z[0x47]<<8; u16 d=z[0x44]|z[0x45]<<8; A=0; P&=~fC;
    if(z[0x43]!=0x70||b>=blkn/512){ fprintf(stderr,"BLK: cmd=%02X unidad=%02X bloque=%u\n",z[0x42],z[0x43],b); A=0x27; P|=fC; }
    else if(z[0x42]==1) for(int i=0;i<512;i++){ u8*p=wp_[(u16)(d+i)>>8]; if(p)p[(d+i)&255]=blk[b*512+i]; }
    else if(z[0x42]==2) for(int i=0;i<512;i++){ u8*p=rp[(u16)(d+i)>>8]; if(p)blk[b*512+i]=p[(d+i)&255]; }
    else if(z[0x42]==0){ X=blkn/512; Y=blkn/512>>8; } cyc+=2000; u16 r=pull(); r|=pull()<<8; PC=r+1; return 1; }
  return 0; }
static void step(void){ if((PC>>8)==0xC7&&bloque()) return; if(prof)hist[PC]++; u8*p=rp[PC>>8];
  if(p&&!p[PC&255]) fprintf(stderr,"BRK en %04X A=%02X X=%02X Y=%02X S=%02X ramrd=%d\n",PC,A,X,Y,S,sw.ramrd);  // avisa y sigue: la ROM salta al monitor
  cpu_step(); }
static void reset(void){ d_reset(cyc); int t=sw.text,m=sw.mixed; memset(&sw,0,sizeof sw); sw.text=t; sw.mixed=m; sw.lcbank2=1; sw.lcwrite=1; mapa(); S-=3; P=(P|fI)&~fD; cyc+=5; PC=rd(0xFFFC); PC|=rd(0xFFFD)<<8; }
static void encender(const char*pat){ // contenido de la RAM al dar la corriente
  u64 s=1234567; if(!strncmp(pat,"rnd",3)){ s^=strtoull(pat+3,0,10)*0x9E3779B97F4A7C15ull; for(int i=0;i<0x20000;i++)((u8*)ram)[i]=rnd(&s); for(int i=0;i<0x2000;i++)((u8*)lcb1)[i]=rnd(&s); }
  else if(!strcmp(pat,"00")||!strcmp(pat,"ff")) { memset(ram,pat[0]=='f'?255:0,sizeof ram); memset(lcb1,pat[0]=='f'?255:0,sizeof lcb1); }
  else if(!strcmp(pat,"dram")) for(int i=0;i<0x20000;i++)((u8*)ram)[i]=(i&2)?0xFF:0; // tipico de las 4164
  else for(int i=0;i<0x10000;i++){ram[0][i]=(i*7)^(i>>8);ram[1][i]=0xFF^(i*3);}
  A=X=Y=rnd(&s); S=rnd(&s); key=0; memset(pad,0,sizeof pad); sw.text=1; sw.mixed=0; dc.gira=0; reset(); }

// --- salidas
static void shot(const char*fn,int color){ // PPM 560x384 (igual que tools/emu.c)
  static u8 img[384][560][3]; memset(img,0,sizeof img); static const u8 pal[4][3]={{40,210,30},{200,60,230},{235,110,30},{40,140,250}};
  for(int y=0;y<192;y++){ u16 b=(sw.page2&&!sw.store80?0x4000:0x2000)+((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40; u8 px[284]={0},hb[284]={0};
    for(int c=0;c<40;c++){u8 v=ram[0][b+c];for(int k=0;k<7;k++){px[1+c*7+k]=(v>>k)&1;hb[1+c*7+k]=v>>7;}}
    for(int x=0;x<280;x++){ const u8 w[3]={255,255,255}; const u8*col=0; int on=px[x+1];
      if(!color){ if(on)col=w; int o=hb[x+1]; for(int k=0;k<2;k++){int xx=x*2+k+o; if(col&&xx<560)for(int j=0;j<2;j++)memcpy(img[y*2+j][xx],col,3);} continue; }
      if(on){ if(px[x]||px[x+2])col=w; else col=pal[(hb[x+1]?2:0)+((x&1)?0:1)]; }
      else if(px[x]&&px[x+2]&&!((x>0&&px[x-1])||(x<279&&px[x+3])))col=pal[(hb[x+1]?2:0)+((x&1)?1:0)];
      if(col)for(int k=0;k<2;k++)for(int j=0;j<2;j++)memcpy(img[y*2+j][x*2+k],col,3); } }
  FILE*f=fopen(fn,"wb"); if(!f){perror(fn);return;} fprintf(f,"P6\n560 384\n255\n"); fwrite(img,1,sizeof img,f); fclose(f); }
static void wav(const char*fn){ int sr=44100; u64 end=cyc; size_t n=(size_t)((end-spk0)/CPS*sr); short*o=calloc(n+1,2); size_t i=0; int lev=1; double lp=0,hp=0,prev=0; while(i<nspk&&spk[i]<spk0)i++;
  for(size_t s=0;s<n;s++){ double a0=spk0+s*CPS/sr,a1=a0+CPS/sr,acc=0,cur=a0; while(i<nspk&&spk[i]<a1){acc+=lev*((double)spk[i]-cur);cur=spk[i];lev=-lev;i++;} acc+=lev*(a1-cur); acc/=(a1-a0); lp+=0.45*(acc-lp); hp=0.995*(hp+lp-prev); prev=lp; double q=hp*11000; o[s]=(short)(q>32000?32000:q<-32000?-32000:q); }
  FILE*f=fopen(fn,"wb"); if(!f){perror(fn);return;} unsigned dl=n*2,h[11]={0x46464952,36+dl,0x45564157,0x20746d66,16,0x00010001,sr,sr*2,0x00100002,0x61746164,dl}; fwrite(h,4,11,f); fwrite(o,2,n,f); fclose(f); free(o); }
static void texto(void){ int p2=sw.page2&&!sw.store80; printf("+%.*s+ %s%s\n",sw.col80?80:40,"--------------------------------------------------------------------------------",sw.text?"texto":sw.hires?"HGR":"GR",sw.mixed?" mixto":"");
  for(int y=0;y<24;y++){ int b=(p2?0x800:0x400)+((y&7)<<7)+(y>>3)*40; putchar('|'); for(int x=0;x<(sw.col80?80:40);x++){ u8 c=sw.col80?ram[!(x&1)][b+x/2]:ram[0][b+x];
      if(c<0x80){ if(sw.altchar&&c>=0x40&&c<0x60)c='.'; else if(!(sw.altchar&&c>=0x60)){ c&=0x3F; if(c<0x20)c+=0x40; } } else { c&=0x7F; if(c<0x20)c+=0x40; } putchar(c<0x7F?c:' '); } puts("|"); } }

// --- ordenes
static void correr(u64 e){ while(cyc<e&&!dead)step(); }
static void orden_disco(int d,char*l){ Unidad*u=&un[d]; char a[8]="",b[400]=""; double x; sscanf(l,"%7s %399[^\n]",a,b); d_run(cyc*2,0);
  if(!strcmp(a,"load")){ if(d_cargar(u,b))printf("ok\n"); } else if(!strcmp(a,"save")) d_guardar(u,b); else if(!strcmp(a,"check")) d_guardar(u,"-");
  else if(!strcmp(a,"blank")){ d_virgen(u,strcmp(b,"cero")!=0); printf("ok\n"); } else if(!strcmp(a,"eject")) u->hay=0; else if(!strcmp(a,"wp")) u->wp=atoi(b);
  else if(!strcmp(a,"rpm")&&sscanf(b,"%lf",&x)==1) u->rpm=300*(1+x/100); else if(!strcmp(a,"jitter")) d_jitter=atof(b); else if(!strcmp(a,"log")) d_log=atoi(b);
  else if(!strcmp(a,"pos")) printf("pista=%.2f motor=%d gira=%d q6=%d q7=%d reg=%02X wp=%d hay=%d escritos=%llu\n",u->cabeza/4,dc.mot,dc.gira,dc.q6,dc.q7,dc.reg,u->wp,u->hay,(unsigned long long)dc.escritas);
  else printf("disk load|save|check|blank [cero]|eject|wp 0/1|rpm %%|jitter ns|pos|log n\n"); }
static void orden_cinta(char*l){ char a[400]="",*p; if(sscanf(l,"%399s",a)!=1)return;
  if(!strcmp(a,"stop"))t_stop(cyc); else if(!strcmp(a,"play"))t_play(cyc); else if(!strcmp(a,"rewind")){t_stop(cyc);t_ir(cyc,0);} else if(!strcmp(a,"seek"))t_ir(cyc,atof(l+strcspn(l," ")));
  else if(!strcmp(a,"pos")) printf("cinta %.3f/%.3f s %s flancos=%zu/%zu nivel=%d\n",t_pos(cyc),tp.dur,tp.on?"sonando":"parada",tp.i,tp.n,t_nivel(cyc));
  else { t_def(); int auto_=1; for(p=strtok(l+strlen(a)," \n");p;p=strtok(0," \n")){ char*q=strchr(p,'='); if(!q){printf("parametro: %s?\n",p);continue;} *q++=0; double x=atof(q);
      if(!strcmp(p,"speed"))tq.speed=x; else if(!strcmp(p,"gain"))tq.gain=x; else if(!strcmp(p,"vol"))tq.vol=x; else if(!strcmp(p,"noise"))tq.noise=x; else if(!strcmp(p,"hum"))tq.hum=x; else if(!strcmp(p,"dc"))tq.dc=x; else if(!strcmp(p,"ofs"))tq.ofs=x;
      else if(!strcmp(p,"hp"))tq.hp=x; else if(!strcmp(p,"lp"))tq.lp=x; else if(!strcmp(p,"rs"))tq.rs=x; else if(!strcmp(p,"slew"))tq.slew=x; else if(!strcmp(p,"vth"))tq.vth=x; else if(!strcmp(p,"inv"))tq.inv=x?-1:1; else if(!strcmp(p,"ch"))tq.ch=x; else if(!strcmp(p,"interp"))snprintf(tq.interp,8,"%s",q); else if(!strcmp(p,"play"))auto_=x; else printf("parametro: %s?\n",p); }
    tp.on=0; if(t_cargar(a)&&auto_)t_play(cyc); } }
static void escribir(char*l){ int n=0,q=*l=='"'; if(q)l++; for(;*l&&*l!='\n'&&!(q&&*l=='"')&&n<4000;l++){ u8 c=*l; if(c=='\\'){ l++; if(*l=='n')c=13; else if(*l=='e')c=27; else if(*l=='x'){ c=strtol((char[]){l[1],l[2],0},0,16); l+=2; } else c=*l; } cola[n++]=c; }
  c0=0; c1=n; u64 e=cyc+(u64)60e6; while(!dead&&cyc<e&&(c1||(key&0x80)))step(); if(cyc>=e){printf("type: nadie lee el teclado\n");c0=c1=0;} }
static void dirroms(const char*arg0,const char*d){ char p[1024]; const char*s=strrchr(arg0,'/'); for(int k=0;k<2;k++){ const char*fn=k?"disk2_p5a.rom":"apple2e_enh.rom"; if(d)snprintf(p,sizeof p,"%s/%s",d,fn); else snprintf(p,sizeof p,"%.*s%s",s?(int)(s-arg0+1):0,arg0,fn);
    FILE*f=fopen(p,"rb"); if(!f||fread(k?p5a:rom,1,k?256:0x4000,f)!=(size_t)(k?256:0x4000)){ fprintf(stderr,"Falta %s: ejecuta tools/hw/getroms.py\n",p); exit(1); } fclose(f); } }
int main(int c,char**v){ const char*img=0,*pat="emu",*dr=getenv("HWROMS"); int block=0; un[0].rpm=un[1].rpm=300; un[0].rng=88172645463325252ull; un[1].rng=521288629546311ull; dc.sel=0; t_def();
  for(int i=1;i<c;i++){ if(!strcmp(v[i],"block"))block=1; else if(!strcmp(v[i],"floppy"))block=0; else if(!strcmp(v[i],"--ram")&&i+1<c)pat=v[++i]; else if(!strcmp(v[i],"--roms")&&i+1<c)dr=v[++i]; else if(!strcmp(v[i],"--semilla")&&i+1<c)un[0].rng^=strtoull(v[++i],0,10)*0x9E3779B97F4A7C15ull; else img=v[i]; }
  dirroms(v[0],dr); if(img){ if(block){ FILE*f=fopen(img,"rb"); if(!f){perror(img);return 1;} blkn=fread(blk,1,sizeof blk,f); fclose(f); } else if(!d_cargar(&un[0],img))return 1; }
  un[0].cabeza=un[1].cabeza=40; mapa(); encender(pat);
  static char l[8192]; while(fgets(l,sizeof l,stdin)){ char a[400]; int n,m,k; double x;
    if(sscanf(l,"run %d",&n)==1) correr(cyc+(u64)n*CUADRO); else if(sscanf(l,"cyc %d",&n)==1) correr(cyc+n); else if(sscanf(l,"seg %lf",&x)==1) correr(cyc+(u64)(x*CPS));
    else if(sscanf(l,"until %x %d",&n,&m)==2){ u64 e=cyc+(u64)m*CUADRO; int hit=0; do{ step(); if(PC==n){hit=1;break;} }while(cyc<e&&!dead); printf("%s\n",hit?"hit":"timeout"); }
    else if(sscanf(l,"flips %d %d",&n,&m)==2){ u64 e=flips+n, lim=cyc+(u64)m*CUADRO; while(flips<e&&cyc<lim&&!dead)step(); }
    else if(sscanf(l,"key %x",&n)==1) key=n|0x80; else if(sscanf(l,"hold %x",&n)==1){ held=n!=0; if(n){key=n|0x80;trep=cyc+33*CUADRO;} }
    else if(!strncmp(l,"type ",5)) escribir(l+5); else if(!strncmp(l,"textscreen",10)) texto();
    else if(sscanf(l,"joy %d %d",&n,&m)==2){joy[0]=n;joy[1]=m;} else if(sscanf(l,"ruido %d %d",&n,&m)==2){ rui_m=n; rui_a=m; rui_t=cyc; } else if(sscanf(l,"btn %d %d",&n,&m)==2){ if(n>=0&&n<3)btn[n]=m; }
    else if(!strncmp(l,"tape ",5)) orden_cinta(l+5); else if(!strncmp(l,"disk ",5)) orden_disco(0,l+5); else if(!strncmp(l,"disk2 ",6)) orden_disco(1,l+6);
    else if(!strncmp(l,"reset",5)) reset(); else if(!strncmp(l,"power",5)) encender(sscanf(l+5,"%20s",a)==1?a:pat);
    else if(sscanf(l,"shotc %399s",a)==1) shot(a,1); else if(sscanf(l,"shot %399s",a)==1) shot(a,0);
    else if(!strcmp(l,"wav0\n")) spk0=cyc; else if(sscanf(l,"wav %399s",a)==1) wav(a);
    else if(sscanf(l,"peek %x %d",&n,&m)==2){ for(k=0;k<m;k++)printf("%02X ",ram[0][(n+k)&0xFFFF]); printf("\n"); }
    else if(sscanf(l,"peekaux %x %d",&n,&m)==2){ for(k=0;k<m;k++)printf("%02X ",ram[1][(n+k)&0xFFFF]); printf("\n"); }
    else if(sscanf(l,"poke %x %x",&n,&m)==2) ram[0][n&0xFFFF]=m; else if(sscanf(l,"pokeaux %x %x",&n,&m)==2) ram[1][n&0xFFFF]=m;
    else if(sscanf(l,"loadmem %x %399s",&n,a)==2){ FILE*f=fopen(a,"rb"); if(f){ m=fread(ram[0]+(n&0xFFFF),1,0x10000-(n&0xFFFF),f); fclose(f); printf("%d bytes\n",m); } else perror(a); }
    else if(sscanf(l,"cmpmem %x %399s",&n,a)==2){ static u8 b[0x10000]; FILE*f=fopen(a,"rb"); if(!f){perror(a);} else { m=fread(b,1,0x10000-(n&0xFFFF),f); fclose(f); int mal=0,pri=-1,ult=-1; for(k=0;k<m;k++)if(ram[0][n+k]!=b[k]){mal++;if(pri<0)pri=n+k;ult=n+k;} if(mal)printf("DISTINTO: %d de %d bytes, de $%04X a $%04X\n",mal,m,pri,ult); else printf("IGUAL: %d bytes, $%04X-$%04X\n",m,n,n+m-1); } }
    else if(sscanf(l,"dumpmem %399s",a)==1){ FILE*f=fopen(a,"wb"); if(f){ fwrite(ram[0],1,0x10000,f); fwrite(ram[1],1,0x10000,f); fwrite(lcb1,1,sizeof lcb1,f); fclose(f); } else perror(a); } // main 64K, aux 64K, banco 1 de $D000 main y aux
    else if(sscanf(l,"watch %x",&n)==1){watch=n;watchon=1;} else if(sscanf(l,"iolog %d",&n)==1) rmon=n;
    else if(sscanf(l,"lax %d",&n)==1){ laxo=n; if(n)dead=0; }
    else if(!strncmp(l,"regs",4)) printf("PC=%04X A=%02X X=%02X Y=%02X S=%02X P=%02X cyc=%llu flips=%llu dead=%d\n",PC,A,X,Y,S,P,(unsigned long long)cyc,(unsigned long long)flips,dead);
    else if(!strncmp(l,"sw",2)) printf("ramrd=%d ramwrt=%d altzp=%d 80store=%d page2=%d hires=%d text=%d mixed=%d intcx=%d slotc3=%d intc8=%d 80col=%d altchar=%d an3=%d lcread=%d lcbank2=%d lcwrite=%d linea=%d\n",sw.ramrd,sw.ramwrt,sw.altzp,sw.store80,sw.page2,sw.hires,sw.text,sw.mixed,sw.intcx,sw.slotc3,sw.intc8,sw.col80,sw.altchar,sw.an3,sw.lcread,sw.lcbank2,sw.lcwrite,(int)(cyc%CUADRO/65));
    else if(!strncmp(l,"prof",4)){ prof=1; memset(hist,0,sizeof hist);} else if(sscanf(l,"dumpprof %399s",a)==1){ FILE*g=fopen(a,"w"); for(k=0;k<65536;k++)if(hist[k])fprintf(g,"%04X %u\n",k,hist[k]); fclose(g);}
    else if(l[0]!='\n'&&l[0]!='#') printf("orden desconocida: %s",l);
    fflush(stdout); }
  return dead?3:0; }
