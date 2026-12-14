# SPDX-License-Identifier: MIT
import json
import unittest
from analyze import N, xy, analyze, decode

def part(seq, t, p, shift=0, tilt=0):
    vals=[(53 + (tilt if x>=16 else -tilt)) if abs(x-15.5-shift)<6 and abs(y-12.5)<5 else 22 for x,y in xy(p)]
    return json.dumps(dict(seq=seq,t_ms=t,parity=p,pixels_c=vals))

class Test(unittest.TestCase):
    def runrows(self,*lines):
        return list(analyze(lines))
    def test_parities_cover_each_pixel_once(self):
        self.assertEqual(N,384)
        self.assertEqual(len(set(xy(0)+xy(1))),768)
    def test_pair(self):
        self.assertEqual(self.runrows(part(0,0,0),part(1,500,1)),[(1,250,"ok",53,53,0)])
    def test_reversed_parity(self):
        self.assertEqual(self.runrows(part(0,0,1),part(1,500,0))[0][2],"ok")
    def test_left_right_sign(self):
        for tilt,expected in [(1,2),(-1,-2)]:
            self.assertEqual(self.runrows(part(0,0,0,tilt=tilt),part(1,500,1,tilt=tilt))[0][-1],expected)
    def test_missing_sequence(self):
        self.assertEqual([x[2] for x in self.runrows(part(0,0,0),part(2,500,1))],["unpaired","unpaired"])
    def test_repeat_and_recover(self):
        rows=self.runrows(part(0,0,0),part(1,500,0),part(2,1000,1))
        self.assertEqual([x[2] for x in rows],["unpaired","ok"])
    def test_large_time_gap(self):
        self.assertEqual(self.runrows(part(0,0,0),part(1,1000,1))[0][2],"unpaired")
    def test_between_halves_movement(self):
        self.assertEqual(self.runrows(part(0,0,0),part(1,500,1,shift=3))[0][2],"movement_suspected")
    def test_between_frames_movement(self):
        rows=self.runrows(part(0,0,0),part(1,500,1),part(2,1000,0,3),part(3,1500,1,3))
        self.assertEqual([x[2] for x in rows],["ok","movement_suspected"])
    def test_bad_pixels(self):
        for samples in ([0], [float("nan")]*384, [True]*384):
            with self.assertRaises(ValueError):
                decode(json.dumps(dict(seq=0,t_ms=0,parity=0,pixels_c=samples)))
    def test_non_monotonic(self):
        self.assertEqual(self.runrows(part(0,100,0),part(1,0,1))[0][2],"nonmonotonic")
    def test_low_contrast(self):
        lines=[json.dumps(dict(seq=i,t_ms=i*500,parity=i,pixels_c=[25]*384)) for i in range(2)]
        self.assertEqual(self.runrows(*lines)[0][2],"weak_silhouette")
    def test_regions_outside_target(self):
        self.assertEqual(self.runrows(part(0,0,0,shift=5),part(1,500,1,shift=5))[0][2],"roi_outside_target")

if __name__ == "__main__":
    unittest.main()
