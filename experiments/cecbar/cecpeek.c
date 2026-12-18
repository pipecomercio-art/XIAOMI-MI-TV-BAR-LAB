// cecpeek: lee registros CEC del MStar via /dev/mem (solo lectura por defecto)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <fcntl.h>
#include <unistd.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#define RIU_PHYS 0x1F000000UL
#define RIU_SIZE 0x00400000UL
static volatile uint8_t *riu;
static unsigned bank = 0x0600;
static unsigned off(unsigned r){ unsigned a = bank + r; return (a<<1) - (a&1); }
static uint8_t rd(unsigned r){ return riu[off(r)]; }
int main(int argc,char**argv){
  int fd=open("/dev/mem",O_RDONLY|O_SYNC); if(fd<0){perror("open /dev/mem");return 1;}
  riu=mmap(0,RIU_SIZE,PROT_READ,MAP_SHARED,fd,RIU_PHYS); if(riu==MAP_FAILED){perror("mmap");return 1;}
  printf("myaddr reg(0x1104)=0x%02x -> LA=%u\n", rd(0x1104), rd(0x1104)>>4);
  printf("rxflag(0x1123)=0x%02x  len(0x1108)=0x%02x\n", rd(0x1123), rd(0x1108));
  printf("regs 0x1100..0x110f:"); for(unsigned r=0x1100;r<0x1110;r++) printf(" %02x",rd(r)); printf("\n");
  printf("rxbuf 0x1140..0x114f:"); for(unsigned r=0x1140;r<0x1150;r++) printf(" %02x",rd(r)); printf("\n");
  int secs = argc>1?atoi(argv[1]):0; uint8_t last[16]; memset(last,0,16);
  time_t end=time(0)+secs;
  while(time(0)<end){
    uint8_t cur[16]; for(int i=0;i<16;i++) cur[i]=rd(0x1140+i);
    if(memcmp(cur,last,16)){ unsigned n=(rd(0x1108)&0x1f)+1; printf("[%ld] rx len=%u:",(long)time(0),n); for(unsigned i=0;i<n&&i<16;i++) printf(" %02x",cur[i]); printf("\n"); fflush(stdout); memcpy(last,cur,16);}
    usleep(2000);
  }
  return 0;
}
