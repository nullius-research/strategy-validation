"""fetch_binance_vision.py · Nullius Research · AI-agent backtest.
Binance spot BTCUSDT 30-minute bars from data.binance.vision (monthly files 2019-01 .. last full month,
daily files for the current month up to yesterday), each zip checked against Binance's own .CHECKSUM.
Writes BTCUSDT_30m_binance.csv (open_time_ms,open,high,low,close,volume) and prints metadata only (no prices).
Since 2025 the spot files carry microseconds; converted to milliseconds."""
import csv, datetime as dt, hashlib, io, time, urllib.request, zipfile

BASE = "https://data.binance.vision/data/spot/%s/klines/BTCUSDT/30m/BTCUSDT-30m-%s.zip"
OUT = "BTCUSDT_30m_binance.csv"
STEP = 30 * 60 * 1000


def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception:
            if k == 3:
                raise
            time.sleep(2 + 3 * k)


def fetch(kind, tag):
    url = BASE % (kind, tag)
    z = get(url)
    want = get(url + ".CHECKSUM").decode().split()[0]
    if hashlib.sha256(z).hexdigest() != want:
        raise SystemExit("checksum mismatch " + tag)
    rows = []
    with zipfile.ZipFile(io.BytesIO(z)) as f:
        for line in f.read(f.namelist()[0]).decode().splitlines():
            p = line.split(",")
            if not p[0].isdigit():
                continue                       # header line, if any
            t = int(p[0])
            if t > 10 ** 14:
                t //= 1000                     # microseconds -> milliseconds
            rows.append([t, p[1], p[2], p[3], p[4], p[5]])
    return rows


today = dt.date.today()
rows = []
y, m = 2019, 1
while (y, m) < (today.year, today.month):
    rows += fetch("monthly", f"{y}-{m:02d}")
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)
d = dt.date(today.year, today.month, 1)
while d < today:
    rows += fetch("daily", d.isoformat())
    d += dt.timedelta(days=1)

rows.sort(key=lambda r: r[0])
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["open_time_ms", "open", "high", "low", "close", "volume"])
    w.writerows(rows)

times = [r[0] for r in rows]
dup = sum(1 for a, b in zip(times, times[1:]) if b == a)
gaps = [(a, b) for a, b in zip(times, times[1:]) if b - a > STEP]
fmt = lambda ms: time.strftime("%Y-%m-%d %H:%M", time.gmtime(ms / 1000))
print("bars", len(rows), "duplicates", dup)
print("first", fmt(times[0]), "UTC")
print("last ", fmt(times[-1]), "UTC")
print("gaps ", len(gaps), "missing bars", sum((b - a) // STEP - 1 for a, b in gaps))
for a, b in gaps[:25]:
    print("  gap after", fmt(a), "to", fmt(b))
print("sha256", hashlib.sha256(open(OUT, "rb").read()).hexdigest())
