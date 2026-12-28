"""Downloads the raw map around a city from Overture Maps (open data, built largely from
OpenStreetMap) as one parquet file per layer, for tiles.py to turn into game tiles.
Usage: pip install pyarrow && python3 tools/osm/overture_download.py <folder>   (CITY=bratislava for Bratislava)
Reads the public bucket directly; takes about half a minute.
"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
import pyarrow.compute as pc
import pyarrow.dataset as ds
import pyarrow.fs as fs
import pyarrow.parquet as pq
from cities import city

RELEASE = "2026-12-16.0"  # list them at https://overturemaps-us-west-2.s3.amazonaws.com/?prefix=release/&delimiter=/
LAYERS = [
    "transportation/segment", "transportation/connector", "buildings/building", "buildings/building_part", "places/place",
    "base/water", "base/land_use", "base/land", "base/infrastructure", "divisions/division", "divisions/division_area",
]

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
opts = {}
if proxy := os.environ.get("HTTPS_PROXY"):
    opts["proxy_options"] = proxy if urlsplit(proxy).scheme else f"http://{proxy}"
if ca := os.environ.get("SSL_CERT_FILE"):
    opts["tls_ca_file_path"] = ca
bucket = fs.S3FileSystem(anonymous=True, region="us-west-2", **opts)


def fetch(layer):
    theme, kind = layer.split("/")
    path = f"overturemaps-us-west-2/release/{RELEASE}/theme={theme}/type={kind}/"
    side = lambda k: pc.field("bbox", k)
    w, s, e, n = city.bbox
    table = ds.dataset(path, filesystem=bucket, format="parquet").to_table(
        filter=(side("xmin") < e) & (side("xmax") > w) & (side("ymin") < n) & (side("ymax") > s)
    )
    pq.write_table(table, f"{out}/{kind}.parquet")
    return f"{kind}: {table.num_rows}"


with ThreadPoolExecutor(4) as pool:
    for line in pool.map(fetch, LAYERS):
        print(line)
