#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include "snes.h"
#define API __declspec(dllexport)
static Snes *s;
typedef struct {unsigned pc, cycles; unsigned short a,x,y,sp,d; unsigned char b,flags; } Step;
static Step steps[100000];
static int ns,logmode,nb;
static unsigned cur;
static unsigned bus[100000][4], dmaBytes;
void record(Cpu*c){
  cur=c->pc+(c->k<<16);
  if(logmode && ns<100000) steps[ns++]=(Step){cur,(unsigned)s->cycles,c->a,c->x,c->y,c->sp,c->dp,c->db,c->mf*2+c->xf};
}
static void write8(void* m,uint32_t a,uint8_t v){
 if(logmode && nb<99990){unsigned *r=bus[nb++]; r[0]=cur;r[1]=a;r[2]=v;r[3]=ns;}
 if((a&0x40ffff)==0x420b) for(int i=0;i<8;i++)if(v&(1<<i)){
   DmaChannel *d=s->dma->channel+i;
   dmaBytes+=d->size?d->size:65536;
   if(logmode && nb<99990){unsigned *r=bus[nb++];r[0]=cur;r[1]=0x1000000+(d->aBank<<16)+d->aAdr;r[2]=d->size+(d->bAdr<<16);r[3]=s->ppu->vramPointer+(s->vPos<<16);}
 }
 snes_cpuWrite(m,a,v);
}
API int init(unsigned char*rom,int len){
 if(s)snes_free(s);
 s=snes_init();s->cpu->write=write8;
 return snes_loadRom(s,rom,len);
}
API void* ptr(int i){
 void *p[]={s->ram,s->ppu->vram,s->ppu->cgram,s->ppu->oam,steps,bus};
 return p[i];
}
API void frame(int p1,int p2,int mode,unsigned *out){
 s->input1->currentState=p1;s->input2->currentState=p2;
 ns=nb=dmaBytes=0;logmode=mode;
 snes_runFrame(s);
 out[0]=ns;out[1]=nb;out[2]=dmaBytes;out[3]=s->ppu->rangeOver;out[4]=s->ppu->timeOver;out[5]=(unsigned)s->cycles;
}
API void pixels(unsigned char*p){snes_setPixels(s,p);}
API int save(unsigned char*p){return snes_saveState(s,p);}
API int restore(unsigned char*p,int len){return snes_loadState(s,p,len);}
