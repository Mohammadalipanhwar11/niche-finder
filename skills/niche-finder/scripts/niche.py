#!/usr/bin/env python3
"""Niche finder helper.

filter: Google Keyword Planner CSV export -> ranked shortlist CSV
score:  shortlist enriched with SERP + Ahrefs columns -> scored CSV
"""
import argparse
import csv
import io
import math
import re
import sys

DEFAULT_EXCLUDE = [
    "buy", "price", "prices", "cheap", "sale", "amazon", "walmart", "ebay",
    "near me", "store", "shop", "casio", "texas instruments", "ti-84", "ti 84",
    "ti-83", "sharp", "hp ", "app download", "apk", "for sale", "best buy",
    "review", "reviews", "battery", "case", "cover", "watch",
]

EXTRA_COLS = ["serp_widget", "weak_serp", "kd", "clicks_per_search", "traffic_potential",
              "serp_min_dr", "parent_topic", "notes"]


def read_planner(path):
    raw = open(path, "rb").read()
    for enc in ("utf-16", "utf-8-sig", "utf-8", "latin-1"):
        try:
            text = raw.decode(enc)
            if "keyword" in text.lower():
                break
        except UnicodeDecodeError:
            continue
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines)
                  if re.match(r'^\W*keyword\b', l.strip(), re.I)
                  and "search" in l.lower() and ("\t" in l or "," in l)), 0)
    body = "\n".join(lines[start:])
    delim = "\t" if body.split("\n", 1)[0].count("\t") > 0 else ","
    return list(csv.DictReader(io.StringIO(body), delimiter=delim))


def find_col(row, *needles):
    for k in row:
        lk = (k or "").lower()
        if all(n in lk for n in needles):
            return k
    return None


def num(v):
    """Parse '1,200', '1K – 10K', '$0.45', '10K' -> float (range -> geometric mean)."""
    if v is None:
        return None
    s = str(v).strip().replace(",", "").replace("$", "")
    if not s or s in ("-", "--"):
        return None
    parts = re.split(r"\s*[–\-]\s*", s)
    vals = []
    for p in parts:
        m = re.match(r"^([\d.]+)\s*([KkMm]?)$", p.strip())
        if not m:
            continue
        x = float(m.group(1))
        x *= {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1)
        vals.append(x)
    if not vals:
        return None
    if len(vals) == 2 and all(vals):
        return math.sqrt(vals[0] * vals[1])
    return vals[0]


def norm_key(kw):
    toks = re.findall(r"[a-z0-9]+", kw.lower())
    toks = [t[:-1] if t.endswith("s") and len(t) > 3 else t for t in toks]
    return " ".join(sorted(set(toks) - {"a", "an", "the", "for", "of", "to", "online", "free"}))


def cmd_filter(a):
    rows = read_planner(a.input)
    if not rows:
        sys.exit("No rows found in CSV")
    kc = find_col(rows[0], "keyword")
    vc = find_col(rows[0], "avg", "search") or find_col(rows[0], "search")
    hc = find_col(rows[0], "top of page", "high")
    lc = find_col(rows[0], "top of page", "low")
    cc = find_col(rows[0], "competition")
    if not kc or not vc:
        sys.exit(f"Could not find keyword/volume columns. Columns: {list(rows[0])}")

    exclude = [e.lower() for e in DEFAULT_EXCLUDE + (a.exclude or [])]
    stats = {"in": len(rows), "no_volume": 0, "volume": 0, "bid": 0, "intent": 0, "dupe": 0}
    best = {}
    for r in rows:
        kw = (r.get(kc) or "").strip()
        if not kw:
            continue
        vol = num(r.get(vc))
        hi = num(r.get(hc)) if hc else None
        lo = num(r.get(lc)) if lc else None
        if vol is None:
            stats["no_volume"] += 1
            continue
        if vol < a.min_volume or vol > a.max_volume:
            stats["volume"] += 1
            continue
        if a.min_bid and (hi or 0) < a.min_bid:
            stats["bid"] += 1
            continue
        padded = f" {kw.lower()} "
        if any(f" {e.strip()} " in padded or (" " in e.strip() and e.strip() in kw.lower()) for e in exclude):
            stats["intent"] += 1
            continue
        score = math.log10(vol + 1) * math.log10((hi or 0.1) * 10 + 1)
        rec = {"keyword": kw, "volume": int(vol), "bid_low": lo or "", "bid_high": hi or "",
               "ads_competition": r.get(cc, "") if cc else "",
               "value_score": round(score, 3)}
        key = norm_key(kw)
        if key in best:
            stats["dupe"] += 1
            if rec["volume"] <= best[key]["volume"]:
                continue
        best[key] = rec

    out = sorted(best.values(), key=lambda x: x["value_score"], reverse=True)
    if a.top:
        out = out[: a.top]
    fields = ["keyword", "volume", "bid_low", "bid_high", "ads_competition", "value_score"] + EXTRA_COLS
    with open(a.output, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in out:
            w.writerow({**{c: "" for c in EXTRA_COLS}, **r})
    print(f"rows in: {stats['in']} | dropped: no-volume {stats['no_volume']}, volume {stats['volume']}, "
          f"bid {stats['bid']}, buyer/brand intent {stats['intent']}, near-duplicate {stats['dupe']} "
          f"| shortlist: {len(out)} -> {a.output}")
    for r in out[:15]:
        print(f"  {r['value_score']:>6}  {r['volume']:>8}  ${r['bid_high'] or 0:<6}  {r['keyword']}")


def yes(v):
    return str(v or "").strip().lower() in ("yes", "y", "true", "1")


def cmd_score(a):
    rows = list(csv.DictReader(open(a.input, newline="")))
    kept, dropped = [], 0
    for r in rows:
        if yes(r.get("serp_widget")):
            dropped += 1
            continue
        base = float(r.get("value_score") or 0)
        kd = num(r.get("kd"))
        serp = 1.3 if yes(r.get("weak_serp")) else (0.6 if str(r.get("weak_serp", "")).strip().lower() in ("no", "n") else 1.0)
        # Unchecked KD gets a mild penalty so verified easy wins outrank unknowns.
        kd_factor = 0.7 if kd is None else max(0.1, 1 - kd / 60)
        cps = num(r.get("clicks_per_search"))
        cps_factor = 1.0 if cps is None else min(1.2, max(0.3, cps))
        # Traffic potential above the keyword's own volume means the page can rank for many variants.
        tp, vol = num(r.get("traffic_potential")), num(r.get("volume"))
        tp_factor = 1.0 if not tp or not vol else min(1.3, max(0.8, (tp / vol) ** 0.25))
        # A low-DR site already in the top 10 is direct proof the SERP is winnable.
        dr = num(r.get("serp_min_dr"))
        dr_factor = 1.0 if dr is None else (1.2 if dr < 20 else 1.0 if dr < 40 else 0.85)
        r["niche_score"] = round(base * serp * kd_factor * cps_factor * tp_factor * dr_factor, 3)
        r["unverified"] = ",".join(x for x, v in (("serp", r.get("weak_serp")), ("kd", r.get("kd"))) if not str(v or "").strip())
        kept.append(r)
    kept.sort(key=lambda x: x["niche_score"], reverse=True)
    fields = [k for k in rows[0].keys() if k not in ("niche_score", "unverified")] + ["niche_score", "unverified"] if rows else []
    with open(a.output, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(kept)
    print(f"scored {len(kept)}, dropped {dropped} Google-answered SERPs -> {a.output}")
    for r in kept[:15]:
        print(f"  {r['niche_score']:>6}  KD {r.get('kd') or '?':>3}  weak={r.get('weak_serp') or '?':<3}  {r['keyword']}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sp = p.add_subparsers(dest="cmd", required=True)
    f = sp.add_parser("filter")
    f.add_argument("input")
    f.add_argument("-o", "--output", default="shortlist.csv")
    f.add_argument("--min-volume", type=float, default=500)
    f.add_argument("--max-volume", type=float, default=100000)
    f.add_argument("--min-bid", type=float, default=0.5)
    f.add_argument("--top", type=int, default=60)
    f.add_argument("--exclude", nargs="*", help="extra buyer/brand terms to drop")
    f.set_defaults(fn=cmd_filter)
    s = sp.add_parser("score")
    s.add_argument("input")
    s.add_argument("-o", "--output", default="scored.csv")
    s.set_defaults(fn=cmd_score)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
