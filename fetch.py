import json, urllib.request, datetime
from decimal import Decimal, ROUND_HALF_UP
url="https://query1.finance.yahoo.com/v8/finance/chart/%5ETWII?range=5d&interval=1m&includePrePost=false"
req=urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
d=json.load(urllib.request.urlopen(req, timeout=20))
r=d["chart"]["result"][0]; q=r["indicators"]["quote"][0]
tz=datetime.timezone(datetime.timedelta(hours=8))
today=datetime.datetime.now(tz).date().isoformat()
rows=[]
for t,c in zip(r["timestamp"], q["close"]):
    if c is None: continue
    dt=datetime.datetime.fromtimestamp(t, tz)
    if dt.date().isoformat()==today: rows.append((dt,c))
win=[c for dt,c in rows if datetime.time(13,0) < dt.time() <= datetime.time(13,25)]
close=rows[-1][1] if rows else None
vals=win+[close] if close else win
avg=sum(Decimal(str(v)) for v in vals)/len(vals) if vals else None
price=int(avg.quantize(Decimal("1"), rounding=ROUND_HALF_UP)) if avg else None
out={"date":today,"window_count":len(win),"close":close,"avg":float(avg) if avg else None,"settlement_estimate":price,"updated_at":datetime.datetime.now(tz).isoformat(),"note":"Yahoo 1-min estimate, official TAIFEX price is authoritative"}
json.dump(out, open("data.json","w"), ensure_ascii=False, indent=2)
print(out)
