# Tầng 1: Thiết kế & Quy trình Sinh Code "Lite Graph MCP" bằng Kiro

Tài liệu này là **bản thiết kế kỹ thuật đầu vào (`Design-First`)** để dùng trực tiếp **Kiro IDE 1.7.x** tự sinh mã nguồn, unit test và cấu hình cho một **Code Knowledge Graph MCP Server nội bộ** — **không cần `npx`, không `git clone`, không tải `web-tree-sitter` WASM hay model HuggingFace/ONNX từ Internet**.

- **Khi nào nên dựng Tầng 1?** Chỉ dựng sau khi đã bật xong [**Tầng 0 (Code Intelligence / LSP)**](./tang-0-code-intelligence-lsp.md) mà repo vẫn gặp bài toán **truy vết đa tầng (multi-hop impact radius)**, **dò luồng Controller → Service → Repository/Kafka/Table**, hoặc tiêu hao quá nhiều token do agent phải dò chéo hàng chục file trong codebase lớn.
- **Tài liệu liên quan:** [Tầng 0 `tang-0-code-intelligence-lsp.md`](./tang-0-code-intelligence-lsp.md) · [Playbooks & `codebase-design`](./playbooks.md) · [Giao thức `kiro-spec-backbone.md`](../steering/kiro-spec-backbone.md).

---

## 1. Triết lý Rút gọn so với KiroGraph gốc

Đối chiếu thiết kế của `davide-desio-eleva/kirograph` với ràng buộc vận hành trong môi trường ngân hàng, phiên bản **Lite Graph MCP** giữ đúng phần tạo ra 80% giá trị thực tế và loại bỏ toàn bộ phần gây nặng hoặc bị chặn mạng:

| Thành phần | KiroGraph gốc | Lite Graph MCP (Tầng 1 tự dựng) | Lý do điều chỉnh |
|---|---|---|---|
| **Cài đặt & phân phối** | `npx` / npm registry / GitHub | **Code nguồn nội bộ trong repo** (hoặc folder dùng chung) | Không bị chặn `npx` / `git clone`; audit 100% mã nguồn trong nội bộ |
| **Runtime & thư viện** | Node `>=22.16` + `web-tree-sitter` + `@huggingface/transformers` + `parquetjs-lite` | **Python 3 (`>=3.10`) 100% Standard Library** *(hoặc Node `>=22.16` `node:sqlite` + `typescript` có sẵn)* | **0 thư viện bên ngoài**, chạy ngay trên máy trạm ngân hàng |
| **Parsing ngôn ngữ** | 43 ngôn ngữ qua `.wasm` | **1–2 ngôn ngữ lõi của team** (Java/Spring, TS/JS, Python) + đọc bytecode `javap` / `ts` API / `ast` | Độ chính xác cao hơn regex/AST thô và không cần tải `.wasm` |
| **Tìm kiếm ngữ nghĩa** | Vector embeddings (`nomic-embed-text`) + ONNX Gemma (~3–4GB) | **SQLite FTS5 (BM25) + Banking Domain Edges** (`endpoint`, `topic`, `table`) | Không tải model 3–4GB; FTS5 đủ nhanh và chính xác cho tên class/method/endpoint |
| **Số lượng MCP Tools** | Tối đa **126 tools** (~6.240 tokens schema/lượt) | Cố định **6 tools** (~700–900 tokens schema/lượt) | Tránh *tool bloat* làm LLM chọn nhầm tool |
| **Chống stale index** | Dựa vào hook chạy riêng (dễ lệch/lock SQLite) | **SQLite WAL + Auto-freshness sync** kiểm tra nhanh file đổi ngay trước khi query | Luôn phản ánh đúng file trên đĩa, kể cả khi agent sửa qua shell |

---

## 2. Đặc tả Kỹ thuật cho Kiro `Spec` Agent (`Design-First`)

Toàn bộ mục 2 dưới đây được viết theo dạng đặc tả chuẩn để nạp trực tiếp làm đầu vào cho **Kiro Built-in `Spec` Agent (`Design-First`)**.

### 2.1. Kiến trúc tổng thể & Cấu trúc thư mục

Đặt công cụ ở một thư mục gọn (ví dụ `tools/lite-graph/`, không trộn vào `src/` sản phẩm, và thêm `.lite-graph/` vào `.gitignore`):

```text
<repo-root>/
├── tools/
│   └── lite-graph/
│       ├── lite_graph/
│       │   ├── __init__.py
│       │   ├── db.py                 # SQLite WAL, schema, FTS5, Recursive CTE queries
│       │   ├── scanner.py            # Quét file theo .gitignore/.kiroignore, sha256/mtime
│       │   ├── extractors/
│       │   │   ├── __init__.py
│       │   │   ├── base.py           # Interface NodeRecord, EdgeRecord, BaseExtractor
│       │   │   ├── java_ext.py       # Java + Spring/JPA/Kafka + tùy chọn javap bytecode
│       │   │   ├── ts_ext.py         # TS/JS (gọi compiler API trong node_modules hoặc scanner)
│       │   │   └── py_ext.py         # Python stdlib ast.NodeVisitor
│       │   ├── graph_service.py      # Điều phối sync, context, callers, impact, flow
│       │   └── mcp_server.py         # JSON-RPC 2.0 over stdio (0 dependencies)
│       └── tests/
│           ├── test_db_queries.py    # Test FTS5, Recursive CTE, cycle guard, WAL concurrency
│           ├── test_extractors.py    # Test bóc tách node/edge + banking annotations
│           ├── test_sync.py          # Test incremental sync khi thêm/sửa/xóa file
│           └── test_mcp_stdio.py     # Test handshake & tools/call qua stdin/stdout giả lập
└── .kiro/
    ├── settings/
    │   └── mcp.json                  # Khai báo server lite-graph
    └── steering/
        └── graph-usage.md            # Quy tắc gọi 6 tool (< 25 dòng)
```

### 2.2. Ràng buộc Runtime & Môi trường Windows/Linux
* **Ngôn ngữ cài đặt mặc định:** Python `>= 3.10` **chỉ dùng Standard Library** (`sys`, `json`, `sqlite3`, `ast`, `re`, `hashlib`, `pathlib`, `subprocess`, `fnmatch`, `time`, `unittest`). **Cấm** `import` gói ngoài (`pip`) để bảo đảm chạy 100% offline.
* **An toàn Unicode trên Windows (BẮT BUỘC):** Trong `mcp_server.py`, cấu hình ngay khi khởi động:
  ```python
  if hasattr(sys.stdin, "reconfigure"):
      sys.stdin.reconfigure(encoding="utf-8")
  if hasattr(sys.stdout, "reconfigure"):
      sys.stdout.reconfigure(encoding="utf-8")
  ```
* **Kỷ luật `stdout` vs `stderr`:** Giao thức MCP `stdio` dùng `stdout` duy nhất cho thông điệp JSON-RPC. **Mọi log debug/warning phải ghi ra `sys.stderr`**, tuyệt đối không dùng `print(...)` ra `stdout`.

### 2.3. Thiết kế SQLite Schema (`.lite-graph/graph.db`)

Yêu cầu bật ngay khi mở kết nối:
```sql
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA busy_timeout = 5000;
PRAGMA foreign_keys = ON;
```

Các bảng cốt lõi:
```sql
CREATE TABLE IF NOT EXISTS files (
  path TEXT PRIMARY KEY,
  sha256 TEXT NOT NULL,
  mtime_ns INTEGER NOT NULL,
  lang TEXT NOT NULL,
  indexed_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS nodes (
  id TEXT PRIMARY KEY,              -- VD: "java:com.bank.pay.QrService#verify(String)"
  name TEXT NOT NULL,               -- Tên ngắn: "verify"
  qualified_name TEXT NOT NULL,     -- Tên đầy đủ: "com.bank.pay.QrService.verify"
  kind TEXT NOT NULL,               -- class | interface | method | function | endpoint | topic | table
  file_path TEXT NOT NULL,
  start_line INTEGER NOT NULL,
  end_line INTEGER NOT NULL,
  signature TEXT DEFAULT '',
  metadata_json TEXT DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_nodes_file ON nodes(file_path);
CREATE INDEX IF NOT EXISTS idx_nodes_kind ON nodes(kind);
CREATE INDEX IF NOT EXISTS idx_nodes_name ON nodes(name);

CREATE VIRTUAL TABLE IF NOT EXISTS nodes_fts USING fts5(
  id UNINDEXED,
  name,
  qualified_name,
  signature,
  kind,
  content='nodes',
  content_rowid='rowid'
);

CREATE TABLE IF NOT EXISTS edges (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source_id TEXT NOT NULL,
  target_id TEXT NOT NULL,
  kind TEXT NOT NULL,               -- calls | imports | extends | implements | injects | exposes_endpoint | publishes_topic | consumes_topic | queries_table
  file_path TEXT NOT NULL,
  line INTEGER NOT NULL DEFAULT 0,
  UNIQUE(source_id, target_id, kind, file_path, line)
);

CREATE INDEX IF NOT EXISTS idx_edges_source ON edges(source_id, kind);
CREATE INDEX IF NOT EXISTS idx_edges_target ON edges(target_id, kind);
CREATE INDEX IF NOT EXISTS idx_edges_file ON edges(file_path);
```

#### Quy tắc đồng bộ tăng dần (Incremental Sync) & Tự làm mới (Auto-freshness)
1. **Lọc file an toàn:** Quét workspace nhưng **luôn loại bỏ** `.git/`, `.lite-graph/`, `node_modules/`, `target/`, `build/`, `dist/`, `.venv/`, `__pycache__/`, và các file khớp mẫu nhạy cảm trong `.kiroignore` (`.env*`, `*.pem`, `*.key`, `*.p12`, `*.jks`, `*.dump`).
2. **Xóa sạch rồi nạp lại theo file:** Khi `file_path` thay đổi `sha256` hoặc bị xóa khỏi đĩa, xóa toàn bộ dòng trong `edges` và `nodes` (cùng bản ghi `nodes_fts`) có `file_path` tương ứng trong cùng **một `TRANSACTION`** trước khi ghi mới -> không bao giờ sinh node/edge mồ côi.
3. **Auto-freshness gate:** Các tool truy vấn (`graph_context`, `graph_callers`, `graph_impact`, `graph_flow`, `graph_search`) tự động chạy kiểm tra nhanh `mtime_ns` / `sha256` (nếu chưa sync trong vòng `5` giây gần nhất) để tự cập nhật các file vừa sửa trước khi truy vấn.

#### Truy vấn đệ quy đa tầng an toàn (Cycle-Safe Recursive CTE)
Mọi truy vấn `graph_callers` và `graph_impact` dùng `WITH RECURSIVE` với điều kiện chặn độ sâu (`depth < max_depth`) và kiểm tra đường đi chống lặp vô hạn khi hàm A gọi B và B gọi lại A:
```sql
WITH RECURSIVE walk(node_id, edge_kind, depth, path) AS (
  SELECT source_id, kind, 1, '|' || target_id || '|' || source_id || '|'
  FROM edges
  WHERE target_id = :start_id
  UNION ALL
  SELECT e.source_id, e.kind, w.depth + 1, w.path || e.source_id || '|'
  FROM edges e
  JOIN walk w ON e.target_id = w.node_id
  WHERE w.depth < :max_depth
    AND instr(w.path, '|' || e.source_id || '|') = 0
)
SELECT DISTINCT node_id, edge_kind, MIN(depth) AS min_depth
FROM walk
GROUP BY node_id, edge_kind
ORDER BY min_depth ASC;
```

### 2.4. Thiết kế Extractors (Ưu tiên đúng stack team dùng)

Không cố viết parser cho 43 ngôn ngữ ngay từ đầu. Chọn đúng extractor của stack dự án:

1. **`py_ext.py` (Python):** Dùng `ast.parse()` để trích `ClassDef`, `FunctionDef`/`AsyncFunctionDef`, `Import`/`ImportFrom`, quan hệ kế thừa và `Call` trong thân hàm.
2. **`java_ext.py` (Java / Spring Boot):**
   * *Chế độ nguồn `.java`:* Trích `package`, `import`, `class`/`interface`/`record` (`extends`, `implements`), các field `@Autowired` / constructor injection, annotation định tuyến (`@RestController`, `@RequestMapping`, `@GetMapping`/`@PostMapping`/`@PutMapping`/`@DeleteMapping`), `@Service`, `@Repository`, `@KafkaListener`, `@Table(name=...)`, và lời gọi method.
   * *Chế độ nâng cao không cần thư viện ngoài (`javap -c -p`):* Nếu tồn tại thư mục `target/classes` hoặc `build/classes/java/main` và `javap` có trên máy, đọc bytecode để lấy chính xác `invokevirtual`, `invokeinterface`, `invokestatic` theo full class signature — xử lý được cả overloaded method và type resolution mà regex không làm nổi.
3. **`ts_ext.py` (TypeScript / JavaScript / Angular / React):**
   * Nếu repo có sẵn `node_modules/typescript` và `node` trên máy, gọi một script Node nhỏ (`ts.createProgram` + `getTypeChecker`) xuất JSON nodes/edges qua stdout để Python nạp vào SQLite.
   * Nếu không có `node_modules/typescript`, fallback sang structural scanner cho `class`, `interface`, `function`, `export`, `import ... from`, `@Controller` / `@Injectable`.
4. **Banking Domain Nodes & Edges (Tất cả extractors đều chuẩn hóa về chung một mô hình):**
   * Node `endpoint`: ID dạng `endpoint:POST /api/v1/transfers`
   * Node `topic`: ID dạng `topic:payment.settlement.events`
   * Node `table`: ID dạng `table:TBL_TRANSFER_LOG`
   * Edge đặc thù: `exposes_endpoint`, `publishes_topic`, `consumes_topic`, `queries_table`.

### 2.5. Đặc tả Giao thức MCP (`stdio` JSON-RPC 2.0)

`mcp_server.py` đọc từng dòng JSON từ `sys.stdin` và trả lời JSON-RPC 2.0 về `sys.stdout`:
* `initialize` -> trả `{"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "lite-graph", "version": "0.1.0"}}`.
* `notifications/initialized` (hoặc bất kỳ JSON-RPC request nào không có trường `"id"`) -> **không trả response**.
* `ping` -> trả `{}`.
* `tools/list` -> trả `{ "tools": [...] }` gồm đúng **6 tool** bên dưới.
* `tools/call` -> thực thi handler; luôn bắt ngoại lệ và trả `{ "content": [{ "type": "text", "text": "..." }], "isError": true }` thay vì làm sập server.

### 2.6. Đặc tả 6 MCP Tools (Cân bằng ngữ cảnh, tránh tool bloat)

| # | Tên Tool | Tham số | Hành vi & Output trả về (dạng Markdown/text súc tích để tiết kiệm token) |
|---|---|---|---|
| 1 | `graph_sync` | `incremental: boolean = true` | Quét và cập nhật chỉ mục vào `.lite-graph/graph.db`; trả về số file quét, số file cập nhật, số node/edge và thời gian chạy (ms). |
| 2 | `graph_search` | `query: string`, `kind?: string`, `limit: number = 15` | Tìm trên `nodes_fts` (hỗ trợ lọc `kind` như `method`, `endpoint`, `topic`, `table`). Trả về `id`, `kind`, `file_path:start_line-end_line`, `signature`. |
| 3 | `graph_context` | `target: string`, `hops: number = 1` | Nhận `node_id` hoặc từ khóa tên symbol/file; trả về chữ ký, định nghĩa, implementations và danh sách lân cận `hops` bước (outgoing calls + incoming callers) trong **1 lượt gọi**. |
| 4 | `graph_callers` | `symbol: string`, `depth: number = 2` | Truy ngược các caller đa tầng bằng Recursive CTE, phân nhóm theo `depth = 1, 2, ...` kèm `file_path:line`. |
| 5 | `graph_impact` | `target: string`, `depth: number = 3` | Tính **Blast Radius** khi sửa một `symbol` hoặc `file_path`: gom tất cả caller bị ảnh hưởng và **tách riêng mục "Entrypoints bị ảnh hưởng" (`endpoint`, `topic`)** ở đầu kết quả. |
| 6 | `graph_flow` | `keyword: string` | Tìm tất cả node khớp `keyword` (endpoint URL, tên topic, tên table, hoặc service) rồi lần theo chuỗi `endpoint/topic -> service -> repository/table` để dựng sơ đồ luồng ngắn gọn. |

### 2.7. Cấu hình mẫu gắn vào Kiro IDE 1.7.x

#### `.kiro/settings/mcp.json`
```json
{
  "mcpServers": {
    "lite-graph": {
      "command": "python",
      "args": ["tools/lite-graph/lite_graph/mcp_server.py", "--root", "."],
      "env": {
        "PYTHONUTF8": "1"
      },
      "disabled": false,
      "autoApprove": [
        "graph_search",
        "graph_context",
        "graph_callers",
        "graph_impact",
        "graph_flow"
      ]
    }
  }
}
```
*(Nếu máy Windows chỉ có `py` hoặc đường dẫn Python tuyệt đối từ `.venv`, thay `"command"` tương ứng; nhớ chạy **Trust Workspace + `Developer: Reload Window`** sau khi thêm `mcp.json`.)*

#### `.kiro/steering/graph-usage.md` (giữ ngắn < 25 dòng)
```markdown
---
inclusion: always
---

# Quy tắc dùng Lite Graph MCP

- Với tác vụ ảnh hưởng nhiều file, refactor DTO/Interface hoặc truy vết luồng API/Kafka, ưu tiên gọi `graph_context`, `graph_impact` hoặc `graph_flow` trước khi đọc hàng loạt file.
- Khi cần tìm chính xác lỗi compile hoặc tham chiếu 1 bước theo type hệ thống, ưu tiên LSP của IDE (Tầng 0).
- Luôn kiểm chứng chéo bằng `grep_search` đối với chuỗi cấu hình YAML/properties, reflection, hoặc tên topic truyền động để tránh sót cạnh mà static parser không thấy.
```

#### `.kiro/hooks/graph-sync.sample.json` *(tùy chọn — theo chuẩn `"version": "v1"`)*
```json
{
  "version": "v1",
  "hooks": [
    {
      "name": "Sync Lite Graph on session stop",
      "description": "Cập nhật nhanh các file mới sửa vào .lite-graph/graph.db",
      "trigger": "Stop",
      "action": {
        "type": "command",
        "command": "python tools/lite-graph/lite_graph/mcp_server.py --root . --sync-only"
      }
    }
  ]
}
```
*(Ghi chú: vì thiết kế mục 2.3 đã có **Auto-freshness gate**, hook này chỉ là tùy chọn bổ sung chứ không bắt buộc; nếu repo cực lớn gây trễ lúc kết thúc lượt chat thì có thể bỏ hook và để tool tự sync tăng dần khi cần.)*

---

## 3. Quy trình Giao Kiro IDE 1.7.x Tự Sinh Code (Theo trục Kiro Spec)

Thực hiện đúng giao thức trong [`steering/kiro-spec-backbone.md`](../steering/kiro-spec-backbone.md): **không** để `Default` agent code tự phát mà đưa bản thiết kế này qua **Kiro Built-in `Spec` Agent (`Design-First`)** để có cổng duyệt kiến trúc, EARS requirements, `Analyze Requirements` và chạy `tasks.md` theo Wave.

### Bước 1: Chốt phạm vi ngôn ngữ trước khi bấm Spec
Mở mục 2.4 sửa nhẹ hoặc ghi chú ngay trong prompt xem repo thí điểm của team dùng ngôn ngữ nào (ví dụ **chỉ Java Spring Boot**, hoặc **chỉ TypeScript + Python**) để Kiro không phải sinh code thừa cho các ngôn ngữ chưa dùng tới.

### Bước 2: Chuyển sang `Spec` Agent (`Design-First`) trên Kiro IDE 1.7.x
* Trên Kiro IDE 1.7.x: mở **Agent Picker → chọn `Spec`** (hoặc tạo Spec mới và chọn chế độ **`Design-First`**).
* Dán **Prompt 1** dưới đây:

```text
Xây dựng công cụ Lite Graph MCP nội bộ theo chế độ Design-First từ tài liệu
#docs/tang-1-lite-graph-mcp.md.

Ràng buộc bắt buộc:
1. Chỉ dùng Python >= 3.10 Standard Library (0 thư viện pip ngoài), tương thích Windows UTF-8 và Linux/macOS.
2. Trong đợt đầu tiên này, chỉ cần triển khai extractor cho ngôn ngữ: [<điền 1-2 ngôn ngữ của team, VD: Java Spring Boot (kèm javap nếu có) và TypeScript>].
3. Đặt toàn bộ code + unittest trong tools/lite-graph/, thêm .lite-graph/ vào .gitignore.
4. Viết đầy đủ unit test bằng unittest (test parser, FTS5, Recursive CTE chống vòng lặp, incremental sync, JSON-RPC stdio handshake & 6 tools).

Hãy lập design.md trước để tôi duyệt và rà soát bằng /codebase-design trước khi chuyển sang requirements.md và tasks.md.
```

### Bước 3: Kiểm tra chất lượng tại 2 cổng duyệt của Kiro Spec
1. **Tại cổng duyệt `design.md` (trước khi sinh `requirements.md` / `tasks.md`):**
   Chạy prompt kiểm tra kiến trúc theo [`playbooks.md`](./playbooks.md):
   ```text
   Dùng /codebase-design (kèm DEEPENING.md) rà lại design.md vừa tạo:
   - Kiểm tra xem các module có bị chia quá mỏng (shallow wrapper) không.
   - Chốt interface gọn giữa scanner, extractor, db và mcp_server để dễ test độc lập qua temp_dir + sqlite :memory: hoặc file tạm.
   ```
2. **Tại pha `requirements.md`:** Bấm **`Analyze Requirements`** của Kiro IDE để rà lỗi thiếu edge case (file rỗng, lỗi syntax khi user đang gõ dở, cycle call A <-> B, lỗi UTF-8 Windows, khóa DB đồng thời).
3. **Tại pha `tasks.md`:** Cho Kiro chạy các Wave thực thi + tự chạy `python -m unittest discover -s tools/lite-graph/tests -v` để xác nhận toàn bộ test pass 100%.

### Bước 4: Nghiệm thu bảo mật & đo kiểm hiệu quả A/B

1. **Review chỉ đọc bằng `code-reviewer`:** Chuyển **Agent Picker → `code-reviewer`** với prompt:
   ```text
   Review toàn bộ tools/lite-graph/ và cấu hình .kiro/ đối chiếu với #spec:<slug-cua-spec>,
   kiểm tra kỹ: không có đường dẫn/thông tin nhạy cảm, tôn trọng .kiroignore, không ghi stdout ngoài JSON-RPC, và toàn bộ unittest chạy thật không dùng mock sai lệch.
   ```
2. **Kiểm chứng nối MCP trong Kiro IDE 1.7.x:**
   * Chạy `Developer: Reload Window` (`Ctrl+Shift+P`).
   * Mở tab **MCP Servers** của Kiro IDE kiểm tra server `lite-graph` lên trạng thái xanh (Connected) và hiện đúng **6 tools**.
   * Thử gọi `graph_sync` lần đầu trên repo dự án, sau đó thử `graph_impact` trên một Service/DTO lõi.
3. **Bảng đo kiểm A/B trước khi nhân rộng cho cả team:** Chọn **3–5 task thật** (ví dụ: trace luồng API đến DB, đổi 1 field DTO, tìm caller của hàm dùng chung) và ghi nhận:

| Chỉ số đo | Kiro + Tầng 0 (LSP + `grep`) | Kiro + Tầng 0 + Tầng 1 (Lite Graph MCP) | Ghi chú |
|---|---|---|---|
| Số lượt gọi tool (`grep` / `read` / `graph_*`) | | | |
| Thời gian agent tìm ra đúng các file cần sửa | | | |
| Độ đầy đủ (có sót implementation qua DI/Kafka không?) | | | |
| Thời gian `graph_sync` lần đầu & tăng dần | — | | |

> **Nguyên tắc quyết định nhân rộng:** Chỉ đóng gói `tools/lite-graph/` thành mẫu chung cho team khi kết quả đo A/B cho thấy **giảm rõ số lượt đọc file thừa** và **không làm tăng tỷ lệ sót cạnh** so với luồng Tầng 0.
