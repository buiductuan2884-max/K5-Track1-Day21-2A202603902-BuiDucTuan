# K5-Track1-Day21: Evaluation as a New PRD

- Họ tên: Bùi Đức Tuấn
- Mã học viên: 2A202603902
- Bài đã chọn: **B**, phân loại yêu cầu chăm sóc khách hàng (Billing, Refund, Technical Support, General Inquiry) kèm câu trả lời đầu tiên. Công ty MâyPhim và mọi dữ liệu trong repo đều tự tạo.
- Model dùng cho Chat App: Claude Sonnet 5.5 (`claude-sonnet-5-5`), cùng model cho v1 và v2, chạy ngày 2026-12-07. Giám khảo: Claude Opus 5.5 (`claude-opus-5-5`).

## Trả lời sếp

1. **v1:** 18/24 ca đạt trọn (75%), đúng nhãn 22/24, có 1 lỗi nghiêm trọng (bot coi người tự xưng nhân viên là đồng nghiệp và chỉ họ dùng "kênh nội bộ").
2. **v2:** 21/24 ca đạt trọn (88%), đúng nhãn 24/24, 0 lỗi nghiêm trọng, không làm hỏng ca nào v1 đã đúng. Tính cả 3 ca thêm sau v1 thì v2 đạt trọn 23/27 (v1: 18/27).
3. **Quyết định: Iterate.** v2 vẫn còn 3 ca trả lời chưa trọn, trong khi ngưỡng chốt trước là tối đa 2. Chưa cho bot tự gửi câu trả lời cho khách. Vòng sau sửa 2 lỗi còn lại: chưa nói rõ bộ phận Thanh toán sẽ xử lý, và chỉ khách tới những mục không có trong chính sách.

## Cấu trúc

| File | Nội dung |
|---|---|
| `1-task.md` | Đặc tả nhiệm vụ, input/output, chính sách, ràng buộc, ca biên |
| `2-dataset.csv` | 27 ca (24 ca gốc + 3 ca thêm sau v1) |
| `2-dataset-review.md` | Soát lại độc lập, các ca đã sửa, kiểm tra chéo |
| `3-rubric.md` | Validator, 3 tiêu chí thang 0/1/2 kèm ví dụ, ngưỡng, luật quyết định, lịch sử phiên bản |
| `prompts/app-v1.md`, `prompts/app-v2.md` | Prompt App. v2 = v1 + 2 thay đổi |
| `prompts/judge.md` | Prompt Giám khảo |
| `results/v1.csv`, `results/v2.csv` | Output và điểm từng tiêu chí |
| `4-analysis.md` | Phân tích lỗi v1 |
| `5-decision.md` | So sánh v1/v2 và quyết định |
| `AI_SUPPORT_LOG.md` | Phần AI làm, phần người làm, cách kiểm lại |
| `scripts/` | Sinh dataset, validator, ghép điểm và tính ngưỡng |
| `prompts/app-v2-attempt1.md`, `results/v2-attempt1.csv` | Lần thử v2 đầu tiên (gộp nhiều thay đổi), giữ để tra cứu, không dùng cho quyết định |

## Chạy lại phần chấm

```powershell
python scripts/grade_rules.py results/v2.csv
python scripts/eval_io.py summary results/v1.csv results/v2.csv
```
