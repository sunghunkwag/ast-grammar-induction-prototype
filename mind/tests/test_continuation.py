"""Synthetic fixed-width weather rows only. No data, network or training required."""
from pathlib import Path
import struct
import unittest
from unittest.mock import patch

from worlds import continuation as c


def row(field,index,year=2016,month=2,flags=None):
    flags = flags or {}
    records = "".join(f"{v:5d}"+flags.get(d,"  A")
                      for d,v in enumerate([index]*31,1))
    return f"{c.STATION}{year:04d}{month:02d}{field}{records}\n".encode("ascii")


class Continuation(unittest.TestCase):
    def test_calendar_station_order_and_period(self):
        data = b"".join(row(k,v) for k,v in zip(c.FIELDS,(2,10,-8,14)))
        other = row("TMAX",50,2015)+row("AWND",90,2026)+row("SNOW",1)
        lines = list(reversed(data.splitlines(keepends=True)))
        subset,stream,years,skipped = c.extract(other+b"".join(lines)+data)
        self.assertEqual(subset,b"".join(sorted(lines)))
        self.assertEqual(stream,struct.pack("<4h",2,10,-8,14)*29)
        self.assertEqual(sum(years.values()),29)
        self.assertEqual(len(skipped),3653-29)
        self.assertNotIn("2016-02-29",skipped)
        self.assertIn("2016-03-01",skipped)

    def test_missing_and_quality(self):
        data = b"".join(row(k,0,year=2017,flags={1:" XZ",2:"T A",3:"  B"}) for k in c.FIELDS)
        _,stream,years,skipped = c.extract(data)
        self.assertEqual(len(stream),27*8)
        self.assertEqual(years[2017],27)
        self.assertEqual(skipped["2017-02-01"],[k+" flagged" for k in c.FIELDS])
        partial = row("PRCP",-9999)+row("TMAX",3)+row("TMIN",0)
        self.assertEqual(c.extract(partial)[3]["2016-02-17"],["PRCP missing","AWND missing"])

    def test_conflicts_fail(self):
        source = row("AWND",8)
        for malformed in (source+row("AWND",9),source[:-3],b"X"+source[1:],row("PRCP",7,month=13)):
            with self.assertRaises(ValueError):
                c.extract(malformed)

    def test_digest_enforcement(self):
        data = b"".join(row(k,i) for i,k in enumerate(c.FIELDS))
        subset,stream,_,_ = c.extract(data)
        with patch.multiple(c,SNAPSHOT=c.identity(data),MONTHS=c.identity(subset),STREAM=c.identity(stream)):
            self.assertEqual(c.checked(data,True)[0],stream)
            future = data+row("PRCP",9,2026)
            self.assertFalse(c.checked(future)[1]["exact_snapshot"])
            with self.assertRaises(ValueError):
                c.checked(future,True)
            with self.assertRaises(ValueError):
                c.checked(data.replace(b"  A",b"  B"))
            with patch.object(c,"STREAM",c.identity(b"changed")):
                with self.assertRaises(ValueError):
                    c.checked(data)

    def test_never_overwrite(self):
        with patch.object(Path,"exists",return_value=True), patch.object(Path,"read_bytes",return_value=b"prior"):
            with self.assertRaises(ValueError):
                c.preserve(Path("placeholder"),b"changed")
