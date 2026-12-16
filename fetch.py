import json, re, urllib.request, datetime
from decimal import Decimal, ROUND_HALF_UP
tz=datetime.timezone(datetime.timedelta(hours=8))
today=datetime.datetime.now(tz).date().isoformat()

def fetch_official(date_iso):
    # 期交所最後結算價表：https://www.taifex.com.tw/cht/5/futIndxFSP
    # 該日列的第一個數字欄就是 TX/MTX/TMF（台指期）正式結算價
    try:
        req=urllib.request.Request("https://www.taifex.com.tw/cht/5/futIndxFSP", headers={"User-Agent":"Mozilla/5.0"})
        html=urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
        d=date_iso.replace("-","/")
        m=re.search(re.escape(d)+r"</TD>\s*<TD[^>]*>([^<]+)</TD>\s*<TD[^>]*>([\d,]+(?:\.\d+)?)</TD>", html)
        if m:
            return float(m.group(2).replace(",",""))
    except Exception as e:
        print("official fetch failed:", e)
    return None

def main():
    url="https://query1.finance.yahoo.com/v8/finance/chart/%5ETWII?range=5d&interval=1m&includePrePost=false"
    req=urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    d=json.load(urllib.request.urlopen(req, timeout=20))
    r=d["chart"]["result"][0]; q=r["indicators"]["quote"][0]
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
    official=fetch_official(today)
    # 保留舊的正式價，避免後面那次跑的時候期交所頁面還沒更新就蓋掉
    try:
        old=json.load(open("data.json"))
        if official is None and old.get("date")==today and old.get("official_settlement_price"):
            official=old["official_settlement_price"]
    except Exception:
        pass
    out={"date":today,"window_count":len(win),"close":close,"avg":float(avg) if avg else None,
         "settlement_estimate":price,
         "official_settlement_price":official,
         "diff": (price-official) if (price is not None and official is not None) else None,
         "updated_at":datetime.datetime.now(tz).isoformat(),
         "note":"Estimate from Yahoo 1-min K; official TAIFEX final settlement price is authoritative"}
    json.dump(out, open("data.json","w"), ensure_ascii=False, indent=2)
    print(out)

main()
