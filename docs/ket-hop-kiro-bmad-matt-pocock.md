# Kết hợp Kiro (Spec-Driven chủ đạo) với BMAD v7.3 và Matt Pocock trong môi trường Ngân hàng

Tài liệu này nghiên cứu sâu và đề xuất kiến trúc tích hợp + kế hoạch triển khai thực tế khi dùng **Kiro (Spec-Driven Development làm trục chính)** kết hợp với **[BMAD Method v7.3.0](../bmad-method/docs/bmad-method.md)** (`core-tools` + `method`, 25 skill) và **[bộ skill Matt Pocock](../matt-pocock/docs/matt-pocock-skills.md)** (commit `688f28b`, 2026-12-23, 39 skill) trong môi trường làm việc hàng ngày ở **ngân hàng**.

**Phạm vi & mức độ kiểm chứng:**
- **Đã kiểm chứng từ nguồn gốc (primary source):** toàn bộ hành vi Kiro được đối chiếu trực tiếp từ tài liệu chính thức `https://kiro.dev/docs/` (bản cập nhật tháng 12/2026 cho Kiro IDE 1.x & Kiro CLI V3); hành vi BMAD v7.3.0 và Matt Pocock được rút từ mã nguồn `.agents/skills/` (kể cả script Python trong `bmad/scripts/config_utils.py` và khai báo PEP 723 của cả 40 file `.py`).
- **Cần kiểm chứng thực địa:** tương tác trên máy trạm thật của ngân hàng (firewall/TLS inspection, Nexus/Artifactory nội bộ, phiên bản Kiro IDE/CLI được cấp phép, hành vi tự kích hoạt của skill trên các model được tổ chức mở). Các mục này được gom thành checklist ở [mục 6.2](#62-checklist-kiểm-chứng-thực-địa-trên-máy-ngân-hàng).
- **Quy ước:** tài liệu giữ nguyên thuật ngữ kỹ thuật gốc tiếng Anh (`Feature Spec`, `Bugfix Spec`, `Requirements-First`, `Design-First`, `Analyze Requirements`, `Correctness / Property-Based Testing`, `EARS`, `Steering`, `Custom Agents`, `Hooks`, `Intent-Spec Tree`, `altitude`, `frontier`, `seam`, `deep module`, `party mode`, `bmod`, `mock drift`…), không gắn tên ngân hàng, khách hàng hay dữ liệu nội bộ cụ thể.

---

## 1. Bài toán Ngân hàng & Nguyên tắc Kiến trúc Bất biến

### 1.1. Sáu ràng buộc đặc thù trong môi trường ngân hàng

Khác với dự án startup hoặc side-project, triển khai AI coding agent ở ngân hàng chịu 6 ràng buộc cứng:

1. **Bảo mật dữ liệu & vùng mạng (*Data Perimeter*):** tuyệt đối không đưa mã nguồn nội bộ, schema cơ sở dữ liệu core banking, thông tin định danh khách hàng (PII, CIF, số thẻ/PAN, số tài khoản) hay log giao dịch thật lên dịch vụ tra web công cộng. Firewall doanh nghiệp thường bật **TLS inspection**, giới hạn truy cập ra `github.com`, `pypi.org` hoặc chặn công cụ tải gói bên ngoài.
2. **Tuân thủ & hồ sơ kiểm toán (*Compliance, Auditability & CAB*):** mọi thay đổi đưa lên môi trường sản xuất cần truy vết rõ từ yêu cầu nghiệp vụ (BRD / Change Request) → thiết kế kỹ thuật → task thực thi → test → bằng chứng trước/sau và đánh giá rủi ro triển khai (*Merge Danger / Blast Radius / Rollback*).
3. **Hệ thống Brownfield & tích hợp phức tạp:** phần lớn là kết hợp microservices và legacy services (đối soát T+0/T+1, hạch toán bút toán kép, thanh toán/chuyển tiền, khoá phân tán, idempotency, cut-off time), ràng buộc NFR khắt khe về độ trễ, tính nhất quán và an toàn giao dịch.
4. **Độ chính xác tuyệt đối với Regression:** sửa một lỗi ở luồng xử lý giao dịch hoặc tính phí không được phép làm lệch bất kỳ hành vi hiện hữu nào ở các luồng liên quan.
5. **Phối hợp đa vai trong Agile Scrum:** BA/Khối nghiệp vụ gửi BRD hoặc CR dài, đôi khi mơ hồ; PO/tracker (Jira, GitLab…) giữ sprint chính thức; Techlead chốt kiến trúc và review MR; Dev thực thi; QA/Security kiểm thử độc lập.
6. **Kỷ luật Git:** agent không bao giờ được tự `git push`, `reset --hard`, `clean -f` hoặc ghi đè lịch sử nhánh dùng chung; dev kiểm soát commit và tự tạo MR.

### 1.2. Nguyên tắc Kiến trúc Số 1: "Một Trục Spec Duy Nhất trong Repo Code"

Sai lầm phổ biến nhất khi cài đồng thời Kiro + BMAD v7.3 + Matt Pocock là để **cả 3 hệ thống spec/task cùng hoạt động trong repo code**:
- Kiro Specs: `.kiro/specs/<slug>/{requirements|bugfix,design,tasks}.md`
- Matt Pocock: `.scratch/<feature>/{spec.md,issues/NN-*.md}`
- BMAD v7.3: `_bmad-output/.../tickets/tickets.toml`, `story-*.md`, Amelia `spec-<slug>.md` và `*-result.md`

Khi ba hệ thống cùng tranh quyền *"viết spec, chia task, code tính năng"*, agent sẽ chọn lẫn lộn, mất truy vết và tăng mạnh nhiễu context. Vì vậy kiến trúc này đặt **một nguyên tắc bất biến**:

| Tầng | Vai trò duy nhất | Công cụ chủ đạo | Đầu ra chuẩn |
|---|---|---|---|
| **Tầng 1 — Thượng nguồn** *(Upstream Discovery & Architecture)* | Gom BRD/CR dài, phản biện rủi ro nghiệp vụ/tuân thủ, chuẩn hoá thuật ngữ, chốt kiến trúc xuyên dịch vụ và chắt lọc yêu cầu EARS | **BMAD v7.3** (Mary, John, Sally, Winston, Sofia, `distill`, `party-mode`) + **Matt** (`grilling`, `domain-modeling`, `to-questionnaire`) | `GLOSSARY.md`, `AD-n` / `arch-spine`, `story-<slug>.md` (EARS + `INV-N`), bảng hỏi BA |
| **Tầng 2 — Trục Thực thi Duy nhất** *(Single Execution Backbone)* | Chuyển yêu cầu đã chốt thành thiết kế chi tiết, kiểm tra mâu thuẫn, chia task chạy theo Wave, sửa bug có bảo toàn hành vi và sinh test | **Kiro Spec-Driven Development** (`.kiro/specs/<slug>/`) + kỹ thuật hỗ trợ không xung đột (`diagnosing-bugs`, `tdd` seam/chống `mock drift`) | `requirements.md` / `bugfix.md` → `design.md` → `tasks.md` + code & test |
| **Tầng 3 — Kiểm chứng, Review & CAB** | Review hai trục Standards + Spec, review PR trên worktree tạm, dẫn đường đọc MR, xuất bằng chứng thay đổi cho CAB và cải tiến hàng rào kỹ thuật | **Matt** (`code-review`, `pr`, `writing-for-agents`) + **BMAD v7.3** (`bmad-code-review`, `bmad-walkthrough`, `bmad-review`, `bmad-project-context`, `bmad-retrospective`) | Báo cáo review, MR description (*Evidence + Merge Danger*), `AGENTS.md`, `.kiro/steering/`, `.kiro/hooks/` |

---

## 2. Giải phẫu Cơ chế Gốc của Kiro (12/2026) và 5 Điểm Giao cắt Kỹ thuật Quan trọng

Hiểu chính xác 5 cơ chế dưới đây từ tài liệu `kiro.dev/docs/` và mã nguồn BMAD v7.3 giúp tránh hầu hết các bẫy triển khai thực tế.

### 2.1. Kiro Specs (`.kiro/specs/<slug>/`)

| Cơ chế gốc của Kiro | Hỗ trợ bề mặt | Đặc điểm quan trọng với ngân hàng |
|---|---|---|
| **Feature Spec — `Requirements-First`** | IDE, CLI, Web, Mobile | `requirements.md` → cổng duyệt → `design.md` → cổng duyệt → `tasks.md`. Hợp khi yêu cầu nghiệp vụ dẫn đường. |
| **Feature Spec — `Design-First`** | IDE, CLI, Web, Mobile | `design.md` → cổng duyệt → `requirements.md` → cổng duyệt → `tasks.md`. Tài liệu Kiro chỉ định rõ cho hệ thống có **NFR khắt khe (latency, throughput, compliance)** hoặc khi mang sẵn tài liệu kiến trúc/sơ đồ vào. |
| **Quick Spec** | IDE, CLI, Web, Mobile | Sinh một mạch 3 file không có cổng duyệt giữa các pha. **Không khuyến nghị** cho luồng tài chính/tuân thủ; chỉ dùng cho thay đổi nhỏ, quen thuộc (kèm chạy lại `Analyze Requirements` sau khi sinh). |
| **Chuẩn EARS + `Analyze Requirements`** | IDE, CLI *(Feature Spec)* | `requirements.md` dùng mẫu `WHEN [điều kiện] THE SYSTEM SHALL [hành vi]`. **`Analyze Requirements`** suy luận chéo toàn bộ tập yêu cầu (mất vài phút) để bắt *logical inconsistencies*, *ambiguities*, *conflicting constraints*, *unstated assumptions* và *missing edge cases* (failure modes, concurrent access). Tài liệu Kiro nêu đích danh *financial services & compliance* là nhóm hưởng lợi rõ nhất. *(Lưu ý: trên IDE ≥ 1.4.215, tính năng này chỉ chạy trên Feature Spec, không chạy trên Bugfix Spec.)* |
| **Correctness (`Property-Based Testing` / PBT)** | IDE *(CLI/Web chưa hỗ trợ)* | Trích xuất các *universal properties / invariants* từ `requirements.md` ở pha Design rồi sinh hàng trăm/nghìn input ngẫu nhiên kiểm chứng khi chạy task — rất mạnh cho bất biến số dư, làm tròn tiền tệ, idempotency. Hạn chế: PBT là bằng chứng thực nghiệm chứ không phải chứng minh hình thức; logic phụ thuộc hệ thống ngoài vẫn cần mock/example-based test. |
| **Bugfix Spec** | IDE, CLI, Web, Mobile | Tạo `bugfix.md` tách 3 khối EARS: *Current Behavior (Defect)*, *Expected Behavior (`SHALL`)*, và **`Unchanged Behavior (SHALL CONTINUE TO)`** → `design.md` (root cause + properties) → `tasks.md` (sinh test tái hiện, fix và PBT chống hồi quy). Không chuyển đổi trực tiếp sang Feature Spec nếu phát hiện cần tính năng mới. |
| **Thực thi Task theo Wave & `#spec`** | IDE, CLI, Web, Mobile | Kiro dựng DAG phụ thuộc trong `tasks.md` và chạy song song các task độc lập theo từng **Wave** (`Wave 1 → Wave 2 → …`), hỗ trợ `Sync Files`, và tham chiếu cả 3 file spec trong mọi phiên chat qua **`#spec:<tên>`**. |

> **Lưu ý về chia sẻ Spec:** Kiro khuyến nghị commit `.kiro/specs/<slug>/` cùng mã nguồn để làm bằng chứng kiểm toán và cộng tác nhóm. Khi nhiều team dùng chung đặc tả, có thể đặt một repo spec trung tâm và gắn bằng Git submodule hoặc tham chiếu gói.

### 2.2. Đường dẫn Skill (`.kiro/skills/` vs `.agents/skills/`) và Phát hiện từ Mã nguồn BMAD v7.3

Theo `kiro.dev/docs/skills/` (cập nhật 22/12/2026) và mã nguồn `.agents/skills/bmad/scripts/config_utils.py`:

| Khía cạnh | `.kiro/skills/` (workspace) | `.agents/skills/` (workspace) |
|---|---|---|
| **Kiro IDE 1.x** | Có (theo tài liệu chính thức) | **Không** được bảng tài liệu IDE liệt kê |
| **Kiro CLI** | Có (`~/.kiro/skills/` cho global) | Chỉ từ **Kiro CLI ≥ 3.7.1** (và `.kiro/skills/` thắng khi trùng tên) |
| **Kiro Web & Mobile** | Có *(Web hỗ trợ qua cấu hình đồng bộ)* | Không được liệt kê |
| **BMAD v7.3 auto-discovery (`config_utils.py`)** | **KHÔNG có** trong `DEFAULT_SKILL_ROOT_CANDIDATES` | **CÓ** (đứng đầu danh sách ưu tiên dòng 28–39) |

**Hệ quả triển khai thực tế:**
1. Trên **Kiro IDE**, skill bắt buộc phải nằm trong `.kiro/skills/` (hoặc `~/.kiro/skills/`) để dùng ổn định cho cả IDE lẫn CLI.
2. Trong `bmad/scripts/config_utils.py` (dòng 28–50), mảng `DEFAULT_SKILL_ROOT_CANDIDATES` gồm `.agents/skills`, `.claude/skills`, `.agent/skills`, `.cline/skills`, `.codex/skills`, `.cursor/skills`, `.windsurf/skills`, `.bob/skills`, `.adal/skills`, `skills` — **chưa có `.kiro/skills`**.
   - Nếu cài bằng `npx bmad-method install -t kiro-cli` mặc định (dùng symlink từ `.kiro/skills/` trỏ về `.agents/skills/`), cả Kiro lẫn BMAD script đều thấy đủ.
   - Nếu máy trạm **Windows ở ngân hàng** bị khoá quyền tạo symlink (chưa bật Developer Mode) nên phải dùng cờ `--copy` hoặc chép tay từ GitLab nội bộ chỉ vào `.kiro/skills/`, script `knowledge.py` / `list_templates.py` của BMAD sẽ **không tự thấy** thư mục `.kiro/skills/` nếu không truyền `--root .kiro/skills` (khi chạy `/bmad setup`, cần chỉ rõ `--root .kiro/skills` hoặc giữ bản sao tương ứng tại `.agents/skills/`).

### 2.3. Kiro Bỏ qua `disable-model-invocation: true` — Rủi ro Hijack Luồng Spec

Theo `kiro.dev/docs/skills/`, YAML frontmatter của Kiro chỉ hỗ trợ 5 trường: `name`, `description`, `license`, `compatibility`, `metadata`. **Kiro không hỗ trợ `disable-model-invocation: true`.**

- Mọi skill nằm trong `.kiro/skills/` hoặc `~/.kiro/skills/` đều được nạp `name` + `description` vào ngữ cảnh khởi động và có thể **tự kích hoạt** khi câu chat khớp mô tả (ngoài việc gõ `/tên-skill`).
- Trên **CLI**, `$ARGUMENTS` và `${N}` được nội suy vào thân skill; trên **IDE**, phần văn bản gõ sau `/tên-skill` được truyền làm ngữ cảnh bổ sung cho agent.
- **Rủi ro trực tiếp:** nếu chép nguyên bộ 64 skill vào `.kiro/skills/`, các skill `user-invoked` của Matt (`/to-spec`, `/to-tickets`, `/implement`, `/implement-spec`…) và các agent có description rất rộng của BMAD (`bmad-agent-dev` Amelia, `bmad-agent-po` Sofia) sẽ tự bật khi bạn gõ *"lên spec"*, *"chia task"*, *"sửa bug này"* — cướp quyền điều phối của Kiro Specs.
- **Cách triệt tiêu:** tuyệt đối lọc bỏ các skill xung đột khỏi `.kiro/skills/` (xem ma trận [mục 3](#3-ma-trận-phân-loại-toàn-bộ-64-skill-khi-kiro-spec-làm-chủ-đạo)) và **cô lập** các skill thượng nguồn vào repo planning riêng hoặc `.kiro/skill-packs/upstream/` nạp qua Custom Agent.

### 2.4. Kiro Steering (`.kiro/steering/*.md`) & Ngân sách `AGENTS.md` (40k / 100k ký tự)

Theo `kiro.dev/docs/steering/` (21/12/2026) và tài liệu quản lý ngữ cảnh CLI:
- Kiro tự nhận 3 file nền trong `.kiro/steering/`: `product.md`, `tech.md`, `structure.md`.
- Kiro hỗ trợ 4 chế độ nạp (*inclusion modes*) qua YAML frontmatter:
  - `inclusion: always` (mặc định nếu không khai báo) — nạp mọi lượt chat.
  - `inclusion: fileMatch` + `fileMatchPattern` — chỉ nạp khi làm việc trên file khớp glob (ví dụ test files, SQL migrations, API controllers).
  - `inclusion: auto` + `name` + `description` — nạp tự động khi yêu cầu phù hợp mô tả.
  - `inclusion: manual` — chỉ nạp khi gọi `#tên-file` hoặc `/tên-file`.
- Kiro tự động nạp **`AGENTS.md`** ở `~/.kiro/steering/`, gốc workspace và các thư mục con (ví dụ `services/payment/AGENTS.md`). **Lưu ý:** `AGENTS.md` **không hỗ trợ inclusion mode** — luôn ở chế độ `always`.
- **Ngưỡng cảnh báo cứng của Kiro:** 1 file `always` vượt **40.000 ký tự**, hoặc tổng các file `always` vượt **100.000 ký tự** (kiểm tra bằng `/context show` trên CLI hoặc biểu tượng Context Usage trên IDE). Điều này ăn khớp hoàn toàn với triết lý `AGENTS.md` mỏng (~60–120 dòng) của `bmad-project-context` và `writing-for-agents`: chỉ giữ quy định bất biến, lệnh verify và 1 dòng pointer trỏ tới chuẩn chi tiết (`fileMatch` / `auto` / `manual`).

### 2.5. Kiro Custom Agents (`.kiro/agents/*.md`), Sub-agents, Hooks & `permissions.yaml`

- **Custom Agents & `skill://`:** khai báo bằng Markdown frontmatter hoặc JSON trong `.kiro/agents/`, kiểm soát riêng `tools`, `permissions.rules`, `model`, `resources` (`file://`, `skill://`, và `knowledgeBase` đánh chỉ mục hàng triệu token tài liệu nội bộ).
- **Cảnh báo kế thừa mặc định (từ `configuration-reference`):** theo mặc định, Custom Agent **vẫn kế thừa** steering, skills trong `.kiro/skills/` và `AGENTS.md` của workspace! Trên Kiro CLI có thể tắt bằng `kiro-cli settings --workspace chat.disableInheritingDefaultResources true`, nhưng **Built-in Agents (`Default`, `Spec`, `Quick Spec`, `Bug Fix`) luôn nạp toàn bộ `.kiro/skills/`**. Vì thế:
  - `.kiro/skills/` **chỉ chứa skill Nhóm 1** (bổ trợ, không xung đột).
  - Skill thượng nguồn BMAD/Matt (**Nhóm 2**) đặt **ngoài** `.kiro/skills/` (ở repo planning riêng hoặc `.kiro/skill-packs/upstream/`), rồi gắn tường minh qua `skill://.kiro/skill-packs/upstream/*/SKILL.md` vào Custom Agent `.kiro/agents/bmad-planner.md`.
- **Built-in Sub-agents:** `Validation` sub-agent tự kiểm tra thay đổi ≥ 3 file trên `Default` agent (tối đa 5 claim, 1 lượt sửa, chưa áp dụng cho `Spec`/`Quick Spec`/`Bug Fix`). `Plan` agent ở chế độ chỉ đọc nhưng **mặc định vẫn có `Web search`** — ở ngân hàng phải khoá bằng `permissions.yaml`.
- **Hooks (`.kiro/hooks/*.json`, schema `"version": "v1"`):** dùng sự kiện PascalCase (`PreToolUse`, `PostToolUse`, `PostFileSave`, `SessionStart`, `Stop`…) với action `"command"` (script shell chặn lệnh nguy hiểm, format/lint) hoặc `"agent"`.
- **Permissions (`~/.kiro/settings/permissions.yaml` & `~/.kiro/workspace-roots/<hash>/permissions.yaml`):** lưu **ngoài repo** nên repo clone về không tự cấp quyền được. Đánh giá theo **`deny > ask > allow > evaluate`** trên mọi phạm vi; riêng ghi vào `.kiro/steering`, `.kiro/skills`, `.kiro/agents`, `.kiro/hooks`, `.agents/skills` luôn hỏi xác nhận theo mặc định. Trong môi trường headless, mọi `ask` bị xem như `deny`.

---

## 3. Ma trận Phân loại Toàn bộ 64 Skill khi Kiro Spec làm Chủ đạo

### 3.1. Bốn điểm cộng hưởng tự nhiên đáng giá nhất

1. **Hội tụ chuẩn EARS:** `story-<slug>.md` của Sofia (BMAD v7.3) và `requirements.md` của Kiro đều dùng **EARS**. Sofia chốt `E0X-REQ-xx`, `INV-N`, `OKR-N` ở thượng nguồn → đưa thẳng vào Kiro `requirements.md` → Kiro chạy `Analyze Requirements` bắt mâu thuẫn chéo và sinh **Correctness PBT** từ chính `INV-N`.
2. **Kiến trúc → `Design-First` Spec:** Winston (`arch-spine`, `solution-design`, `api-design`, `security-review`) đóng băng bất biến và hợp đồng API → mở Kiro `Feature Spec (Design-First)` nạp thẳng vào `design.md` trước khi sinh requirements và task.
3. **Chẩn đoán sâu → `Bugfix Spec`:** `/diagnosing-bugs` (Matt) lấp đúng điểm yếu của Kiro Bug Fix (bắt buộc có vòng lặp phản hồi đỏ tất định + 3–5 giả thuyết bác bỏ được trước khi đoán) → sau khi khoanh đúng root cause mới mở Kiro `Bugfix Spec` để khoá `Unchanged Behavior (SHALL CONTINUE TO)` và lưu hồ sơ PBT chống hồi quy.
4. **Cặp Review Bổ trợ Kép + CAB Evidence:** `/code-review` (Matt) đối chiếu song song 2 trục `Standards` + `Spec` (truyền `#spec:<slug>`, phủ cả code chưa commit) trước khi tạo MR; `bmad-code-review` (v7.3) chạy trên Git worktree tạm để Techlead review PR người khác ở mức `high` mà không phải stash việc đang làm; `/pr` sinh mô tả MR có *Evidence trước/sau* + *Merge Danger* sẵn sàng cho hồ sơ CAB.

### 3.2. Nhóm 1 — Cài trực tiếp vào Repo Code (`.kiro/skills/`) — 24 skill

Không xung đột với Kiro Specs; được chia làm **1A (Zero-`uv`, Matt Pocock — bật trước ở Giai đoạn 1)** và **1B (BMAD v7.3 — bật ở Giai đoạn 2 sau khi cấu hình `uv`)**.

#### Nhóm 1A: Matt Pocock — 14 skill (không cần `uv` / Python)

| Skill | Cách dùng cùng Kiro Specs | Ghi chú / Rủi ro trên Kiro |
|---|---|---|
| `domain-modeling` | Xây & giữ `GLOSSARY.md` (hoặc `GLOSSARY-MAP.md` theo bounded context) và `docs/adr/` chuẩn thuật ngữ nghiệp vụ ngân hàng | An toàn; gọi trước khi viết Kiro Spec |
| `grilling` | Phỏng vấn theo vòng frontier để bóc hết nhánh quyết định mơ hồ trước khi mở Kiro Feature Spec | An toàn; câu trả lời `"yes"` chấp nhận đề xuất |
| `to-questionnaire` | Gom các câu `PENDING` thành bảng hỏi phi kỹ thuật gửi BA / Risk / DBA | An toàn; không tự gửi ra ngoài |
| `diagnosing-bugs` | Dựng feedback loop đỏ tất định + giả thuyết bác bỏ được trước khi mở Kiro `Bugfix Spec` | Rất hợp với lỗi chập chờn, đối soát lệch, chậm |
| `codebase-design` | Từ vựng *deep module*, *seam*, *adapter*, *design it twice* khi rà `design.md` của Kiro | An toàn (vocabulary layer) |
| `improve-codebase-architecture` | Quét hot spot legacy, xuất báo cáo HTML tìm cơ hội deepening trước khi lập Kiro `Design-First` Spec | Báo cáo ghi vào thư mục temp OS |
| `tdd` | Giữ kỷ luật chọn seam và chống 4 anti-pattern (đặc biệt **mock drift**) khi Kiro chạy task trong `tasks.md` | Cần kiểm chứng mô tả để không chen vào pha lập spec |
| `code-review` | Review 2 trục song song (**Standards** + **Spec**), truyền `#spec:<slug>` làm trục Spec, phủ cả uncommitted work | Rất nhanh cho dev tự review trước MR |
| `pr` | Tạo mô tả MR gồm *Summary*, *Evidence trước/sau*, *Merge Danger (one-way/two-way door, blast radius)* | Rất hợp làm hồ sơ đầu vào cho CAB |
| `wait-what` | Giải thích lại thông điệp khó hiểu bằng câu ngắn dựa trên `GLOSSARY.md` | An toàn |
| `writing-for-agents` | Tối ưu `AGENTS.md`, `.kiro/steering/*.md` (tránh ngưỡng 40k/100k ký tự) và custom skills | An toàn (vocabulary layer) |
| `retro` | Cải tiến môi trường agent (navigation, automated check, `CODING_STANDARDS.md`, steering) sau một phiên làm việc | **Lưu ý:** bản nhẹ không cần `uv`; khi đã cài `bmad-retrospective` ở Nhóm 1B nên gọi đích danh để tránh trùng ý định |
| `prototype` | *Tuỳ chọn:* tạo HTML chạy thử state machine (`LOGIC.md`) hoặc biến thể UI (`UI.md`) để chốt câu hỏi khó trước spec | Chỉ dùng trên dữ liệu giả lập, nhánh `prototype/*` không merge |
| `wizard` | *Tuỳ chọn:* sinh bash script hướng dẫn người vận hành làm cutover / cấu hình từng bước | Hỏi xác nhận trước bước không đảo ngược |

#### Nhóm 1B: BMAD v7.3.0 — 10 skill (cần Python ≥ 3.11 + `uv`)

| Skill | Cách dùng cùng Kiro Specs | Ghi chú / Rủi ro trên Kiro |
|---|---|---|
| `bmad` | Router & quản trị (`bmad setup`, `bmad status`, `bmad update`, `bmad migrate`) | Bắt buộc đi cùng `bmod-*`; dặn rõ Kiro Spec làm trục code |
| `bmod-core-tools` | Bản ghi module `core-tools` (`bmod.toml`, `routing.toml`, `help/`) | Bắt buộc để script BMAD chạy (không gọi trực tiếp) |
| `bmod-method` | Bản ghi module `method` (`roster.toml`, 35 `doc-templates/`, `tickets.py`) | Bắt buộc để script BMAD chạy (không gọi trực tiếp) |
| `bmad-deep-recon` | Điều tra codebase + lịch sử Git + đối chiếu PDF/CSV/SQLite nội bộ (trước khi mở Kiro `Design-First` / `Bugfix Spec`) | **Bắt buộc khoá web** qua `permissions.yaml` và `rules.toml` |
| `bmad-code-review` | Review độc lập PR/nhánh trong **Git worktree tạm** (không cần stash) hoặc audit cả service theo đợt (`low`/`medium`/`high`) | Chọn `medium` mặc định, `high` cho luồng giao dịch/bảo mật |
| `bmad-walkthrough` | Dẫn Techlead/Reviewer đi từng bước qua một MR lớn hoặc module kế thừa phức tạp | Rất hợp cho Change lớn ở ngân hàng |
| `bmad-project-context` | Thiết lập, kiểm toán (`audit`), ghi lỗi lặp (`record`) vào `AGENTS.md` tinh gọn | Kết hợp tốt với giới hạn 40k/100k của Kiro |
| `bmad-retrospective` | Tổng kết phiên, nhánh, PR hoặc epic để siết automated check, `REVIEW.md`, `CONTRIBUTING.md`, `AGENTS.md` | Cần đồng bộ gọi rõ tên với `retro` (Matt) nếu cài chung |
| `bmad-review` | Soát tài liệu BRD/PRD/Spec/code theo các lens (`adversarial`, `edge-case-hunter`, `verification-gap`, `structure`, `prose`) | Không tự chạy trừ khi yêu cầu rõ `"review"` |
| `bmad-advanced-elicitation` | Gõ **`AE`** (`AE direct`, `AE 3`) ngay sau một câu trả lời để 2 agent phản biện nhanh và đề xuất bản sửa | Rất gọn khi đang tinh chỉnh tài liệu/kiến trúc |

### 3.3. Nhóm 2 — Cô lập ở Thượng nguồn (20 skill: 12 BMAD + 8 Matt)

**Không** đặt trong `.kiro/skills/` của repo code. Đặt ở **Repo Planning/Architecture riêng** (*Topology A*) hoặc thư mục **`.kiro/skill-packs/upstream/`** chỉ gắn qua `skill://` vào Custom Agent `.kiro/agents/bmad-planner.md` (*Topology B*).

| Nguồn | Skill | Số lượng | Lý do cô lập & vai trò |
|---|---|---|---|
| **BMAD v7.3** | `bmad-facilitate`, `bmad-agent-analyst` (Mary), `bmad-agent-pm` (John), `bmad-agent-po` (Sofia), `bmad-agent-architect` (Winston), `bmad-agent-ux-designer` (Sally), `bmad-party-mode`, `bmad-forge-idea`, `bmad-brainstorming`, `bmad-distill`, `bmad-shard-pro`, `bmad-customize` | 12 | Rất mạnh cho discovery, nén BRD dài, phản biện đa góc nhìn (*"Hội đồng Ngân hàng"*), viết `arch-spine`/`security-review`/`migration-plan`, cắt EARS `story-*.md` trước khi giao sang Kiro Spec. Nếu để ở `.kiro/skills/`, description của Sofia/John/Winston dễ chen ngang khi dev đang mở Kiro Spec. |
| **Matt Pocock** | `wayfinder`, `research`, `handoff`, `writing-fragments`, `writing-shape`, `writing-beats`, `perfect-docs`, `software-factory` | 8 | Phục vụ hoạch định lớn còn mù mờ (`wayfinder` — **dặn giữ nhánh research ở local, không `git push`**), nghiên cứu tài liệu nội bộ (`research` khi khoá web), bàn giao ngữ cảnh (`handoff`), viết tài liệu kỹ thuật/RFC/docs site (`writing-*`, `perfect-docs`), thiết kế tự động hoá CI/agent (`software-factory`). |

### 3.4. Nhóm 3 — Loại bỏ / KHÔNG cài vào Repo Kiro Spec-Driven (17 skill: 14 Matt + 3 BMAD)

| Lý do loại bỏ | Nguồn | Skill | Số lượng | Thay thế chuẩn trên Kiro |
|---|---|---|---|---|
| **Trùng trực tiếp với Kiro Specs / Task Execution** | Matt | `to-spec`, `to-tickets`, `implement`, `implement-spec`, `grill-with-docs`, `grill-me`, `ask-matt`, `setup-matt-pocock-skills` | 8 | Kiro `Feature Spec` + `tasks.md` Wave Execution + `#spec`; dùng `grilling` và `domain-modeling` trực tiếp; cấu hình repo bằng `.kiro/steering/` thay vì `docs/agents/`. |
| **Trùng Kiro Specs hoặc đã deprecated** | BMAD | `bmad-agent-dev` *(Amelia)*, `bmad-build`, `bmad-build-auto` | 3 | Kiro `Spec` / `Bug Fix` agent đảm nhiệm code & task. *(Ngoại lệ: nếu team muốn dùng riêng action `TEST` viết black-box E2E của Amelia, chỉ gắn `bmad-agent-dev` vào một Custom Agent QA riêng, không để ở `.kiro/skills/`.)* |
| **Đặc thù công cụ khác / không hợp repo ngân hàng** | Matt | `claude-handoff`, `git-guardrails-claude-code`, `ea`, `scaffold-exercises`, `migrate-to-shoehorn`, `setup-ts-deep-modules` | 6 | `claude-handoff`/`git-guardrails-claude-code` chỉ chạy Claude Code (thay bằng `.kiro/hooks/*.json`); `ea` gọi chuỗi `to-spec`/`implement-spec`; `scaffold-exercises` riêng khoá học AI Hero; `migrate-to-shoehorn` chỉ dùng khi test TS dùng shoehorn; `setup-ts-deep-modules` chỉ chạy một lần nếu dự án là TypeScript monorepo. |

### 3.5. Nhóm 4 — Workspace Cá nhân Tách biệt (3 skill Matt)

Không đưa vào repo ngân hàng để tránh lẫn không gian dữ liệu:
- **`teach`**: học nghiệp vụ ngân hàng (thanh toán, hạch toán, quản trị rủi ro), Kafka, kiến trúc phân tán ở một thư mục học tập riêng ngoài công ty.
- **`loop-me`**: phỏng vấn thiết kế quy trình công việc cá nhân lặp lại.
- **`triage`**: chỉ dùng nếu bạn tự quản lý một hàng đợi bug/issue riêng trên local/GitLab tách khỏi Jira của team.

> **Kiểm đếm tổng cộng:** Nhóm 1 (`14 + 10 = 24`) + Nhóm 2 (`12 + 8 = 20`) + Nhóm 3 (`14 + 3 = 17`) + Nhóm 4 (`3`) = **64 skill** (đủ 39 Matt Pocock + 25 BMAD v7.3.0).

---

## 4. Kiến trúc Tích hợp 3 Tầng ("Cầu nối EARS") & 5 Playbook Thực chiến

### 4.1. Sơ đồ Luồng Kết hợp Tổng thể

```mermaid
flowchart TD
    subgraph L1["Tầng 1: Thượng nguồn (Repo Planning / bmad-planner)"]
        IN["BRD / CR / Biên bản họp"] --> DIST["bmad-distill<br/>(nén + giữ trích đoạn gốc)"]
        DIST --> GR["/grilling + /domain-modeling<br/>(chốt GLOSSARY.md, gắn PENDING)"]
        GR --> Q["/to-questionnaire → BA/Risk/DBA"]
        Q --> PM["bmad-party-mode<br/>(Hội đồng Ngân hàng)"]
        PM --> ART["John (prd/prd-epic) + Winston (arch-spine/security)<br/>+ Sofia (story-*.md chuẩn EARS + INV-N)"]
    end

    subgraph BRIDGE["Cầu nối EARS (Single Handoff)"]
        HO["story-slug.md (EARS + INV-N)<br/>+ AD-n liên quan + GLOSSARY.md"]
    end

    subgraph L2["Tầng 2: Kiro Spec-Driven Backbone (Repo Code)"]
        HO --> SPEC["Kiro Feature Spec<br/>(Requirements-First hoặc Design-First)"]
        SPEC --> ANA["Analyze Requirements<br/>(bắt mâu thuẫn, thiếu edge case)"]
        ANA --> DES["design.md + Correctness (PBT)<br/>từ bất biến INV-N"]
        DES --> TASK["tasks.md chạy theo Wave<br/>(kỷ luật seam & chống mock drift /tdd)"]
        DBG["/diagnosing-bugs<br/>(feedback loop đỏ tất định)"] --> BUG["Kiro Bugfix Spec<br/>(Current / Expected / SHALL CONTINUE TO)"]
        BUG --> TASK
    end

    subgraph L3["Tầng 3: Kiểm chứng, Review & CAB"]
        TASK --> CR1["/code-review + #spec:slug<br/>(Standards + Spec, cả uncommitted)"]
        CR1 --> CR2["bmad-code-review (worktree tạm)<br/>+ bmad-walkthrough (MR lớn)"]
        CR2 --> PR["/pr → Evidence + Merge Danger<br/>(hồ sơ MR / CAB)"]
        PR --> RETRO["bmad-retrospective / /retro<br/>(siết .kiro/steering, hooks, checks)"]
    end

    ART --> HO
```

### 4.2. Hai Topology Triển khai

| Topology | Cấu trúc | Khi nào chọn |
|---|---|---|
| **Topology A — Tách Repo Planning (`obeya`) & Repo Code** | Repo tài liệu/planning chứa `_bmad/`, `_bmad-output/`, toàn bộ skill BMAD Nhóm 1B + 2 (chỉ PM/PO/Techlead dùng); từng repo microservice chỉ chứa `.kiro/specs/`, `.kiro/steering/`, `.kiro/hooks/` và skill Nhóm 1A (+ `bmad-code-review`/`bmad-walkthrough`/`bmad-project-context` nếu cần). Liên kết nhiều repo bằng `git config bmad.workspace <path>` hoặc Git submodule specs. | **Khuyến nghị cho Techlead & Team** quản lý nhiều microservices, tách rõ quyền truy cập tài liệu và giữ repo code cực sạch. |
| **Topology B — Một Repo Duy Nhất có Cô lập** | Trong cùng repo code: `.kiro/skills/` chỉ chứa Nhóm 1; toàn bộ Nhóm 2 đặt ngoài ở `.kiro/skill-packs/upstream/` và chỉ nạp qua `skill://` bên trong Custom Agent `.kiro/agents/bmad-planner.md`. | **Khuyến nghị cho cá nhân** dùng Kiro hàng ngày trên 1 repo trước khi nhân rộng ra team. |

### 4.3. Năm Playbook Thực chiến Hàng ngày tại Ngân hàng

#### Playbook 1 — Nhận BRD / Change Request mơ hồ từ BA hoặc Khối Nghiệp vụ
1. *(Custom Agent `bmad-planner`)* Nén tài liệu dài: `/bmad-distill` lên BRD/email/biên bản họp → tách rõ quyết định đã chốt, giả định và câu hỏi mở kèm trích đoạn gốc.
2. *(Default agent hoặc `bmad-planner`)* Chạy `/grilling` kết hợp `/domain-modeling` đối chiếu với `GLOSSARY.md` (ví dụ phân biệt *"ngày hạch toán"* vs *"ngày giá trị"*, *"khoá tạm"* vs *"phong toả"*). Câu nào chưa chắc → đánh dấu **`PENDING`**, không để AI tự bịa.
3. Xuất `/to-questionnaire` gom toàn bộ `PENDING` thành bảng hỏi phi kỹ thuật gửi BA / Risk / Kế toán / DBA.
4. *(Tuỳ chọn cho CR rủi ro cao)* Chạy `/bmad-party-mode` với custom party **"Hội đồng Ngân hàng"** (Risk/Compliance, Core Banking/DBA, Ops Đối soát, QA) để rà lỗ hổng phân quyền, audit trail, idempotency, cut-off time.
5. Chuyển kết quả đã chốt sang John/Sofia xuất `story-<slug>.md` chuẩn EARS kèm `INV-N`.
6. **Chuyển sang Kiro `Spec` agent (`Requirements-First`):** nạp `#story-<slug>.md` sinh `.kiro/specs/<slug>/requirements.md` → **bắt buộc bấm `Analyze Requirements`** để bắt mâu thuẫn chéo & thiếu concurrency/failure case → duyệt `design.md` → `tasks.md` → thực thi Wave tasks.

#### Playbook 2 — Tính năng Lõi có Ràng buộc NFR / Bảo mật / Thanh toán Khắt khe
1. Chạy `/bmad-deep-recon` (chỉ đọc codebase + lịch sử Git + tài liệu nội bộ, đã khoá web) để nắm toàn bộ caller, schema và lý do lịch sử của vùng code sắp đụng tới.
2. *(Custom Agent `bmad-planner`)* Gọi Winston dùng template `solution-design`, `api-design`, `security-review` hoặc `migration-plan` (nếu có đổi DB/cắt chuyển) để chốt `AD-n`, hợp đồng API, cơ chế retry/idempotency và kế hoạch rollback.
3. **Chuyển sang Kiro `Spec` agent (`Design-First`):** nạp bản thiết kế của Winston (và sơ đồ nếu có) vào `.kiro/specs/<slug>/design.md` trước → Kiro sinh ngược `requirements.md` (EARS) khả thi theo ràng buộc → chạy **`Analyze Requirements`**.
4. Khai thác **Correctness (PBT)** trên Kiro IDE cho các bất biến tài chính (ví dụ: tổng ghi nợ = tổng ghi có, làm tròn không sinh sai lệch đồng lẻ, xử lý trùng `idempotencyKey` luôn trả cùng kết quả).
5. Khi chạy `tasks.md`, áp kỷ luật `/tdd`: chốt seam test cao nhất hợp lý và chống **mock drift** (mock phản hồi của Core Banking / cổng thanh toán phải lấy từ contract/response mẫu thật đã ẩn PII, không tự bịa).

#### Playbook 3 — Điều tra & Sửa Bug Khó / Lỗi Chập chờn trên UAT hoặc Prod
1. **Chưa mở `Bugfix Spec` vội.** Trên Kiro `Default` agent (với dữ liệu đã làm sạch/ẩn PII), gọi `/diagnosing-bugs`:
   - Dựng **1 feedback loop đỏ tất định** (test tích hợp, replay trace ẩn danh, curl local, harness tạm…).
   - Thu nhỏ ca tái hiện tối thiểu; viết **3–5 giả thuyết bác bỏ được** và duyệt trước khi chạm code.
   - Gắn log tiền tố riêng `[DEBUG-xxxx]`, mỗi lần chỉ đổi một biến.
2. Khi đã **chứng minh chắc chắn root cause**, mở Kiro **`Bug Fix` agent (`Bugfix Spec`)**: ghi `.kiro/specs/<bug-slug>/bugfix.md` gồm đúng 3 phần EARS: *Current Behavior (Defect)*, *Expected Behavior (`SHALL`)*, và **`Unchanged Behavior (SHALL CONTINUE TO)`**.
3. Dọn toàn bộ log `[DEBUG-xxxx]`, hoàn tất regression test + PBT qua `tasks.md` để vừa giữ bằng chứng kiểm toán, vừa chặn tái phát.

#### Playbook 4 — Tiếp nhận & Refactor Service Legacy Ít Tài liệu
1. Chạy `/bmad-deep-recon` lần theo caller/lịch sử Git của module nóng + `/bmad-project-context` quét và kiểm chứng lệnh build/test thật, tạo `AGENTS.md` mỏng (~60–120 dòng).
2. Dùng `/domain-modeling` đề xuất thuật ngữ nghiệp vụ từ enum/schema DB/API (đánh dấu `PENDING` phần chưa chắc) và `/to-questionnaire` hỏi người cũ trước khi viết bất kỳ ADR nào.
3. Chạy `/improve-codebase-architecture` (*"chỉ khảo sát, chưa sửa code"*) lấy *hot spot* và các cơ hội deepening, kết hợp `/codebase-design` (*design it twice*) để chốt interface mới.
4. Đưa lát cắt refactor đã chọn vào Kiro **`Design-First` Spec**, bắt buộc **task 1 là viết characterization/contract test khoá hành vi hiện hữu** trước khi thay đổi cấu trúc bên trong.

#### Playbook 5 — Tự Review, Trình duyệt MR & Lập Hồ sơ CAB
1. **Dev tự review:** gọi `/code-review` truyền `#spec:<slug>` — hai sub-agent chạy song song kiểm **Standards** (`CODING_STANDARDS.md`, `REVIEW.md`, 12 code smell) và **Spec** (thiếu/thừa/sai so với `.kiro/specs/<slug>/`), phủ cả thay đổi chưa commit.
2. **Techlead review MR người khác / thay đổi rủi ro cao:** gọi `/bmad-code-review` (mức `high` cho luồng tiền tệ/bảo mật/migration, `medium` cho thay đổi thường) để Kiro tạo **Git worktree tạm** review PR mà không phải stash nhánh đang làm; với MR lớn, chạy thêm `/bmad-walkthrough` sinh lộ trình đọc code.
3. **Chuẩn bị MR / CAB:** gọi `/pr` sinh mô tả MR gồm *Summary*, *Evidence (before/after test output)* và *Merge Danger (one-way/two-way door, blast radius, bước rollback)*.
4. **Đóng vòng cải tiến:** cuối sprint/epic chạy `/bmad-retrospective` (hoặc `/retro` nếu chưa có `uv`) để biến các lỗi máy móc thành linter/CI/`.kiro/hooks/`, và chỉ giữ luật phán đoán trong `.kiro/steering/` hoặc `REVIEW.md`.

---

## 5. Hàng rào Bảo mật, Hạ tầng Mạng Ngân hàng & Bộ Cấu hình Mẫu

### 5.1. Giải bài toán `uv` & Python PEP 723 trong mạng Ngân hàng khoá Internet/PyPI

Qua kiểm tra trực tiếp toàn bộ **40 file `.py`** trong bộ BMAD v7.3.0 đã cài ở repo này:
- Yêu cầu phiên bản Python: **`>=3.11`**.
- Toàn bộ script dùng thư viện chuẩn (`tomllib`, `json`, `argparse`, `pathlib`, `re`, `os`, `stat`…) và **chỉ cần đúng 2 gói bên thứ ba** trong khai báo PEP 723:
  - `pyyaml>=6.0.2,<7`
  - `jinja2>=3.1` *(phụ thuộc bắc cầu của Jinja2 là `MarkupSafe`)*

**Phương án A — Mirror Nexus/Artifactory nội bộ** (`~/.config/uv/uv.toml` trên Linux/macOS hoặc `%APPDATA%\uv\uv.toml` trên Windows):

```toml
# Không tự tải Python từ internet; dùng Python >= 3.11 do IT ngân hàng cấp sẵn
python-preference = "only-system"
python-downloads = "never"

# Sử dụng chứng chỉ CA gốc của hệ điều hành (để đi qua TLS inspection nội bộ)
native-tls = true

# Trỏ thẳng về PyPI proxy / mirror nội bộ của ngân hàng
[[index]]
url = "https://nexus.internal-bank.local/repository/pypi-group/simple"
default = true
```

**Phương án B — Hoàn toàn Offline (môi trường cô lập / không có Nexus PyPI):** tải trước 3 file wheel (`PyYAML`, `Jinja2`, `MarkupSafe` đúng kiến trúc OS & Python) vào thư mục được duyệt (ví dụ `/opt/bmad-wheels` hoặc `C:\tools\bmad-wheels`), đặt `offline = true` và `find-links = ["/opt/bmad-wheels"]` trong `uv.toml`. Nếu chưa được duyệt `uv`, **vẫn chạy được toàn bộ Kiro Specs + 14 skill Matt Pocock Nhóm 1A** ngay từ ngày đầu.

### 5.2. Xử lý TLS Inspection & Mirror Skill Nội bộ

- **Lỗi `read ECONNRESET` qua proxy TLS inspection:** theo `kiro.dev/docs/enterprise/tls-inspection/`, tắt *post-quantum key exchange* trong Kiro IDE theo hướng dẫn chính thức khi gặp hiện tượng phiên IDE đời mới rớt kết nối trên mạng ngân hàng.
- **Không chạy `npx` kéo trực tiếp từ `github.com` trên máy dev:** tạo một repo GitLab/Bitbucket nội bộ chứa bản sao các gói skill Nhóm 1 & Nhóm 2 đã qua Security review (lưu ý: `npx skills` và BMAD từng gắn cảnh báo Snyk/Gen ở mức medium/high do hành vi hợp pháp như chạy script Python, đọc PR diff, chạy hook — Security nên rà mã nguồn 1 lần khi đưa vào mirror nội bộ). Nếu nhập skill trực tiếp trên Kiro IDE từ GitLab tự host, thêm domain vào setting `kiroAgent.powers.trustedGitLabHosts`.

### 5.3. Mẫu `permissions.yaml` (`~/.kiro/settings/permissions.yaml` — hoặc phạm vi workspace ngoài repo)

Áp dụng nguyên tắc *deny-overrides* (`deny > ask > allow > evaluate`). Lưu ý: file workspace permissions nằm ở `~/.kiro/workspace-roots/<hash>/permissions.yaml`, **không** commit trong repo code:

```yaml
rules:
  # 1. Chặn tuyệt đối rò rỉ dữ liệu qua tìm kiếm/fetch web ngoài
  - capability: web_search
    effect: deny
  - capability: web_fetch
    match: ["*"]
    exclude: ["https://*.internal-bank.local/*"]
    effect: deny
  - capability: web_fetch
    match: ["https://*.internal-bank.local/*"]
    effect: allow

  # 2. Chặn lệnh Git và shell phá huỷ (agent không bao giờ tự push)
  - capability: shell
    match:
      - "git push*"
      - "git reset --hard*"
      - "git clean -f*"
      - "git branch -D*"
      - "rm -rf *"
      - "sudo *"
    effect: deny

  # 3. Khoá đọc/ghi secret, chứng chỉ và cấu hình production
  - capability: fs_read
    match: [".env*", "*.pem", "*.key", "*.p12", "*.jks", "config/prod/**"]
    effect: deny
  - capability: fs_write
    match: [".env*", "*.pem", "*.key", "*.p12", "*.jks", "config/prod/**"]
    effect: deny

  # 4. Cho phép thao tác đọc & kiểm tra Git an toàn
  - capability: shell
    match: ["git status*", "git diff*", "git log*", "git rev-parse*", "uv run *"]
    effect: allow
```

*(Nếu dùng Local Command Sandbox của Kiro CLI ≥ 3.7.0 / IDE ≥ 1.6.2, bổ sung thêm rule `sandbox_network` deny ra ngoài theo chuẩn doanh nghiệp; lưu ý tên file không có dấu `/` như `.env.*` chỉ ẩn với công cụ file của Kiro chứ không ẩn khỏi lệnh shell trong sandbox — muốn chặn shell hãy ghi đường dẫn cụ thể như `.env.local`.)*

### 5.4. Mẫu `.kiroignore` (gốc repo)

```gitignore
# Bí mật, khoá, chứng chỉ
.env
.env.*
*.pem
*.key
*.p12
*.jks
*.keystore
secrets/
config/prod/

# Dữ liệu khách hàng / bản dump không bao giờ đưa vào ngữ cảnh AI
*.sql
*.dump
*.bak
*.csv
*.parquet
data/samples-real/
logs/prod/
```

### 5.5. Mẫu `_bmad/custom/rules.toml` (Quy tắc xuyên skill cho BMAD v7.3)

Tự động áp cho mọi skill BMAD có hỗ trợ `persistent_facts` (đặc biệt hữu ích ở Repo Planning hoặc Topology B):

```toml
# _bmad/custom/rules.toml (commit cùng repo)
[[rules]]
match = "bmad-*"
[rules.workflow]
persistent_facts = [
  "Môi trường ngân hàng nội bộ: KHÔNG gọi web search/fetch ra Internet công cộng. Nếu thiếu dữ kiện bên ngoài, tạo danh sách câu hỏi/prompt để người dùng tự tra cứu.",
  "Bảo mật dữ liệu: KHÔNG ghi PII, CIF, PAN, số tài khoản thật, secret hay hostname production vào tài liệu, spec hay ví dụ. Luôn dùng dữ liệu giả lập.",
  "Ngôn ngữ: trả lời và viết tài liệu bằng tiếng Việt; giữ nguyên thuật ngữ kỹ thuật/domain tiếng Anh (EARS, idempotency, reconciliation, seam, deep module…).",
  "Trục thực thi: trong repo code, Kiro Spec (.kiro/specs/<slug>/) là nguồn sự thật duy nhất để chia task và triển khai code. Dừng ở tài liệu phân tích, kiến trúc hoặc story EARS để bàn giao sang Kiro Spec."
]
```

### 5.6. Mẫu Cấu trúc Thư mục `.kiro/`, Phân tầng Steering, Custom Agent & Hooks

#### Cây thư mục gợi ý (Topology B — 1 repo cô lập sạch)

```text
<bank-service-repo>/
├── AGENTS.md                        # Mỏng ~60–120 dòng (always): lệnh build/test, nguyên tắc bất biến, pointer
├── GLOSSARY.md                      # Thuật ngữ nghiệp vụ ngân hàng (domain-modeling)
├── CODING_STANDARDS.md              # Quy tắc phán đoán cho reviewer (/code-review)
├── REVIEW.md                        # Ưu tiên review & checklist Always check / Skip
├── .kiroignore
├── docs/adr/                        # ADR ngắn (khi khó đảo ngược, đánh đổi thật)
├── _bmad/custom/rules.toml          # Chỉ có khi bật BMAD v7.3
└── .kiro/
    ├── specs/<slug>/                # Trục thực thi duy nhất (requirements|bugfix, design, tasks)
    ├── steering/
    │   ├── product.md               # Nền (always, ngắn)
    │   ├── tech.md                  # Nền (always, ngắn)
    │   ├── structure.md             # Nền (always, ngắn)
    │   ├── banking-security.md      # inclusion: always — PII/PAN redaction, idempotency, audit trail
    │   ├── glossary-pointer.md      # inclusion: auto — nạp GLOSSARY.md khi bàn nghiệp vụ
    │   └── testing-seams.md         # inclusion: fileMatch — quy ước test & chống mock drift
    ├── skills/                      # CHỈ chứa skill Nhóm 1 (đã lọc xung đột)
    ├── skill-packs/upstream/        # Cô lập Nhóm 2 (không tự nạp vào Kiro Spec / Bug Fix)
    ├── agents/
    │   └── bmad-planner.md          # Custom Agent thượng nguồn (gắn skill:// + knowledgeBase, KHÔNG có web)
    └── hooks/
        └── banking-guardrails.json  # PreToolUse chặn git nguy hiểm + PostFileSave kiểm lint/format
```

#### Mẫu Steering phân tầng (giữ tổng `always` dưới xa ngưỡng 40k / 100k ký tự)

`.kiro/steering/testing-seams.md`:

```markdown
---
inclusion: fileMatch
fileMatchPattern: ["**/*Test*.java", "**/*Spec*.java", "**/*.test.ts", "**/*.spec.ts"]
---

# Quy ước Kiểm thử & Seam

- Ưu tiên test ở seam công khai cao nhất còn nhanh và ổn định; không test chi tiết hàm private.
- Chống mock drift: dữ liệu mock của Core Banking / cổng thanh toán phải lấy từ contract hoặc response mẫu đã ẩn PII.
- Với luồng tiền tệ/hạch toán: bổ sung Property-Based Test (PBT) cho bất biến số dư, làm tròn và idempotency.
```

`.kiro/steering/glossary-pointer.md`:

```markdown
---
inclusion: auto
name: banking-glossary
description: Load when clarifying business requirements, writing specs, naming domain entities, or reviewing terminology for banking workflows.
---

Đọc và tuân thủ đúng thuật ngữ chuẩn tại `GLOSSARY.md` ở gốc repo (và các ADR liên quan trong `docs/adr/`). Khi gặp thuật ngữ mơ hồ hoặc mâu thuẫn, đề xuất chuẩn hoá qua skill `domain-modeling` trước khi chốt `requirements.md`.
```

#### Mẫu Custom Agent thượng nguồn (`.kiro/agents/bmad-planner.md`)

```markdown
---
name: bmad-planner
description: Upstream banking discovery, BRD distillation, architecture design, and EARS story shaping using isolated BMAD & Matt Pocock planning skills (no web, no code execution).
tools: ["read", "write", "shell"]
resources:
  - file://AGENTS.md
  - file://GLOSSARY.md
  - file://.kiro/steering/banking-security.md
  - skill://.kiro/skill-packs/upstream/*/SKILL.md
  - type: knowledgeBase
    source: file://./docs
    name: ServiceDocs
    description: Internal banking BRDs, ADRs, OpenAPI contracts, and architecture guides
    indexType: best
    autoUpdate: true
permissions:
  rules:
    - capability: web_search
      effect: deny
    - capability: web_fetch
      effect: deny
    - capability: shell
      match: ["uv run *", "git status*", "git diff*", "git log*"]
      effect: allow
    - capability: fs_write
      match: ["_bmad-output/**", "GLOSSARY.md", "docs/adr/**", "to-questionnaire-*.md"]
      effect: allow
welcomeMessage: "Đã sẵn sàng cho pha thượng nguồn (distill, party-mode, architecture, EARS stories). Không tự sửa code ứng dụng."
---

Bạn là trợ lý thượng nguồn cho vai Techlead/PO ngân hàng. Chỉ làm việc với tài liệu phân tích, kiến trúc và story EARS để bàn giao sang Kiro Feature Spec (`.kiro/specs/`). Không viết hoặc sửa mã nguồn ứng dụng; không bịa yêu cầu nghiệp vụ khi còn thiếu dữ kiện (đánh dấu PENDING hoặc [ASSUMPTION]).
```

*(Mẹo: nếu dùng Kiro CLI V3 và muốn `bmad-planner` hoàn toàn tách biệt khỏi các skill ở `.kiro/skills/`, cấu hình thêm `kiro-cli settings --workspace chat.disableInheritingDefaultResources true` — lưu ý điều này chỉ áp cho custom agents, Built-in Agents không bị ảnh hưởng.)*

#### Mẫu Hook bảo vệ (`.kiro/hooks/banking-guardrails.json`)

```json
{
  "version": "v1",
  "hooks": [
    {
      "name": "Block dangerous git commands",
      "description": "Ngăn agent tự push hoặc xoá lịch sử/file chưa commit",
      "trigger": "PreToolUse",
      "matcher": "shell",
      "action": {
        "type": "command",
        "command": "python3 -c \"import json,re,sys; s=sys.stdin.read(); sys.exit(2 if re.search(r'git\\s+(push|reset\\s+--hard|clean\\s+-[a-z]*f|branch\\s+-D)', s) else 0)\""
      }
    },
    {
      "name": "Check sensitive staged files before finish",
      "description": "Cảnh báo nếu có file đã stage mang đuôi nhạy cảm (.env, .pem, .key, .p12, .jks) trước khi dừng",
      "trigger": "Stop",
      "action": {
        "type": "command",
        "command": "git diff --cached --name-only | grep -E '\\.(env|pem|key|p12|jks)$' && exit 1 || exit 0"
      }
    }
  ]
}
```

*(Lưu ý: kiểm tra mã thoát chặn của `PreToolUse` và tên field JSON trên STDIN theo phiên bản Kiro IDE/CLI thực tế tại ngân hàng — xem checklist mục 6.2.)*

---

## 6. Kế hoạch Triển khai 4 Giai đoạn & Checklist Kiểm chứng

### 6.1. Lộ trình triển khai

| Giai đoạn | Thời gian | Phạm vi & hành động cụ thể | Tiêu chí hoàn thành (*Exit Criteria*) | Rủi ro chính & cách xử lý |
|---|---|---|---|---|
| **Giai đoạn 0: Hạ tầng, An toàn & Mirror Nội bộ** | Tuần 1 | 1. Kiểm tra phiên bản Kiro IDE (ưu tiên ≥ 1.6+) và Kiro CLI (V3 ≥ 3.10+).<br/>2. Kiểm tra TLS inspection (`read ECONNRESET`) và xác nhận cấu hình với Security/Infra.<br/>3. Áp dụng `permissions.yaml`, `.kiroignore`, `.kiro/hooks/banking-guardrails.json`.<br/>4. Dựng GitLab/Bitbucket mirror nội bộ chứa 2 gói đã lọc (Nhóm 1 & Nhóm 2) sau khi Security rà script.<br/>5. Phối hợp Infra cấp Python ≥ 3.11 + `uv` qua Nexus/Artifactory (hoặc wheelhouse 3 gói `PyYAML`, `Jinja2`, `MarkupSafe`). | `permissions.yaml` chặn được `web_search` và `git push`; `uv run` chạy được script đọc TOML/YAML không ra Internet công cộng. | Nếu `uv` bị chậm phê duyệt → vẫn tiến thẳng sang **Giai đoạn 1** bằng Kiro + Matt Pocock Nhóm 1A (zero-`uv`). |
| **Giai đoạn 1: Thí điểm Cá nhân "Zero-Runtime"** | Tuần 2 | 1. Chép **Nhóm 1A** (10–14 skill Matt Pocock không cần `uv`) vào `.kiro/skills/`.<br/>2. Tạo `AGENTS.md` mỏng (~80 dòng), `GLOSSARY.md` khởi tạo, `CODING_STANDARDS.md`, `REVIEW.md` và bộ steering phân tầng (`always` / `auto` / `fileMatch`).<br/>3. Chạy thử **1 tính năng thật** (grilling → Kiro Feature Spec + `Analyze Requirements` → Wave tasks → `/code-review` `#spec` → `/pr`) và **1 bug khó thật** (`/diagnosing-bugs` → Kiro `Bugfix Spec`). | Không có hiện tượng skill Matt chiếm quyền khi gọi Kiro Spec; `/context show` (hoặc Context Usage IDE) không báo cảnh báo 40k/100k; 100% lệnh verify chạy sạch. | Mô tả `tdd`/`retro` có thể tự bật sớm → tinh chỉnh từ khoá hoặc chỉ giữ tập lõi tối giản nhất khi làm việc trên Kiro. |
| **Giai đoạn 2: Kích hoạt Thượng nguồn BMAD v7.3 & Custom Agent** | Tuần 3–4 | 1. Cài Nhóm 1B vào `.kiro/skills/` (và `.agents/skills/` hoặc chạy `/bmad setup --root .kiro/skills` nếu dùng `--copy` trên Windows).<br/>2. Đặt Nhóm 2 vào repo planning riêng (*Topology A*) hoặc `.kiro/skill-packs/upstream/` (*Topology B*) + tạo `.kiro/agents/bmad-planner.md` và custom party **"Hội đồng Ngân hàng"**.<br/>3. Áp `_bmad/custom/rules.toml`.<br/>4. Thử nghiệm trọn chuỗi **Playbook 1 hoặc 2** trên 1 CR thật và **Playbook 5** (`bmad-code-review` worktree tạm) trên 1 MR thật. | `bmad-planner` xuất được `story-<slug>.md` EARS & `arch-spine`; Kiro nhận mượt `#story-<slug>.md` vào `Feature Spec`; `bmad-code-review` review PR không làm mất code đang dở. | Windows chặn symlink → dùng `--copy` + truyền rõ `--root .kiro/skills` khi chạy `/bmad setup`. `bmad-code-review` mức `high` tốn token → đặt mặc định `medium`, chỉ nâng `high` cho luồng tiền/bảo mật. |
| **Giai đoạn 3: Chuẩn hoá Starter Kit cho Team Scrum & Cải tiến Liên tục** | Tháng 2+ | 1. Đóng gói template `.kiro/` + `AGENTS.md` + `_bmad/custom/rules.toml` thành starter kit nội bộ.<br/>2. Tổ chức buổi hướng dẫn thực hành 60 phút cho BA/PO (cách dùng `bmad-distill` + `grilling`), Techlead (`bmad-planner` + `bmad-code-review`), Dev (Kiro Spec + `diagnosing-bugs` + `/code-review`).<br/>3. Đặt lịch `bmad-retrospective` cuối mỗi epic để tỉa `AGENTS.md`, chuyển lỗi lặp thành hook/lint.<br/>4. Ghi kết quả thực tế (đã ẩn thông tin nội bộ) về `case-studies/` của repo này. | Tỷ lệ team áp dụng ổn định trên ≥ 2 service; đo được xu hướng cải thiện KPI bên dưới. | Quá tải tài liệu / rule phình → giữ kỷ luật pruning định kỳ qua `bmad-project-context audit`. |

**Thước đo hiệu quả đề xuất (so sánh trước và sau thí điểm):**
- **Số vòng hỏi lại BA / PO sau khi bắt đầu code** (kỳ vọng giảm nhờ `grilling` + `to-questionnaire` + `Analyze Requirements`).
- **Số defect hồi quy hoặc thiếu edge case phát hiện muộn ở UAT / sau release** (kỳ vọng giảm nhờ `Bugfix Spec` `SHALL CONTINUE TO` + `Correctness PBT` + `mock drift` check).
- **Thời gian trung bình review 1 MR** và số comment về lỗi cơ học (kỳ vọng giảm nhờ `/code-review` `#spec` + `bmad-walkthrough` + hooks/linter).
- **Tỷ lệ `always` steering context** (luôn giữ dưới 25–30% ngưỡng 100k ký tự để tránh suy giảm chất lượng suy luận).

### 6.2. Checklist Kiểm chứng Thực địa trên Máy Ngân hàng

- [ ] Kiro IDE đang dùng có nhận đủ skill từ `.kiro/skills/` không (và Kiro CLI có ≥ 3.7.1 nếu dùng `.agents/skills/`)?
- [ ] Khi gõ *"lên spec tính năng X"* hoặc *"sửa bug Y"*, Kiro có giữ nguyên Built-in `Spec` / `Bug Fix` agent thay vì tự bật skill ngoài không?
- [ ] `permissions.yaml` có chặn thực sự `web_search`, `web_fetch` ra ngoài và `git push` trong cả `Default`, `Plan` và `bmad-planner` agent không?
- [ ] `PreToolUse` hook trong `.kiro/hooks/banking-guardrails.json` có nhận đúng JSON trên STDIN và chặn được lệnh shell vi phạm ở phiên bản Kiro hiện tại không?
- [ ] Trên Windows công ty, lệnh `uv run` có dùng được Nexus/Artifactory hoặc wheelhouse offline với Python ≥ 3.11 không?
- [ ] Nếu phải dùng `--copy` thay cho symlink, `/bmad setup --root .kiro/skills` có khởi tạo `_bmad/config.toml` và chạy `knowledge.py --digest` thành công không?
- [ ] `Analyze Requirements` và `Correctness (PBT)` có hoạt động ổn định qua proxy/TLS inspection nội bộ không?
- [ ] `bmad-code-review` khi review một MR trên GitLab/Bitbucket nội bộ có tạo và dọn sạch Git worktree tạm không?
- [ ] Mức sử dụng ngữ cảnh của các file `always` (`AGENTS.md` + `product.md` + `tech.md` + `structure.md` + `banking-security.md`) có nằm an toàn dưới ngưỡng cảnh báo 40k / 100k ký tự không?

---

## 7. Nguồn Tham khảo Chính thống (Primary Sources)

### Tài liệu chính thức Kiro (`kiro.dev/docs/`, tra cứu ngày 2026-12-26)
- Specs tổng quan & thực thi Wave: <https://kiro.dev/docs/specs/>
- Feature Specs (`Requirements-First` & `Design-First`, EARS): <https://kiro.dev/docs/specs/feature-specs/> · <https://kiro.dev/docs/specs/feature-specs/requirements-first/>
- Bugfix Specs (`Current / Expected / Unchanged`): <https://kiro.dev/docs/specs/bugfix-specs/>
- Analyze Requirements (financial services / compliance): <https://kiro.dev/docs/specs/analyze-requirements/>
- Correctness (Property-Based Testing): <https://kiro.dev/docs/specs/correctness/>
- Specs Best Practices (`#spec`, `Sync Files`, Quick Spec): <https://kiro.dev/docs/specs/best-practices/>
- Agent Skills (`.kiro/skills/` vs `.agents/skills/`, frontmatter): <https://kiro.dev/docs/skills/>
- Steering (`always` / `fileMatch` / `auto` / `manual`, `AGENTS.md`, ngưỡng 40k/100k): <https://kiro.dev/docs/steering/>
- Custom Agents, Built-in Agents & Sub-agents: <https://kiro.dev/docs/custom-agents/built-in/> · <https://kiro.dev/docs/custom-agents/creating/> · <https://kiro.dev/docs/custom-agents/configuration-reference/> · <https://kiro.dev/docs/custom-agents/subagents/>
- Hooks (`.kiro/hooks/*.json`, schema `v1`): <https://kiro.dev/docs/hooks/>
- Permissions (`permissions.yaml`, `deny > ask > allow > evaluate`): <https://kiro.dev/docs/permissions/>
- Enterprise TLS Inspection & Data Protection: <https://kiro.dev/docs/enterprise/tls-inspection/> · <https://kiro.dev/docs/privacy-and-security/data-protection/>

### Mã nguồn & Tài liệu BMAD v7.3.0 / Matt Pocock (`688f28b`) trong repo này
- Tìm kiếm thư mục skill của BMAD: [`.agents/skills/bmad/scripts/config_utils.py`](../.agents/skills/bmad/scripts/config_utils.py) (`DEFAULT_SKILL_ROOT_CANDIDATES`, dòng 28–50).
- Hướng dẫn tổ chức & chuẩn bị repo BMAD v7.3: [`.agents/skills/bmod-method/help/working-in-an-organization.md`](../.agents/skills/bmod-method/help/working-in-an-organization.md) · [`.agents/skills/bmod-method/help/preparing-a-repo-for-agents.md`](../.agents/skills/bmod-method/help/preparing-a-repo-for-agents.md) · [`.agents/skills/bmod-method/help/altitudes.md`](../.agents/skills/bmod-method/help/altitudes.md).
- Tài liệu tổng quan nội bộ: [`so-sanh-voi-matt-pocock.md`](./so-sanh-voi-matt-pocock.md) · [`case-study-matt-pocock-voi-bmad.md`](./case-study-matt-pocock-voi-bmad.md) · [`bmad-method.md`](../bmad-method/docs/bmad-method.md) · [`matt-pocock-skills.md`](../matt-pocock/docs/matt-pocock-skills.md).
