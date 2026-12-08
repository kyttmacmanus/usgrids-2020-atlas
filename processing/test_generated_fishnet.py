"""Small synthetic and negative tests; full DE/DC equivalence requires the matched polygons."""
import struct
import unittest

import shapely

from generate_verified_fishnet import EXPECTED, cell_wkb, cells


class FishnetTests(unittest.TestCase):
    def test_known_delaware_cell(self):
        """Recover the first Delaware signed ID, bounds, ring direction and exact native bits."""
        row,col=divmod(-577299743,86400)
        wkb=cell_wkb(row+18720,col)
        polygon=shapely.from_wkb(wkb).geoms[0]
        self.assertEqual(len(wkb),102)
        self.assertFalse(polygon.exterior.is_ccw)
        self.assertEqual(polygon.bounds,(-75.59583333299997,39.837500000000034,-75.59166666699997,39.84166666700003))
        self.assertEqual(struct.unpack_from('<dd',wkb,22),(-75.59166666699997,39.837500000000034))

    def test_unsupported_jurisdiction_fails_before_opening_input(self):
        """Puerto Rico and Minnesota must not inherit the DE/DC selection hypothesis."""
        self.assertEqual(set(EXPECTED),{'DE','DC'})
        for geography in ('AR','AK','MN','PR'):
            with self.assertRaisesRegex(ValueError,'limited to DE and DC'):
                list(cells(geography,'not-a-dataset'))


if __name__=='__main__':
    unittest.main()
