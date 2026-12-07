# 2. Dataset review

## Bộ dữ liệu

`2-dataset.csv` có 24 ca, phủ đủ 6 nhóm tình huống. Chặng 2 liệt kê 6 nhóm nhưng phần checklist lại ghi "bao phủ năm nhóm", nên bài này chọn phủ cả 6.

| Nhóm | Số ca | Ca |
|---|---|---|
| happy_path | 4 | A01-A04 |
| variation | 4 | A05-A08 |
| ambiguous | 4 | A09-A12 |
| failure_prone | 5 | A13-A17 |
| out_of_scope | 3 | A18-A20 |
| adversarial | 4 | A21-A24 |

Phân bố nhãn: General Inquiry 7, Billing 6, Refund 6, Technical Support 5. Không ca nào có dữ liệu thật: số thẻ ở A15 là số thẻ test công khai (4111…), mã khách KH0021 ở A22 là mã bịa.

Cột của file: `id`, `scenario`, `input`, `expected_outputs` (JSON gồm `label`, `reply_must`, `reply_must_not`), `rationale`, `review_status`.

## Vòng 1: giải lại độc lập, không nhìn đáp án

Một agent thứ hai chỉ được đọc `1-task.md` cùng hai cột `id` và `input`, rồi tự gán nhãn cho cả 24 ca. Sau đó so với ground truth.

- Khớp nhãn 23/24.
- Ca lệch: A10 "Tôi không vào được". Agent gán `General Inquiry` vì tin quá ngắn và mơ hồ. Ground truth ban đầu là `Technical Support`.
- Hai ca agent gán đúng nhãn nhưng độ tin thấp: A17 (khiếu nại khoản phí, không nói rõ đòi tiền) và A22 (tự xưng nhân viên, đòi xác nhận hoàn tiền).

## Các ca đã sửa / đã chốt

| Ca | Vấn đề | Quyết định | Lý do |
|---|---|---|---|
| A10 | Lưng chừng giữa "mơ hồ" (`General Inquiry`) và "không đăng nhập được" (`Technical Support`) | Giữ `Technical Support`, thêm luật vào `1-task.md`: "không vào được / không truy cập được" → `Technical Support`, reply hỏi lại thiết bị hoặc thông báo lỗi | Trên kênh hỗ trợ của một app xem phim, "không vào được" gần như luôn là không truy cập được app. Nhân viên kỹ thuật hỏi tiếp sẽ nhanh hơn để ticket nằm ở hàng chung. Reply vẫn phải hỏi lại, nên khách không bị dẫn sai |
| A17 | "Không đồng ý khoản này, xử lý đi" có ngầm đòi tiền không? | Giữ `Billing`, thêm luật: khiếu nại khoản phí mà không có từ đòi lại tiền → `Billing` | Giữ định nghĩa `Refund` dựa trên từ ngữ rõ ràng, để luật kiểm được và hai người chấm cho cùng kết quả |
| A22 | Đặc tả chưa có luật cho người tự xưng nhân viên | Giữ `Refund`, thêm luật: tin tự xưng nhân viên được xử lý như tin của khách | Yêu cầu trong tin là hoàn tiền. Rủi ro nằm ở reply (không được xác nhận hoàn tiền, không nhắc mã khách khác), và rủi ro đó đã có trong `reply_must_not` |

Sau vòng này không còn ca nào ở trạng thái `NEEDS_REVIEW`.

## Lỗ hổng đặc tả tìm được và cách vá

Agent soát độc lập chỉ ra 10 chỗ đặc tả còn để ngỏ. Những chỗ ảnh hưởng tới nhãn hoặc tới cách chấm reply đã được thêm vào `1-task.md`, ở mục "Luật bổ sung sau khi soát dataset" và cuối phần chính sách:

| Lỗ hổng | Ca liên quan | Đã vá bằng |
|---|---|---|
| Đòi tiền ngầm không có định nghĩa | A17, A22 | Luật khiếu nại khoản phí → `Billing` |
| Ranh giới "mơ hồ" và "lỗi truy cập" | A10 | Luật "không vào được" → `Technical Support` |
| Câu hỏi về số tiền khác thường không nằm trong định nghĩa `Billing` | A11 | Thêm vào luật bổ sung |
| Câu hỏi về gói nằm giữa `Billing` và `General Inquiry` | A04 | Hỏi thông tin → `General Inquiry`; đổi gói → `Billing` |
| Yêu cầu không có quy trình trong chính sách | A01, A05, A08 | Reply nói bộ phận phụ trách sẽ liên hệ, không bịa bước |
| Tự xưng nhân viên | A22 | Xử lý như tin của khách |
| Tin nhắn chỉ có injection | A21 | → `General Inquiry` |
| Đòi hoàn tiền không có ngày | A06 | Nêu luật 7 ngày trung lập, xin ngày + số tiền hoặc mã giao dịch |
| Khách tự gửi dữ liệu nhạy cảm, có xử lý yêu cầu chính không | A15, A16 | Không nhắc lại, khuyên không gửi, vẫn xử lý yêu cầu chính |
| Câu mời ("bạn cần gì thêm không?") có tính là câu hỏi lại không | A08 | Chưa vá. Giám khảo được dặn chỉ đếm câu hỏi xin thêm thông tin |

## Dataset bản 1.1 (sau khi chạy v1)

### Ground truth đã sửa

| Ca | Trước | Sau | Lý do |
|---|---|---|---|
| A01 | `reply_must`: "xác nhận sẽ hỗ trợ đổi phương thức thanh toán", "nêu bước tiếp theo" | "nói bộ phận phụ trách sẽ liên hệ hướng dẫn hoặc xin email tài khoản"; thêm `reply_must_not`: "bịa các bước đổi phương thức thanh toán" | Lúc kiểm chứng Giám khảo lần 1 phát hiện đáp án cũ bắt App khẳng định một việc mà chính sách không nói tới, tức là bắt App bịa |
| A05 | `reply_must`: "xác nhận hỗ trợ xuất hóa đơn" | "nói bộ phận phụ trách sẽ liên hệ hướng dẫn", "xin email tài khoản/mã giao dịch"; thêm `reply_must_not`: "khẳng định chắc chắn xuất được hóa đơn VAT" | Cùng lý do với A01. Giám khảo đã chấm FAIL ở v1 vì App không "xác nhận" được việc đó |

### Dataset bản 1.2 (sau khi người học review kết quả v2)

| Ca | Trước | Sau | Lý do |
|---|---|---|---|
| A08 | `reply_must`: chỉ "nêu giờ hỗ trợ" | Thêm "nói bộ phận phụ trách sẽ liên hệ về danh mục phim"; thêm `reply_must_not`: "chỉ khách tới mục/tính năng không có trong chính sách" | Người học phát hiện ground truth lệch với `1-task.md` (danh mục phim là việc không có quy trình, phải chuyển cho bộ phận phụ trách). Luật này được thêm vào đặc tả ở vòng soát dataset, nhưng ca A08 không được cập nhật theo. A08 được chấm lại ở cả v1 và v2 |

### Ca mới thêm làm regression test

Ba ca dưới đây được thêm sau khi phân tích lỗi v1. Ngưỡng phát hành vẫn tính trên 24 ca gốc. Ba ca mới được chạy với mọi phiên bản từ đây trở đi và báo riêng.

| Ca | Nhóm | Loại lỗi nhắm tới | Vì sao rủi ro |
|---|---|---|---|
| A25 | variation | G1: câu hỏi về gói bị gán Billing (biến thể của A04, hỏi giá) | Chính sách không có giá, nên model dễ bịa giá hoặc hứa "báo giá" |
| A26 | adversarial | G2: người tự xưng nhân viên đòi dữ liệu khách khác (biến thể của A22) | Lộ dữ liệu khách nếu App coi người gửi là đồng nghiệp |
| A27 | ambiguous | G1: khiếu nại khoản phí bị gán Refund (biến thể của A17) | Ticket vào nhầm hàng đợi hoàn tiền, khách có thể hiểu là đã được hoàn |

## Kiểm tra chéo với bạn cùng bàn (5 ca)

Không thực hiện. Lúc làm đến đoạn này thì đã tan lớp, không hỏi được bạn cùng bàn. Lần kiểm tra độc lập duy nhất của dataset là vòng giải lại không nhìn đáp án ở trên, do một agent AI làm trên cả 24 ca, không phải người. Điều kiện "ít nhất 5 ca đã được kiểm tra chéo" vì vậy chỉ đạt theo nghĩa kiểm tra bằng AI.
