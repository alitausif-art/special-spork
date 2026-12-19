"""Fetch every ayah's words from quran.com's site API (QDC) for one mushaf: 6 = Indo-Pak 15 lines, 7 = Indo-Pak 16 lines."""
import json, subprocess, sys, time

data_path, mushaf, out = sys.argv[1], sys.argv[2], sys.argv[3]
keys = [d["k"] for d in json.load(open(data_path, encoding="utf-8"))]
res = {}
for key in keys:
    url = f"https://api.qurancdn.com/api/qdc/verses/by_key/{key}?words=true&word_fields=text_indopak,char_type_name,line_number,page_number&mushaf={mushaf}&fields=text_indopak"
    for attempt in range(4):
        r = subprocess.run(["curl", "-sS", "--max-time", "30", url], capture_output=True, text=True)
        try:
            v = json.loads(r.stdout)["verse"]
            break
        except Exception:
            time.sleep(1.5)
    else:
        raise SystemExit("failed " + key)
    res[key] = {
        "text_indopak": v.get("text_indopak"),
        "words": [{"t": w.get("text"), "ip": w.get("text_indopak"), "type": w.get("char_type_name"), "line": w.get("line_number"), "page": w.get("page_number")} for w in v["words"]],
    }
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("verses", len(res))
chars = sorted({c for v in res.values() for w in v["words"] for c in (w["t"] or "")})
print("codepoints in mushaf text:", " ".join("%04X" % ord(c) for c in chars))
ends = {}
for k, v in res.items():
    e = [w for w in v["words"] if w["type"] == "end"]
    ends[k] = " ".join("%04X" % ord(c) for c in e[-1]["t"]) if e else None
print("end words:", ends)
