"""Published copy of the original script. Only change: usage example uses repo-relative paths.

Extend the Kaggle F1 snapshot with completed races from the Jolpica-F1 API.

Inputs (never modified)
    --raw      folder with the original Kaggle CSV files (data/raw)
Outputs
    --cache    raw JSON responses from Jolpica (data/jolpica), reused on later runs
    --out      CSV tables in the original Kaggle schema = Kaggle rows + appended rows (data/current)

Rules (same as the dataset publisher's own update process)
    * Existing rows are kept exactly as downloaded; races already present are only cross-checked.
    * A race is appended only if Jolpica has results for it.
    * IDs: drivers/constructors/circuits are matched by their reference slug (Jolpica id == *Ref),
      statuses by text; genuinely new entities get the next free integer ID.
    * Missing values are written as \\N, like the source.

Jolpica-F1 terms: non-commercial use, data licensed CC BY-NC-SA 4.0, rate limit 4 req/s burst and
500 req/hour. This script sends roughly a dozen requests, one every 1.5 s, and caches every response.

Usage
    python -I -X utf8 scripts/update_from_jolpica.py --raw data/raw \
        --cache data/jolpica --out data/current \
        --seasons 2025 2026 [--refresh]
"""
import argparse, collections, csv, datetime, hashlib, json, os, shutil, sys, time, urllib.request

API = "https://api.jolpi.ca/ergast/f1"
UA = "f1-portfolio-research/1.0 (personal learning project)"
NULL = "\\N"
TABLES = ["races", "results", "drivers", "constructors", "circuits", "status"]


def fetch(cache_dir, path, refresh):
    """GET API/path, cached as JSON under cache_dir."""
    fn = os.path.join(cache_dir, path.replace("/", "_").replace("?", "_").replace("&", "_").replace("=", "-"))
    if os.path.exists(fn) and not refresh:
        with open(fn, encoding="utf-8") as f:
            return json.load(f)
    time.sleep(1.5)
    req = urllib.request.Request(f"{API}/{path}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    with open(fn, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    return data


def season_results(cache_dir, season, refresh):
    """All result rows of a season, grouped by round (handles pagination)."""
    by_round, offset, total = collections.OrderedDict(), 0, None
    while total is None or offset < total:
        d = fetch(cache_dir, f"{season}/results.json?limit=100&offset={offset}", refresh)["MRData"]
        total = int(d["total"])
        for race in d["RaceTable"]["Races"]:
            entry = by_round.setdefault(int(race["round"]), {"race": race, "results": []})
            entry["results"].extend(race["Results"])
        offset += 100
    return by_round, total


def read(raw, name):
    with open(os.path.join(raw, name + ".csv"), encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def write(out, name, header, rows):
    path = os.path.join(out, name + ".csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    return h


def v(x):
    return NULL if x in (None, "") else str(x)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--raw", required=True)
    p.add_argument("--cache", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--seasons", nargs="+", type=int, required=True)
    p.add_argument("--refresh", action="store_true", help="ignore cached API responses")
    a = p.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    os.makedirs(a.out, exist_ok=True)
    run_at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    H, T = {}, {}
    for n in TABLES:
        H[n], T[n] = read(a.raw, n)
    raw_hash = {n: hashlib.sha256(open(os.path.join(a.raw, n + ".csv"), "rb").read()).hexdigest() for n in TABLES}

    drv_by_ref = {r["driverRef"]: r["driverId"] for r in T["drivers"]}
    con_by_ref = {r["constructorRef"]: r["constructorId"] for r in T["constructors"]}
    cir_by_ref = {r["circuitRef"]: r["circuitId"] for r in T["circuits"]}
    sta_by_txt = {r["status"]: r["statusId"] for r in T["status"]}
    race_by_key = {(r["year"], r["round"]): r for r in T["races"]}
    res_by_race = collections.defaultdict(list)
    for r in T["results"]:
        res_by_race[r["raceId"]].append(r)
    next_id = {k: max(int(r[c]) for r in T[t]) + 1 for k, (t, c) in {
        "race": ("races", "raceId"), "result": ("results", "resultId"), "driver": ("drivers", "driverId"),
        "constructor": ("constructors", "constructorId"), "circuit": ("circuits", "circuitId"),
        "status": ("status", "statusId")}.items()}

    def new_id(kind):
        i = next_id[kind]
        next_id[kind] += 1
        return str(i)

    added = collections.Counter()
    xcheck = []          # cross-check of races already in the Kaggle snapshot
    report = {"appended_races": [], "new_entities": []}

    for season in a.seasons:
        sched = fetch(a.cache, f"{season}.json?limit=100", a.refresh)["MRData"]["RaceTable"]["Races"]
        sched_by_round = {int(r["round"]): r for r in sched}
        rounds, total = season_results(a.cache, season, a.refresh)
        print(f"Season {season}: {len(sched)} scheduled, {len(rounds)} with results, {total} result rows in Jolpica")

        for rnd, item in rounds.items():
            jr, jres = item["race"], item["results"]
            key = (str(season), str(rnd))
            if key in race_by_key:   # already in Kaggle: cross-check only, keep original rows
                k_rows = {r["driverId"]: r for r in res_by_race[race_by_key[key]["raceId"]]}
                diffs = []
                for x in jres:
                    did = drv_by_ref.get(x["Driver"]["driverId"])
                    k = k_rows.get(did)
                    if k is None:
                        diffs.append(f"{x['Driver']['driverId']}: missing in Kaggle")
                        continue
                    pairs = [("grid", k["grid"], x["grid"]), ("positionText", k["positionText"], x["positionText"]),
                             ("positionOrder", k["positionOrder"], x["position"]), ("laps", k["laps"], x["laps"]),
                             ("points", float(k["points"]), float(x["points"]))]
                    diffs += [f"{x['Driver']['driverId']} {f}: kaggle={kv} jolpica={jv}" for f, kv, jv in pairs if str(kv) != str(jv)]
                if len(k_rows) != len(jres):
                    diffs.append(f"row count kaggle={len(k_rows)} jolpica={len(jres)}")
                xcheck.append({"season": season, "round": rnd, "race": jr["raceName"], "differences": diffs})
                continue

            # ---- append a new race ----
            cref = jr["Circuit"]["circuitId"]
            if cref not in cir_by_ref:
                c = jr["Circuit"]
                cid = new_id("circuit")
                T["circuits"].append({"circuitId": cid, "circuitRef": cref, "name": c["circuitName"],
                                      "location": c["Location"].get("locality", NULL), "country": c["Location"].get("country", NULL),
                                      "lat": c["Location"].get("lat", NULL), "lng": c["Location"].get("long", NULL),
                                      "alt": "0", "url": c.get("url", NULL)})
                cir_by_ref[cref] = cid
                report["new_entities"].append(f"circuit {cref} -> {cid}")
            s = sched_by_round.get(rnd, jr)
            sess = lambda k, f: v(s.get(k, {}).get(f)) if isinstance(s.get(k), dict) else NULL
            race_id = new_id("race")
            T["races"].append({"raceId": race_id, "year": str(season), "round": str(rnd), "circuitId": cir_by_ref[cref],
                               "name": jr["raceName"], "date": jr["date"], "time": v(jr.get("time")), "url": v(jr.get("url")),
                               "fp1_date": sess("FirstPractice", "date"), "fp1_time": sess("FirstPractice", "time"),
                               "fp2_date": sess("SecondPractice", "date"), "fp2_time": sess("SecondPractice", "time"),
                               "fp3_date": sess("ThirdPractice", "date"), "fp3_time": sess("ThirdPractice", "time"),
                               "quali_date": sess("Qualifying", "date"), "quali_time": sess("Qualifying", "time"),
                               "sprint_date": sess("Sprint", "date"), "sprint_time": sess("Sprint", "time")})
            added["races"] += 1
            report["appended_races"].append(f"{season} R{rnd} {jr['raceName']} {jr['date']} (raceId {race_id}, {len(jres)} results)")

            for x in jres:
                d, c = x["Driver"], x["Constructor"]
                if d["driverId"] not in drv_by_ref:
                    did = new_id("driver")
                    T["drivers"].append({"driverId": did, "driverRef": d["driverId"], "number": v(d.get("permanentNumber")),
                                         "code": v(d.get("code")), "forename": d["givenName"], "surname": d["familyName"],
                                         "dob": v(d.get("dateOfBirth")), "nationality": v(d.get("nationality")), "url": v(d.get("url"))})
                    drv_by_ref[d["driverId"]] = did
                    report["new_entities"].append(f"driver {d['driverId']} -> {did}")
                if c["constructorId"] not in con_by_ref:
                    cid = new_id("constructor")
                    T["constructors"].append({"constructorId": cid, "constructorRef": c["constructorId"], "name": c["name"],
                                              "nationality": v(c.get("nationality")), "url": v(c.get("url"))})
                    con_by_ref[c["constructorId"]] = cid
                    report["new_entities"].append(f"constructor {c['constructorId']} -> {cid}")
                if x["status"] not in sta_by_txt:
                    sid = new_id("status")
                    T["status"].append({"statusId": sid, "status": x["status"]})
                    sta_by_txt[x["status"]] = sid
                    report["new_entities"].append(f"status '{x['status']}' -> {sid}")
                fl = x.get("FastestLap", {}) or {}
                tm = x.get("Time", {}) or {}
                T["results"].append({
                    "resultId": new_id("result"), "raceId": race_id, "driverId": drv_by_ref[d["driverId"]],
                    "constructorId": con_by_ref[c["constructorId"]], "number": v(x.get("number")), "grid": x["grid"],
                    "position": x["positionText"] if x["positionText"].isdigit() else NULL,
                    "positionText": x["positionText"], "positionOrder": x["position"],
                    "points": str(float(x["points"])), "laps": x["laps"], "time": v(tm.get("time")), "milliseconds": v(tm.get("millis")),
                    "fastestLap": v(fl.get("lap")), "rank": v(fl.get("rank")), "fastestLapTime": v((fl.get("Time") or {}).get("time")),
                    "fastestLapSpeed": NULL, "statusId": sta_by_txt[x["status"]]})
                added["results"] += 1

    # ---- structural validation (stop on failure) ----
    pk = {"races": "raceId", "results": "resultId", "drivers": "driverId", "constructors": "constructorId",
          "circuits": "circuitId", "status": "statusId"}
    for n, k in pk.items():
        keys = [r[k] for r in T[n]]
        assert len(keys) == len(set(keys)), f"duplicate {n}.{k}"
    ids = {n: {r[pk[n]] for r in T[n]} for n in pk}
    for col, ref in [("raceId", "races"), ("driverId", "drivers"), ("constructorId", "constructors"), ("statusId", "status")]:
        assert all(r[col] in ids[ref] for r in T["results"]), f"orphan results.{col}"
    assert all(r["circuitId"] in ids["circuits"] for r in T["races"]), "orphan races.circuitId"
    assert len({(r["year"], r["round"]) for r in T["races"]}) == len(T["races"]), "duplicate (year, round)"

    # ---- business checks for the requested seasons (reported, not asserted) ----
    races_s = sorted((r for r in T["races"] if int(r["year"]) in a.seasons), key=lambda r: (int(r["year"]), int(r["round"])))
    res_by_race = collections.defaultdict(list)
    for r in T["results"]:
        res_by_race[r["raceId"]].append(r)
    checks = []
    for r in races_s:
        rows = res_by_race[r["raceId"]]
        po = sorted(int(x["positionOrder"]) for x in rows)
        checks.append({
            "season": int(r["year"]), "round": int(r["round"]), "race": r["name"], "date": r["date"], "rows": len(rows),
            "unique_drivers": len({x["driverId"] for x in rows}) == len(rows),
            "grid1": sum(x["grid"] == "1" for x in rows), "grid0": sum(x["grid"] == "0" for x in rows),
            "winners": sum(x["position"] == "1" for x in rows), "order_ok": po == list(range(1, len(rows) + 1)),
            "points": sum(float(x["points"]) for x in rows),
            "classified_iff_numeric": all((x["position"] == NULL) != x["positionText"].isdigit() for x in rows)})

    hashes = {n: write(a.out, n, H[n], T[n]) for n in TABLES}
    # Power BI reads one folder only (one privacy setting): copy the curated reference files next to the tables
    ref_dir = os.path.join(os.path.dirname(os.path.abspath(a.out)), "reference")
    if os.path.isdir(ref_dir):
        for fn in os.listdir(ref_dir):
            if fn.endswith(".csv"):
                shutil.copyfile(os.path.join(ref_dir, fn), os.path.join(a.out, fn))
    raw_after ={n: hashlib.sha256(open(os.path.join(a.raw, n + ".csv"), "rb").read()).hexdigest() for n in TABLES}
    assert raw_after == raw_hash, "raw files changed!"

    last = races_s[-1]
    manifest = {
        "run_at_utc": run_at, "sources": {"kaggle_snapshot": a.raw, "jolpica_api": API, "jolpica_license": "CC BY-NC-SA 4.0"},
        "seasons": a.seasons, "latest_race_included": f"{last['year']} R{last['round']} {last['name']} ({last['date']})",
        "appended": dict(added), **report, "cross_check_existing": xcheck, "race_checks": checks,
        "output_sha256": hashes, "raw_sha256_unchanged": True}
    with open(os.path.join(a.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)

    print(f"Appended: {dict(added)}; new entities: {report['new_entities'] or 'none'}")
    for line in report["appended_races"]:
        print("  +", line)
    bad_x = [c for c in xcheck if c["differences"]]
    print(f"Cross-check of races already in Kaggle: {len(xcheck)} races, {len(bad_x)} with differences")
    for c in bad_x:
        print(f"  {c['season']} R{c['round']} {c['race']}: {c['differences'][:4]}")
    print("Race checks (season, round, rows, grid1, grid0, winners, order_ok, points, classified rule):")
    for c in checks:
        flag = "" if (c["grid1"] == 1 and c["winners"] == 1 and c["order_ok"] and c["unique_drivers"] and c["classified_iff_numeric"]) else "  <-- check"
        print(f"  {c['season']} R{c['round']:>2} {c['race'][:28]:<28} {c['date']} rows={c['rows']} g1={c['grid1']} g0={c['grid0']} win={c['winners']} order={c['order_ok']} pts={c['points']:.0f} cls={c['classified_iff_numeric']}{flag}")
    print("Latest race included:", manifest["latest_race_included"])


if __name__ == "__main__":
    main()
