"""Build and verify the reserved weather continuation. No scoring or original files."""
import argparse
from calendar import monthrange
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import struct
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
STATION = "USW00024233"
FIELDS = ("PRCP", "TMAX", "TMIN", "AWND")
YEARS = range(2016, 2026)
VERSION = 1
URL = f"https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/{STATION}.dly"
SOURCE = ROOT / "raw" / f"home03-{STATION}.dly"
OUTPUT = ROOT / "data" / "home03-2016-2025.bin"
LIMIT = 16 * 1024 * 1024
SNAPSHOT = (4416930, "f15fa8dc1008b74424174139b9f0ba1a9a42280cdd294bbcd0f2c699bc20f94e")
MONTHS = (129600, "f1b7afc838c7a9cedbce56e862e4865a9b1b9bc6ed4d9d2bff85bce72ce5f7f6")
STREAM = (29160, "ea27aa5e5df757354d4d85eb68ea3ae575245ca52568a30b7a09c3355b5098c3")


def identity(data):
    return len(data),sha256(data).hexdigest()


def extract(source):
    """Parse NOAA's fixed-width station rows, retaining untouched monthly records."""
    months = {}
    for row in source.decode("ascii").splitlines():
        if (len(row)!=269 or row[:11]!=STATION or not row[11:17].isdigit()
                or not 1<=int(row[15:17])<=12):
            raise ValueError("Invalid station, date or record length")
        key = year,month,field = int(row[11:15]),int(row[15:17]),row[17:21]
        if year in YEARS and field in FIELDS and months.setdefault(key,row)!=row:
            raise ValueError(f"Conflicting station records for {key}")
    canonical = "".join(months[k]+"\n" for k in sorted(months)).encode("ascii")
    stream = bytearray()
    skipped = {}
    annual = {}
    for year in YEARS:
        kept = 0
        for month in range(1,13):
            for day in range(1,monthrange(year,month)[1]+1):
                fields,issues = [],[]
                start = 21+8*(day-1)
                for name in FIELDS:
                    row = months.get((year,month,name))
                    if row is None or int(row[start:start+5])==-9999:
                        issues.append(name+" missing")
                    elif row[start+6]!=" ":
                        issues.append(name+" flagged")
                    else:
                        fields.append(int(row[start:start+5]))
                if issues:
                    skipped[date(year,month,day).isoformat()] = issues
                else:
                    stream.extend(struct.pack("<4h",*fields))
                    kept += 1
        annual[year] = kept
    return canonical,bytes(stream),annual,skipped


def checked(source,strict=False):
    snapshot = identity(source)
    if strict and snapshot!=SNAPSHOT:
        raise ValueError("Full historical source snapshot mismatch")
    subset,stream,annual,skipped = extract(source)
    if identity(subset)!=MONTHS or identity(stream)!=STREAM:
        raise ValueError("Dated monthly records or extracted weather digest changed")
    return stream,dict(version=VERSION,source=snapshot,exact_snapshot=snapshot==SNAPSHOT,
                       months=MONTHS,stream=STREAM,annual=annual,skipped=skipped)


def preserve(path,content):
    """Refuse to replace an existing input or derived stream."""
    if path.exists():
        if path.read_bytes()!=content:
            raise ValueError(f"Existing file differs at {path}")
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:
        f.write(content)


def download():
    with urlopen(URL,timeout=45) as response:
        if response.status!=200 or response.url!=URL:
            raise ValueError("Unexpected station download response")
        raw = response.read(LIMIT+1)
        length = response.headers.get("Content-Length")
        if len(raw)>LIMIT or (length is not None and int(length)!=len(raw)):
            raise ValueError("Station file length mismatch")
        return raw


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument("--fetch",action="store_true",help="Retrieve the NOAA archive if absent")
    modes.add_argument("--check",action="store_true",help="Verify both local files without writing")
    ap.add_argument("--strict",action="store_true",help="Also require the original complete station archive")
    args = ap.parse_args()
    raw = download() if args.fetch and not SOURCE.exists() else SOURCE.read_bytes()
    stream,report = checked(raw,args.strict)
    if not args.check:
        preserve(SOURCE,raw)
        preserve(OUTPUT,stream)
    if OUTPUT.read_bytes()!=stream:
        raise ValueError("Local stream differs from verified extraction")
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
