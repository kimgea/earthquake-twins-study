import math
import unittest

from search import distance, ray_table
from verify import compatible


class Checks(unittest.TestCase):
    def test_joint(self):
        self.assertTrue(compatible([8,10,12],1))
        self.assertFalse(compatible([10,7,13],1))
        self.assertFalse(compatible([8,10,12],.5))

    def test_dateline(self):
        self.assertAlmostEqual(distance((0,179),(0,-179)),2)

    def test_constant_speed_chord(self):
        points = ray_table([(0,10),(2889,10)],33)
        self.assertTrue(points)
        for angle,seconds in points:
            chord = math.sqrt(6371**2+6338**2-2*6371*6338*math.cos(math.radians(angle)))
            self.assertAlmostEqual(seconds,chord/10)
