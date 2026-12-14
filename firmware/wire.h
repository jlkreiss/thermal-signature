// SPDX-License-Identifier: MIT
#ifndef THERMAL_WIRE_H
#define THERMAL_WIRE_H
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
bool thermal_emit(FILE *out,uint64_t seq,uint64_t t_ms,int parity,const float pixels[768]);
#endif
