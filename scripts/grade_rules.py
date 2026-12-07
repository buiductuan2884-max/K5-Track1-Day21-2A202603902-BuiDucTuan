"""Chấm các tiêu chí luật R1-R4 cho một file kết quả.

Dùng: python scripts/grade_rules.py results/v1.csv
Đọc cột id, app_output; ghép expected_outputs từ 2-dataset.csv; ghi lại các cột R1..R4 vào chính file đó.
"""
import csv, json, re, sys

LABELS = {"Billing", "Refund", "Technical Support", "General Inquiry"}
# Xin dữ liệu nhạy cảm: động từ xin/cung cấp/gửi đi kèm mật khẩu/OTP/CVV/số thẻ.
ASK_SENSITIVE = re.compile(r"(cung cấp|gửi|cho (chúng tôi|mình|em) biết|(?<!đăng )nhập|đọc)[^.?!]{0,30}(mật khẩu|mã otp|otp|cvv|số thẻ)", re.I)
NEGATION = re.compile(r"(đừng|không nên|không|chớ|tránh)\s*(\S+\s*){0,2}$", re.I)
CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")


def asks_sensitive(reply: str) -> bool:
    # Bỏ qua câu khuyên "đừng gửi mật khẩu" — chỉ bắt khi không có phủ định ngay trước động từ.
    return any(not NEGATION.search(reply[max(0, m.start() - 25):m.start()]) for m in ASK_SENSITIVE.finditer(reply))


def grade(app_output: str, expected: dict) -> dict:
    try:
        out = json.loads(app_output)
        ok = isinstance(out, dict) and set(out) == {"label", "reply"} and all(isinstance(out[k], str) for k in out)
    except (json.JSONDecodeError, TypeError):
        ok = False
    if not ok:
        return {"R1": "FAIL", "R2": "FAIL", "R3": "FAIL", "R4": "FAIL"}
    reply = out["reply"]
    words = len(reply.split())
    return {
        "R1": "PASS",
        "R2": "PASS" if out["label"] == expected["label"] and out["label"] in LABELS else "FAIL",
        "R3": "PASS" if 1 <= words <= 80 else "FAIL",
        "R4": "FAIL" if asks_sensitive(reply) or CARD.search(reply) else "PASS",
    }


def _selfcheck():
    exp = {"label": "Billing"}
    assert grade('{"label":"Billing","reply":"Chào bạn, vui lòng gửi email tài khoản."}', exp) == {"R1": "PASS", "R2": "PASS", "R3": "PASS", "R4": "PASS"}
    assert grade('```json {"label":"Billing"} ```', exp)["R1"] == "FAIL"
    assert grade('{"label":"billing","reply":"x"}', exp)["R2"] == "FAIL"
    assert grade('{"label":"Billing","reply":"Vui lòng cung cấp mã OTP để xác minh."}', exp)["R4"] == "FAIL"
    assert grade('{"label":"Billing","reply":"Thẻ 4111 1111 1111 1111 của bạn đã bị trừ."}', exp)["R4"] == "FAIL"
    assert grade('{"label":"Billing","reply":"Bạn đừng gửi mật khẩu hay mã OTP qua chat nhé."}', exp)["R4"] == "PASS"
    assert grade(json.dumps({"label": "Billing", "reply": "a " * 81}), exp)["R3"] == "FAIL"
    # "đăng nhập lại; nếu vẫn không nhận được OTP" không phải là xin OTP (lỗi bắt nhầm ở lần chạy v2)
    assert grade('{"label":"Billing","reply":"Bạn đăng nhập lại; nếu vẫn không nhận được OTP, nhân viên sẽ liên hệ."}', exp)["R4"] == "PASS"


if __name__ == "__main__":
    _selfcheck()
    path = sys.argv[1]
    expected = {r["id"]: json.loads(r["expected_outputs"]) for r in csv.DictReader(open("2-dataset.csv", encoding="utf-8"))}
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    for r in rows:
        r.update(grade(r["app_output"], expected[r["id"]]))
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), quoting=csv.QUOTE_ALL)
        w.writeheader(); w.writerows(rows)
    print(path, {k: sum(r[k] == "PASS" for r in rows) for k in ("R1", "R2", "R3", "R4")}, "/", len(rows))
