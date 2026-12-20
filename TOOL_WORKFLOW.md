# Quy trình thao tác công cụ và tạo báo cáo

Tài liệu này ghi lại các quy trình đã dùng trong workspace Windows hiện tại để có thể áp dụng lại cho các bài khác. Các đường dẫn ví dụ bên dưới dựa trên repo `ADM_Local_Spark_Starter`; khi dùng repo khác, thay thư mục gốc và tên file đầu ra tương ứng.

## 1. Workspace và công cụ

- Repo hiện tại: `D:\Ths\Khai pha du lieu\ADM_Local_Spark_Starter`
- Hệ điều hành: Windows, dùng PowerShell.
- Python hiện có: Python 3.12.4 tại `D:\Install\Python\Python312\python.exe`.
- JDK hiện có: Amazon Corretto 21.0.6 tại `D:\Install\jdk\corretto-21.0.6`.
- Môi trường bài ADM trong README khuyến nghị Python 3.11 và JDK 17. Không ghi nhận phiên bản thực tế thành phiên bản chuẩn nếu chưa xác nhận bằng `python --version` và `java -version`.

Các công cụ làm việc trong workspace:

| Công cụ | Dùng để |
|---|---|
| `glob` | Liệt kê file theo mẫu, ví dụ tìm README, PDF hoặc script. |
| `rg` | Tìm nội dung trong file, có thể giới hạn theo thư mục và phần mở rộng. |
| `view` | Đọc file hoặc đoạn file đã biết đường dẫn. |
| `apply_patch` | Tạo/sửa file mã nguồn hoặc Markdown. |
| `powershell` | Chạy lệnh PowerShell, Python, kiểm tra file và môi trường. |
| `multi_tool_use.parallel` | Thực hiện các thao tác đọc/kiểm tra độc lập cùng lúc. |

PowerShell được khởi chạy trong tiến trình mới cho mỗi lệnh. Vì vậy, dùng `Set-Location` và đặt các biến cần thiết trong cùng câu lệnh với việc chạy chương trình; không giả định thư mục hiện tại hay biến môi trường của lệnh trước vẫn còn.

## 2. Khảo sát dự án trước khi sửa

1. Liệt kê file:

   ```powershell
   Get-ChildItem -Force
   Get-ChildItem -Recurse -File
   ```

2. Tìm các tài liệu và cấu hình quan trọng: `README.md`, hướng dẫn nộp, `requirements.txt`, script chạy, cấu hình build/test và dữ liệu nguồn.
3. Đọc hướng dẫn trước khi thực thi script. Kiểm tra script có ghi đè hay xóa dữ liệu không.
4. Chạy lệnh từ thư mục repo bằng `Set-Location` rõ ràng.
5. Không đọc hoặc in các file `.env`, token, khóa hay thông tin đăng nhập trừ khi có yêu cầu cần thiết; không đưa secrets vào tài liệu.

Ví dụ dùng công cụ tìm kiếm trong workspace:

```text
glob: **/*.{md,pdf,py}
rg: pattern="spark_session|groupBy" paths="<repo>" glob="*.py"
view: đọc README hoặc script cụ thể
```

Ưu tiên `glob`, `rg`, `view` cho việc đọc/tìm; dùng PowerShell cho chạy lệnh, kiểm tra runtime và xác minh file đầu ra.

## 3. Python, package và chạy script

### Kiểm tra runtime

```powershell
python --version
python -m pip --version
java -version
$env:JAVA_HOME
```

Để xem Python launcher tìm thấy phiên bản nào:

```powershell
py --list
```

### Tạo virtual environment và cài dependencies

Ưu tiên virtual environment riêng cho từng dự án:

```powershell
Set-Location "<repo>"
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Nếu cần package bổ sung cho một tác vụ tạo báo cáo, cài vào đúng Python đang dùng:

```powershell
.\.venv\Scripts\python.exe -m pip install reportlab python-docx openpyxl
```

Không cài vào Python toàn hệ thống nếu dự án có `.venv`. Khi không có đúng phiên bản Python, báo rõ phiên bản đang chạy; đừng tuyên bố đã kiểm tra trên phiên bản khác.

### Chạy script và xác minh

```powershell
Set-Location "<repo>"
.\.venv\Scripts\python.exe scripts\ten_script.py
```

Nếu chưa có virtual environment, có thể dùng `python scripts\ten_script.py`, nhưng cần ghi lại `python --version` và package được dùng. Sau khi chạy, xác minh exit code, đọc báo cáo JSON/log và kiểm tra file đầu ra có tồn tại, dung lượng khác 0:

```powershell
Get-Item reports\<task>\<file>
Get-Content reports\<task>\result.json
```

Không tự tạo số liệu thành công thay cho lần chạy thật. Nếu chương trình lỗi, ghi lỗi và giới hạn thực tế vào báo cáo.

## 4. Biến môi trường và Java

### Chỉ cho tiến trình PowerShell hiện tại

Thiết lập tạm thời sẽ mất khi tiến trình PowerShell kết thúc:

```powershell
$env:JAVA_HOME = "D:\Install\jdk\corretto-21.0.6"
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
java -version
```

Đặt các dòng trên trong cùng lệnh PowerShell với lệnh chạy Spark:

```powershell
Set-Location "<repo>"
$env:JAVA_HOME = "<JDK path>"
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
python scripts\lab1_smoke.py
```

### Lưu cho người dùng hiện tại

```powershell
[Environment]::SetEnvironmentVariable(
  "JAVA_HOME",
  "D:\Install\jdk\corretto-21.0.6",
  [EnvironmentVariableTarget]::User
)
```

`JAVA_HOME` chỉ lưu một thư mục JDK, không thêm `\bin`. Nếu muốn gọi `java` từ PATH, thêm thư mục `bin` của JDK vào PATH người dùng. Mở terminal mới rồi kiểm tra lại.

### Lưu ở cấp máy

`[EnvironmentTarget]::Machine` cần quyền Administrator. Nếu bị `Requested registry access is not allowed`, thao tác chưa được áp dụng; không được báo đã đổi mặc định máy. Chỉ dùng quyền nâng cao khi người dùng yêu cầu rõ, sau đó xác minh các giá trị Machine và User. Thay đổi biến môi trường không tự cập nhật các tiến trình đang mở; mở terminal mới để nhận cấu hình.

Kiểm tra giá trị đã lưu:

```powershell
[Environment]::GetEnvironmentVariable("JAVA_HOME", "User")
[Environment]::GetEnvironmentVariable("JAVA_HOME", "Machine")
```

## 5. Tạo file Word (`.docx`)

Package đã dùng: `python-docx`. Tạo script có thể chạy lại, lưu trong `scripts\`, và đặt file giao nộp dưới `reports\<task>\`.

Mẫu tối thiểu:

```python
from docx import Document
from pathlib import Path

output = Path("reports/task/report.docx")
output.parent.mkdir(parents=True, exist_ok=True)

doc = Document()
doc.add_heading("Báo cáo", level=0)
doc.add_heading("Kết quả", level=1)
doc.add_paragraph("Mô tả kết quả đã được chạy và kiểm chứng.")
doc.save(output)
```

Đối với báo cáo dài, tạo bảng cho thông số/kết quả, đặt tiêu đề theo cấp, và kiểm tra nội dung trong file sau khi sinh. Tài liệu Lab 1 hiện được tạo bằng `scripts\build_lab1_docx.py`, đầu ra là `reports\lab1\Lab1.docx`.

## 6. Tạo file PDF

Package đã dùng: `reportlab`. Có thể nhúng font TrueType để hiển thị tiếng Việt. Trên Windows, Arial thường nằm trong `C:\Windows\Fonts`; kiểm tra file font trên máy trước khi tham chiếu.

Mẫu tối thiểu:

```python
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

output = Path("reports/task/report.pdf")
output.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(output), pagesize=A4)
styles = getSampleStyleSheet()
doc.build([Paragraph("Báo cáo đã kiểm chứng", styles["Title"])])
```

Tạo bảng với `reportlab.platypus.Table` và `TableStyle`; dùng `TTFont`/`pdfmetrics.registerFont` khi cần font Unicode. Tài liệu Lab 1 hiện được tạo bằng `scripts\build_lab1_pdf.py`, đầu ra là `reports\lab1\Lab1.pdf`.

## 7. Tạo file Excel (`.xlsx`)

Package gợi ý: `openpyxl`. Nếu project đã dùng pandas và chỉ cần export bảng, có thể dùng `DataFrame.to_excel`, nhưng cần cài engine tương ứng.

Mẫu tạo workbook:

```python
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

output = Path("reports/task/report.xlsx")
output.parent.mkdir(parents=True, exist_ok=True)

wb = Workbook()
ws = wb.active
ws.title = "Summary"
ws.append(["Metric", "Value"])
ws.append(["Rows", 10000])
ws.append(["Status", "PASS"])
ws.freeze_panes = "A2"

for cell in ws[1]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="1F4E78")

table = Table(displayName="SummaryTable", ref=f"A1:B{ws.max_row}")
table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws.add_table(table)
ws.column_dimensions["A"].width = 24
ws.column_dimensions["B"].width = 32
wb.save(output)
```

Trước khi giao, kiểm tra worksheet names, header, kiểu dữ liệu, công thức, kích thước cột, và mở lại workbook bằng `openpyxl.load_workbook()` để xác minh file đọc được.

## 8. Phân biệt package đã dùng và package gợi ý

- Đã dùng cho đầu ra Lab 1: `reportlab`, `python-docx`.
- Đã dùng cho Spark Lab: các package trong `requirements.txt`, gồm `pyspark`, `numpy`, `pandas`, `scikit-learn`.
- Được đề xuất để tạo Excel trong tác vụ sau: `openpyxl`; chưa dùng để tạo file Excel cho Lab 1.

Tạo tài liệu bằng script Python giúp tái lập đầu ra. Không sửa file xuất thủ công nếu cần tái tạo nhiều lần; hãy sửa script nguồn rồi chạy lại.

## 9. Quy trình xác minh đầu ra

1. Đọc yêu cầu và tài liệu dự án, xác định nội dung/định dạng cần giao.
2. Xác nhận runtime và dependencies trước khi chạy.
3. Dùng `apply_patch` để tạo hoặc sửa script; tránh ghi đè file nguồn/dữ liệu không liên quan.
4. Chạy script bằng Python interpreter đã chọn.
5. Kiểm tra exit code và đọc log/JSON đầu ra.
6. Kiểm tra file sinh ra tồn tại và dung lượng lớn hơn 0.
7. Nếu lỗi, sửa nguyên nhân, chạy lại và ghi đúng giới hạn còn lại.

## 10. Các file Lab 1 đã tạo trong repo này

| File | Vai trò |
|---|---|
| `scripts\build_lab1_pdf.py` | Tạo PDF từ dữ liệu kết quả và nội dung báo cáo. |
| `scripts\build_lab1_docx.py` | Tạo Word DOCX với nội dung tương ứng. |
| `reports\lab1_environment.json` | Kết quả JSON từ lần chạy thực tế của Lab 1. |
| `reports\lab1\Lab1.pdf` | Bản PDF đã xuất. |
| `reports\lab1\Lab1.docx` | Bản Word đã xuất. |

Lệnh tái tạo các báo cáo Lab 1:

```powershell
Set-Location "D:\Ths\Khai pha du lieu\ADM_Local_Spark_Starter"
python scripts\build_lab1_pdf.py
python scripts\build_lab1_docx.py
```

Chọn Python đã cài `reportlab` và `python-docx` (hoặc dùng interpreter `.venv` đã cài các package đó). Hai lệnh tái tạo báo cáo từ JSON hiện có; muốn cập nhật số liệu thì chạy Lab 1 trước để tạo lại JSON.
