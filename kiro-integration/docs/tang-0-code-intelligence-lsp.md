# Tầng 0: Code Intelligence, LSP & `lsp.json` trên Kiro IDE 1.7.x

Tài liệu hướng dẫn thực hành dành cho toàn bộ team DEV sử dụng **Kiro IDE 1.7.x** trong môi trường ngân hàng bị giới hạn Internet (không `npx`, không `git clone`, không tải plugin tự do).

Mục tiêu của **Tầng 0** là **tận dụng tối đa năng lực hiểu code có sẵn của Kiro IDE 1.7.x và hệ thống Language Server nội bộ** trước khi cân nhắc tự dựng các công cụ graph MCP phức tạp hơn (Tầng 1).

- **Tài liệu liên quan:** [Kiến trúc tổng thể `ket-hop-kiro-bmad-matt-pocock.md`](./ket-hop-kiro-bmad-matt-pocock.md) · [Workbook kiểm chứng thực địa `01-kiem-chung-thuc-dia.md`](../case-studies/01-kiem-chung-thuc-dia.md) · [Tài liệu Tầng 1 `tang-1-lite-graph-mcp.md`](./tang-1-lite-graph-mcp.md).

---

## 1. Hiểu đúng Kiến trúc Code Intelligence của Kiro (và Sự thật về `lsp.json`)

Theo tài liệu chính thức của Kiro (`https://kiro.dev/docs/`), hệ thống **Code Intelligence** của Kiro gồm **2 lớp bổ sung cho nhau**:

| Lớp | Công nghệ | Cần cài thêm gì? | Bề mặt hỗ trợ | Năng lực chính |
|---|---|---|---|---|
| **Lớp 1 (Nền tảng)** | **Tree-sitter (Built-in)** | **Không** (có sẵn) | IDE, CLI, Web, Mobile | Tìm symbol mờ (*fuzzy symbol search*), danh sách symbol trong file (*document outline*), tìm/viết lại mẫu AST (*pattern search/rewrite*), tổng quan codebase |
| **Lớp 2 (Nâng cao)** | **LSP (Language Server Protocol)** | **Có** (Language Server / Extension theo ngôn ngữ) | **Kiro IDE** & **Kiro CLI** | `go_to_definition`, `find_references`, `get_diagnostics` (lỗi compile/type), `hover` (kiểu & doc), semantic `rename` |

**18 ngôn ngữ có sẵn Tree-sitter trong Kiro:** Bash, C, C++, C#, Elixir, Go, Java, JavaScript, Kotlin, Lua, PHP, Python, Ruby, Rust, Scala, Swift, TSX, TypeScript.

### Sự khác biệt sống còn giữa `Kiro IDE 1.7.x` và `Kiro CLI` về `lsp.json`

Đây là điểm rất dễ nhầm khi đọc bài hướng dẫn trên mạng và cần thống nhất rõ cho cả team:

1. **Trên Kiro CLI:** Vì CLI không có giao diện editor hay VS Code Extension Host, Kiro CLI quản lý LSP theo từng repo qua file **`.kiro/settings/lsp.json`** (tạo bằng lệnh `/code init`, theo schema `https://kiro.dev/schemas/lsp-v1.json`) để tự spawn tiến trình Language Server qua JSON-RPC `stdio`.
2. **Trên Kiro IDE 1.7.x (Desktop IDE):** Kiro IDE được xây trên nền VS Code / Open VSX. Theo tài liệu của Kiro:
   > *Trong IDE, các năng lực dựa trên LSP hoạt động tự động thông qua các **Language Extension** đã cài đặt trong môi trường editor của bạn* (cùng với công cụ phân tích code tích hợp của IDE như `read_code`, `getDiagnostics`, semantic rename).
3. **Hệ quả thực tế cho team:**
   - Nếu bạn **chỉ tạo file `.kiro/settings/lsp.json`** trong repo mà **không cài Language Extension hoặc không trỏ đúng JDK / Node / Python SDK nội bộ** trong Kiro IDE, thì **Kiro IDE 1.7.x vẫn KHÔNG có LSP**.
   - Ngược lại, một repo vẫn có thể đặt sẵn `.kiro/settings/lsp.json` (theo chuẩn `lsp-v1.json`) để đồng bộ cho thành viên dùng Kiro CLI (nếu có) hoặc dự phòng cho các phiên bản đồng nhất engine sau này — nhưng **trọng tâm kích hoạt trên Kiro IDE 1.7.x nằm ở Extension + SDK Settings + Workspace Trust**.

---

## 2. Bật LSP & Code Intelligence lên thì có tác dụng gì?

Khi Lớp 2 (LSP) hoạt động trơn tru trên Kiro IDE 1.7.x, chất lượng làm việc của AI agent thay đổi rõ rệt ở **5 điểm**:

1. **Agent tự thấy lỗi biên dịch / lỗi kiểu ngay sau khi sửa file (`get_diagnostics`):**
   - *Khi chưa bật:* Agent sửa xong file A (ví dụ đổi kiểu field trong DTO hoặc xóa 1 tham số), không biết file B, C đang báo đỏ trong IDE nên báo *"Done"*, khiến dev phải tự build lại rồi quay vào sửa tiếp.
   - *Khi đã bật:* Kiro đọc trực tiếp danh sách lỗi/cảnh báo real-time từ Language Server của IDE và tự khắc phục lỗi type/import ngay trong lượt chạy.
2. **Tìm nơi sử dụng chính xác theo ngữ nghĩa (`find_references` + `go_to_definition`):**
   - *Khi chưa bật:* Agent dùng `grep` theo chuỗi tên hàm (ví dụ `validate()` hoặc `save()`), bị lẫn hàng chục class không liên quan, hoặc đọc nhầm sang interface thay vì nhảy tới định nghĩa thực.
   - *Khi đã bật:* LSP phân giải đúng scope, package, import và overload — trả về chính xác những chỗ thực sự tham chiếu symbol đó.
3. **Đọc kiểu dữ liệu & docstring gọn nhẹ, tiết kiệm token (`hover`):**
   - Thay vì mở nguyên một file Service/Model dài 500–1.000 dòng để xem kiểu trả về hay Javadoc/TSDoc, agent lấy được chữ ký hàm và kiểu dữ liệu chuẩn ngay tại vị trí gọi.
4. **Đổi tên & refactor nhiều file an toàn hơn (Semantic `rename`):**
   - Đổi tên method, field hoặc class đúng phạm vi symbol thay vì find-and-replace theo text thuần (dễ sửa nhầm comment, string log hoặc biến trùng tên).
5. **Tăng độ chính xác cho pha `Design` & `Bugfix Spec`:**
   - Khi chạy Kiro `Spec` hoặc `Bug Fix` agent, dữ liệu type thật từ LSP giúp agent kiểm tra contract giữa các module chính xác hơn trước khi sinh `tasks.md`.

### Giới hạn của Tầng 0 (để biết khi nào mới cần Tầng 1)

LSP sinh ra cho editor (trả lời tốt các câu hỏi 1 bước: *hàm này định nghĩa ở đâu, ai gọi trực tiếp nó, file này có lỗi gì*), **không phải** công cụ vẽ đồ thị toàn hệ thống. LSP vẫn chưa giải quyết tốt:
- **Truy vết đa tầng (Multi-hop Impact Radius):** *"Sửa field X ở DTO tầng lõi thì những API Controller hoặc Kafka Consumer nào ở cách đó 3–4 bước gọi bị ảnh hưởng?"*
- **Liên kết đặc thù framework/ngân hàng:** nối từ `@RestController` / `@KafkaListener` / SQL table xuyên qua các lớp Interface/DI khi chưa chạy hoặc không đủ ngữ cảnh nghiệp vụ.

Nếu team gặp nhiều bài toán đa tầng này trên service lớn, hãy nâng cấp thêm [**Tầng 1: Lite Graph MCP**](./tang-1-lite-graph-mcp.md).

---

## 3. Cách kích hoạt chuẩn trên Kiro IDE 1.7.x (Môi trường mạng nội bộ)

Thực hiện lần lượt **4 bước** dưới đây trên từng máy làm việc hoặc chuẩn hóa thành cấu hình mẫu trong repo dự án.

### Bước 1: Bắt buộc Trust Workspace & Reload Window
Kiro IDE 1.7.x sẽ khóa agent tools, hooks và một phần tích hợp mở rộng nếu thư mục đang ở *Restricted Mode*:
1. Mở repo dự án bằng Kiro IDE 1.7.x.
2. Nếu thấy thanh cảnh báo *Restricted Mode*, bấm **Manage → Trust** (chọn tin tưởng thư mục dự án).
3. Mở Command Palette (`Ctrl+Shift+P` trên Windows/Linux hoặc `Cmd+Shift+P` trên macOS) → chạy **`Developer: Reload Window`**.

### Bước 2: Cài Language Extensions offline & Trỏ đúng SDK nội bộ (Quan trọng nhất cho IDE 1.7.x)

Trong mạng ngân hàng bị chặn marketplace công cộng, tải gói `.vsix` từ kho artifact nội bộ (hoặc kênh chuyển file được phê duyệt từ Open VSX) rồi cài trong Kiro IDE qua **Extensions (`Ctrl+Shift+X`) → `...` → Install from VSIX...**.

Sau đó cấu hình `.vscode/settings.json` (hoặc User Settings của Kiro IDE) để Language Server **chạy hoàn toàn offline, không thử tải runtime từ Internet**:

#### A. Java / Spring Boot (phổ biến nhất ở core & backend)
* **Extension cần có:** `redhat.java` (*Language Support for Java(TM) by Red Hat*), `vscjava.vscode-maven` hoặc `vscjava.vscode-gradle` (tùy build tool).
* **Cấu hình bắt buộc trong `settings.json`:**
  ```json
  {
    "java.jdt.ls.java.home": "C:/Tools/jdk-21",
    "java.configuration.runtimes": [
      {
        "name": "JavaSE-17",
        "path": "C:/Tools/jdk-17",
        "default": true
      }
    ],
    "java.configuration.maven.userSettings": "C:/Users/<user>/.m2/settings.xml",
    "java.import.maven.offline.enabled": false,
    "java.server.launchMode": "Standard"
  }
  ```
  > **Lưu ý mạng kín:** `java.configuration.maven.userSettings` phải trỏ đúng file `settings.xml` đã khai báo Nexus/Artifactory nội bộ của ngân hàng. Nếu thiếu, JDT.LS sẽ treo rất lâu khi cố kết nối Maven Central. (Sửa đường dẫn phù hợp OS của từng thành viên ở User Settings thay vì commit đường dẫn máy cá nhân vào repo.)

#### B. TypeScript / JavaScript / Angular / React
* **Extension:** Đã tích hợp sẵn trong Kiro IDE (`TypeScript and JavaScript Language Features`), không cần cài thêm để có LSP cơ bản.
* **Cấu hình khuyến nghị trong `.vscode/settings.json` (commit được vào repo):**
  ```json
  {
    "typescript.tsdk": "node_modules/typescript/lib",
    "typescript.enablePromptUseWorkspaceTsdk": true
  }
  ```

#### C. Python
* **Extension cần có:** `ms-python.python` + `detachhead.basedpyright` *(hoặc `ms-python.vscode-pylance` bản `.vsix` tương thích Open VSX)*.
* **Cấu hình User/Workspace `settings.json`:**
  ```json
  {
    "python.defaultInterpreterPath": "${workspaceFolder}/.venv/Scripts/python.exe",
    "basedpyright.analysis.typeCheckingMode": "basic"
  }
  ```

#### D. Go / C# (.NET)
* **Go:** Cài extension `golang.go` (`.vsix`) + đảm bảo binary `gopls` đã có sẵn trong `GOPATH/bin` nội bộ và `GOPROXY` trỏ mirror nội bộ.
* **C#:** Cài extension C# tương thích Open VSX (kèm SDK `.NET` nội bộ trên `PATH`).

### Bước 3: Thiết lập `.kiro/settings/lsp.json` (Đồng bộ chuẩn `lsp-v1.json` & hỗ trợ Kiro CLI)

Nếu team bạn có thành viên dùng thêm Kiro CLI, hoặc muốn chuẩn hóa sẵn cấu hình LSP ở cấp workspace theo schema chính thức `https://kiro.dev/schemas/lsp-v1.json`, hãy tạo file `.kiro/settings/lsp.json` trong repo:

```json
{
  "$schema": "https://kiro.dev/schemas/lsp-v1.json",
  "languages": {
    "typescript": {
      "name": "typescript-language-server",
      "command": "node",
      "args": ["./node_modules/typescript-language-server/lib/cli.mjs", "--stdio"],
      "file_extensions": ["ts", "tsx", "js", "jsx"],
      "project_patterns": ["package.json", "tsconfig.json"],
      "exclude_patterns": ["**/node_modules/**", "**/dist/**", "**/build/**"]
    },
    "python": {
      "name": "basedpyright-langserver",
      "command": "basedpyright-langserver",
      "args": ["--stdio"],
      "file_extensions": ["py"],
      "project_patterns": ["pyproject.toml", "requirements.txt"],
      "exclude_patterns": ["**/.venv/**", "**/__pycache__/**"]
    },
    "java": {
      "name": "jdtls",
      "command": "jdtls",
      "args": [],
      "file_extensions": ["java"],
      "project_patterns": ["pom.xml", "build.gradle", "build.gradle.kts"],
      "exclude_patterns": ["**/target/**", "**/build/**"]
    }
  }
}
```

**5 lưu ý quan trọng khi cấu hình `lsp.json`:**
1. **Chỉ khai báo ngôn ngữ mà binary thực sự tồn tại trên máy:** Kiro sẽ khởi chạy tiến trình theo `command` qua `stdio`. Nếu máy chạy Kiro IDE thuần chưa cài `jdtls` CLI hay `typescript-language-server`, không nên khai báo bừa tránh lỗi spawn process vô ích.
2. **Đường dẫn trong `command`:** Với phần mềm GUI trên Windows/macOS, đôi khi `PATH` của IDE khác với terminal; dùng đường dẫn tương đối trong repo (như `./node_modules/...`) hoặc binary đã đặt chắc chắn trong `PATH` hệ thống.
3. **JSON nghiêm ngặt:** Kiro validate file `lsp.json` rất chặt (không trailing comma, không comment `//` trong JSON thật).
4. **Cẩn thận với repo đa ngôn ngữ (Polyglot):** Các issue trên `kirodotdev/Kiro` (`#9402`, `#12041`) từng ghi nhận hiện tượng nhận diện nhầm ngôn ngữ chính ở repo có nhiều file marker (vd vừa có `pom.xml` vừa có `package.json`), hoặc một số lệnh fallback dùng bảng mặc định thay vì override trong `lsp.json`. Luôn kiểm chứng thực tế trên repo của team.
5. **Nhắc lại nguyên tắc:** Trên **Kiro IDE 1.7.x**, nguồn LSP chính vẫn là **Language Extensions (Bước 2)**; đừng trông chờ chỉ đặt `.kiro/settings/lsp.json` là IDE tự có intelligence nếu Bước 2 chưa xong.

### Bước 4 (Khuyến nghị bổ trợ Tầng 0): Tạo Static Repo Map vào `.kiro/steering/`

Để khắc phục điểm yếu *"LSP không tự vẽ bức tranh kiến trúc toàn repo"*, bạn có thể dùng một script Python 0-dependency (~50 dòng) sinh file `.kiro/steering/repo-map.md` liệt kê các module, Controller/Endpoint, Service, Entity/Table và Kafka topic, rồi gắn `inclusion: auto` (hoặc nạp thủ công `#repo-map.md`).
* Lưu ý giữ file `repo-map.md` gọn (vài nghìn ký tự) để không chạm ngưỡng cảnh báo steering `40.000 / 100.000` ký tự của Kiro IDE 1.7.x.

---

## 4. Checklist Kiểm chứng 5 phút cho cả team

Mỗi thành viên sau khi cài đặt xong hãy mở một repo thật trên **Kiro IDE 1.7.x** và chạy nhanh 4 bài kiểm tra sau:

- [ ] **Check 1 — Status Bar của Language Extension:** Mở 1 file code chính (`.java`, `.ts`, `.py`). Quan sát góc dưới bên phải/trái Kiro IDE: Language Server báo sẵn sàng (ví dụ Java *thumbs-up* / Ready, TypeScript hiển thị version), **không** hiện lỗi thiếu JDK, sai Python interpreter hay timeout tải Maven Central.
- [ ] **Check 2 — Test `Diagnostics`:** Cố tình tạo 1 lỗi type hoặc gọi sai tên method trong file đang mở (chưa lưu hoặc vừa lưu). Hỏi Kiro trong chat (`Default` agent):
  > *"Không chạy lệnh build/test ngoài shell, hãy kiểm tra file hiện tại đang có lỗi type hoặc lỗi biên dịch nào qua code intelligence của IDE."*
  *Kỳ vọng:* Kiro chỉ ra đúng dòng lỗi và thông báo lỗi của Language Server.
- [ ] **Check 3 — Test `Find References` & `Go to Definition`:** Chọn 1 method hoặc DTO class dùng ở ≥ 3 file khác nhau. Hỏi Kiro:
  > *"Dùng code intelligence tìm mọi nơi tham chiếu thực sự tới class/method `<TênSymbol>` và mô tả chữ ký hàm của nó."*
  *Kỳ vọng:* Kiro trả về đúng danh sách chỗ gọi mà không cần đọc nguyên hàng loạt file không liên quan.
- [ ] **Check 4 — Kiểm chứng hành vi thực tế của `.kiro/settings/lsp.json` trên Kiro IDE 1.7.x:** Nếu team có thử đặt `.kiro/settings/lsp.json`, ghi lại kết quả thực tế (IDE 1.7.x bản đang dùng có nạp/báo lỗi gì trong Output panel hay hoàn toàn do Language Extension xử lý) vào [`case-studies/01-kiem-chung-thuc-dia.md`](../case-studies/01-kiem-chung-thuc-dia.md) để đồng bộ chuẩn chung toàn đội.

---

## 5. Xử lý sự cố thường gặp trong môi trường mạng kín

| Triệu chứng | Nguyên nhân phổ biến | Cách xử lý |
|---|---|---|
| Kiro báo không thấy lỗi type dù file đang đỏ lòm hoặc không tìm thấy references | Chưa Trust workspace / chưa `Reload Window`, hoặc Language Server extension chưa chạy xong index | Kiểm tra góc dưới trái xem còn *Restricted Mode* không; chạy `Developer: Reload Window`; chờ extension index xong |
| Java extension báo lỗi `Java 17/21 required` hoặc treo mãi ở `Importing Maven projects` | Thiếu `java.jdt.ls.java.home` hoặc JDT.LS đang cố kết nối Maven Central bị firewall chặn | Khai báo `java.jdt.ls.java.home` trỏ JDK nội bộ và `java.configuration.maven.userSettings` trỏ `settings.xml` của Nexus nội bộ |
| TypeScript check chậm hoặc lệch version so với lệnh `tsc` khi build | IDE dùng bản TypeScript đóng gói sẵn khác bản trong dự án | Đặt `"typescript.tsdk": "node_modules/typescript/lib"` trong `.vscode/settings.json` |
| Python chỉ nhảy được trong 1 file, không hiểu thư viện trong `.venv` | IDE chưa chọn đúng interpreter của repo | Chạy `Python: Select Interpreter` trỏ vào `.venv` của dự án |
| Tạo `.kiro/settings/lsp.json` xong thấy báo lỗi schema hoặc treo khi mở repo đa ngôn ngữ | Sai cú pháp JSON (dư dấu phẩy/comment), thiếu binary `command` trên `PATH`, hoặc xung đột marker trong polyglot repo | Xóa comment trong JSON; kiểm tra binary chạy được từ terminal; tạm bỏ ngôn ngữ chưa có binary hoặc thu hẹp `project_patterns` |
