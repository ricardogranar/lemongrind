// Disk II a nivel de flujo: controladora (9334 + secuenciador + registro 74LS323 + 556) y unidad Shugart
// (motor con inercia, 4 fases, medias pistas, AGC del MC3470). El secuenciador corre a 2 pasos por ciclo
// de CPU: el paso 2n (fase 1) y el 2n+1 (fase 0, cuando la CPU pone o recoge el dato del ciclo n).
// El plato guarda un bit por ranura angular de medio ciclo: 1 = inversion de flujo.
#define RAN 406250                 // ranuras por vuelta a 300 rpm: 200 ms x 2,03125 MHz
#define NQ 160                     // cuartos de pista
#define T2(ms) ((u64)((ms)*2031.25))
typedef struct { u8 *q; int hay,wp; double cabeza,rpm; u64 pos,rng; u32 desde,vel; int pend; } Unidad; // pos y vel en 16.16
static Unidad un[2]; static double d_jitter=0; static int d_log=0;
static struct { u8 reg,est,fases,q6,q7,mot,sel; u64 t,ton,toff,tmec; int gira,pendw; u64 escritas; } dc;
#define BIT(p,i) ((p)[(i)>>3]>>((i)&7)&1)
static u32 rnd(u64*s){ *s^=*s<<13; *s^=*s>>7; *s^=*s<<17; return *s>>16; }

// --- secuenciador logico (diagrama de estados de Sather, fig. 9.11)
typedef struct { u8 reg,est; } Lss;
static inline void lss(u8*reg,u8*est,int pulso,int q6,int q7,int wp,u8 bus){
  static const char SIG[4][17]={"1234567892B5D0F4","12DDDDDDDDCDDDFD","132456789ABCAEFE","1304DDDDDDDDDEFE"}, // [QA*2+pulso]
                    CMD[4][17]={"8D88888889D998DD","8D88888888D998DD","8888888888880880","8888888888888880"};
  int s=*est,qa=*reg>>7; char c;
  if(q7){ *est=(s&7)==7?(s&8)^(qa<<3):s+1; c=(s&7)==2?(q6?'B':'9'):'8'; }   // escribir: 8 pasos por celda; bit 1 = cambia la señal
  else if(q6){ *est=0; c='A'; }                                              // cargar en lectura: proteccion de escritura
  else { c=SIG[qa*2+pulso][s]; *est=c<='9'?c-'0':c-'A'+10; c=CMD[qa*2+pulso][s]; }
  switch(c){ case '0':*reg=0;break; case '9':*reg<<=1;break; case 'D':*reg=*reg<<1|1;break; case 'A':*reg=*reg>>1|(wp?0x80:0);break; case 'B':*reg=bus;break; } }

// --- mecanica
static void d_mecanica(void){ // mueve el cabezal hacia el equilibrio de los imanes: 1/4 de pista cada 1,2 ms
  static const signed char EQ[16]={-1,0,2,1,4,-1,3,2,6,7,-1,0,5,6,4,-1};
  Unidad*u=&un[dc.sel]; double ms=(dc.t-dc.tmec)/2031.25; dc.tmec=dc.t; int e=EQ[dc.fases]; if(e<0||!dc.gira||ms<=0) return;
  double d=e-u->cabeza; d-=8*floor(d/8+0.5); if(d<-3.9||d>3.9) return; double m=ms/1.2;   // enfrentado: no se mueve
  u->cabeza+=d>m?m:d<-m?-m:d; if(u->cabeza<0)u->cabeza=0; if(u->cabeza>NQ-1)u->cabeza=NQ-1; }
static void d_velocidad(void){ // arranca en 300 ms y para en 200 ms; el 556 mantiene el motor 1 s
  for(int i=0;i<2;i++){ Unidad*u=&un[i]; double k=0; if(dc.gira&&i==dc.sel){ k=(dc.t-dc.ton)/(double)T2(300); if(k>1)k=1; } u->vel=(u32)(65536*k*u->rpm/300); } }

static void d_run(u64 hasta,u8 bus){ // adelanta el secuenciador hasta el paso indicado (sin incluirlo)
  while(dc.t<hasta){
    if(dc.gira&&!dc.mot&&dc.t>=dc.toff+T2(1000)){ d_mecanica(); dc.gira=0; dc.est=0; }
    if(!dc.gira){ dc.t=hasta; dc.tmec=hasta; return; }
    u64 fin=dc.t+1024; if(fin>hasta)fin=hasta; if(!dc.mot&&fin>dc.toff+T2(1000))fin=dc.toff+T2(1000);
    d_mecanica(); d_velocidad(); Unidad*u=&un[dc.sel]; int q=(int)(u->cabeza+0.5), esc=dc.q7&&u->hay&&!u->wp; u8*p=u->q?u->q+q*(RAN/8+1):0;
    for(;dc.t<fin;dc.t++){
      u32 a=u->pos>>16; u->pos+=u->vel; u32 b=u->pos>>16; int pulso=0;
      if(b>=RAN){ u->pos-=(u64)RAN<<16; }
      u8 antes=dc.est;
      if(!dc.q7){ if(p&&u->hay) for(;a<b;a++) if(BIT(p,a>=RAN?a-RAN:a)) pulso=1;
        u->desde=pulso?0:u->desde+1;
        if(u->desde>28&&(rnd(&u->rng)&255)<10) pulso=1;                     // sin flujo ~14 us: el AGC del MC3470 inventa pulsos
        if(d_jitter>0&&(pulso||u->pend)){ // desplazamiento aleatorio de picos
          if(pulso){ double g=0; for(int k=0;k<4;k++)g+=(rnd(&u->rng)&0xFFFF)/65536.0-0.5; u->pend=4+(int)floor(g*1.73*d_jitter/492.3+0.5); if(u->pend<1)u->pend=1; pulso=0; }
          else if(--u->pend==0) pulso=1; } }
      lss(&dc.reg,&dc.est,pulso,dc.q6,dc.q7,u->hay&&u->wp,bus);
      if(esc){ int cambia=dc.pendw|((antes^dc.est)>>3&1); dc.escritas++;                // la cabeza borra y escribe tambien los cuartos vecinos
        for(;a<b;a++){ u32 i=a>=RAN?a-RAN:a; for(int k=q?-1:0;k<2&&q+k<NQ;k++){ u8*w=p+k*(RAN/8+1)+(i>>3); *w&=~(1<<(i&7)); if(cambia)*w|=1<<(i&7); } cambia=0; } dc.pendw=cambia; } } } }

static u8 d_io(u64 cyc,u8 lo,int wr,u8 v,u8 flota){ // acceso de la CPU a $C080-$C08F,X en el ciclo cyc
  d_run(cyc*2+1,v); d_mecanica(); int on=lo&1;
  switch(lo>>1&7){
    case 4: if(on){ if(!dc.gira){dc.gira=1;dc.ton=dc.t;} else if(!dc.mot&&d_log>1)fprintf(stderr,"DISK motor sigue\n"); } else if(dc.mot)dc.toff=dc.t; dc.mot=on; break;
    case 5: dc.sel=on; break; case 6: dc.q6=on; break; case 7: dc.q7=on; break;
    default: { int f=1<<(lo>>1&3); dc.fases=on?dc.fases|f:dc.fases&~f; } }
  (void)wr; d_run(cyc*2+2,v); return on?flota:dc.reg; }
static void d_reset(u64 cyc){ d_run(cyc*2,0); d_mecanica(); if(dc.mot)dc.toff=dc.t; dc.fases=dc.q6=dc.q7=dc.mot=dc.sel=0; }

// --- disquetes
static const u8 NIB[64]={0x96,0x97,0x9A,0x9B,0x9D,0x9E,0x9F,0xA6,0xA7,0xAB,0xAC,0xAD,0xAE,0xAF,0xB2,0xB3,0xB4,0xB5,0xB6,0xB7,0xB9,0xBA,0xBB,0xBC,0xBD,0xBE,0xBF,0xCB,0xCD,0xCE,0xCF,0xD3,
  0xD6,0xD7,0xD9,0xDA,0xDB,0xDC,0xDD,0xDE,0xDF,0xE5,0xE6,0xE7,0xE9,0xEA,0xEB,0xEC,0xED,0xEE,0xEF,0xF2,0xF3,0xF4,0xF5,0xF6,0xF7,0xF9,0xFA,0xFB,0xFC,0xFD,0xFE,0xFF};
static const u8 DOS[16]={0,7,14,6,13,5,12,4,11,3,10,2,9,1,8,15}, PRO[16]={0,8,1,9,2,10,3,11,4,12,5,13,6,14,7,15}; // sector fisico -> posicion en .dsk / .po
static int es_po(const char*f){ int n=strlen(f); return n>3&&!strcmp(f+n-3,".po"); }
static void d_virgen(Unidad*u,int ruido){ u64 s=u->rng|1; if(!u->q)u->q=malloc(NQ*(RAN/8+1)); memset(u->q,0,NQ*(RAN/8+1));
  if(ruido) for(int q=0;q<NQ;q++){ u8*p=u->q+q*(RAN/8+1); for(u32 i=0;i<RAN;i+=3+rnd(&s)%45) p[i>>3]|=1<<(i&7); }
  u->hay=1; u->wp=0; u->rng=s; }
static u8*g_p; static double g_i,g_c;
static void g_nib(u8 v,int sync){ for(int k=0;k<8;k++){ if(v>>(7-k)&1){ u32 i=(u32)g_i; if(i<RAN)g_p[i>>3]|=1<<(i&7); } g_i+=g_c; } if(sync)g_i+=2*g_c; }
static void g_44(u8 v){ g_nib(v>>1|0xAA,0); g_nib(v|0xAA,0); }
static int d_cargar(Unidad*u,const char*fn){ static u8 im[143360]; FILE*f=fopen(fn,"rb"); if(!f){perror(fn);return 0;} int n=fread(im,1,sizeof im,f); fclose(f); if(n!=143360){fprintf(stderr,"%s: no mide 143360 bytes\n",fn);return 0;}
  d_virgen(u,0); const u8*ord=es_po(fn)?PRO:DOS; const int pre=22; // celdas: 16 x (22 sync x10 + 14x8 + 6 sync x10 + 349x8), estiradas hasta la vuelta
  g_c=(double)RAN/(16*(pre*10+112+60+2792));
  for(int t=0;t<35;t++){ g_p=u->q+t*4*(RAN/8+1); g_i=0;
    for(int s=0;s<16;s++){ u8*d=im+t*4096+ord[s]*256, b[343]; int i;
      for(i=0;i<pre;i++)g_nib(0xFF,1); g_nib(0xD5,0);g_nib(0xAA,0);g_nib(0x96,0); g_44(254);g_44(t);g_44(s);g_44(254^t^s); g_nib(0xDE,0);g_nib(0xAA,0);g_nib(0xEB,0);
      for(i=0;i<6;i++)g_nib(0xFF,1); g_nib(0xD5,0);g_nib(0xAA,0);g_nib(0xAD,0);
      for(i=0;i<86;i++){ int x=0; for(int k=0;k<3;k++){ int j=i+86*k; u8 w=j<256?d[j]:0; x|=((w&1)<<1|(w>>1&1))<<(2*k); } b[i]=x; }
      for(i=0;i<256;i++)b[86+i]=d[i]>>2; u8 a=0; for(i=0;i<342;i++){ g_nib(NIB[b[i]^a],0); a=b[i]; } g_nib(NIB[a],0); g_nib(0xDE,0);g_nib(0xAA,0);g_nib(0xEB,0); }
    if(t)memcpy(g_p-(RAN/8+1),g_p,RAN/8+1); memcpy(g_p+(RAN/8+1),g_p,RAN/8+1); }
  return 1; }
// Lee las pistas con el mismo secuenciador que la controladora y las decodifica. Devuelve sectores buenos (0-560).
static int d_guardar(Unidad*u,const char*fn){ static u8 im[143360], nb[20000]; static u8 val[256]; memset(im,0,sizeof im); memset(val,0xFF,256); for(int i=0;i<64;i++)val[NIB[i]]=i;
  const u8*ord=es_po(fn)?PRO:DOS; int ok=0,malos=0; if(!u->q){printf("sin disco\n");return 0;}
  for(int t=0;t<35;t++){ u8*p=u->q+t*4*(RAN/8+1),reg=0,est=0; int n=0,vis=0,qa=0; u32 desde=0;
    for(u32 i=0;i<RAN*2+RAN/4;i++){ int pu=BIT(p,i%RAN); desde=pu?0:desde+1; if(desde>28&&(rnd(&u->rng)&255)<10)pu=1; lss(&reg,&est,pu,0,0,0,0); if((reg>>7)&&!qa&&n<20000)nb[n++]=reg; else if((reg>>7)&&n)nb[n-1]=reg; qa=reg>>7; }
    for(int i=0;i+400<n;i++){ if(nb[i]!=0xD5||nb[i+1]!=0xAA||nb[i+2]!=0x96) continue;
#define G44(k) ((nb[i+k]<<1|1)&nb[i+k+1])
      int vol=G44(3),tr=G44(5),se=G44(7),ck=G44(9); if((vol^tr^se)!=ck||tr!=t||se>15||nb[i+11]!=0xDE||nb[i+12]!=0xAA){ if(d_log)printf("p%d cabecera mala v%d t%d s%d\n",t,vol,tr,se); malos++; continue; }
      int j=i+13; while(j<i+13+24&&!(nb[j]==0xD5&&nb[j+1]==0xAA&&nb[j+2]==0xAD))j++; if(j>=i+13+24||j+349>n){ if(j+349<=n){malos++; if(d_log)printf("p%d s%d sin datos\n",t,se);} continue; }
      u8 b[343],a=0; int mal=0; for(int k=0;k<343;k++){ u8 w=val[nb[j+3+k]]; if(w==0xFF)mal=1; a^=w; b[k]=a; } if(b[342]!=0||mal||nb[j+346]!=0xDE||nb[j+347]!=0xAA){ malos++; if(d_log)printf("p%d s%d checksum malo\n",t,se); continue; }
      u8*d=im+t*4096+ord[se]*256; for(int k=0;k<256;k++){ int x=b[k%86]>>(2*(k/86)); d[k]=b[86+k]<<2|(x&1)<<1|(x>>1&1); }
      if(!(vis>>se&1)){vis|=1<<se;ok++;} } 
    if(vis!=0xFFFF)printf("pista %d: faltan sectores (mascara %04X)\n",t,vis); }
  if(fn[0]!='-'){ FILE*f=fopen(fn,"wb"); if(!f){perror(fn);return 0;} fwrite(im,1,sizeof im,f); fclose(f); }
  printf("%d/560 sectores correctos, %d lecturas malas\n",ok,malos); return ok; }
