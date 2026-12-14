#include "wire.h"
#include <math.h>
int main(void){
  float frame[768];
  for(int y=0;y<24;y++)for(int x=0;x<32;x++)
    frame[y*32+x]=(x>=10&&x<=21&&y>=8&&y<=17)?(x<16?52:54):22;
  if(!thermal_emit(stdout,0,0,0,frame)||!thermal_emit(stdout,1,500,1,frame))return 1;
  frame[0]=NAN;
  return thermal_emit(stdout,2,1000,0,frame)?2:0;
}
