# SPDX-License-Identifier: MIT
"""Offline analysis of calibrated MLX90640 chess-mode subpages."""
import csv
import json
import math
import sys
from statistics import median

W, H = 32, 24
N = W * H // 2

def xy(parity):
    return [(x,y) for y in range(H) for x in range(W) if (x+y)%2==parity]

def decode(line):
    d = json.loads(line)
    if not isinstance(d, dict):
        raise ValueError("object required")
    s,t,p = (d[k] for k in ("seq","t_ms","parity"))
    vals = d["pixels_c"]
    if any(type(x) is not int or x < 0 for x in (s,t,p)) or p not in (0,1):
        raise ValueError("invalid sequence, time or parity")
    if not isinstance(vals,list) or len(vals)!=N or any(
        type(x) not in (int,float) or not math.isfinite(x) or not -40 <= x <= 300 for x in vals
    ):
        raise ValueError("invalid thermal pixels")
    return s,t,p,dict(zip(xy(p),vals))

def centroid(pixels, threshold):
    hot=[(x,y) for (x,y),t in pixels.items() if t >= threshold]
    if len(hot)<18:
        raise ValueError("weak_silhouette")
    return tuple(sum(z)/len(hot) for z in zip(*hot))

def upper_region(f, side):
    xs=range(12,15) if side=="left" else range(17,20)
    return median(f[x,y] for y in range(10,15) for x in xs)

def analyze(lines, hot_c=35, max_gap=750, max_shift=1.5):
    """Fixed central fixture: 35 C is a synthetic-demo mask, not a sensor calibration."""
    pending=None
    anchor=None
    last=None
    for line in lines:
        if not line.strip():
            continue
        try:
            s,t,p,pix=decode(line)
        except (ValueError, KeyError, TypeError, OverflowError):
            pending=None
            yield ("","","invalid_input","","","")
            continue
        if last is not None and (s<=last[0] or t<=last[1]):
            pending=None
            yield (s,t,"nonmonotonic","","","")
            continue
        last=(s,t)
        if pending is None:
            pending=(s,t,p,pix)
            continue
        s0,t0,p0,pix0=pending
        if s!=s0+1 or t-t0>max_gap or p==p0:
            pending=(s,t,p,pix)
            yield (s0,t0,"unpaired","","","")
            continue
        pending=None
        mid=(t0+t)//2
        try:
            c0,c1=(centroid(a,hot_c) for a in (pix0,pix))
        except ValueError:
            yield (s,mid,"weak_silhouette","","","")
            continue
        center=tuple((a+b)/2 for a,b in zip(c0,c1))
        if math.dist(c0,c1)>max_shift or (anchor is not None and math.dist(center,anchor)>max_shift):
            yield (s,mid,"movement_suspected","","","")
            continue
        merged={**pix0,**pix}
        # Reject if the fixture does not place both selected regions inside warm material.
        if any(merged[x,y]<hot_c for y in range(10,15) for x in (12,13,14,17,18,19)):
            yield(s,mid,"roi_outside_target","","","")
            continue
        if anchor is None:
            anchor=center
        left,right=(upper_region(merged,k) for k in ("left","right"))
        yield (s,mid,"ok",round(left,3),round(right,3),round(right-left,3))
    if pending is not None:
        yield (pending[0],pending[1],"unpaired","","","")

def main():
    if len(sys.argv)!=2:
        raise SystemExit("usage: python analyze.py capture.jsonl")
    writer=csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(("seq_last","time_ms","quality","left_c","right_c","right_minus_left_c"))
    with open(sys.argv[1],encoding="utf-8") as f:
        writer.writerows(analyze(f))

if __name__=="__main__":
    main()
