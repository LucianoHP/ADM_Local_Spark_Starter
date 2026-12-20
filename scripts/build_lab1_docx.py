import json
import platform
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
RESULT_PATH = ROOT / "reports" / "lab1_environment.json"
EXPERIMENT_PATH = ROOT / "reports" / "lab1" / "group_count_experiment.json"
EXPLORATION_PATH = ROOT / "reports" / "lab1" / "bike_sharing_exploration.json"
OUTPUT_PATH = ROOT / "reports" / "lab1" / "Lab1.docx"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

result = json.loads(RESULT_PATH.read_text(encoding="utf-8"))
experiment = json.loads(EXPERIMENT_PATH.read_text(encoding="utf-8"))
exploration = json.loads(EXPLORATION_PATH.read_text(encoding="utf-8"))

java_result = subprocess.run(
    ["java", "-version"],
    capture_output=True,
    text=True,
    check=False,
)
java_text = (java_result.stderr or java_result.stdout).strip().splitlines()[0]

document = Document()
section = document.sections[0]
section.top_margin = Cm(1.8)
section.bottom_margin = Cm(1.8)
section.left_margin = Cm(2)
section.right_margin = Cm(2)

styles = document.styles
styles["Normal"].font.name = "Arial"
styles["Normal"].font.size = Pt(10)
styles["Heading 1"].font.name = "Arial"
styles["Heading 1"].font.size = Pt(15)
styles["Heading 1"].font.bold = True
styles["Heading 1"].font.color.rgb = RGBColor(31, 78, 121)
styles["Heading 2"].font.name = "Arial"
styles["Heading 2"].font.size = Pt(12)
styles["Heading 2"].font.bold = True

for label in ("Title", "Subtitle"):
    styles[label].font.name = "Arial"

title = document.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.add_run("BÁO CÁO THỰC HÀNH LAB 1").bold = True
title.runs[0].font.size = Pt(18)
title.runs[0].font.color.rgb = RGBColor(31, 78, 121)

subtitle = document.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run("Kiểm tra môi trường Spark local và DataFrame cơ bản")
run.bold = True
run.font.size = Pt(14)

document.add_paragraph()
document.add_paragraph("Môn học: Advanced Data Mining 2026")
document.add_paragraph("Chủ đề: PySpark local, DataFrame và phép nhóm dữ liệu")
document.add_paragraph("Ngày thực hiện: 18/12/2026")
document.add_paragraph()

status = document.add_paragraph()
status.alignment = WD_ALIGN_PARAGRAPH.CENTER
status_run = status.add_run("KẾT QUẢ CHÍNH: PASS")
status_run.bold = True
status_run.font.size = Pt(14)
status_run.font.color.rgb = RGBColor(23, 107, 58)

document.add_heading("1. Mục tiêu", level=1)
document.add_paragraph(
    "Lab 1 kiểm tra Spark có khởi tạo thành công ở chế độ local hay không, "
    "đồng thời xác nhận khả năng tạo DataFrame, ánh xạ nhóm bằng phép modulo "
    "và thực hiện phép groupBy().count()."
)

document.add_heading("2. Môi trường thực thi", level=1)
env_rows = [
    ("Hệ điều hành", f"{platform.system()} {platform.release()} {platform.machine()}"),
    ("Python", result["python"]),
    ("PySpark", result["spark_version"]),
    ("Java", java_text),
    ("Spark master", result["master"]),
    ("Spark shuffle partitions", "4 (cấu hình chung của dự án)"),
]

env_table = document.add_table(rows=1, cols=2)
env_table.style = "Table Grid"
env_table.alignment = WD_TABLE_ALIGNMENT.CENTER
header = env_table.rows[0].cells
header[0].text = "Thành phần"
header[1].text = "Phiên bản / cấu hình"

for name, value in env_rows:
    cells = env_table.add_row().cells
    cells[0].text = name
    cells[1].text = value

for row in env_table.rows:
    for cell in row.cells:
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.name = "Arial"
                run.font.size = Pt(9)

document.add_heading("3. Cách chạy", level=1)
document.add_paragraph("Lệnh thực thi tại thư mục có README:")
code = document.add_paragraph()
code.add_run("java -version\npython scripts\\lab1_smoke.py").bold = True

document.add_heading("4. Dữ liệu và logic kiểm tra", level=1)
document.add_paragraph(
    "Chương trình tạo 10.000 bản ghi bằng SparkSession.range(0, 10000). "
    "Mỗi bản ghi được gán group_id = id % 5, sau đó Spark đếm số dòng trong "
    "từng nhóm bằng groupBy('group_id').count(). Kết quả kỳ vọng là 5 nhóm "
    "và mỗi nhóm có đúng 2.000 dòng."
)
code = document.add_paragraph()
code.add_run(
    "df = spark.range(0, 10000).withColumn('group_id', F.col('id') % 5)\n"
    "summary = df.groupBy('group_id').count().orderBy('group_id').collect()\n"
    "assert df.count() == 10000\n"
    "assert all(count == 2000 for _, count in summary)"
)

document.add_heading("5. Kết quả thực tế", level=1)
result_table = document.add_table(rows=1, cols=2)
result_table.style = "Table Grid"
result_table.alignment = WD_TABLE_ALIGNMENT.CENTER
result_table.rows[0].cells[0].text = "Chỉ số"
result_table.rows[0].cells[1].text = "Giá trị"

result_rows = [
    ("Tổng số dòng", str(result["rows"])),
    ("Số partitions", str(result["partitions"])),
    ("Số nhóm", str(len(result["groups"]))),
    ("Số dòng tối thiểu mỗi nhóm", str(min(c for _, c in result["groups"]))),
    ("Số dòng tối đa mỗi nhóm", str(max(c for _, c in result["groups"]))),
]
for name, value in result_rows:
    cells = result_table.add_row().cells
    cells[0].text = name
    cells[1].text = value

document.add_paragraph()
group_table = document.add_table(rows=1, cols=2)
group_table.style = "Table Grid"
group_table.alignment = WD_TABLE_ALIGNMENT.CENTER
group_table.rows[0].cells[0].text = "group_id"
group_table.rows[0].cells[1].text = "Số bản ghi"
for group, count in result["groups"]:
    cells = group_table.add_row().cells
    cells[0].text = str(group)
    cells[1].text = str(count)

document.add_heading("Thử nghiệm thay đổi số nhóm", level=2)
experiment_table = document.add_table(rows=1, cols=4)
experiment_table.style = "Table Grid"
experiment_table.alignment = WD_TABLE_ALIGNMENT.CENTER
for index, value in enumerate(("Cấu hình", "Số nhóm", "Dòng mỗi nhóm", "Tổng dòng")):
    experiment_table.rows[0].cells[index].text = value
experiment_rows = [
    (
        "Mặc định (% 5)",
        experiment["baseline"]["group_count"],
        ", ".join(str(value) for value in experiment["baseline"]["rows_per_group"]),
        experiment["baseline"]["total_rows"],
    ),
    (
        "Thử nghiệm (% 10)",
        experiment["changed"]["group_count"],
        ", ".join(str(value) for value in experiment["changed"]["rows_per_group"]),
        experiment["changed"]["total_rows"],
    ),
]
for row_values in experiment_rows:
    cells = experiment_table.add_row().cells
    for index, value in enumerate(row_values):
        cells[index].text = str(value)
document.add_paragraph(
    "Đổi modulo từ 5 sang 10 làm số nhóm tăng từ 5 lên 10 và số dòng mỗi nhóm "
    "giảm từ 2.000 xuống 1.000; tổng vẫn là 10.000. Các assert đều đạt. Sau thử "
    "nghiệm, mã đã được khôi phục về mặc định 5 nhóm."
)

document.add_paragraph(
    "Kết luận kiểm tra: PASS. Tổng số dòng bằng 10.000, có đúng 5 nhóm "
    "và mỗi nhóm có đúng 2.000 dòng."
)

document.add_heading("6. KDD và vị trí của các giai đoạn trong pipeline", level=1)
document.add_paragraph(
    "KDD (Knowledge Discovery in Databases) là quá trình tìm tri thức có ý nghĩa "
    "từ dữ liệu. Với bài toán Bike Sharing, các giai đoạn được ánh xạ như sau:"
)

kdd_table = document.add_table(rows=1, cols=3)
kdd_table.style = "Table Grid"
kdd_table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, value in enumerate(("Giai đoạn", "Vai trò", "Vị trí trong pipeline dự án")):
    kdd_table.rows[0].cells[i].text = value

kdd_rows = [
    ("Selection / Data understanding", "Chọn dữ liệu và xác định target",
     "Chọn dữ liệu Bike Sharing, hiểu 17 thuộc tính"),
    ("Preprocessing", "Kiểm tra schema, làm sạch, tạo đặc trưng",
     "LAB 2 ingestion và LAB 3 cleaning/silver"),
    ("Transformation", "Chuẩn hóa kiểu dữ liệu và sinh biến",
     "hr_sin, hr_cos, is_weekend, is_peak"),
    ("Data mining", "Huấn luyện và kiểm thử mô hình",
     "LAB 4 LR, RF và MLP"),
    ("Interpretation / Evaluation", "Đánh giá và giới hạn",
     "RMSE, MAE, R², train/test theo thời gian"),
]
for row_values in kdd_rows:
    cells = kdd_table.add_row().cells
    for i, value in enumerate(row_values):
        cells[i].text = value

document.add_paragraph(
    "Ingestion nằm ở đầu pipeline: đọc CSV/JSON/luồng file, chuẩn hóa thời gian "
    "và ghi dữ liệu Bronze."
)
document.add_paragraph(
    "Preprocessing nằm sau ingestion: loại trùng/lỗi, điền giá trị thiếu theo quy tắc, "
    "sinh đặc trưng và ghi dữ liệu Silver."
)
document.add_paragraph(
    "Modeling nằm sau Silver: chọn đặc trưng hợp lệ, tách train/test theo thời gian "
    "rồi huấn luyện mô hình."
)

document.add_heading("7. Nhật ký cấu hình và xử lý sự cố", level=1)
log_table = document.add_table(rows=1, cols=2)
log_table.style = "Table Grid"
log_table.alignment = WD_TABLE_ALIGNMENT.CENTER
log_table.rows[0].cells[0].text = "Thời điểm / mục"
log_table.rows[0].cells[1].text = "Nội dung"

log_rows = [
    ("Python thực tế", "3.12.4"),
    ("JDK thực tế", "Corretto 21.0.6.7.1"),
    ("PySpark", "3.5.10"),
    ("Môi trường Spark", "master=local[2]; shuffle partitions=4"),
    ("Lệnh chạy", "python scripts\\lab1_smoke.py"),
    ("Kết quả", "PASS; 10.000 dòng; 5 nhóm x 2.000 dòng"),
    ("Sự cố Windows", "Thiếu winutils/native Hadoop; giữ cảnh báo native code loader"),
    ("Cách xử lý", "Không tải winutils.exe từ nguồn không rõ. Spark local vẫn chạy "
     "vì Lab 1 không cần I/O Hadoop phức tạp."),
    ("Chuẩn đề xuất", "Python 3.11 x64 và JDK 17; ghi rõ nếu môi trường thực tế "
     "chưa khớp chuẩn."),
]
for name, value in log_rows:
    cells = log_table.add_row().cells
    cells[0].text = name
    cells[1].text = value

document.add_heading("8. Bài toán Bike Sharing", level=1)
document.add_paragraph(
    "Bài toán là dự báo tổng số lượt thuê xe đạp theo giờ (casual + registered). "
    "Đây là bài toán hồi quy có giám sát vì biến mục tiêu cnt là số đếm."
)
document.add_paragraph(
    "Nguồn dữ liệu: starter sử dụng dữ liệu mô phỏng do scripts/generate_data.py tạo "
    "với seed 2026, 17.544 quan sát theo giờ trong 2011-2012. Đây không phải dữ liệu "
    "quan sát thực. Nếu dùng dữ liệu thật: UCI Machine Learning Repository, "
    "Fanaee-T (2013), Bike Sharing, DOI 10.24432/C5W894, CC BY 4.0."
)

bike_table = document.add_table(rows=1, cols=3)
bike_table.style = "Table Grid"
bike_table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, value in enumerate(("STT", "Thuộc tính", "Nội dung")):
    bike_table.rows[0].cells[i].text = value

bike_rows = [
    ("1", "instant", "Số thứ tự bản ghi"),
    ("2", "dteday", "Ngày"),
    ("3", "season", "Mùa"),
    ("4", "yr", "Năm"),
    ("5", "mnth", "Tháng"),
    ("6", "hr", "Giờ trong ngày"),
    ("7", "holiday", "Ngày lễ"),
    ("8", "weekday", "Ngày trong tuần"),
    ("9", "workingday", "Ngày làm việc"),
    ("10", "weathersit", "Tình trạng thời tiết"),
    ("11", "temp", "Nhiệt độ chuẩn hóa"),
    ("12", "atemp", "Nhiệt độ cảm nhận chuẩn hóa"),
    ("13", "hum", "Độ ẩm chuẩn hóa"),
    ("14", "windspeed", "Tốc độ gió chuẩn hóa"),
    ("15", "casual", "Số lượt thuê không đăng ký"),
    ("16", "registered", "Số lượt thuê đã đăng ký"),
    ("17", "cnt", "Tổng lượt thuê = casual + registered"),
]
for row_values in bike_rows:
    cells = bike_table.add_row().cells
    for i, value in enumerate(row_values):
        cells[i].text = value

document.add_paragraph(
    "Biến mục tiêu: cnt. Mô hình dự đoán tổng lượt thuê trong từng khoảng thời gian."
)
document.add_paragraph(
    "Nguy cơ rò rỉ dữ liệu (data leakage): casual và registered không được dùng "
    "làm đặc trưng huấn luyện vì chúng cộng lại chính xác thành cnt "
    "(cnt = casual + registered). Mô hình đưa hai cột này vào có thể cho chỉ số "
    "giả tạo. LAB 4 loại bỏ cả casual và registered."
)
document.add_paragraph(
    "instant và dteday là khóa/thời gian nên cần sử dụng cẩn thận. Việc tách "
    "train/test phải theo epoch, không shuffle ngẫu nhiên, để mô phỏng dự báo tương lai."
)

document.add_heading("9. File bằng chứng", level=1)
document.add_paragraph(
    "Kết quả thô được lưu tại reports/lab1_environment.json. "
    "Tệp JSON là đầu ra có thể kiểm chứng từ lần chạy thực tế."
)

document.add_heading("10. Phân tích và hạn chế", level=1)
document.add_paragraph(
    "Môi trường thực thi hiện dùng Python 3.12.4 và JDK 21.0.6. README của dự án "
    "khuyến nghị Python 3.11 và JDK 17."
)
document.add_paragraph(
    "Spark báo cảnh báo thiếu thư viện native Hadoop/winutils trên Windows. "
    "Cảnh báo này không làm Lab 1 thất bại vì tác vụ chỉ dùng Spark local."
)
document.add_paragraph(
    "Lab 1 chứng minh Spark local chạy đúng và phép phân hoạch dữ liệu hoạt động, "
    "nhưng chưa phải benchmark hiệu năng hoặc benchmark cluster."
)

document.add_heading("11. Khảo sát dữ liệu bằng Spark", level=1)
document.add_paragraph(
    f"Spark đọc {exploration['row_count']:,} dòng và {exploration['column_count']} cột "
    "từ data/raw/hour.csv. Schema và 10 dòng mẫu đầy đủ được lưu trong "
    "reports/lab1/bike_sharing_exploration.json."
)
schema_table = document.add_table(rows=1, cols=2)
schema_table.style = "Table Grid"
schema_table.alignment = WD_TABLE_ALIGNMENT.CENTER
schema_table.rows[0].cells[0].text = "Thuộc tính"
schema_table.rows[0].cells[1].text = "Kiểu Spark"
for field in exploration["schema"]:
    cells = schema_table.add_row().cells
    cells[0].text = field["name"]
    cells[1].text = field["type"]

document.add_heading("Thống kê mô tả", level=2)
statistics_by_name = {
    item["summary"]: item
    for item in exploration["descriptive_statistics"]
}
statistics_table = document.add_table(rows=1, cols=5)
statistics_table.style = "Table Grid"
statistics_table.alignment = WD_TABLE_ALIGNMENT.CENTER
for index, value in enumerate(("Thống kê", *exploration["summary_columns"])):
    statistics_table.rows[0].cells[index].text = value
for statistic in ("count", "mean", "stddev", "min", "max"):
    cells = statistics_table.add_row().cells
    cells[0].text = statistic
    for index, column in enumerate(exploration["summary_columns"], start=1):
        value = statistics_by_name[statistic][column]
        cells[index].text = (
            f"{int(float(value)):,}"
            if statistic == "count"
            else f"{float(value):.4f}"
        )

document.add_paragraph(
    "Dữ liệu là bộ mô phỏng theo data/PROVENANCE.md, không phải quan sát người dùng "
    "thật. cnt là biến mục tiêu; casual và registered không được dùng làm đầu vào "
    "khi dự báo vì cnt = casual + registered gây rò rỉ nhãn."
)
document.add_paragraph(
    "Khai báo hỗ trợ AI: AI hỗ trợ tạo script khảo sát và định dạng bằng chứng; "
    "người nộp cần tự kiểm tra, giải thích kết quả và bổ sung thông tin cá nhân."
)

document.save(str(OUTPUT_PATH))
print(f"Created DOCX: {OUTPUT_PATH}")
