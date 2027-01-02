# Tài liệu Tham chiếu: Kiro Custom Agents trong Bộ Kit

Hướng dẫn cô đọng về cơ chế **Custom Agent** của Kiro (chuẩn **Kiro IDE 1.7.x**, không dùng CLI — đối chiếu từ `kiro.dev/docs/custom-agents/`) để đội ngũ hiểu rõ cách vận hành, tuỳ biến và kiểm soát quyền cho các agent trong [`kiro-integration/agents/`](../agents/).

- **Tài liệu liên quan:** [kiến trúc tổng thể `ket-hop-kiro-bmad-matt-pocock.md`](./ket-hop-kiro-bmad-matt-pocock.md) · [`bmad-planner.md`](./bmad-planner.md) · [`code-reviewer.md`](./code-reviewer.md) · [`release-cab.md`](./release-cab.md) · [`ba-analyst.md`](./ba-analyst.md) · [`qa-designer.md`](./qa-designer.md).

---

## 1. Phân biệt Built-in Agent, Custom Agent, Sub-agent, Skill & Steering

| Khái niệm | Vị trí | Vai trò chính | Khi nào tạo mới? |
|---|---|---|---|
| **Built-in Agent** | Có sẵn trong Kiro (`Default`, `Spec`, `Quick Spec`, `Bug Fix`, `Plan`) | Luồng làm việc lõi của Kiro (đặc biệt `Spec` và `Bug Fix` có approval gate, `Analyze Requirements`, Correctness PBT, Wave execution) | Không tự viết lại; luôn dùng bản gốc làm trục thực thi |
| **Custom Agent** | `.kiro/agents/<name>.md` *(hoặc `.json`)* | Đóng gói **vai trò riêng** với `tools`, `permissions.rules`, `resources` (`skill://`, `knowledgeBase`), `model` và system prompt cố định | Khi cần **giới hạn quyền ghi**, **cô lập skill pack**, hoặc **gắn `knowledgeBase` riêng** |
| **Sub-agent** | Gọi qua `invoke_sub_agent` hoặc nhắc tên trong prompt | Giao một việc cô lập cho agent chuyên biệt chạy trong context window riêng rồi trả kết quả về | Mọi Custom Agent đều có thể được dùng như sub-agent |
| **Skill** | `.kiro/skills/<name>/SKILL.md` | Quy trình / kiến thức chuyên sâu nạp theo yêu cầu (không khoá quyền `tools`/`fs_write`) | Khi chỉ cần thêm *kỹ năng*, không cần tách quyền hay context riêng |
| **Steering** | `.kiro/steering/*.md` | Quy định nền / theo đường dẫn file (`always`, `auto`, `fileMatch`, `manual`) | Khi là luật bắt buộc áp chung (như `db-migration-safety.md`) |

---

## 2. Vị trí lưu trữ & định dạng file

| Phạm vi | Đường dẫn | Lưu ý |
|---|---|---|
| **Workspace (khuyến nghị)** | `.kiro/agents/<name>.md` *(hoặc `.json`)* | Commit cùng repo để cả team dùng chung một chuẩn |
| **Global (cá nhân)** | `~/.kiro/agents/<name>.md` *(hoặc `.json`)* | Dùng riêng trên máy cá nhân, không commit |

- **Ưu tiên định dạng Markdown (`.md`)** (như toàn bộ file trong `kiro-integration/agents/`): phần **YAML frontmatter** khai báo cấu hình, phần **thân Markdown** chính là system prompt — rất dễ đọc và review qua `git diff`.
- Định dạng **JSON (`.json`)** đặt system prompt trong trường `"prompt"`.

---

## 3. Bảng tham chiếu các trường cấu hình (Kiro IDE 1.7.x)

| Trường | Kiểu | Mô tả |
|---|---|---|
| `name` | String | Tên định danh duy nhất của agent (khớp tên file) |
| `description` | String | Mô tả ngắn vai trò — Kiro dùng để chọn sub-agent khi uỷ quyền |
| `model` | String | Model LLM chỉ định cho agent này (tuỳ chọn; vd `claude-sonnet-4.6`) |
| `prompt` | String | System prompt (**chỉ dùng ở file `.json`**; ở file `.md` viết thẳng vào phần thân) |
| `tools` | Array | Nhóm/công cụ được phép dùng: `read`, `write`, `shell`, `web`, `@builtin`, `*` |
| `excludedTools` | Array | Loại bỏ công cụ cụ thể dù `tools` mở rộng hơn (vd `["knowledge"]`) |
| `permissions.rules` | Array | Kiểm soát quyền theo năng lực (`capability`: `shell`, `fs_read`, `fs_write`, `subagent`, `skill`, `power`, `mcp`, hoặc meta `filesystem` / `builtin` / `all`; `match`: glob; `exclude`: glob loại trừ tuỳ chọn; `effect`: `allow` / `ask` / `deny`) |
| `resources` | Array | Nạp sẵn `file://...` *(tối đa 128 tham chiếu)*, `skill://...` và object `{ type: "knowledgeBase", source, name, description, indexType, autoUpdate }` *(lưu ý: cần kiểm chứng thực địa khả năng tự đánh chỉ mục `knowledgeBase` trên Kiro IDE 1.7.x khi không dùng CLI)* |
| `mcpServers` | Object | Khai báo MCP server riêng ngay trong agent (tuỳ chọn) |
| `includeMcpJson` | Boolean | Có kế thừa MCP server từ `mcp.json` của workspace hay không |
| `includePowers` | Boolean | Có kế thừa các IDE power đã cài hay không |
| `welcomeMessage` | String | Lời chào khi bắt đầu phiên chat với agent |

> **Các trường cũ đã lỗi thời (không dùng trong bộ kit):** `toolsSettings`, `allowedTools`, `keyboardShortcut` (thường gặp trong các mẫu JSON cũ của Kiro CLI v2 như `aws-samples/sample-kiro-custom-agent-templates`).

### Mẫu tối thiểu chuẩn `.md`

```markdown
---
name: example-reviewer
description: Read-only reviewer checking specs and diffs against team rules.
tools: ["read", "shell"]
resources:
  - file://AGENTS.md
  - file://.kiro/steering/banking-security.md
  - skill://.kiro/skills/code-review/SKILL.md
permissions:
  rules:
    - capability: shell
      match: ["git status*", "git diff*", "git log*"]
      effect: allow
welcomeMessage: "Sẵn sàng review chỉ đọc."
---

Bạn là reviewer chỉ đọc. Không sửa mã nguồn; chỉ báo cáo phát hiện kèm file và dòng.
```

---

## 4. Kế thừa mặc định, thứ tự ưu tiên quyền & cách gọi

### 4.1. Kế thừa tài nguyên mặc định
Mặc định, Custom Agent **tự động kế thừa** `AGENTS.md`, `.kiro/steering/` và `.kiro/skills/` của workspace cùng với `resources` khai báo riêng.
- Đây là lý do bộ kit đặt **16 skill DEV** trong `.kiro/skills/` (nhẹ, 0 Python, dùng chung được) và **cô lập 16 thư mục BMAD** sang `.kiro/skill-packs/upstream/` rồi chỉ gắn vào `bmad-planner` qua `skill://.kiro/skill-packs/upstream/*/SKILL.md`.

### 4.2. Thứ tự ưu tiên quyền (`permissions`) & lưu ý `allow` vs `deny`
Kiro áp quy tắc cứng **`deny > ask > allow > evaluate`** trên mọi phạm vi:
- Một lệnh **`deny`** trong `~/.kiro/settings/permissions.yaml` (ngoài repo) **luôn thắng** lệnh `allow` bên trong `.kiro/agents/<name>.md` (trong repo). Nhờ vậy, repo clone về không thể tự nới quyền vượt chính sách máy trạm.
- **Lưu ý quan trọng khi đọc/viết `permissions.rules`:** quy tắc `effect: allow` chỉ là **tự động duyệt (auto-approve)** cho đường dẫn/lệnh khớp `match`; mọi thao tác **không khớp** mặc định rơi về **`ask` (hỏi người dùng)** chứ **không** tự động bị `deny`. Nếu cần chặn cứng tuyệt đối ở tầng agent, phải khai báo tường minh `effect: deny` (kết hợp `exclude:` nếu muốn *"chặn tất cả trừ danh sách cho phép"*). *(Các điểm nâng cấp `deny`/hardening cho 3 agent hiện được ghi trong Backlog của [`he-sinh-thai-bo-kit-kiro.md`](./he-sinh-thai-bo-kit-kiro.md#52-kết-luận-có-cần-cập-nhật-lại-custom-agents-của-bộ-kit-không) để tìm hiểu và kiểm chứng thực địa trước khi sửa.)*

### 4.3. Cách gọi Custom Agent & yêu cầu nạp trên Kiro IDE 1.7.x
- **Bắt buộc trước khi dùng lần đầu:** thư mục dự án phải được **Trust** (thoát *Restricted Mode*) và chạy **`Developer: Reload Window`** (Command Palette) thì Kiro IDE 1.7.x mới hiển thị Custom Agent trong Agent Picker và kích hoạt `.kiro/hooks/*.json`.
- **Chuyển làm Primary Agent:** chọn trực tiếp trong **Agent Picker → `<tên-agent>`** ngay trên khung chat (chuyển được giữa phiên mà không mất lịch sử).
- **Gọi như Sub-agent:** nhắc rõ trong prompt (vd *"Use the code-reviewer agent to review..."*) hoặc qua công cụ `invoke_sub_agent` khi agent gọi có quyền.

---

## 5. Bản đồ Custom Agent trong `kiro-integration/` & Checklist chống phình

| Agent | Trạng thái | Quyền `tools` / `fs_write` | Lý do phải là Custom Agent |
|---|---|---|---|
| [`bmad-planner`](../agents/bmad-planner.md) | **Đã có (`v0.3`)** | `read, write, shell` · chỉ ghi `_bmad-output/**`, `GLOSSARY.md`, `docs/adr/**`, `to-questionnaire-*.md` | Cô lập 16 thư mục BMAD, gắn `knowledgeBase`, khoá ghi `src/` và `.kiro/specs/` |
| [`code-reviewer`](../agents/code-reviewer.md) | **Đã có (`v0.3`)** | `read, shell` · **chỉ đọc** | Đảm bảo không lén sửa code/spec; context tươi; nạp `code-review` + `bmad-walkthrough` |
| [`release-cab`](../agents/release-cab.md) | **Đã có (`v0.4`)** | `read, write, shell` · chỉ ghi `docs/releases/**`, `docs/postmortems/**` | Gom nhiều MR/migration thành hồ sơ CAB & RCA mà không chạm `src/` |
| [`ba-analyst`](./ba-analyst.md) | *Đề xuất (chờ khảo sát)* | `read, write, shell` · chỉ ghi `docs/brd/**`, `docs/cr/**`, `GLOSSARY.md`… | Tách không gian làm việc nghiệp vụ cho đội BA, gắn `knowledgeBase` kho quy định |
| [`qa-designer`](./qa-designer.md) | *Đề xuất (chờ khảo sát)* | `read, write` · chỉ ghi `docs/qa/**` (hoặc `tests/e2e/**`) | Tách vai thiết kế test matrix/SIT/UAT độc lập với DEV |

**Checklist 4 câu hỏi trước khi tạo thêm Custom Agent mới:**
1. Có giải quyết được chỉ bằng 1 **steering `fileMatch`** hoặc 1 **skill** nhẹ hơn không? *(Ví dụ: `db-migration-safety.md` không cần agent riêng.)*
2. Agent này có cần **khoá quyền `tools` / `fs_write`** khác hẳn `Default` / `Spec` không?
3. Agent này có cần **cô lập `skill-pack`** hoặc gắn **`knowledgeBase` riêng** không?
4. Đã ghi rõ cách nó **bàn giao** sang bước tiếp theo (không dẫm lên Kiro Built-in `Spec` / `Bug Fix` Agent) chưa?
