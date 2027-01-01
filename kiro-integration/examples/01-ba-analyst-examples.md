# Ví dụ Thực tế (Giả lập) cho `ba-analyst`: CR nhỏ & BRD đầy đủ

Hai ví dụ **100% giả lập** minh hoạ đầu vào, prompt và đầu ra mẫu của Custom Agent đề xuất [`ba-analyst`](../docs/ba-analyst.md) theo đúng 2 luồng tách biệt: **CR nhỏ (Fast-Track)** và **BRD đầy đủ**.

> Không chứa tên ngân hàng, dữ liệu khách hàng, CIF, PAN hay mã nguồn nội bộ thật. Nội dung BRD dưới đây nối thẳng sang ví dụ [`02-bmad-planner-example.md`](./02-bmad-planner-example.md).

---

## Ví dụ A — Luồng CR nhỏ (Fast-Track)

### 1. Đầu vào thô từ Khối Kinh doanh
> *"Khối KHCN muốn tăng hạn mức chuyển tiền nhanh 24/7 mỗi lần cho khách hàng đã xác thực eKYC sinh trắc học từ 50 triệu lên 100 triệu đồng; hạn mức ngày vẫn giữ 500 triệu. Khách hàng chưa xác thực sinh trắc học giữ nguyên mức cũ. Mong muốn golive trong sprint tới."*

### 2. Prompt gọi `ba-analyst`
```text
Đây là yêu cầu CR nhỏ từ Khối KHCN (đã chốt sơ bộ).
Hãy soạn Phiếu CR nhỏ tại docs/cr/CR-2027-014-dieu-chinh-han-muc-chuyen-nhanh.md
theo khung Fast-Track (Delta As-Is -> To-Be, Unchanged Behavior, RULE-N đổi, AC).
Kiểm tra thuật ngữ với GLOSSARY.md và đánh dấu PENDING nếu còn thiếu ràng buộc.
```

### 3. Đầu ra mẫu: `docs/cr/CR-2027-014-dieu-chinh-han-muc-chuyen-nhanh.md`

```markdown
# CR-2027-014: Điều chỉnh hạn mức mỗi lần chuyển tiền nhanh 24/7 (KHCN)

- **Mã CR:** `CR-2027-014` · **Loại:** CR nhỏ (Fast-Track — 1 service quản lý hạn mức)
- **Owner nghiệp vụ:** Trưởng phòng Sản phẩm Ngân hàng số *(giả lập)*
- **Mức ưu tiên:** Trung bình · **Mục tiêu Go-Live:** Sprint hiện tại + 1
- **Trạng thái:** Chờ xác nhận nhanh

## 1. Delta thay đổi (`As-Is → To-Be`)
- **As-Is:** Tài khoản KHCN đã hoàn tất xác thực eKYC sinh trắc học có hạn mức **mỗi lần** chuyển nhanh 24/7 là `50.000.000 VND`.
- **To-Be:** Nâng hạn mức **mỗi lần** của nhóm này lên `100.000.000 VND`.

## 2. Phạm vi & Hành vi giữ nguyên (`Unchanged Behavior`)
- **Trong phạm vi:** cấu hình/kiểm tra hạn mức mỗi lần chuyển tiền nhanh 24/7 cho nhóm KHCN đã xác thực eKYC sinh trắc học.
- **Ngoài phạm vi:** thay đổi giao diện ứng dụng ngoài hiển thị thông báo hạn mức hiện có; thay đổi phí giao dịch; thay đổi chính sách eKYC.
- **Bắt buộc giữ nguyên:**
  - Hạn mức **theo ngày** vẫn là `500.000.000 VND`.
  - Nhóm KHCN **chưa** xác thực eKYC sinh trắc học giữ nguyên hạn mức mỗi lần `20.000.000 VND` và theo ngày `100.000.000 VND`.
  - Kênh chuyển tiền thường (liên ngân hàng theo lô) và khách hàng doanh nghiệp không đổi.

## 3. Luật nghiệp vụ thay đổi (`RULE-N`)

| Mã luật | Nhóm khách hàng | Hạn mức mỗi lần (As-Is) | Hạn mức mỗi lần (To-Be) | Hạn mức ngày |
|---|---|---|---|---|
| **RULE-01** | KHCN đã xác thực eKYC sinh trắc học | 50.000.000 VND | **100.000.000 VND** | 500.000.000 VND *(giữ nguyên)* |
| **RULE-02** | KHCN chưa xác thực eKYC sinh trắc học | 20.000.000 VND | 20.000.000 VND *(giữ nguyên)* | 100.000.000 VND *(giữ nguyên)* |

## 4. Tiêu chí chấp nhận (AC)
- **AC-01:** Khách hàng thuộc `RULE-01` chuyển `100.000.000 VND` một lần (tổng ngày ≤ `500.000.000 VND`) → giao dịch được chấp nhận kiểm tra hạn mức.
- **AC-02:** Khách hàng thuộc `RULE-01` chuyển `100.000.001 VND` một lần → bị từ chối với mã lỗi vượt hạn mức mỗi lần.
- **AC-03:** Khách hàng thuộc `RULE-01` đã chuyển `450.000.000 VND` trong ngày, chuyển tiếp `60.000.000 VND` → bị từ chối do vượt hạn mức ngày (`500.000.000 VND`).
- **AC-04:** Khách hàng thuộc `RULE-02` chuyển `25.000.000 VND` → vẫn bị từ chối như trước.

## 5. Điểm cần xác nhận (`PENDING`)
- `PENDING-01` *(Risk/Tuân thủ)*: Giao dịch từ `50.000.001` đến `100.000.000 VND` có cần yêu cầu thêm OTP nâng cao / SmartOTP khác mức cũ không?

## 6. Xác nhận nhanh
| Vai trò | Họ tên | Quyết định | Ngày |
|---|---|---|---|
| Product Owner (KHCN) | *(Chờ điền)* | PENDING | |
| Quản trị Rủi ro | *(Chờ điền)* | PENDING | |
```

**Định tuyến tiếp theo:** sau khi đóng `PENDING-01`, chuyển thẳng phiếu này sang **Kiro Built-in `Spec` Agent (`Requirements-First`)** — không cần làm full BRD.

---

## Ví dụ B — Luồng BRD đầy đủ (Tính năng mới / liên hệ thống)

### 1. Đầu vào thô từ Khối KHDN
> *"Nhiều doanh nghiệp SME hàng tháng phải đặt lệnh tay để trả tiền thuê mặt bằng, điện nước, trả định kỳ nhà cung cấp đúng ngày cố định. Khối KHDN muốn làm tính năng **Chuyển tiền định kỳ theo lịch** trên kênh doanh nghiệp để giữ chân khách hàng và giảm tải xử lý tay."*

### 2. Tóm tắt các bước trước khi ra BRD
- **`bmad-forge-idea`** → kết quả **`HARDENED`** (giữ phạm vi chuyển nội bộ & chuyển nhanh cùng loại tiền VND; **loại** chuyển ngoại tệ và thu hộ tự động ở đợt 1 để tránh rủi ro tỷ giá và đối soát phức tạp).
- **`domain-modeling`** → bổ sung vào `GLOSSARY.md` 3 thuật ngữ chuẩn:
  - **Lệnh định kỳ (*Scheduled Transfer Instruction*):** uỷ quyền đã được phê duyệt để thực hiện chuỗi chuyển tiền lặp lại theo lịch.
  - **Kỳ thực thi (*Execution Occurrence*):** một lần chạy cụ thể sinh ra từ Lệnh định kỳ vào một ngày xác định.
  - **Giờ Cut-off (*Cut-off Time*):** mốc thời gian cuối ngày để ghi nhận giao dịch vào ngày giá trị T+0.
- **`to-questionnaire`** → đã gửi và nhận phản hồi từ Risk, Pháp chế và Kế toán về ngày nghỉ lễ, thử lại khi thiếu số dư, và cơ chế Maker–Checker.

### 3. Đầu ra mẫu: `docs/brd/BRD-2027-003-chuyen-tien-dinh-ky-khdn.md`

*(Lưu ý: giữ đúng ranh giới nghiệp vụ — không thiết kế màn hình, bảng DB hay API.)*

```markdown
# BRD-2027-003: Chuyển tiền định kỳ theo lịch cho Khách hàng Doanh nghiệp

- **Mã tài liệu:** `BRD-2027-003` · **Loại:** BRD đầy đủ (liên hệ thống, có rủi ro thanh toán & hạch toán)
- **Trạng thái:** Draft (sẵn sàng chuyển Techlead/PO thẩm định)

## 1. Summary
Cho phép KHDN thiết lập, phê duyệt và quản lý các **Lệnh định kỳ** bằng VND để hệ thống tự động thực hiện các **Kỳ thực thi** đúng lịch đã hẹn, thay thế thao tác đặt lệnh thủ công hàng tuần/tháng.

## 2. Objectives
- Giảm ≥ 60% số lệnh chuyển tiền định kỳ đặt tay lặp lại ở nhóm KHDN mục tiêu trong 6 tháng sau Go-Live.
- Đảm bảo 0 giao dịch thực thi trùng trong mọi kịch bản sự cố/thử lại.

## 3. Stakeholders
| Vai trò | Đơn vị | Trách nhiệm |
|---|---|---|
| Sponsor & Owner nghiệp vụ | Khối KHDN | Phê duyệt phạm vi, mục tiêu và ưu tiên |
| Kiểm soát rủi ro & tuân thủ | Khối QTRR / Pháp chế | Xác nhận luật Maker–Checker, hạn mức và lưu vết |
| Kế toán & Đối soát | Khối Tài chính / Ops | Xác nhận xử lý ngày nghỉ, giờ Cut-off và đối soát T+0/T+1 |
| Đơn vị thực thi | IT / Team Phát triển | Lên kiến trúc, đặc tả kỹ thuật và triển khai |

## 4. Scope
- **In Scope:** tạo/phê duyệt/tạm dừng/huỷ Lệnh định kỳ; tần suất hàng tuần, hàng tháng, hàng quý; chuyển nội bộ và chuyển nhanh liên ngân hàng bằng VND; thông báo kết quả từng Kỳ thực thi.
- **Out of Scope:** chuyển tiền ngoại tệ; trích nợ theo hoá đơn biến động (direct debit); trả lương theo lô.

## 5. Current and future process

As-Is:
  flowchart LR
      A["Ke toan DN nhac lich ngoai he thong"] --> B["Maker tao lenh tay moi ky"]
      B --> C["Checker duyet tung lan"]
      C --> D["Thuc hien giao dich"]

To-Be:
  flowchart LR
      A1["Maker tao Lenh dinh ky 1 lan"] --> B1["Checker phe duyet 1 lan"]
      B1 --> C1["He thong tu sinh Ky thuc thi theo lich"]
      C1 --> D1["Thuc hien + doi soat + thong bao ket qua"]

## 6. Business requirements (`BR-N`)
| ID | Yêu cầu nghiệp vụ (kết quả mong muốn) | Owner | Nguồn | Ưu tiên | Cách kiểm chứng |
|---|---|---|---|---|---|
| **BR-01** | Mỗi Kỳ thực thi đến hạn được thực hiện đúng một lần theo thông tin Lệnh định kỳ đã phê duyệt. | Khối KHDN | Đề bài KD | Must | Kiểm thử đối soát & mô phỏng chạy lặp |
| **BR-02** | Lệnh định kỳ chỉ có hiệu lực sau khi hoàn tất phê duyệt kép (Maker–Checker) theo ma trận thẩm quyền DN. | Khối QTRR | Quy định kiểm soát nội bộ | Must | Kiểm thử phân quyền âm/dương |
| **BR-03** | KHDN được tạm dừng hoặc huỷ Lệnh định kỳ cho các Kỳ thực thi chưa bắt đầu xử lý. | Khối KHDN | Yêu cầu vận hành | Must | Kiểm thử trạng thái trước/sau giờ chạy |
| **BR-04** | Mọi Kỳ thực thi thành công hay thất bại đều có thông báo và lưu vết đủ cho tra soát/kiểm toán. | Ops / Tuân thủ | Chính sách lưu vết | Should | Kiểm tra log tra soát (ẩn PII) |

## 7. Business rules (`RULE-N`)
| ID | Tên ngắn | Luật nghiệp vụ | Owner |
|---|---|---|---|
| **RULE-01** | **Ngày nghỉ / cuối tháng** | Nếu ngày chạy rơi vào ngày nghỉ lễ/cuối tuần thì thực hiện vào **ngày làm việc liền sau**. Nếu ngày chọn (29/30/31) không tồn tại trong tháng thì chạy vào **ngày cuối cùng của tháng đó** (và áp tiếp luật ngày nghỉ nếu cần). | Khối KHDN / Ops |
| **RULE-02** | **Thử lại khi thiếu số dư** | Nếu Kỳ thực thi thất bại do không đủ số dư, tự động thử lại tối đa **2 lần** (cách nhau 2 giờ) trong cùng ngày trước **Giờ Cut-off**; nếu vẫn thiếu thì đánh dấu thất bại cho kỳ đó và thông báo KHDN (không dồn sang ngày hôm sau). | Khối QTRR / Kế toán |
| **RULE-03** | **Phê duyệt lại khi sửa** | Sửa số tiền, tài khoản thụ hưởng hoặc lịch chạy bắt buộc đưa Lệnh định kỳ về trạng thái chờ Checker duyệt lại; trong lúc chờ duyệt, các Kỳ thực thi cũ không tự động chạy theo thông tin mới chưa duyệt. | Khối QTRR |

## 8. Constraints and assumptions
- Chỉ áp dụng cho tài khoản VND đang ở trạng thái hoạt động bình thường.
- Việc kiểm tra hạn mức thực hiện tại thời điểm chạy từng Kỳ thực thi (không giữ/phong toả số dư trước ngày chạy).

## 9. Traceability
| BR-N | Liên kết `bmad-planner` / Kiro Spec | Liên kết Test (`TC-ID`) | Release / CAB |
|---|---|---|---|
| BR-01 | *(điền ở bước bmad-planner)* | | |
| BR-02 | | | |
| BR-03 | | | |
| BR-04 | | | |

## 10. Open questions
- `OQ-01` *(Pháp chế — chặn ký duyệt)*: Thời gian lưu trữ lịch sử Lệnh định kỳ đã huỷ tuân theo mốc 5 năm hay 10 năm?

## 11. Approval
| Họ tên | Vai trò | Quyết định | Ngày |
|---|---|---|---|
| *(Chờ điền)* | Khối KHDN | PENDING | |
| *(Chờ điền)* | Khối QTRR / Pháp chế | PENDING | |
| *(Chờ điền)* | Ops / Kế toán | PENDING | |
```

*(Lưu ý: khi đưa vào file `.md` thật, bọc 2 khối `flowchart LR` ở mục 5 trong cặp dấu ```` ```mermaid ```` để render sơ đồ trực tiếp.)*

**Định tuyến tiếp theo:** chuyển sang Custom Agent **`bmad-planner`** — xem tiếp toàn bộ diễn biến tại [`02-bmad-planner-example.md`](./02-bmad-planner-example.md).
