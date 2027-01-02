import unittest
import numpy as np

from spectrum import resolution


class Resolution(unittest.TestCase):
    def test_repeated_panels_and_width_choices(self):
        q = np.full((16,9,2,191,3),1600.)
        q[:,:,1,182,2] = 1000.
        q[:,:,1,183,2] = 500.
        b = np.full((9,16,3,2),900_000_000)
        b[:,0] = 100_000_000
        w = np.full((9,8),8)
        w[:,:2] = 2
        a = dict(costs=q)
        x = dict(bounds=b,widths=w)
        data = resolution.rows(a,x)
        self.assertEqual(len(data),18)
        self.assertEqual([r[2] for r in data[:4]],[90.,30.,90.,10.])
        self.assertIn("nine destinations",resolution.render(a,x))
