#!/usr/bin/env python3
"""Plan, estimate and optionally run ONE original cinematic text-to-video clip.
No paid action unless submit is explicitly invoked with an approved estimate.
A local estimate cannot guarantee the final provider charge.
"""
import argparse, hashlib, http.client, json, os, re, ssl, sys, time, uuid
from decimal import Decimal, ROUND_UP
from pathlib import Path
from urllib.parse import quote as urlquote

MODEL = "seedance-2.0-mini"
MODELS = (MODEL, "seedance-2.0-fast", "seedance-2.0", "seedance-2.5-flash", "seedance-2.5")
CREATE = "/v1/video/generations"
PUBLIC = "/api/public/approved-models?source=live"
TASK = re.compile(r"[A-Za-z0-9_-]{1,128}")
TOPUP = "https://leaplark.ai/"
class Stop(Exception): pass
def require(ok, msg):
    if not ok: raise Stop(msg)
def digest(d):
    return hashlib.sha256(json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
def read(p):
    return json.loads(Path(p).read_text())
def save(p, data, replace=False):
    p=Path(p)
    if replace:
        t=p.with_name(p.name+"."+uuid.uuid4().hex+".tmp")
        save(t,data)
        os.replace(t,p)
    else:
        fd=os.open(p, os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"w") as f:
            json.dump(data,f,indent=2,ensure_ascii=False);f.flush();os.fsync(f.fileno())
    fd=os.open(p.parent,os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)
def plan(subject, seconds, resolution, ratio, model=MODEL):
    require(isinstance(subject,str) and 0<len(subject.strip())<=1800,"Describe an original subject (1–1800 characters).")
    require(model in MODELS and type(seconds) is int and 4<=seconds<=15 and resolution in ("480p","720p") and ratio in ("9:16","16:9"),"Unsupported specification.")
    prompt=f"""Original fictional cinema premiere, {seconds} seconds, {ratio}. A mundane subject is treated as an epic film premiere: {subject.strip()}. Handheld rear aisle at audience eye height, realistic adult patrons in red velvet seats with varied faces, outfits, skin tones and positions, one consistent theater. First quarter: dim screen and quiet patrons, slow camera move. Second: original subject appears clearly on glowing screen, a dramatic visual reveal, never change its identity. Third: staggered surprise and delighted natural gestures from distinct individuals, one stands, others stay seated. Last: return to rear view of the coherent screen and audience. Authentic physical lighting, fine natural expressions, stable hands and body proportions, no duplicated faces, no synchronized clone crowd, no third-party footage, no real endorsements, no subtitles, no soundtrack, no music."""
    return dict(model=model,duration=seconds,resolution=resolution,ratio=ratio,generate_audio=False,watermark=False,content=[{"type":"text","text":prompt}])
def valid(body):
    require(set(body)=={"model","duration","resolution","ratio","generate_audio","watermark","content"},"Unexpected request field.")
    require(body["model"] in MODELS and type(body["duration"]) is int and 4<=body["duration"]<=15 and body["resolution"] in ("480p","720p") and body["ratio"] in ("9:16","16:9") and body["generate_audio"] is False and body["watermark"] is False,"Unsupported specification.")
    c=body["content"]
    require(isinstance(c,list) and len(c)==1 and set(c[0])=={"type","text"} and c[0]["type"]=="text" and isinstance(c[0]["text"],str) and 0<len(c[0]["text"])<=5000,"Only one text prompt is supported.")
def request(host,path,body=None,key=None,once=None,media=False):
    require(host in ("leaplark.ai","api.leaplark.ai"),"Unknown origin.")
    # Direct system TLS; no redirects or arbitrary download URLs.
    conn=http.client.HTTPSConnection(host,timeout=45,context=ssl.create_default_context())
    headers={}
    if key: headers["Authorization"]="Bearer "+key
    if once: headers["Idempotency-Key"]=once
    if body is not None: headers["Content-Type"]="application/json"
    try:
        conn.request("POST" if body is not None else "GET",path,json.dumps(body).encode() if body is not None else None,headers)
        r=conn.getresponse()
        if r.status==402: raise Stop("HTTP 402: payment required. Verify balance; optional recharge: "+TOPUP+" . Do not retry this receipt.")
        if r.status==401 or r.status==403: raise Stop("Authentication or access refused. Check account/model permission; not proof of insufficient balance.")
        if r.status==429: raise Stop("Rate limited. Wait and reconcile the original request; never repeat an uncertain POST.")
        require(r.status in (200,201,202),"Provider rejected or uncertain. No redirects or automatic retries.")
        size=64*1024*1024 if media else 4*1024*1024
        data=r.read(size+1)
        require(0<len(data)<=size,"Unexpected response size.")
        if media:
            require(len(data)>12 and data[4:8]==b"ftyp","Response is not an MP4; retain receipt.")
            return data
        return json.loads(data,parse_float=Decimal)
    finally: conn.close()
def one(rows,k,v):
    rows=[x for x in rows if x.get(k)==v]
    require(len(rows)==1,"Missing or ambiguous catalog option.")
    return rows[0]
def price(body,catalog,now):
    valid(body)
    require(catalog.get("success",True) is True,"Public catalog unavailable.")
    e=one(catalog["data"],"model_name",body["model"])["customer_quote"]
    require(e["available"] is True and e["currency"]=="USD","Model rate unavailable in USD.")
    require(type(e.get("version")) is int and type(e.get("refresh_at")) is int and e["refresh_at"]>now+45,"Missing or stale tariff.")
    observed=e.get("checked_at",now)
    require(type(observed) is int and 0<=now-observed<900,"Stale observation.")
    spec=body["resolution"]+"/text_to_video"
    o=one(e["options"],"spec",spec);r=o["rate"]
    require(r["unit"]=="second" and o.get("currency","USD")=="USD" and r.get("currency","USD")=="USD","No verified per-second USD estimate.")
    require(all(r.get(k,0)==0 for k in ("input","output","cache_read","cache_write")),"Unsupported mixed rate.")
    if "tariffs" in e or "active_tariff" in o:
        i=o["active_tariff"];require(type(i) is int and 0<=i<len(e["tariffs"]) and e["tariffs"][i]["spec"]==spec and e["tariffs"][i]["rate"]==r,"Ambiguous active tariff.")
    amount=Decimal(str(r["amount"]));require(amount.is_finite() and amount>0,"Invalid rate.")
    total=(amount*body["duration"]).quantize(Decimal(".000001"),rounding=ROUND_UP)
    return dict(request_sha256=digest(body),model=body["model"],duration=body["duration"],resolution=body["resolution"],ratio=body["ratio"],spec=spec,published_rate=str(amount),estimate_usd=str(total),billing_unit=e.get("billing_unit"),quote_version=e["version"],estimated_from_tokens=e.get("estimated_from_tokens",False),checked_at=now,expires_at=min(now+900,e["refresh_at"]-45),hard_cap_verified=False,actual_charge_usd=None,source="https://leaplark.ai"+PUBLIC)
def get_quote(body):
    return price(body,request("leaplark.ai",PUBLIC),int(time.time()))
def key():
    k=os.environ.get("LEAPLARK_API_KEY","")
    require(re.fullmatch(r"[!-~]{8,512}",k),"Connect a private LeapLark key in the host environment; do not paste it into chat.")
    return k
def task_id(d):
    # Accept exact documented id or task_id, including a single data envelope.
    if isinstance(d.get("data"),dict): d=d["data"]
    ids={d[k] for k in ("id","task_id") if isinstance(d.get(k),str)}
    require(len(ids)==1 and TASK.fullmatch(next(iter(ids))),"Unable to verify a task ID. Do not resubmit.")
    return next(iter(ids))
def submit(body,q,receipt,approved):
    valid(body)
    require(body["model"]==MODEL,"Portable execution validated only for Seedance 2.0 Mini. Other models are comparison-only.")
    require(not Path(receipt).exists(),"Receipt exists: status or reconcile it, never submit again.")
    now=int(time.time())
    require(q["request_sha256"]==digest(body) and q["checked_at"]<=now<q["expires_at"]<=q["checked_at"]+900,"Request changed or quote expired.")
    cap=Decimal(str(approved))
    require(cap.is_finite() and cap>0 and Decimal(q["estimate_usd"])<=cap,"Estimate exceeds approved range.")
    fresh=get_quote(body)
    for f in ("request_sha256","published_rate","estimate_usd","quote_version","billing_unit"):
        require(fresh[f]==q[f],"Price changed. Ask for a new approval.")
    k=key()
    models=request("api.leaplark.ai","/v1/models",key=k)
    require(any(m.get("id")==MODEL for m in models["data"]),"Selected model not enabled for this key.")
    require(int(time.time())<q["expires_at"],"Quote expired before submission.")
    rec=dict(state="submission_uncertain",request_sha256=q["request_sha256"],estimate_usd=q["estimate_usd"],model=MODEL,idempotency_key=uuid.uuid4().hex,task_id=None)
    save(receipt,rec) # exclusive barrier BEFORE posting; never remove on error
    response=request("api.leaplark.ai",CREATE,body=body,key=k,once=rec["idempotency_key"])
    rec.update(state="accepted",task_id=task_id(response))
    save(receipt,rec,replace=True)
    return {"state":rec["state"],"task_id":rec["task_id"],"estimate_usd":rec["estimate_usd"],"actual_charge_usd":None}
def status(rec):
    t=rec.get("task_id")
    require(isinstance(t,str) and TASK.fullmatch(t),"No confirmed task ID. Reconcile in provider dashboard; never resubmit.")
    d=request("api.leaplark.ai",CREATE+"/"+t,key=key())
    if isinstance(d.get("data"),dict): d=d["data"]
    s=d.get("status");require(isinstance(s,str),"No confirmed task status.")
    return dict(task_id=t,status=s,actual_charge_usd=None)
def download(rec,out):
    require(not Path(out).exists(),"Output already exists; don’t download again.")
    require(status(rec)["status"] in ("completed","succeeded","success"),"Job not confirmed completed.")
    data=request("api.leaplark.ai","/v1/videos/"+rec["task_id"]+"/content",key=key(),media=True)
    fd=os.open(out,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),file=str(out),decode_verified=False)
def main():
    p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest="cmd",required=True)
    for name in ("plan","quote","submit","status","download"):
        a=sp.add_parser(name)
        if name=="plan":
            a.add_argument("--subject",required=True);a.add_argument("--seconds",type=int,default=10);a.add_argument("--resolution",choices=("480p","720p"),default="720p");a.add_argument("--ratio",choices=("9:16","16:9"),default="9:16");a.add_argument("--model",choices=MODELS,default=MODEL)
        if name in ("quote","submit"):a.add_argument("--request",required=True)
        if name=="submit":a.add_argument("--quote",required=True);a.add_argument("--approved-estimate",required=True,help="Human-approved estimate; not a binding cost limit.")
        if name in ("submit","status","download"):a.add_argument("--receipt",required=True)
        if name in ("plan","quote","download"):a.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        if a.cmd=="plan":d=plan(a.subject,a.seconds,a.resolution,a.ratio,a.model);save(a.out,d)
        elif a.cmd=="quote":d=get_quote(read(a.request));save(a.out,d)
        elif a.cmd=="submit":d=submit(read(a.request),read(a.quote),a.receipt,a.approved_estimate)
        elif a.cmd=="status":d=status(read(a.receipt))
        else:d=download(read(a.receipt),a.out)
        print(json.dumps(d,ensure_ascii=False,indent=2));return 0
    except Stop as e:print(str(e),file=sys.stderr);return 1
    except (Exception,KeyboardInterrupt):print("Could not verify operation. Inspect the private receipt; no automatic retry.",file=sys.stderr);return 1
if __name__=="__main__":sys.exit(main())
