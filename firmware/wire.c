// SPDX-License-Identifier: MIT
#include <inttypes.h>
#include <math.h>
#include "wire.h"
bool thermal_emit(FILE *out,uint64_t seq,uint64_t t_ms,int parity,const float pixels[768]){
    if(parity!=0&&parity!=1)return false;
    for(int y=0;y<24;y++)for(int x=0;x<32;x++)if((x+y)%2==parity){
        float v=pixels[32*y+x];
        if(!isfinite(v)||v < -40||v > 300)return false;
    }
    fprintf(out,"{\"seq\":%" PRIu64 ",\"t_ms\":%" PRIu64 ",\"parity\":%d,\"pixels_c\":[",seq,t_ms,parity);
    int n=0;
    for(int y=0;y<24;y++)for(int x=0;x<32;x++)if((x+y)%2==parity)
        fprintf(out,"%s%.3f",n++?",":"",pixels[32*y+x]);
    fputs("]}\n",out);
    return !ferror(out);
}
