// cecbar: hace que la Xiaomi (MStar) se presente por HDMI-CEC como Sistema de Audio (LA 5)
// y traduce el volumen del control del TV a teclas de volumen locales.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <time.h>
#include <sys/mman.h>
#include <sys/time.h>
#define EV_KEY 1
#define EV_SYN 0
#define KEY_VOLUMEUP 115
#define KEY_VOLUMEDOWN 114
#define KEY_MUTE 113
struct ie{uint32_t sec,usec;uint16_t type,code;int32_t value;};
#define RIU_PHYS 0x1F000000UL
#define RIU_SIZE 0x00400000UL
static volatile uint8_t *riu; static unsigned bank=0x0600;
static unsigned MYLA=5; static unsigned PA=0x3000; static int verbose=1; static int keyfd=-1;
static unsigned off(unsigned r){unsigned a=bank+r;return (a<<1)-(a&1);}
static uint8_t rd(unsigned r){return riu[off(r)];}
static void wr(unsigned r,uint8_t v){riu[off(r)]=v;}
static void msleep(int ms){usleep(ms*1000);}
static double now(void){struct timeval t;gettimeofday(&t,0);return t.tv_sec+t.tv_usec/1e6;}
static void setla(unsigned la){wr(0x1104,(rd(0x1104)&0x0f)|(la<<4));}
static int tx(unsigned dest,int opcode,const uint8_t*ops,unsigned n){
  wr(0x1125,0x0e); wr(0x1125,0);
  wr(0x1130,(MYLA<<4)|dest);
  unsigned tries;
  if(opcode<0){ wr(0x1131,0); wr(0x1100,0); tries=5; }
  else { wr(0x1131,opcode); for(unsigned i=0;i<n;i++) wr(0x1132+i,ops[i]); wr(0x1100,n+1); tries=(n+2)*4; }
  msleep(20); int st=0;
  for(unsigned i=0;i<=tries;i++){ msleep(10); st=rd(0x1123)&0x0e; if(st) break; }
  wr(0x1125,0x0e); wr(0x1125,0);
  if(verbose){printf("TX %X->%X op=%02x len=%u st=%02x\n",MYLA,dest,opcode&0xff,n,st);fflush(stdout);}
  return st;
}
static int STEP=3;
static void key1(int code);
static void key(int code){ int i; for(i=0;i<(code==113?1:STEP);i++){ key1(code); usleep(15000);} }
static void key1(int code){
  if(keyfd<0) return; struct ie ev[4]; memset(ev,0,sizeof ev);
  ev[0].type=EV_KEY; ev[0].code=code; ev[0].value=1; ev[1].type=EV_SYN;
  ev[2].type=EV_KEY; ev[2].code=code; ev[2].value=0; ev[3].type=EV_SYN;
  write(keyfd,ev,sizeof ev);
}
static int vol=50, muted=0;
static void report_audio(unsigned dest){ uint8_t b=(muted?0x80:0)|(vol&0x7f); tx(dest,0x7A,&b,1); }
static void announce(void){
  uint8_t pa[3]={PA>>8,PA&0xff,5}; tx(0xF,0x84,pa,3);
  uint8_t v[3]={0,0,0}; tx(0xF,0x87,v,3);
  uint8_t on=1; tx(0xF,0x72,&on,1);
  tx(0x0,0xC0,0,0); // Initiate ARC
}
int main(int argc,char**argv){
  int secs=argc>1?atoi(argv[1]):0; // 0 = siempre
  if(argc>2) PA=strtoul(argv[2],0,16);
  if(argc>3) STEP=atoi(argv[3]);
  int fd=open("/dev/mem",O_RDWR|O_SYNC); if(fd<0){perror("mem");return 1;}
  riu=mmap(0,RIU_SIZE,PROT_READ|PROT_WRITE,MAP_SHARED,fd,RIU_PHYS); if(riu==MAP_FAILED){perror("mmap");return 1;}
  { int e; char p[64],nm[128]; for(e=0;e<16&&keyfd<0;e++){ snprintf(p,64,"/sys/class/input/event%d/device/name",e); FILE*f=fopen(p,"r"); if(!f) continue; nm[0]=0; fgets(nm,128,f); fclose(f); if(strstr(nm,"IR Receiver")){ snprintf(p,64,"/dev/input/event%d",e); keyfd=open(p,O_WRONLY);} } if(keyfd<0) keyfd=open("/dev/input/event1",O_WRONLY); }
  printf("LA antes=%u mask(0x1126)=%02x PA=%04x keyfd=%d\n",rd(0x1104)>>4,rd(0x1126),PA,keyfd);
  wr(0x1126,0x1f); // enmascarar interrupciones: tvos deja de leer RX
  setla(MYLA);
  printf("poll TV st=%02x\n",tx(0,-1,0,0));
  announce();
  double end=secs?now()+secs:1e18, lastann=now();
  while(now()<end){
    if((rd(0x1104)>>4)!=MYLA) setla(MYLA);
    if(rd(0x1126)!=0x1f) wr(0x1126,0x1f);
    if(rd(0x1123)&1){
      unsigned n=(rd(0x1108)&0x1f)+1; uint8_t m[20]; for(unsigned i=0;i<n&&i<16;i++) m[i]=rd(0x1140+i);
      wr(0x1125,0x11); wr(0x1125,0); wr(0x1122,0xff);
      unsigned src=m[0]>>4, dst=m[0]&0xf; int op=n>1?m[1]:-1;
      if(verbose){printf("RX %X->%X:",src,dst);for(unsigned i=0;i<n;i++)printf(" %02x",m[i]);printf("\n");fflush(stdout);}
      if(dst!=MYLA && dst!=0xF) continue;
      int bcast=(dst==0xF);
      switch(op){
        case 0x44: if(n>2){ if(m[2]==0x41){key(KEY_VOLUMEUP); if(vol<100)vol+=2; muted=0;}
                             else if(m[2]==0x42){key(KEY_VOLUMEDOWN); if(vol>0)vol-=2;}
                             else if(m[2]==0x43){key(KEY_MUTE); muted=!muted;} }
                   if(!bcast) report_audio(src); break;
        case 0x45: break;
        case 0x71: report_audio(src); break;
        case 0x7D: { uint8_t s=1; tx(src,0x7E,&s,1); } break;
        case 0x70: { uint8_t s=1; tx(0xF,0x72,&s,1); } break;
        case 0xC3: tx(src,0xC0,0,0); break;
        case 0xC4: tx(src,0xC5,0,0); break;
        case 0xC1: case 0xC2: break;
        case 0x83: { uint8_t pa[3]={PA>>8,PA&0xff,5}; tx(0xF,0x84,pa,3);} break;
        case 0x46: { const char*nm="Mi TV Bar"; tx(src,0x47,(const uint8_t*)nm,strlen(nm)); } break;
        case 0x8F: { uint8_t p=0; tx(src,0x90,&p,1);} break;
        case 0x9F: { uint8_t v=5; tx(src,0x9E,&v,1);} break;
        case 0x8C: { uint8_t v[3]={0,0,0}; tx(0xF,0x87,v,3);} break;
        case 0xA4: { uint8_t sad[3]={0x09,0x07,0x07}; tx(src,0xA3,sad,3);} break;
        case 0x36: if(verbose){printf("(ignoro Standby)\n");} break;
        case -1: break;
        default: if(!bcast && op>=0){ uint8_t fa[2]={(uint8_t)op,0}; tx(src,0x00,fa,2);} break;
      }
    }
    if(now()-lastann>60){ uint8_t pa[3]={PA>>8,PA&0xff,5}; tx(0xF,0x84,pa,3); lastann=now(); }
    usleep(1000);
  }
  wr(0x1126,0x1e); setla(3);
  printf("fin: LA restaurada a 3, interrupciones restauradas\n");
  return 0;
}
