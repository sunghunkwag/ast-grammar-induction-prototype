import unittest
from unittest.mock import patch

from judge import extended as e


class Extended(unittest.TestCase):
    def test_reserved_pair(self):
        original = [bytes([j])*20000 for j in range(9)]
        original[3] = b"a"*11625+b"x"*63
        weather = bytes(range(200))*20
        meta = dict(source=[234,"a"],months=[12,"b"],stream=list(e.continuation.identity(weather)),
                    exact_snapshot=True)
        with patch.object(e,"streams",return_value=original), \
             patch.object(e.continuation,"STREAM",e.continuation.identity(weather)), \
             patch.object(e.continuation,"checked",return_value=(weather,meta)), \
             patch.object(e.continuation,"SOURCE") as src,patch.object(e.continuation,"OUTPUT") as dst:
            src.read_bytes.return_value = b"mock"
            dst.read_bytes.return_value = weather
            for i in (11625,12025):
                data,proof = e.verify_inputs((i,i+200))
                self.assertEqual(data[3][:1024],original[3][:1024])
                self.assertEqual(data[3][i:i+400],weather[i-11625:i-11625+400])
                self.assertEqual(proof["weather"],[i-11625,i-11425,i-11225])
                self.assertEqual(original[3][-63:],b"x"*63)
                for w in set(range(9))-{3}:
                    self.assertEqual(data[w],original[w])
            for pair in ((11225,11425),(11425,11625),(11626,11826),(11625,11925),(15625,15825)):
                with self.assertRaises(ValueError):
                    e.verify_inputs(pair)
            dst.read_bytes.return_value = weather[:-1]
            with self.assertRaises(ValueError):
                e.verify_inputs((11625,11825))
            with self.assertRaises(ValueError):
                e.supplied()
