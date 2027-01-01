# Playbook Thực chiến & Hướng dẫn `domain-modeling` / `codebase-design` với Kiro

Sổ tay thao tác hàng ngày đi kèm [tài liệu kiến trúc `ket-hop-kiro-bmad-matt-pocock.md`](./ket-hop-kiro-bmad-matt-pocock.md) (**`v0.4`**, 28 skill dùng trực tiếp: 16 DEV trong `skills/` + 12 PM/PO/TL/BA cô lập trong `skill-packs/upstream/` qua [`bmad-planner`](./bmad-planner.md), **Kiro Built-in `Spec` / `Bug Fix` Agent** làm trục thực thi duy nhất).

Xem tổng quan gói và lệnh copy nhanh tại [`kiro-integration/README.md`](../README.md).

---

## 1. Dùng `domain-modeling` và `codebase-design` theo pha Kiro Spec

Hai skill này nằm ở **2 điểm nối sát nhau nhất** trước và trong Kiro `Spec` Agent: `domain-modeling` khoá **ngôn ngữ nghiệp vụ**, còn `codebase-design` khoá **hình dáng module & seam kỹ thuật**.

```text
[Trước Spec] ──► [Kiro Spec: Requirements] ──► [Kiro Spec: Design] ──► [Kiro Spec: Tasks] ──► [Review]
     │                      │                           │                       │
     ▼                      ▼                           ▼                       ▼
domain-modeling       domain-modeling             codebase-design         tdd (+ gọi lại
(dựng GLOSSARY,      (khóa thuật ngữ              (deep module, seam,     codebase-design
 chất vấn CR mơ hồ)   trong requirements.md)       DEEPENING,              nếu thấy khó
                                                   DESIGN-IT-TWICE)        test ở seam)
```

| Khía cạnh | [`domain-modeling`](../skills/domain-modeling/SKILL.md) | [`codebase-design`](../skills/codebase-design/SKILL.md) |
|---|---|---|
| **Câu hỏi cốt lõi** | *"Gọi đúng tên nghiệp vụ là gì? Ranh giới khái niệm & bất biến nằm ở đâu?"* | *"Module này nên có interface thế nào cho sâu, đặt seam ở đâu để dễ đổi & dễ test?"* |
| **Giai đoạn phù hợp** | **Trước Spec & pha `Requirements`** (đọc BRD/CR, chốt `requirements.md`, hoặc khi cần ghi ADR) | **Pha `Design`** (`design.md` — trước khi sinh `tasks.md`), **trước refactor legacy**, và **pha `Tasks`** khi `tdd` thấy khó test |
| **Agent Kiro thường chạy** | `Default` agent (trước Spec) hoặc `Spec` agent ở pha `Requirements` | `Spec` agent ở pha `Design`, hoặc `Default` agent khi chạy `DESIGN-IT-TWICE.md` trước `Design-First` Spec |
| **Đầu ra chính** | `GLOSSARY.md` (hoặc `GLOSSARY-MAP.md`), `docs/adr/NNNN-*.md` | Định hình `design.md` (module, interface, ports/adapters, test surface) → giúp `tasks.md` gọn và test bền |

### 1.1. Cách dùng `domain-modeling`

Việc chỉ *đọc* `GLOSSARY.md` đã được [`steering/glossary-pointer.md`](../steering/glossary-pointer.md) (`inclusion: auto`) tự lo. Chỉ gọi `domain-modeling` khi **tạo mới, sửa, hoặc tranh cãi về mô hình nghiệp vụ**:

1. **Trước khi mở Kiro `Feature Spec` (ở `Default` agent):** dùng cùng `grilling` khi nhận BRD/CR có thuật ngữ dễ nhầm (ví dụ *"ngày hạch toán"* vs *"ngày giá trị"*, *"khoá tạm"* vs *"phong toả"*, *"giao dịch"* vs *"bút toán"*). Chỗ chưa chốt → đánh dấu `PENDING` để xuất `to-questionnaire`.
2. **Trong pha `Requirements` của Kiro `Spec` Agent:** trước khi bấm `Analyze Requirements`, rà xem các mệnh đề EARS trong `requirements.md` có dùng thống nhất từ vựng của `GLOSSARY.md` không.
3. **Ghi ADR có chọn lọc (trước khi khoá `design.md`):** chỉ ghi vào `docs/adr/` khi thoả đủ 3 điều kiện: **khó đảo ngược** + **người sau sẽ thắc mắc tại sao** + **có đánh đổi thật giữa các phương án**.

**Khi KHÔNG cần gọi:** sửa bug nhỏ hoặc thêm trường đơn giản không phát sinh khái niệm nghiệp vụ mới.

```text
Prompt mẫu:
/domain-modeling Rà lại các khái niệm trong CR này đối chiếu với GLOSSARY.md
và code hiện có ở <đường-dẫn-module>. Chỉ ra từ nào đang dùng lẫn nghĩa,
đánh dấu PENDING phần chưa rõ, và cập nhật GLOSSARY.md sau khi mình chốt.
```

### 1.2. Cách dùng `codebase-design` (3 lớp từ nhẹ tới sâu)

1. **Lớp 1 — Rà `design.md` ngay trong Kiro `Spec` Agent (dùng thường xuyên nhất):**
   - Sau khi Kiro sinh nháp `design.md` và **trước khi duyệt sang `tasks.md`**, gọi `codebase-design` (kèm [`DEEPENING.md`](../skills/codebase-design/DEEPENING.md)) để:
     - Chạy **deletion test**: cắt bỏ các class/module mỏng chỉ chuyển tiếp lệnh (*shallow module*).
     - Phân loại từng phụ thuộc theo 4 nhóm: **(1) In-process** (gộp thẳng, không adapter), **(2) Local-substitutable** (seam nội bộ, dùng bản test local), **(3) Remote but owned** (microservice nội bộ / core → mở Port & Adapter), **(4) True external** (bên thứ ba → inject port + mock bám contract thật).
     - Áp kỷ luật seam: **1 adapter = seam giả định (bỏ), ≥ 2 adapter = seam thật (giữ)**; *the interface is the test surface*.
2. **Lớp 2 — So sánh nhiều phương án interface với [`DESIGN-IT-TWICE.md`](../skills/codebase-design/DESIGN-IT-TWICE.md):**
   - Dùng cho module lõi hoặc refactor legacy trước khi khoá `design.md` (hoặc trước khi mở `Design-First` Spec).
   - Spawn song song 3–4 sub-agent thiết kế cùng một module theo các ràng buộc đối lập (tối giản 1–3 entry point vs mở rộng linh hoạt vs tối ưu caller phổ biến vs Ports & Adapters), giữ đúng từ vựng `GLOSSARY.md`, rồi so sánh theo *depth / locality / seam*.
3. **Lớp 3 — Trong pha `Tasks` khi chạy `tdd`:**
   - Nếu khi viết test phải mock quá nhiều thứ nội bộ hoặc phải test hàm private → dấu hiệu module sai hình dáng. `tdd` tự gọi lại `codebase-design` để chỉnh lại interface/seam thay vì vá bằng mock.

**Khi KHÔNG cần gọi:** CRUD nhỏ theo đúng mẫu có sẵn của service, hoặc sửa điều kiện lỗi nhỏ không chạm ranh giới module.

```text
Prompt mẫu (Lớp 1 — tại cổng duyệt design.md trong Kiro Spec Agent):
Dùng /codebase-design (kèm DEEPENING.md) đánh giá bản nháp design.md này:
chỉ ra shallow module, phân loại dependency theo 4 nhóm, và đề xuất rút gọn
interface + đặt seam rõ (giữ đúng thuật ngữ GLOSSARY.md) trước khi tạo tasks.md.

Prompt mẫu (Lớp 2 — trước khi mở Design-First Spec):
Dùng /codebase-design theo quy trình DESIGN-IT-TWICE.md cho cụm module ở
<đường-dẫn-module>. Giữ đúng từ vựng GLOSSARY.md, so sánh 3 phương án interface
theo depth/locality/seam và chốt 1 phương án để đưa vào Kiro Design-First Spec.
```

> **Điểm cộng hưởng:** `domain-modeling` cho ra `GLOSSARY.md` → `codebase-design` dùng chính `GLOSSARY.md` để đặt tên **Module, Interface, Seam, Adapter**. Nhờ vậy chuỗi `GLOSSARY.md` → `requirements.md` → `design.md` → `tasks.md` → test giữ **một bộ từ vựng xuyên suốt**.

---

## 2. Bảng chuyển nhanh sang Kiro Built-in `Spec` / `Bug Fix` Agent

**Quy tắc bắt buộc:** không tự viết tay `.kiro/specs/<slug>/{requirements,bugfix,design,tasks}.md` và không tự code thay từ `Default` agent hoặc từ skill BMAD (`bmad-agent-pm`, `bmad-agent-architect`, `bmad-agent-po`).

| Tình huống | Agent đích | Trên Kiro IDE | Trên Kiro CLI |
|---|---|---|---|
| Phân tích thượng nguồn, stress-test ý tưởng, BRD, kiến trúc, cắt EARS story | `bmad-planner` *(Custom Agent)* | **Agent Picker → `bmad-planner`** | `/agent swap bmad-planner` |
| Tính năng mới dẫn đường bởi nghiệp vụ | `Spec` (`Requirements-First`) | **Agent Picker → `Spec`** hoặc nút **"Build with spec"** | `/agent swap spec` hoặc `kiro-cli chat --mode spec` |
| Tính năng lõi có NFR / kiến trúc chốt trước | `Spec` (`Design-First`) | **Agent Picker → `Spec`** (nạp thiết kế vào `design.md` trước) | `/agent swap spec` (đưa file thiết kế vào prompt đầu) |
| Sửa bug (sau khi đã khoanh chắc root cause) | `Bug Fix` (`Bugfix Spec`) | **Agent Picker → `Bug Fix`** | `/agent swap bug-fix` |
| Review Spec & Tasks trước khi giao Implement *(chỉ đọc)* | `code-reviewer` *(Custom Agent)* | **Agent Picker → `code-reviewer`** | `/agent swap code-reviewer` |
| Review độc lập MR / trước QA *(chỉ đọc)* | `code-reviewer` *(Custom Agent)* | **Agent Picker → `code-reviewer`** | `/agent swap code-reviewer` |
| Lập Hồ sơ Release / CAB (nhiều MR) hoặc nháp Postmortem | `release-cab` *(Custom Agent)* | **Agent Picker → `release-cab`** | `/agent swap release-cab` |

*(Nếu phiên Kiro hiện tại hỗ trợ gọi trực tiếp Built-in agent qua `invoke_sub_agent`, có thể gọi thẳng kèm đường dẫn tài liệu đầu vào. Nếu không, dừng lại và xuất khối handoff gồm: Agent đích, Cách chuyển, và Prompt dán vào.)*

---

## 3. Bảy Playbook thực chiến hàng ngày

*(Sử dụng đúng 28 skill: 16 skill DEV trong [`skills/`](../skills/) và 12 skill PM/PO/TL/BA trong [`skill-packs/upstream/`](../skill-packs/upstream/) qua `bmad-planner`.)*

### Playbook 1: Nhận BRD hoặc Change Request mơ hồ

**Khi dùng:** nhận ý tưởng còn non, hoặc BRD/CR/email/biên bản họp dài, còn nhiều giả định và thuật ngữ chưa thống nhất.

0. *(Tuỳ chọn — nếu ý tưởng còn non, trong `bmad-planner`)* Chạy `bmad-forge-idea` (`"attack this"` / `"defend this"`) để sàng lọc thành **`HARDENED`**, **`KILLED`** hoặc **`CLARIFIED`** trước khi đầu tư viết PRD.
1. **(PM/PO/BA — trong `bmad-planner`)** Chạy `bmad-distill` nén BRD/biên bản họp *(nếu tài liệu quá dài > 50k ký tự cần giữ nguyên văn, chạy **`bmad-shard-pro`** tách thành mảnh có mục lục trước)* → tách quyết định đã chốt, giả định và câu hỏi mở kèm trích đoạn gốc.
2. **(DEV/TL — `Default` agent hoặc `bmad-planner`)** Chạy `grilling` kết hợp `domain-modeling` đối chiếu `GLOSSARY.md`. Đánh dấu `PENDING` mọi điểm chưa chắc; có thể dùng **`prototype`** (dữ liệu giả lập) cho BA/PO xem trước luồng hoặc gõ **`AE`** (`bmad-advanced-elicitation`) để phản biện nhanh một quyết định.
3. Xuất `to-questionnaire` gom các mục `PENDING` thành bảng hỏi phi kỹ thuật gửi BA / Risk / DBA.
4. *(CR rủi ro cao — trong `bmad-planner`)* Chạy `bmad-party-mode` với vai Risk, Core Banking/DBA, Ops đối soát, QA để rà audit trail, idempotency, cut-off time.
5. *(Trong `bmad-planner`)* Gọi John (`bmad-agent-pm`) hoặc Sofia (`bmad-agent-po`) xuất `story-<slug>.md` chuẩn EARS kèm `INV-N`.
6. **Chuyển sang Kiro Built-in `Spec` Agent (`Requirements-First`):** nạp `#story-<slug>.md` và `#GLOSSARY.md` → bắt buộc chạy `Analyze Requirements` → dùng `codebase-design` rà `design.md` → duyệt `tasks.md` chạy theo Wave.

```text
Prompt handoff vào Kiro Spec Agent:
Dựa trên #story-<slug>.md và #GLOSSARY.md, tạo Feature Spec (Requirements-First)
tại .kiro/specs/<slug>/. Giữ nguyên các bất biến INV-N và thuật ngữ chuẩn.
Sau khi sinh requirements.md, nhắc mình chạy Analyze Requirements trước khi sang Design.
```

### Playbook 2: Tính năng lõi có ràng buộc NFR, Bảo mật, Thanh toán

**Khi dùng:** luồng tiền tệ, hạch toán, đối soát, API liên dịch vụ hoặc migration có yêu cầu độ trễ, nhất quán, an toàn cao.

1. Chạy `bmad-deep-recon` khảo sát caller, schema và lịch sử Git của vùng code liên quan.
2. Gọi Winston (`bmad-agent-architect`) lập `solution-design`, `api-design`, `security-review` hoặc `migration-plan` để chốt `AD-n`, retry/idempotency và kế hoạch rollback.
3. Chạy `codebase-design` (`DESIGN-IT-TWICE.md`) nếu cần so sánh các phương án interface/seam trước khi khoá thiết kế.
4. **Chuyển sang Kiro Built-in `Spec` Agent (`Design-First`):** nạp bản thiết kế vào `design.md` trước → sinh ngược `requirements.md` → bắt buộc chạy `Analyze Requirements`.
5. Bật **Correctness (PBT)** trên Kiro IDE cho bất biến số dư, làm tròn tiền tệ, idempotency.
6. Khi chạy `tasks.md`, áp `tdd`: test tại seam công khai, chống `mock drift` (dùng response mẫu đã ẩn PII).

```text
Prompt handoff vào Kiro Spec Agent:
Tạo Feature Spec (Design-First) tại .kiro/specs/<slug>/ dựa trên #<design-doc>,
#<adr-doc> và #GLOSSARY.md. Bổ sung Correctness PBT cho bất biến số dư, làm tròn
và idempotency trong pha Design trước khi sinh tasks.md.
```

### Playbook 3: Điều tra và sửa bug khó, lỗi chập chờn

**Khi dùng:** lỗi UAT/Prod khó tái hiện, đối soát lệch, chậm hoặc không rõ nguyên nhân.

1. **Chưa mở `Bugfix Spec` vội.** Trên dữ liệu đã ẩn PII, ở `Default` agent gọi `diagnosing-bugs`:
   - Dựng **1 feedback loop đỏ tất định** (test tích hợp, replay trace ẩn danh, harness tạm).
   - Thu nhỏ ca tái hiện tối thiểu; viết **3–5 giả thuyết bác bỏ được** trước khi sửa code.
   - Gắn log có tiền tố `[DEBUG-xxxx]`, mỗi lần chỉ đổi một biến.
2. Khi đã **chứng minh chắc chắn root cause**, **chuyển sang Kiro Built-in `Bug Fix` Agent** (`Bugfix Spec`: IDE `Agent Picker → Bug Fix` hoặc CLI `/agent swap bug-fix`), ghi đúng 3 khối EARS (*Current Behavior*, *Expected Behavior*, *`Unchanged Behavior — SHALL CONTINUE TO`*).
3. Dọn toàn bộ log `[DEBUG-xxxx]`, hoàn tất regression test + PBT qua `tasks.md`.

```text
Prompt handoff vào Kiro Bug Fix Agent:
Root cause đã xác định: <tóm tắt ngắn>. Tạo Bugfix Spec tại .kiro/specs/<bug-slug>/
ghi rõ Current Behavior, Expected Behavior và Unchanged Behavior (SHALL CONTINUE TO).
Tạo task thêm regression test tại seam công khai trước khi áp bản sửa.
```

### Playbook 4: Tiếp nhận và refactor service legacy

**Khi dùng:** module cũ ít tài liệu, khó sửa, test giòn hoặc nhiều caller phụ thuộc.

1. Chạy `bmad-deep-recon` lần theo caller và lịch sử Git của module nóng.
2. Dùng `domain-modeling` chuẩn hoá thuật ngữ vào `GLOSSARY.md` (phần chưa chắc đánh dấu `PENDING` rồi dùng `to-questionnaire` hỏi người nắm nghiệp vụ).
3. Chạy **`improve-codebase-architecture`** để quét *hot spot* theo `git log`, xuất **báo cáo HTML 100% offline** (inline CSS/SVG, không CDN ngoài) so sánh *Before / After*, sau đó đi vòng `grilling` + `domain-modeling` + `codebase-design` (`DEEPENING.md`, `DESIGN-IT-TWICE.md`) để chốt lát cắt module sâu hơn.
4. **Chuyển sang Kiro Built-in `Spec` Agent (`Design-First`)**, bắt buộc **task 1 là characterization/contract test khoá hành vi hiện hữu** trước khi thay đổi cấu trúc bên trong.

```text
Prompt handoff vào Kiro Spec Agent:
Tạo Feature Spec (Design-First) cho refactor module <tên-module> tại .kiro/specs/<slug>/
theo phương án đã chốt từ improve-codebase-architecture / codebase-design và #GLOSSARY.md.
Bắt buộc Task 1 là characterization test khoá hành vi hiện hữu tại seam công khai trước khi đổi code bên trong.
```

### Playbook 5: Tự review, trình duyệt MR và đóng vòng cải tiến

**Khi dùng:** sau khi Kiro chạy xong `tasks.md`, trước khi gửi MR / lập hồ sơ CAB, hoặc cuối sprint/epic.

1. **Review độc lập (`code-reviewer` — chỉ đọc):** chuyển sang Custom Agent `code-reviewer` truyền `#spec:<slug>` — báo cáo tách riêng **3 trục**: **Standards** (`CODING_STANDARDS.md`, 12 Fowler smells), **Spec** (`.kiro/specs/<slug>/`), và **Security & Banking Gate** (PII/PAN leak, auth/IDOR, injection, idempotency, rollback), kèm **`## QA Handoff Notes`** (AC đã phủ test tự động vs cần test tay trên UAT, dữ liệu/cấu hình cần chuẩn bị, phạm vi hồi quy).
2. **MR lớn / module legacy:** ngay trong `code-reviewer`, gọi **`bmad-walkthrough`** để dẫn Techlead/reviewer đi từng bước (cần `skill-packs/upstream/bmad-walkthrough` + Python/`uv`; nếu không có, agent tự xuất lộ trình đọc theo file/luồng).
3. **Mô tả MR / CAB / QA:** chạy `pr` sinh *Summary*, *Evidence (before/after test output)*, *Merge Danger (one-way/two-way door, blast radius)* và đính kèm `QA Handoff Notes`.
4. **Cuối phiên / sprint:** chạy `retro` (kết hợp `writing-for-agents`) biến lỗi lặp cơ học thành hook/linter, giữ `.kiro/steering/` và `AGENTS.md` mỏng. *(Nếu phiên điều tra/code dài chưa xong cần chuyển sang phiên mới hoặc đồng nghiệp, dùng **`handoff`**.)*

```text
Prompt mẫu (trong Custom Agent code-reviewer):
Review các thay đổi so với main, trục Spec lấy từ #spec:<slug>.
Báo cáo riêng 3 trục: Standards, Spec, Security & Banking Gate, kèm QA Handoff Notes.
(Thêm nếu MR lớn: Chạy /bmad-walkthrough để dẫn đường đọc các file trọng yếu trước.)
```

### Playbook 6: Review Spec và Tasks trước khi giao Implement

**Khi dùng:** sau khi Kiro `Spec` Agent (hoặc DEV) sinh xong `.kiro/specs/<slug>/{requirements,design,tasks}.md`, trước khi duyệt giao cho DEV code hoặc tự bắt tay implement.

1. **Chạy cổng tự động trước (trong Kiro `Spec` Agent):** đảm bảo đã bấm **`Analyze Requirements`** cho `Feature Spec` và đã xử lý hết mâu thuẫn/thiếu edge case nghiêm trọng.
2. **Chuyển sang Custom Agent `code-reviewer` (chỉ đọc)** để soát chéo cả 3 file theo checklist:
   - **`requirements.md`:** câu EARS rõ & kiểm thử được, đủ `INV-N`/bất biến tài chính (cân bằng bút toán, làm tròn, idempotency), khớp thuật ngữ `GLOSSARY.md`, đủ failure modes & concurrency.
   - **`design.md`:** khớp `AD-n`/thiết kế Winston, không có *shallow module*, đặt đúng seam và phân loại dependency theo 4 nhóm (`codebase-design` / `DEEPENING.md`), rõ audit trail & kế hoạch rollback.
   - **`tasks.md`:** chia theo *vertical slice* (mỗi task tự kiểm thử được), kích thước vừa đủ để DEV/AI không trượt, đặt characterization test / seam test / PBT đúng chỗ trước khi đổi cấu trúc rủi ro.
3. **Phản hồi hoặc khoá spec:** nếu có điểm chưa đạt → quay về Kiro `Spec` Agent sửa. Khi đạt → commit `.kiro/specs/<slug>/` lên nhánh để giao DEV (DEV chỉ cần gói 11 skill Matt trong `.kiro/skills/`).

```text
Prompt mẫu (trong Custom Agent code-reviewer):
Review chỉ đọc bộ spec .kiro/specs/<slug>/{requirements,design,tasks}.md
đối chiếu với #<design-doc/ADR> và #GLOSSARY.md trước khi mình giao Implement.
Kiểm tra 3 nhóm: (1) requirements.md (EARS, INV-N, failure/concurrency),
(2) design.md (AD-n, shallow module/seam theo codebase-design, idempotency/rollback),
(3) tasks.md (vertical slice, kích thước task, thứ tự test/PBT). Không sửa file.
```

### Playbook 7: Tổng hợp Hồ sơ Release / CAB (nhiều MR) và Postmortem

**Khi dùng:** chuẩn bị Go-Live gom nhiều MR (kèm migration/config/flag), hoặc soạn nháp Postmortem/RCA sau sự cố sản xuất. *(Lưu ý: khi DEV đụng file SQL/Liquibase/Flyway trong quá trình code, steering [`db-migration-safety.md`](../steering/db-migration-safety.md) tự động nạp.)*

1. **Chuyển sang Custom Agent `release-cab`** (chỉ ghi `docs/releases/**` và `docs/postmortems/**`, không sửa code/spec/migration).
2. **Chế độ 1 — Hồ sơ Release / CAB:** đưa mốc tag trước → `HEAD` (hoặc danh sách MR) + bằng chứng UAT → xuất `docs/releases/release-<version-or-date>.md` đủ 5 phần (*Scope & Traceability*, *DB Migration & Lock/Rollback*, *Config/Flags & Thứ tự Deploy*, *Bằng chứng Test & Smoke Test*, *Rủi ro & Runbook Rollback*).
3. **Chế độ 2 — Nháp Postmortem / RCA:** đưa timeline và log đã ẩn PII → xuất `docs/postmortems/<YYYY-MM-DD>-<slug>.md` (không suy diễn, không đổ lỗi cá nhân, action items ưu tiên hook/check/monitoring).

```text
Prompt mẫu (trong Custom Agent release-cab — Hồ sơ CAB):
Lập hồ sơ Release/CAB tại docs/releases/release-v2.4.0.md cho phạm vi v2.3.0..HEAD.
Đối chiếu các file .kiro/specs/, script migration và diff config. Ghi PENDING cho
phần thiếu bằng chứng UAT; ẩn PII/secret bằng <REDACTED>.

Prompt mẫu (trong Custom Agent release-cab — Postmortem):
Soạn nháp Postmortem tại docs/postmortems/2027-01-15-<slug>.md từ log đã ẩn PII
và timeline dưới đây, kèm git log liên quan. Không suy diễn nguyên nhân chưa có bằng chứng.
```
