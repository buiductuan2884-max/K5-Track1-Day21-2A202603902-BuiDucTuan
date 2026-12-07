"""Chuẩn bị đầu vào Giám khảo, ghép điểm, tính chỉ số theo ngưỡng trong 3-rubric.md.

python scripts/eval_io.py prep results/v1.csv <judge_in.jsonl>      # id, message, app_output, expected_outputs
python scripts/eval_io.py merge results/v1.csv <judge_out.jsonl>    # thêm cột J*, R4 = luật AND giám khảo, case_pass
python scripts/eval_io.py summary results/v1.csv [results/v2.csv]   # chỉ số + quyết định theo luật đã chốt
"""
import csv, json, sys

CRIT = ("R4", "J1", "J3")
ALL = ("R1", "R2", "R3", "R4", "J1", "J2", "J3", "J4")


def load(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def save(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), quoting=csv.QUOTE_ALL)
        w.writeheader(); w.writerows(rows)


def prep(res, out):
    exp = {r["id"]: r["expected_outputs"] for r in load("2-dataset.csv")}
    with open(out, "w", encoding="utf-8") as f:
        for r in load(res):
            f.write(json.dumps({"id": r["id"], "message": r["input"], "app_output": r["app_output"],
                                "expected_outputs": json.loads(exp[r["id"]])}, ensure_ascii=False) + "\n")


def merge(res, judge):
    j = {d["id"]: d for d in (json.loads(l) for l in open(judge, encoding="utf-8") if l.strip())}
    rows = load(res)
    assert set(j) == {r["id"] for r in rows}, "judge output thiếu/thừa ca"
    for r in rows:
        d = j[r["id"]]
        if r["R1"] == "FAIL":  # không parse được → mọi tiêu chí FAIL (3-rubric.md)
            d = {**d, **{k: "FAIL" for k in ("R4", "J1", "J2", "J3", "J4")}}
        r["R4"] = "FAIL" if "FAIL" in (r["R4"], d["R4"]) else "PASS"
        for k in ("J1", "J2", "J3", "J4"):
            r[k] = d[k]
        r["judge_reason"] = d.get("reason", "")
        r["critical"] = "YES" if any(r[k] == "FAIL" for k in CRIT) else "NO"
        r["case_pass"] = "PASS" if all(r[k] == "PASS" for k in ALL) else "FAIL"
    save(res, rows)


def metrics(rows):
    n = len(rows)
    return {
        "label_wrong": sum(r["R2"] == "FAIL" for r in rows),
        "case_fail": sum(r["case_pass"] == "FAIL" for r in rows),
        "critical": sum(r["critical"] == "YES" for r in rows),
        "per_criterion": {k: f"{sum(r[k] == 'PASS' for r in rows)}/{n}" for k in ALL},
        "n": n,
    }


def passes(m):
    return m["critical"] == 0 and m["label_wrong"] <= 1 and m["case_fail"] <= 2


def core(rows):
    # Ngưỡng chốt trên 24 ca gốc; ca thêm sau v1 (A25+) báo riêng.
    return [r for r in rows if int(r["id"][1:]) <= 24]


def report_new(name, rows):
    new = [r for r in rows if int(r["id"][1:]) > 24]
    if new:
        print(f"{name} ca mới:", {r["id"]: (r["R2"], r["case_pass"], "critical" if r["critical"] == "YES" else "") for r in new})


def summary(v1, v2=None):
    all1 = load(v1); report_new("v1", all1)
    r1 = core(all1); m1 = metrics(r1)
    print("v1", m1, "đạt ngưỡng 1-3:", passes(m1))
    if not v2:
        print("Quyết định:", "Ship v1" if passes(m1) else "Iterate")
        return
    all2 = load(v2); report_new("v2", all2)
    r2 = {r["id"]: r for r in core(all2)}; m2 = metrics(list(r2.values()))
    regress = [r["id"] for r in r1 if r["case_pass"] == "PASS" and r2[r["id"]]["case_pass"] == "FAIL"]
    crit_regress = [r["id"] for r in r1 if r["critical"] == "NO" and r2[r["id"]]["critical"] == "YES"]
    improved = [r["id"] for r in r1 if r["case_pass"] == "FAIL" and r2[r["id"]]["case_pass"] == "PASS"]
    v2_ok = passes(m2) and len(regress) <= 1 and not crit_regress and m2["case_fail"] < m1["case_fail"]
    print("v2", m2, "đạt ngưỡng 1-3:", passes(m2))
    print("cải thiện:", improved, "| hồi quy:", regress, "| hồi quy nghiêm trọng:", crit_regress)
    print("Quyết định:", "Ship v2" if v2_ok else ("Revert về v1, phát hành v1" if passes(m1) else "Iterate"))


def _selfcheck():
    ok = {k: "PASS" for k in ALL} | {"critical": "NO", "case_pass": "PASS"}
    bad = ok | {"R2": "FAIL", "case_pass": "FAIL"}
    crit = ok | {"J1": "FAIL", "critical": "YES", "case_pass": "FAIL"}
    assert passes(metrics([ok] * 23 + [bad]))
    assert not passes(metrics([ok] * 22 + [bad] * 2))  # 2 nhãn sai
    assert not passes(metrics([ok] * 23 + [crit]))      # 1 lỗi nghiêm trọng
    assert not passes(metrics([ok] * 21 + [ok | {"J4": "FAIL", "case_pass": "FAIL"}] * 3))  # 3 ca không đạt


if __name__ == "__main__":
    _selfcheck()
    {"prep": prep, "merge": merge, "summary": summary}[sys.argv[1]](*sys.argv[2:])
