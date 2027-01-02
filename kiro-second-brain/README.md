# Kiro Second Brain — LLM Wiki & Knowledge Graph (Không cần Obsidian, Python Standard Library)

Bộ starter kit **100% offline / Python Standard Library** để dựng **Second Brain** (theo mô hình **LLM Wiki** + **Lightweight Knowledge Graph** + **SQLite FTS5**) vận hành bằng **Kiro IDE 1.7.x** và **Python có sẵn** trên máy tính làm việc trong môi trường ngân hàng:

- **Không cần Obsidian:** dùng **link Markdown tương đối chuẩn** `[Tên trang](../thu-muc/file.md)` để bấm mở trực tiếp bằng `Ctrl+Click` trong Kiro IDE, kết hợp **Offline HTML Knowledge Portal** (đọc bài viết render sẵn + tìm kiếm toàn văn + đồ thị Knowledge Graph + Backlinks ngay trên Edge/Chrome, **0 port mạng, 0 CDN**).
- **Không cần cài thêm gói ngoài:** `0 npx`, `0 pip`, `0 Vector DB`, `0 uv` — chạy 100% bằng Python Standard Library (kể cả cắt file dài `--shard` cho bước Distill-before-Ingest).
- **An toàn dữ liệu & Đồng bộ GitLab nội bộ:** agent bị chặn tự chạy `git push`; `Stop` hook quét PAN/key/secret và cảnh báo nếu phát hiện remote công cộng (`github.com`, `gitlab.com`...) trong khi vẫn cho phép bạn chủ động kiểm duyệt và push lên **GitLab nội bộ** của ngân hàng để sao lưu hoặc chia sẻ với đồng nghiệp.
- **Query chéo từ repo code khác:** hỗ trợ cấu hình **Global Read-Only MCP** (`~/.kiro/settings/mcp.json`) với flag `--read-only`.
- **Liên kết với bộ kit repo code:** [`kiro-integration/`](../kiro-integration/README.md) · **Hạng mục làm sau:** [`BACKLOG.md`](BACKLOG.md).

---

## 1. Cấu trúc bộ kit

```text
kiro-second-brain/
├── README.md
├── BACKLOG.md                     ← Các hạng mục làm sau (decision skill, pending scanner, chốt tên cuối)
├── init-vault.ps1                 ← Script PowerShell khởi tạo Vault + HTML Portal + tùy chọn -InstallGlobalMcp
├── vault-template/                ← Khung Vault tách rời repo code (00-inbox, 10-raw, 20-wiki + tech-debt.md, 30-daily + todo.md, 90-archive)
├── steering/                      ← 3 file steering (brain-core, banking-brain-security, wiki-schema)
├── skills/                        ← 7 Kiro Skills (capture, incident, ingest, meeting-distill, query, lint, briefing)
├── agents/                        ← 2 Custom Agents (brain-librarian, brain-advisor)
├── hooks/                         ← brain-guardrails.json + permissions.sample.yaml
├── settings/                      ← mcp.json (Workspace) + global-mcp.sample.json (User-level --read-only)
└── tools/brain-graph/             ← Python >= 3.10 100% Standard Library (sharder, lint, security scan, offline HTML portal, FTS5 + Graph MCP)
```

---

## 2. Khởi tạo Vault mới trên máy làm việc (1 phút)

> **Nguyên tắc bắt buộc:** Đặt thư mục Second Brain **tách rời** khỏi các repo code dự án.

```powershell
# Khởi tạo Vault + tự cấu hình Python + dựng portal.html + git init
.\kiro-second-brain\init-vault.ps1 -TargetDir "D:\Workspace\my-second-brain"

# Hoặc kèm thêm -InstallGlobalMcp để query chỉ-đọc từ mọi repo code khác qua ~/.kiro/settings/mcp.json
.\kiro-second-brain\init-vault.ps1 -TargetDir "D:\Workspace\my-second-brain" -InstallGlobalMcp
```

### Bước bắt buộc sau khi mở Vault bằng Kiro IDE 1.7.x
1. Mở `$vault` trong Kiro IDE → chọn **Manage → Trust** nếu hiện *Restricted Mode*.
2. Mở Command Palette (`Ctrl+Shift+P`) → chạy **`Developer: Reload Window`** để nạp Custom Agents, Hooks và `brain-graph` MCP.
3. Mở file `.brain-index\portal.html` bằng Edge/Chrome để trải nghiệm giao diện duyệt Wiki + Knowledge Graph offline (không cần Obsidian).

### Query Second Brain từ các Repo Code khác (Global Read-Only MCP)
Nếu không dùng cờ `-InstallGlobalMcp` ở trên, bạn có thể bấm `Ctrl+Shift+P` → **`Kiro: Open user MCP config (JSON)`** (`~/.kiro/settings/mcp.json`) và chép mẫu từ [`settings/global-mcp.sample.json`](settings/global-mcp.sample.json), thay `<VAULT_ABS_PATH>` bằng đường dẫn tới Vault của bạn. Chế độ `--read-only` chỉ mở 4 tool tra cứu (`brain_search`, `brain_context`, `brain_impact`, `brain_timeline`) mà không mang steering/skills của Vault sang repo code.

---

## 3. Khai thác Second Brain hằng ngày trong công việc

| Nhu cầu công việc | Cách dùng trong Kiro IDE | Công cụ / Skill kích hoạt |
|---|---|---|
| **1. Ghi nhanh To-Do, Tech Debt, Note** | Nhắn nhanh: *"Thêm todo kiểm tra cut-off"*, *"Ghi nhận tech debt ở service X"*, hoặc ghi chú 1 dòng | `brain-capture` → `30-daily/todo.md`, `20-wiki/tech-debt.md`, `00-inbox/` |
| **2. Lưu sự cố kỹ thuật & Bài học thực chiến** | Ghi lại lỗi UAT/SIT/tích hợp (Mode A) hoặc bài học dự án/giao tiếp/xử lý tình huống (Mode B) | `brain-incident` → `20-wiki/systems/`, `concepts/`, `decisions/` |
| **3. Nạp ghi chú / Tài liệu dài (BRD, Platform)** | Dán text vào chat, thả vào `00-inbox/` hoặc `10-raw/`. Với file >15.000 ký tự, tự động `--shard` + Distill-before-Ingest | `brain-ingest` + `sharder.py` |
| **4. Chốt biên bản họp & Việc cần làm** | Dán note họp → tự lưu `10-raw/`, đẩy Action Items vào `30-daily/todo.md`, cập nhật `20-wiki/projects/` | `brain-meeting-distill` + `to-questionnaire` |
| **5. Tra cứu & Đánh giá tác động CR** | Chuyển sang `brain-advisor` (chỉ đọc) để hỏi đáp có trích dẫn hoặc dò ảnh hưởng đa tầng | `brain-query` + `brain_search` / `brain_impact` |
| **6. Chuẩn bị họp, Báo cáo & Context Pack** | Tổng hợp việc từ `30-daily/todo.md` + `tech-debt.md` + `projects/`, hoặc đóng gói context sạch sang repo code | `brain-briefing` |
| **7. Duyệt trực quan & Dọn vườn cuối tuần** | Chạy `--lint` + `--html` mở `.brain-index/portal.html` bằng Edge/Chrome | `brain-lint` + `html_graph.py` |

---

## 4. Lệnh tiện ích chạy trực tiếp bằng Python (0 thư viện ngoài)

Chạy bên trong thư mục `$vault`:

```powershell
# Quét bảo mật nhanh (PII/PAN/key/secret & cảnh báo nếu trỏ git remote công cộng)
python tools/brain-graph/brain_graph/mcp_server.py --root . --scan-security

# Cắt file dài (.md/.txt) thành các mảnh nhỏ + 00-map.md trước khi distill
python tools/brain-graph/brain_graph/mcp_server.py --root . --shard 00-inbox/tai-lieu-dai.md

# Kiểm tra sức khỏe toàn vault (broken links, orphan pages, thiếu frontmatter, project >30 ngày)
python tools/brain-graph/brain_graph/mcp_server.py --root . --lint

# Đồng bộ chỉ mục SQLite FTS5 + Knowledge Graph (.brain-index/brain.db)
python tools/brain-graph/brain_graph/mcp_server.py --root . --sync-only

# Cập nhật Offline Knowledge Portal + Graph Viewer
python tools/brain-graph/brain_graph/mcp_server.py --root . --html .brain-index/portal.html

# Chạy toàn bộ unit tests của brain-graph
python -B -m unittest discover -s tools/brain-graph/tests -p "test_*.py" -v
```
