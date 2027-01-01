---
inclusion: always
---

# Trục Spec Duy nhất & Giao thức Gọi Kiro `Spec` Agent

- **Kiro Built-in `Spec` / `Bug Fix` Agent (`.kiro/specs/<slug>/`) là trục spec và thực thi duy nhất** trong repo code:
  - Tính năng mới / thay đổi: **`Spec` agent** (`Feature Spec`: `Requirements-First` cho luồng nghiệp vụ; `Design-First` khi có ràng buộc NFR/kiến trúc khắt khe). Luôn chạy `Analyze Requirements` trước khi sang pha thực thi.
  - Sửa lỗi: **`Bug Fix` agent** (`Bugfix Spec`: `Current Behavior`, `Expected Behavior`, `Unchanged Behavior — SHALL CONTINUE TO`). Chỉ mở `Bugfix Spec` sau khi đã khoanh chắc root cause.
  - Không tạo song song `.scratch/` hay dùng `tickets.toml` làm board thực thi code trong repo này.

## Giao thức gọi & bàn giao sang Kiro `Spec` / `Bug Fix` Agent

- **Không tự viết tay `.kiro/specs/<slug>/{requirements,bugfix,design,tasks}.md` và không tự code thay** từ `Default` agent hoặc từ các skill BMAD (`bmad-agent-pm`, `bmad-agent-architect`, `bmad-agent-po`). Nếu làm vậy sẽ bỏ qua approval gates, `Analyze Requirements`, Correctness (PBT) và Wave execution của Kiro.
- **Ưu tiên 1 (gọi trực tiếp nếu harness hỗ trợ):** nếu phiên Kiro hiện tại có tool gọi/chuyển trực tiếp sang Built-in `Spec` hoặc `Bug Fix` agent (ví dụ `invoke_sub_agent` hoặc agent handoff), hãy gọi trực tiếp kèm đường dẫn tài liệu đầu vào.
- **Ưu tiên 2 (handoff tường minh cho người dùng):** nếu harness không cho chuyển thẳng sang primary Built-in agent, **dừng trước khi sửa code / ghi `.kiro/specs/`** và xuất một khối **Handoff** sẵn sàng chạy gồm đúng 3 mục:
  1. **Agent đích:** `Spec` (`Requirements-First` hoặc `Design-First`) hoặc `Bug Fix`.
  2. **Cách chuyển:** IDE (`Agent Picker → Spec` / `Bug Fix`, hoặc nút **"Build with spec"**); CLI (`/agent swap spec`, `/agent swap bug-fix`, hoặc `kiro-cli chat --mode spec`).
  3. **Prompt dán vào:** tham chiếu thẳng file thượng nguồn (`#story-<slug>.md`, `#<design-doc>`, `#GLOSSARY.md`).

## Ranh giới vai trò & thiết kế

- **BMAD v7.3 (PM / PO / Techlead / BA — cô lập tại `.kiro/skill-packs/upstream/`, dùng qua Custom Agent `bmad-planner`):** `bmad-forge-idea`, `bmad-distill`, `bmad-shard-pro`, `bmad-deep-recon`, `bmad-party-mode`, `bmad-advanced-elicitation` (`AE`), `bmad-customize`, `bmad-agent-analyst` (Mary), `bmad-agent-pm` (John), `bmad-agent-architect` (Winston), `bmad-agent-po` (Sofia), `bmad-walkthrough`. Đầu ra dừng ở tài liệu phân tích, kiến trúc hoặc `story-<slug>.md` chuẩn EARS (`INV-N`) rồi bàn giao sang **Kiro Built-in `Spec` Agent**.
- **Matt Pocock (DEV — đặt tại `.kiro/skills/`, 0 Python):** `grilling`, `to-questionnaire`, `domain-modeling`, `codebase-design`, `improve-codebase-architecture`, `diagnosing-bugs`, `tdd`, `code-review` (gắn `#spec:<slug>`), `pr`, `retro`, `writing-for-agents`, `handoff`, `research`, `perfect-docs`, `prototype` *(dữ liệu giả lập)*, `teach` *(học tập cá nhân ngoài repo prod)*.
- **Review độc lập (Custom Agent `code-reviewer` — chỉ đọc):** review 3 trục tách biệt (**Standards**, **Spec** `#spec:<slug>`, **Security & Banking Gate**); dùng thêm `bmad-walkthrough` (từ `skill-packs/upstream/`) khi MR lớn hoặc chạm module legacy.
- **Thiết kế module & seam:** khi cần thiết kế hoặc đánh giá interface/seam/độ sâu module, dùng skill **`codebase-design`** (`SKILL.md`, `DEEPENING.md`, `DESIGN-IT-TWICE.md`) — độc lập ngôn ngữ và kiến trúc. Với thay đổi khó đảo ngược và có đánh đổi thật, ghi ADR ngắn trong `docs/adr/` trước khi khoá `design.md`.
