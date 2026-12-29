// Entrada de cassette ($C060 bit 7). El WAV se convierte de antemano en la lista de ciclos de CPU en que
// cambia el bit, pasando por: remuestreo -> ganancia/recorte/ruido -> DAC (interpolacion sinc) -> volumen, zumbido,
// continua -> condensador de 100 nF + 12k/12k (paso alto de 66 Hz, divisor 1/2) -> MC1458/741 inversor con histeresis
// 12k/1M (disparo a +103/-75 mV en el jack) -> subida limitada (0,5 V/us) hasta el umbral TTL del 74LS251.
#define CPS 1015625.0
#define PASO 4                      // rejilla de calculo en ciclos; los cruces se interpolan dentro de ella
static struct { u64 *e; size_t n,cap,i; int ini,niv,on; u64 t0,resto; double dur; } tp; // resto: posicion en pausa
static struct { double speed,gain,vol,noise,hum,dc,ofs,hp,lp,rs,slew,vth; int inv,ch; char interp[8]; } tq;
static float sincT[1025][32]; static double sincC=-1;
static void sinc_tab(double c){ if(c==sincC)return; sincC=c; for(int p=0;p<=1024;p++){ double s=0; for(int k=0;k<32;k++){ double x=k-15-p/1024.0, w=0.42+0.5*cos(M_PI*x/16.5)+0.08*cos(2*M_PI*x/16.5); // Blackman
    double y=x==0?c:sin(M_PI*x*c)/(M_PI*x); sincT[p][k]=y*w; s+=y*w; } for(int k=0;k<32;k++)sincT[p][k]/=s; } }
static double sinc_at(const float*s,double t){ long i=(long)floor(t); const float*h=sincT[(int)((t-i)*1024+0.5)]; double a=0; s+=i-15; for(int k=0;k<32;k++)a+=s[k]*h[k]; return a; } // s con 64 muestras de margen
static void t_def(void){ memset(&tq,0,sizeof tq); tq.gain=1; tq.vol=1; tq.hp=66.3; tq.slew=0.5; tq.vth=1.3; tq.inv=1; strcpy(tq.interp,"sinc"); }
static float *t_wav(const char*fn,size_t*n,double*sr){ FILE*f=fopen(fn,"rb"); if(!f){perror(fn);return 0;} fseek(f,0,SEEK_END); long l=ftell(f); rewind(f); u8*b=malloc(l); l=fread(b,1,l,f); fclose(f);
  int c=0,bits=0; long d=0,dl=0; *sr=0; if(l>12&&!memcmp(b,"RIFF",4)) for(long p=12;p+8<=l;){ long z=b[p+4]|b[p+5]<<8|b[p+6]<<16|(long)b[p+7]<<24;
    if(!memcmp(b+p,"fmt ",4)){ c=b[p+10]; *sr=b[p+12]|b[p+13]<<8|b[p+14]<<16; bits=b[p+22]; } if(!memcmp(b+p,"data",4)){ d=p+8; dl=z>l-d?l-d:z; break; } p+=8+z+(z&1); }
  if(!d||!c||(bits!=8&&bits!=16)){ fprintf(stderr,"%s: no es un WAV PCM de 8/16 bits\n",fn); free(b); return 0; }
  int by=bits/8; size_t m=dl/(by*c); float*s=calloc(m+128,4); for(size_t i=0;i<m;i++){ double a=0; for(int k=0;k<c;k++){ if(tq.ch&&k!=tq.ch-1)continue; u8*q=b+d+(i*c+k)*by; a+=by==1?(q[0]-128)/128.0:(int16_t)(q[0]|q[1]<<8)/32768.0; } s[64+i]=tq.ch?a:a/c; }
  free(b); *n=m; return s; }
static void t_flanco(u64 t){ if(tp.n==tp.cap){ tp.cap=tp.cap?tp.cap*2:65536; tp.e=realloc(tp.e,tp.cap*8); } tp.e[tp.n++]=t; }
static int t_cargar(const char*fn){ size_t n; double sr; float*s=t_wav(fn,&n,&sr); if(!s)return 0;
  if(tq.rs>0&&tq.rs!=sr){ double r=tq.rs/sr; size_t m=(size_t)(n*r); float*o=calloc(m+128,4); sinc_tab(r<1?r:1); for(size_t i=0;i<m;i++)o[64+i]=sinc_at(s+64,i/r); free(s); s=o; n=m; sr=tq.rs; }
  u64 z=0x9E3779B97F4A7C15ull; for(size_t i=0;i<n;i++){ double v=s[64+i]*tq.gain; if(tq.noise>0){ double g=0; for(int k=0;k<6;k++)g+=(rnd(&z)&0xFFFF)/65536.0-0.5; v+=g*1.414*tq.noise; } s[64+i]=v>1?1:v<-1?-1:v; }
  sinc_tab(1); int lin=!strcmp(tq.interp,"lin"), ret=!strcmp(tq.interp,"hold");
  double dt=PASO/CPS, kh=exp(-2*M_PI*tq.hp*dt), kl=tq.lp>0?1-exp(-2*M_PI*tq.lp*dt):1, l1=0,l2=0,h=0,xa=0,pa=0, vp=tq.vol*0.5;
  const double VH=4.36,VL=-3.16; double vo=VH,tv=0,sl=tq.slew/CPS*1e6; int alto=1,log=1; double esp=-1; // salida del operacional, instante, estado; esp = cruce del umbral TTL pendiente
  tp.n=0; tp.ini=1; double paso=PASO*sr/CPS*(1+tq.speed/100); u64 K=(u64)((n+64)/paso);
  for(u64 k=0;k<K;k++){ double t=k*paso,v; long i=(long)t; if(i>=(long)n)v=0; else if(ret)v=s[64+i]; else if(lin)v=s[64+i]+(t-i)*(s[65+i]-s[64+i]); else v=sinc_at(s+64,t);
    v=tq.dc+(tq.inv<0?-v:v)+(tq.hum?tq.hum*sin(2*M_PI*50*k*dt):0); if(tq.lp>0){ l1+=kl*(v-l1); l2+=kl*(l1-l2); v=l2; }
    if(!k)xa=v; h=kh*(h+v-xa); xa=v; double p=h*vp+tq.ofs, um=alto?VH*0.011858:VL*0.011858; int cruza=alto?p>um:p<um; double ahora=k*(double)PASO;
    if(esp>=0&&esp<=ahora&&!cruza){ t_flanco((u64)ceil(esp)); log=!log; esp=-1; }
    if(cruza){ double te=ahora-PASO*(p!=pa?(p-um)/(p-pa):0); if(te<ahora-PASO)te=ahora-PASO; if(te<tv)te=tv;
      if(esp>=0&&esp<=te){ t_flanco((u64)ceil(esp)); log=!log; } esp=-1;
      double mx=(te-tv)*sl; vo+=alto?mx:-mx; if(vo>VH)vo=VH; if(vo<VL)vo=VL; tv=te; alto=!alto;                       // hacia donde iba hasta ahora
      if(alto!=log) esp=te+fabs(tq.vth-vo)/sl; }
    pa=p; }
  if(esp>=0)t_flanco((u64)ceil(esp));
  free(s); tp.dur=n/sr/(1+tq.speed/100); tp.i=0; tp.niv=tp.ini; tp.resto=0; return 1; }
static int t_nivel(u64 cyc){ if(tp.on){ u64 r=cyc-tp.t0; while(tp.i<tp.n&&tp.e[tp.i]<=r){tp.niv^=1;tp.i++;} } return tp.niv; }
static double t_pos(u64 cyc){ return (tp.on?cyc-tp.t0:tp.resto)/CPS; }
static void t_play(u64 cyc){ if(!tp.on){ tp.t0=cyc-tp.resto; tp.on=1; } }
static void t_stop(u64 cyc){ if(tp.on){ t_nivel(cyc); tp.resto=cyc-tp.t0; tp.on=0; } }
static void t_ir(u64 cyc,double s){ int on=tp.on; tp.on=0; tp.resto=(u64)(s*CPS); tp.i=0; tp.niv=tp.ini; while(tp.i<tp.n&&tp.e[tp.i]<=tp.resto){tp.niv^=1;tp.i++;} if(on)t_play(cyc); }
