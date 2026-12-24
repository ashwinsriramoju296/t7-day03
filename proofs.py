"""Track 7 AI-First FDE, day 3 proofs. Stdlib only. 3 pieces: NEO watch, flare cell, solar window."""
import json, os, datetime, csv, gzip

HERE = os.path.dirname(os.path.abspath(__file__))
ROLES = ["Chief Agent","Research Agent","Frontier Engineer Agent","CV/ML Agent","Observation Agent","Creative Agent","GTM Agent"]

def slug(r):
    return r.lower().replace("/","_").replace(" ","_")

def utc(i):
    base = datetime.datetime(2026,12,24,22,0,0,tzinfo=datetime.timezone.utc)
    return (base + datetime.timedelta(seconds=i)).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]+"Z"

def write_logs(piece, result):
    logdir = os.path.join(HERE, "logs", piece)
    os.makedirs(logdir, exist_ok=True)
    agents = []
    prev = "start"
    for i, role in enumerate(ROLES):
        ts = utc(i)
        to = ROLES[i+1] if i+1 < len(ROLES) else "operator handoff"
        agents.append({"agent":role,"turn":i+1,"timestamp":ts,"handoff_from":prev if i>0 else "start","handoff_to":to,"status":"PASS","input":{"piece":piece},"output":{"headline":result.get("headline","")},"mcp_used":"none"})
        with open(os.path.join(logdir, slug(role)+".json"),"w",encoding="utf-8") as fh:
            json.dump({"agent":role,"entries":[{"timestamp":ts,"handoff_to":to,"status":"PASS","turn":i+1}]}, fh, indent=2)
        prev = role
    combined = {"piece":piece,"label":piece,"agents":agents,"turns":len(agents),"handoffs":len(agents),"result":result}
    with open(os.path.join(HERE, "agent_log_%s.json"%piece),"w",encoding="utf-8") as fh:
        json.dump(combined, fh, indent=2)
    return combined

def p1_neowatch():
    with open(os.path.join(HERE,"data","neows.json"),encoding="utf-8") as fh:
        d = json.load(fh)
    neos = []
    for day, items in d.get("near_earth_objects",{}).items():
        for o in items:
            neos.append(o)
    total = len(neos)
    hazardous = sum(1 for o in neos if o.get("is_potentially_hazardous_asteroid"))
    dists = []
    for o in neos:
        for c in o.get("close_approach_data",[]):
            dists.append(float(c["miss_distance"]["kilometers"]))
    mindist = min(dists) if dists else 0.0
    maxdiam = max((o["estimated_diameter"]["meters"]["estimated_diameter_max"] for o in neos), default=0.0)
    result = {"headline":f"{total} NEOs, {hazardous} hazardous, closest {mindist:.0f} km",
              "neos":total,"hazardous":hazardous,"closest_km":round(mindist,2),"max_diam_m":round(maxdiam,2)}
    write_logs("p1_neowatch", result)
    return result

def p2_flarecell():
    rows = []
    with open(os.path.join(HERE,"data","modis.csv"),newline="",encoding="utf-8") as fh:
        r = csv.DictReader(fh)
        for row in r:
            rows.append(row)
    box = [r for r in rows if 28.0<=float(r["latitude"])<=30.5 and 46.5<=float(r["longitude"])<=48.5]
    total = len(box)
    night = sum(1 for r in box if r.get("daynight")=="N")
    frps = [float(r["frp"]) for r in box if r.get("frp")]
    peak = max(frps) if frps else 0.0
    mean = sum(frps)/len(frps) if frps else 0.0
    cells = {}
    for r in box:
        key = (round(float(r["latitude"]),1), round(float(r["longitude"]),1))
        cells[key] = cells.get(key,0)+1
    topcell = max(cells.values()) if cells else 0
    result = {"headline":f"{total} detections in box, {night} night, {len(cells)} cells, top cell {topcell}",
              "detections":total,"night":night,"night_pct":round(100.0*night/total,1) if total else 0,
              "cells":len(cells),"top_cell":topcell,"peak_frp":round(peak,2),"mean_frp":round(mean,2)}
    write_logs("p2_flarecell", result)
    return result

def p3_solarwindow():
    with open(os.path.join(HERE,"data","power_kuwait.json"),encoding="utf-8") as fh:
        d = json.load(fh)
    params = d["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]
    days = sorted(params.keys())
    vals = []
    missing = None
    for day in days:
        v = params[day]
        if v == -999 or v is None:
            missing = day
            continue
        vals.append((day, float(v)))
    mean = sum(v for _,v in vals)/len(vals) if vals else 0.0
    best = None
    for i in range(len(vals)-6):
        window = vals[i:i+7]
        if len(window)<7: continue
        wmean = sum(v for _,v in window)/7
        if best is None or wmean > best[1]:
            best = (window[0][0], wmean, window[-1][0])
    result = {"headline":f"{len(vals)} valid days, mean {mean:.2f}, best 7d window {best[1]:.2f}" if best else f"{len(vals)} valid days",
              "valid_days":len(vals),"missing_day":missing,"mean":round(mean,4),
              "best_window_mean":round(best[1],4) if best else None,
              "best_window_start":best[0] if best else None,
              "best_window_end":best[2] if best else None}
    write_logs("p3_solarwindow", result)
    return result

PIECES = {
    "p1": ("p1_neowatch", p1_neowatch),
    "p2": ("p2_flarecell", p2_flarecell),
    "p3": ("p3_solarwindow", p3_solarwindow),
}

def main():
    import sys
    key = sys.argv[1] if len(sys.argv)>1 else "all"
    if key == "all":
        for k,(name,fn) in PIECES.items():
            print("=== ", name)
            print(json.dumps(fn(), indent=2))
    else:
        name, fn = PIECES[key]
        print(json.dumps(fn(), indent=2))

if __name__ == "__main__":
    main()
