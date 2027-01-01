# Ví dụ Thực tế (Giả lập) cho `bmad-planner`: Từ BRD sang EARS & Handoff Kiro `Spec`

Ví dụ này **nối tiếp trực tiếp** từ [`BRD-2027-003` trong `01-ba-analyst-examples.md`](./01-ba-analyst-examples.md) để minh hoạ trọn luồng bên trong Custom Agent [`bmad-planner`](../agents/bmad-planner.md) cho đến bước bàn giao sang **Kiro Built-in `Spec` Agent**.

> 100% giả lập; không chứa tên ngân hàng, PII, CIF, PAN, mã nguồn hay hostname nội bộ thật.

---

## Bước 1 — Mở `bmad-planner` và tra cứu `knowledgeBase`

Chuyển agent trên IDE (`Agent Picker → bmad-planner`) hoặc CLI (`/agent swap bmad-planner`), sau đó dán prompt:

```text
Đầu vào là #BRD-2027-003-chuyen-tien-dinh-ky-khdn.md và #GLOSSARY.md.
1. Tra cứu ServiceDocs (knowledgeBase) xem có ADR hoặc hợp đồng dịch vụ thanh toán/lịch chạy nào liên quan.
2. Chạy /bmad-party-mode ngắn để phản biện rủi ro kỹ thuật & vận hành cho BR-01..BR-04 và RULE-01..RULE-03.
3. Dùng Winston phác excerpt thiết kế & AD-n cần thiết (không sửa src/).
4. Dùng Sofia cắt 1 story EARS đầu tiên (story-scheduled-transfer-execution.md) kèm INV-N.
5. Dừng và xuất khối Handoff sang Kiro Built-in Spec Agent (không tự ghi .kiro/specs/).
```

---

## Bước 2 — Tóm tắt phản biện đa vai (`bmad-party-mode` — "Hội đồng Ngân hàng")

`bmad-planner` đóng 4 vai rà lỗ hổng mà BRD nghiệp vụ thường chưa nói rõ ở tầng hệ thống:

- **Core Banking / DBA:** nếu chạy nhiều instance scheduler (active-active) để đảm bảo HA, hai node cùng quét một Kỳ thực thi đến hạn có thể hạch toán trùng hai lần → bắt buộc có **khoá idempotency duy nhất theo kỳ**.
- **Ops Đối soát:** ở `RULE-02` (thử lại cách nhau 2 giờ trước **Giờ Cut-off**), nếu lần thử lại 1 bị **timeout ở đối tác thanh toán** (trạng thái *unknown*) thì tuyệt đối **không được** tự bắn lệnh chuyển mới ở lần thử 2 trước khi tra soát trạng thái lệnh cũ.
- **QA:** kiểm tra `RULE-01` trên các mốc lịch hiểm: ngày 29/02 năm nhuận vs 28/02 năm thường, ngày 31/01 sang tháng 02, và trường hợp ngày cuối tháng đồng thời rơi vào cuối tuần/ngày lễ.

---

## Bước 3 — Trích đoạn thiết kế & quyết định kiến trúc (Winston — `solution-design`)

*(Lưu tại `_bmad-output/scheduled-transfer/solution-design.md`, chỉ là hợp đồng kỹ thuật — chưa viết code.)*

- **`AD-01` — Idempotency Key theo Kỳ thực thi:** mỗi Kỳ thực thi sinh khoá duy nhất `idemKey = "{instructionId}:{executionDate}"` (ràng buộc `UNIQUE` ở DB). Mọi worker chạy lặp hay retry nội bộ đều đi qua cùng khoá này để bảo đảm **at-most-once settlement** ở hệ thống lõi.
- **`AD-02` — Phân biệt lỗi `INSUFFICIENT_FUNDS` vs `UNKNOWN_TIMEOUT`:** chỉ được lên lịch retry theo `RULE-02` khi hệ thống lõi trả mã **từ chối chắc chắn do thiếu số dư**; khi timeout/mất kết nối, chuyển trạng thái sang `PENDING_RECON` và kích hoạt job truy vấn trạng thái (không tự gửi lệnh mới).
- **`AD-03` — Tách tính lịch (*Calendar Resolver*) thành module sâu thuần logic:** tách toàn bộ luật `RULE-01` (cuối tháng, năm nhuận, bảng ngày nghỉ) ra khỏi scheduler I/O để test tất định và chạy PBT dễ dàng.

---

## Bước 4 — Artifact bàn giao chuẩn EARS (Sofia — `story-scheduled-transfer-execution.md`)

*(Lưu tại `_bmad-output/scheduled-transfer/story-scheduled-transfer-execution.md`.)*

```markdown
# Story: Thực thi một Kỳ thực thi của Lệnh định kỳ đến hạn

- **Nguồn:** `BRD-2027-003` (`BR-01`, `BR-04`, `RULE-01`, `RULE-02`) · `solution-design.md` (`AD-01`, `AD-02`, `AD-03`)
- **Thuật ngữ:** `GLOSSARY.md` (*Lệnh định kỳ*, *Kỳ thực thi*, *Giờ Cut-off*)

## Yêu cầu (EARS)
- **REQ-01 (`BR-01`, `AD-01`):** WHEN một Lệnh định kỳ đang ở trạng thái đã duyệt đến ngày chạy hợp lệ, THE SYSTEM SHALL tạo đúng một bản ghi Kỳ thực thi với khoá duy nhất `instructionId:executionDate` trước khi gửi lệnh thanh toán.
- **REQ-02 (`RULE-01`, `AD-03`):** WHEN ngày chạy định kỳ (29/30/31) không tồn tại trong tháng đích hoặc rơi vào ngày nghỉ lễ/cuối tuần, THE SYSTEM SHALL điều chỉnh ngày thực thi theo thứ tự: (1) kẹp về ngày cuối cùng của tháng đích, rồi (2) dời sang ngày làm việc liền sau.
- **REQ-03 (`RULE-02`, `AD-02`):** WHEN hệ thống lõi trả kết quả thất bại chắc chắn do không đủ số dư, THE SYSTEM SHALL lên lịch thử lại tối đa 2 lần, mỗi lần cách nhau 2 giờ và phải trước Giờ Cut-off trong ngày; WHEN quá số lần hoặc quá Giờ Cut-off, THE SYSTEM SHALL chốt trạng thái Kỳ thực thi là `FAILED_INSUFFICIENT_FUNDS` và gửi thông báo cho KHDN.
- **REQ-04 (`AD-02`):** WHEN lệnh thanh toán bị timeout hoặc trả trạng thái chưa xác định, THE SYSTEM SHALL chuyển Kỳ thực thi sang `PENDING_RECON` và KHÔNG tự động phát sinh lệnh chuyển mới cho đến khi có kết quả đối soát.
- **REQ-05 (`BR-04`):** WHEN một Kỳ thực thi kết thúc ở bất kỳ trạng thái nào, THE SYSTEM SHALL ghi nhận audit trail (mã Lệnh định kỳ, kỳ chạy, thời điểm, trạng thái, mã lỗi đã ẩn dữ liệu nhạy cảm) và phát sự kiện thông báo.

## Bất biến dùng cho Kiro Correctness (PBT)
- **INV-01:** Với mọi tổ hợp chạy song song N worker trên cùng `(instructionId, executionDate)`, số lệnh thanh toán thực tế được tạo ra luôn ≤ 1.
- **INV-02:** Ngày thực thi do `Calendar Resolver` tính ra luôn là ngày làm việc hợp lệ và không bao giờ rơi sau cuối tháng khi tháng đích đủ ngày làm việc (và không bao giờ rớt về tháng trước).
- **INV-03:** Tổng số lần thử lại do lỗi thiếu số dư của một Kỳ thực thi luôn thuộc `[0, 2]` và mọi lần thử lại đều có timestamp `< cutOffTime`.

## Ngoài phạm vi story này
- Màn hình tạo/phê duyệt Maker–Checker (`BR-02`, `RULE-03` — sẽ nằm ở story riêng).
- Luồng tạm dừng / huỷ Lệnh định kỳ (`BR-03` — story riêng).
```

---

## Bước 5 — Khối Handoff do `bmad-planner` xuất ra (DỪNG trước `src/` và `.kiro/specs/`)

Vì `bmad-planner` bị khoá `fs_write` không được ghi vào `src/**` hay `.kiro/specs/**`, agent dừng lại đúng quy tắc và xuất khối sau:

```text
=== HANDOFF SANG KIRO BUILT-IN SPEC AGENT ===
Agent đích: Spec (Design-First — vì có ràng buộc idempotency, timeout & PBT ở AD-01..AD-03)
Cách chuyển:
  - Kiro IDE: Agent Picker → Spec (hoặc bấm "Build with spec")
  - Kiro CLI: /agent swap spec   (hoặc kiro-cli chat --mode spec)

Prompt dán vào:
Tạo Feature Spec (Design-First) tại .kiro/specs/scheduled-transfer-execution/
dựa trên #_bmad-output/scheduled-transfer/solution-design.md,
#_bmad-output/scheduled-transfer/story-scheduled-transfer-execution.md và #GLOSSARY.md.
1. Giữ nguyên AD-01..AD-03 trong design.md và áp codebase-design tách Calendar Resolver thành deep module thuần logic.
2. Sinh requirements.md bám sát REQ-01..REQ-05 và INV-01..INV-03.
3. Nhắc mình chạy Analyze Requirements trước khi duyệt sang tasks.md và bật Correctness PBT cho INV-01..INV-03.
```

> **Bước tiếp theo sau khi Kiro `Spec` Agent hoàn thành `tasks.md`:** chuyển sang [`code-reviewer`](../agents/code-reviewer.md) soát Spec & Tasks (Playbook 6) trước khi giao DEV implement, rồi review code 3 trục kèm `QA Handoff Notes` (Playbook 5).
