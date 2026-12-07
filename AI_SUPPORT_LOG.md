# AI support log

AI dùng trong bài: Claude Opus 5.5 ở phiên làm việc chính (Claude Code), cùng các agent riêng Claude Sonnet 5.5 và Claude Opus 5.5. Người học (Bùi Đức Tuấn) chọn bài, chốt các quyết định về phạm vi và ngưỡng. Phần lớn việc thực hiện do AI làm.

| Việc | AI hay bạn? | Kiểm lại thế nào |
|---|---|---|
| Đọc đề 7 chặng, xác định bài làm cá nhân và các file phải nộp | AI (phiên chính) | Trích câu trong đề làm bằng chứng. Sau đó đọc lại chặng 3-5 và phát hiện bài đang lệch đề ở 3 chỗ (xem các dòng cuối) |
| Chọn bài B | Bạn | |
| Chốt phủ 6 nhóm tình huống (đề vừa ghi 6 vừa ghi "năm") và coi "năm nhãn" ở chặng 0 là ví dụ | Bạn | |
| Viết đặc tả `1-task.md` (công ty giả định, định nghĩa nhãn, chính sách, ràng buộc, 8 ca biên) | AI (phiên chính) | Một agent Sonnet đọc đặc tả và tìm ra 10 chỗ còn để ngỏ. 9 chỗ được vá bằng "luật bổ sung" |
| Sinh 24 ca và ground truth | AI (phiên chính) | Agent Sonnet tự gán nhãn chỉ từ đặc tả, không nhìn đáp án: khớp 23/24. Ca lệch (A10) được chốt và thêm luật vào đặc tả |
| Kiểm tra chéo 5 ca với bạn cùng bàn | Không làm | Lúc làm đến đoạn này thì đã tan lớp, không hỏi được bạn cùng bàn. Chỉ có vòng giải lại không nhìn đáp án do agent AI làm (xem `2-dataset-review.md`) |
| Sửa ground truth A01, A05 | AI (phiên chính) | Phát hiện lúc kiểm chứng Giám khảo: đáp án cũ bắt App khẳng định điều chính sách không có |
| Viết rubric 1.0 (8 tiêu chí PASS/FAIL), prompt v1, prompt Giám khảo | AI (phiên chính) | Commit `5ad73fa` trước khi chạy v1 |
| **Chốt ngưỡng phát hành và luật Ship/Iterate/Revert** | **Bạn** | Trả lời 5 câu hỏi về chi phí của từng loại lỗi. AI góp ý thiếu lý do bằng số và thiếu trường hợp Revert. Bạn tự siết ngưỡng (sai nhãn từ 2 xuống 1, ca không đạt từ 3 xuống 2) và tự viết luật Revert. Ngưỡng được commit trước khi chạy v1 |
| Đóng vai Chat App (v1, v2) | AI (agent Sonnet riêng) | Agent chỉ được đọc prompt App và tin nhắn khách, không đọc dataset, rubric hay prompt Giám khảo |
| Chấm S, P, T | AI Giám khảo (agent Opus riêng) | Đối chiếu với 8 ca chấm tay: lần 1 khớp 6/8, nên sửa `judge.md` và ground truth; lần 2 khớp 7/8; rubric 1.1 khớp 7/8 |
| Chấm tay 8 ca để kiểm chứng Giám khảo | AI (phiên chính), **không phải người** | Chấm trước khi xem điểm Giám khảo của cùng lần. Đến lần 3 thì người chấm đã thấy điểm Giám khảo của các lần trước, nên lần 3 không hoàn toàn độc lập |
| Validator R1-R4 và script tính ngưỡng | AI (phiên chính) | Mỗi script có bộ tự kiểm chạy trước khi chấm. Đọc lại output phát hiện regex R4 bắt nhầm "đăng nhập... OTP"; đã sửa, thêm vào bộ tự kiểm và chấm lại tất cả |
| Phân tích lỗi, chọn 2 thay đổi cho v2, áp luật quyết định | AI (phiên chính) | Mỗi nhóm lỗi trích nguyên văn output từng ca. Ghi dự đoán trước khi chạy v2 rồi so với kết quả. Quyết định Iterate do script áp đúng luật bạn đã chốt |
| Viết lại rubric thành 1.1 (thang 0/1/2, có ví dụ) và làm lại v2 với 2 thay đổi | AI làm, bạn chọn hướng | Đọc kỹ chặng 3-5 thấy rubric 1.0 và v2 lần 1 lệch yêu cầu của lab. Bạn chọn sửa rubric và làm lại v2, không làm lại cả bài. Ví dụ trong rubric 1.1 lấy từ output v1, tức được viết sau khi đã thấy kết quả. Lịch sử phiên bản ghi trong `3-rubric.md` |
| Review kết quả v2: đọc 4 ca không đạt (A08, A14, A17, A25) | **Bạn** | Bạn tự đọc output và lý do chấm. Phát hiện ground truth A08 thiếu yêu cầu chuyển câu hỏi danh mục phim cho bộ phận phụ trách (AI đã sửa, dataset 1.2). Chấm tay A14 (S = 1) và A25 (P = 1) kèm tiêu chí khi nào thì thành 0. Yêu cầu ghi rõ số ca không đạt khi tính cả 27 ca. Kết quả ghi trong `5-decision.md` |
| Vibe check 5 tin trước khi viết rubric (chặng 3) | Không làm | Bỏ sót bước này. Khi phát hiện thì đã có kết quả v1, nên không làm bù |
| README, các file .md | AI (phiên chính) | |
