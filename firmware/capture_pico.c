// SPDX-License-Identifier: MIT
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <inttypes.h>
#include "pico/stdlib.h"
#include "hardware/i2c.h"
#include "MLX90640_API.h"
#include "wire.h"

#define ADDRESS 0x33
#define STATUS_REG 0x8000
static uint8_t bytes[1664];
static uint16_t eeprom[832], raw[834];
static float temperatures[768];
static paramsMLX90640 calibration;
static uint64_t deadline_us;

static unsigned int remaining(void) {
    uint64_t n=time_us_64();
    return n >= deadline_us ? 0u : (unsigned int)(deadline_us-n);
}

int MLX90640_I2CRead(uint8_t addr, uint16_t reg, uint16_t words, uint16_t *out) {
    uint8_t req[2]={reg>>8,reg&255};
    unsigned int t=remaining();
    if (!t || !words || words > sizeof(bytes)/2) return -1;
    if (i2c_write_timeout_us(i2c0,addr,req,2,true,t)!=2) return -1;
    t=remaining();
    if (!t || i2c_read_timeout_us(i2c0,addr,bytes,2*words,false,t)!=2*words) return -1;
    for (unsigned int i=0;i<words;i++) out[i]=((uint16_t)bytes[2*i]<<8)|bytes[2*i+1];
    return 0;
}
int MLX90640_I2CWrite(uint8_t addr,uint16_t reg,uint16_t value) {
    uint8_t b[4]={reg>>8,reg&255,value>>8,value&255};
    unsigned int t=remaining();
    return t && i2c_write_timeout_us(i2c0,addr,b,4,false,t)==4 ? 0 : -1;
}
void MLX90640_I2CInit(void) {}
void MLX90640_I2CFreqSet(int freq) {(void)freq;}
int MLX90640_I2CGeneralReset(void) {return -1;}

static void log_error(uint64_t seq, uint64_t t, const char *why) {
    printf("{\"seq\":%" PRIu64 ",\"t_ms\":%" PRIu64 ",\"error\":\"%s\"}\n",seq,t,why);
}

int main(void) {
    stdio_init_all();
    sleep_ms(1500);
    i2c_init(i2c0,400000);
    gpio_set_function(4,GPIO_FUNC_I2C);
    gpio_set_function(5,GPIO_FUNC_I2C);
    // External 3.3 V pull-ups provided by the selected breakout.
    deadline_us=time_us_64()+500000;
    if (MLX90640_DumpEE(ADDRESS,eeprom)<0 ||
        MLX90640_ExtractParameters(eeprom,&calibration)!=0 ||
        MLX90640_SetChessMode(ADDRESS)!=0 ||
        MLX90640_SetRefreshRate(ADDRESS,2)!=0 ||
        MLX90640_GetCurMode(ADDRESS)!=1 || MLX90640_GetRefreshRate(ADDRESS)!=2) {
        log_error(0,time_us_64()/1000,"sensor_setup_failed");
        return 1;
    }
    // First bench avoids unvalidated single-subpage bad-pixel interpolation.
    if (calibration.brokenPixels[0]!=0xffff || calibration.outlierPixels[0]!=0xffff) {
        log_error(0,time_us_64()/1000,"factory_bad_pixel_unsupported");
        return 1;
    }
    uint64_t seq=0, last=time_us_64();
    for (;;) {
        uint16_t status=0;
        deadline_us=time_us_64()+15000;
        const int sr=MLX90640_I2CRead(ADDRESS,STATUS_REG,1,&status);
        if(sr || time_us_64()-last>1500000){
            log_error(seq++,time_us_64()/1000,sr?"status_io_error":"data_ready_timeout");
            last=time_us_64(); sleep_ms(100); continue;
        }
        if(!(status&8u)){sleep_ms(3);continue;}
        const uint64_t ms=time_us_64()/1000;
        last=time_us_64();
        for(unsigned i=0;i<834;i++)raw[i]=0x7fff;
        for(unsigned i=0;i<768;i++)temperatures[i]=NAN;
        deadline_us=time_us_64()+150000;
        int pg=MLX90640_GetFrameData(ADDRESS,raw);
        uint16_t after=0;
        const int complete=(pg==0||pg==1) && (unsigned)pg==(status&1u) &&
            (raw[832]&0x1000u) && raw[768]!=0x7fffu &&
            !MLX90640_I2CRead(ADDRESS,STATUS_REG,1,&after) && !(after&8u);
        if(!complete){log_error(seq++,ms,"subpage_unreliable");continue;}
        // Both constants are provisional radiometric settings, not measured truth.
        MLX90640_CalculateTo(raw,&calibration,THERMAL_EMISSIVITY,
                            THERMAL_REFLECTED_C,temperatures);
        if(!thermal_emit(stdout,seq,ms,pg,temperatures))
            log_error(seq,ms,"invalid_pixel_data");
        seq++;
    }
}
