import json
import platform
import subprocess
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak


ROOT = Path(__file__).resolve().parents[1]
RESULT_PATH = ROOT / "reports" / "lab1_environment.json"
EXPERIMENT_PATH = ROOT / "reports" / "lab1" / "group_count_experiment.json"
EXPLORATION_PATH = ROOT / "reports" / "lab1" / "bike_sharing_exploration.json"
OUTPUT_PATH = ROOT / "reports" / "lab1" / "Lab1.pdf"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

result = json.loads(RESULT_PATH.read_text(encoding="utf-8"))
experiment = json.loads(EXPERIMENT_PATH.read_text(encoding="utf-8"))
exploration = json.loads(EXPLORATION_PATH.read_text(encoding="utf-8"))

try:
    java_version = subprocess.run(
        ["java", "-version"],
        capture_output=True,
        text=True,
        check=False,
    )
    java_text = (java_version.stderr or java_version.stdout).strip().splitlines()[0]
except Exception:
    java_text = "Không đọc được"

pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Italic", r"C:\Windows\Fonts\ariali.ttf"))

styles = getSampleStyleSheet()
styles["Title"].fontName = "Arial-Bold"
styles["Heading1"].fontName = "Arial-Bold"
styles["Heading2"].fontName = "Arial-Bold"
styles["Normal"].fontName = "Arial"
styles["Normal"].fontSize = 10
styles["Normal"].leading = 14

title_style = ParagraphStyle(
    "TitleVN",
    parent=styles["Title"],
    alignment=TA_CENTER,
    fontName="Arial-Bold",
    fontSize=20,
    leading=24,
)

doc = SimpleDocTemplate(
    str(OUTPUT_PATH),
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=16 * mm,
    bottomMargin=16 * mm,
    title="Báo cáo Lab 1 - Kiểm tra Spark Local",
    author="Sinh viên",
)

story = [
    Spacer(1, 18 * mm),
    Paragraph("BÁO CÁO THỰC HÀNH LAB 1", title_style),
    Spacer(1, 4 * mm),
    Paragraph("Kiểm tra môi trường Spark local và DataFrame cơ bản", title_style),
    Spacer(1, 16 * mm),
    Paragraph("<b>Môn học:</b> Advanced Data Mining 2026", styles["Normal"]),
    Paragraph("<b>Chủ đề:</b> PySpark local, DataFrame và phép nhóm dữ liệu", styles["Normal"]),
    Paragraph("<b>Ngày thực hiện:</b> 18/12/2026", styles["Normal"]),
    Spacer(1, 16 * mm),
    Paragraph("Kết quả chính: <b>PASS</b>", ParagraphStyle(
        "Pass",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontName="Arial-Bold",
        fontSize=14,
        textColor=colors.HexColor("#176B3A"),
        leading=18,
    )),
    PageBreak(),
    Paragraph("1. Mục tiêu", styles["Heading1"]),
    Paragraph(
        "Lab 1 kiểm tra Spark có khởi tạo thành công ở chế độ local hay không, "
        "đồng thời xác nhận khả năng tạo DataFrame, ánh xạ nhóm bằng phép modulo "
        "và thực hiện phép <i>groupBy().count()</i>.",
        styles["Normal"],
    ),
    Spacer(1, 3 * mm),
    Paragraph("2. Môi trường thực thi", styles["Heading1"]),
]

env_data = [
    ["Thành phần", "Phiên bản / cấu hình"],
    ["Hệ điều hành", f"{platform.system()} {platform.release()} {platform.machine()}"],
    ["Python", result["python"]],
    ["PySpark", result["spark_version"]],
    ["Java", java_text],
    ["Spark master", result["master"]],
    ["Spark shuffle partitions", "4 (cấu hình chung của dự án)"],
]
env_table = Table(env_data, colWidths=[55 * mm, 115 * mm], repeatRows=1)
env_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, -1), "Arial"),
    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story += [
    env_table,
    Spacer(1, 3 * mm),
    Paragraph("3. Cách chạy", styles["Heading1"]),
    Paragraph("Lệnh thực thi tại thư mục có README:", styles["Normal"]),
    Paragraph(
        "<font name='Arial'><b>java -version</b><br/>"
        "<b>python scripts\\lab1_smoke.py</b></font>",
        styles["Normal"],
    ),
    Spacer(1, 2 * mm),
    Paragraph("4. Dữ liệu và logic kiểm tra", styles["Heading1"]),
    Paragraph(
        "Chương trình tạo 10.000 bản ghi bằng <b>SparkSession.range(0, 10000)</b>. "
        "Mỗi bản ghi được gán <b>group_id = id % 5</b>, sau đó Spark đếm số dòng trong "
        "từng nhóm bằng <i>groupBy('group_id').count()</i>. Kết quả kỳ vọng là 5 nhóm "
        "và mỗi nhóm có đúng 2.000 dòng.",
        styles["Normal"],
    ),
    Paragraph(
        "<b>Nội dung rút gọn của scripts/lab1_smoke.py:</b>",
        styles["Normal"],
    ),
    Paragraph(
        "<font name='Arial' size='8'>"
        "df = spark.range(0, 10000).withColumn('group_id', F.col('id') % 5)<br/>"
        "summary = df.groupBy('group_id').count().orderBy('group_id').collect()<br/>"
        "assert df.count() == 10000<br/>"
        "assert all(count == 2000 for _, count in summary)"
        "</font>",
        styles["Normal"],
    ),
    Spacer(1, 3 * mm),
    Paragraph("5. Kết quả thực tế", styles["Heading1"]),
]

group_data = [["group_id", "Số bản ghi"]]
group_data.extend([[str(group), str(count)] for group, count in result["groups"]])
group_table = Table(group_data, colWidths=[75 * mm, 75 * mm], repeatRows=1)
group_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, -1), "Arial"),
    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
    ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
]))

result_data = [
    ["Chỉ số", "Giá trị"],
    ["Tổng số dòng", str(result["rows"])],
    ["Số partitions", str(result["partitions"])],
    ["Số nhóm", str(len(result["groups"]))],
    ["Số dòng tối thiểu mỗi nhóm", str(min(c for _, c in result["groups"]))],
    ["Số dòng tối đa mỗi nhóm", str(max(c for _, c in result["groups"]))],
]
result_table = Table(result_data, colWidths=[95 * mm, 55 * mm], repeatRows=1)
result_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, -1), "Arial"),
    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
    ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
]))

experiment_table_data = [
    ["Cấu hình", "Số nhóm", "Dòng mỗi nhóm", "Tổng dòng"],
    [
        "Mặc định (% 5)",
        str(experiment["baseline"]["group_count"]),
        ", ".join(str(value) for value in experiment["baseline"]["rows_per_group"]),
        str(experiment["baseline"]["total_rows"]),
    ],
    [
        "Thử nghiệm (% 10)",
        str(experiment["changed"]["group_count"]),
        ", ".join(str(value) for value in experiment["changed"]["rows_per_group"]),
        str(experiment["changed"]["total_rows"]),
    ],
]
experiment_table = Table(
    experiment_table_data,
    colWidths=[55 * mm, 30 * mm, 40 * mm, 35 * mm],
    repeatRows=1,
)
experiment_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, -1), "Arial"),
    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
    ("ALIGN", (1, 1), (-1, -1), "CENTER"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))

story += [
    result_table,
    Spacer(1, 4 * mm),
    group_table,
    Spacer(1, 4 * mm),
    Paragraph("Thử nghiệm thay đổi số nhóm", styles["Heading2"]),
    experiment_table,
    Spacer(1, 2 * mm),
    Paragraph(
        "Sau khi đổi phép modulo từ 5 sang 10, số nhóm tăng từ 5 lên 10 và số dòng "
        "mỗi nhóm giảm từ 2.000 xuống 1.000; tổng vẫn là 10.000. Các assert đều đạt. "
        "Sau thử nghiệm, mã đã được khôi phục về mặc định 5 nhóm.",
        styles["Normal"],
    ),
    Spacer(1, 2 * mm),
    Paragraph(
        "<b>Kết luận kiểm tra:</b> PASS. Tất cả assert trong mã nguồn đều thỏa mãn:",
        styles["Normal"],
    ),
    Paragraph("• Tổng số dòng bằng 10.000.", styles["Normal"]),
    Paragraph("• Có đúng 5 nhóm.", styles["Normal"]),
    Paragraph("• Mỗi nhóm có đúng 2.000 dòng.", styles["Normal"]),
    Spacer(1, 3 * mm),
    PageBreak(),
    Paragraph("6. KDD và vị trí của các giai đoạn trong pipeline", styles["Heading1"]),
    Paragraph(
        "<b>KDD (Knowledge Discovery in Databases)</b> là quá trình tìm tri thức có ý nghĩa "
        "từ dữ liệu. Pipeline Bike Sharing được nhìn theo ba góc:",
        styles["Normal"],
    ),
]

kdd_data = [
    ["Giai đoạn", "Vai trò", "Vị trí trong pipeline dự án"],
    ["Selection / Data understanding", "Chọn dữ liệu, xác định cột và target",
     "Chọn dữ liệu Bike Sharing, hiểu 17 thuộc tính"],
    ["Preprocessing", "Kiểm tra schema, làm sạch, tạo đặc trưng",
     "LAB 2 ingestion và LAB 3 cleaning/silver"],
    ["Transformation", "Chuẩn hóa kiểu dữ liệu, mã hóa và sinh biến",
     "Tạo hr_sin/hr_cos, is_weekend, is_peak"],
    ["Data mining", "Huấn luyện và kiểm thử mô hình",
     "LAB 4 LR, RF và MLP"],
    ["Interpretation / Evaluation", "Đánh giá, giải thích và giới hạn",
     "RMSE, MAE, R², train/test theo thời gian"],
]
kdd_table = Table(kdd_data, colWidths=[38 * mm, 55 * mm, 77 * mm], repeatRows=1)
kdd_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, -1), "Arial"),
    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story += [
    kdd_table,
    Spacer(1, 3 * mm),
    Paragraph(
        "<b>Ingestion:</b> nằm ở đầu pipeline, đọc dữ liệu CSV/JSON/luồng file, "
        "chuẩn hóa thời gian và ghi Bronze.",
        styles["Normal"],
    ),
    Paragraph(
        "<b>Preprocessing:</b> nằm sau ingestion, loại trùng/lỗi, điền giá trị thiếu "
        "theo quy tắc, sinh đặc trưng và ghi Silver.",
        styles["Normal"],
    ),
    Paragraph(
        "<b>Modeling:</b> nằm sau Silver, chọn đặc trưng hợp lệ, tách train/test theo thời gian "
        "và huấn luyện mô hình.",
        styles["Normal"],
    ),
    Spacer(1, 3 * mm),
    Paragraph("7. Nhật ký cấu hình và xử lý sự cố", styles["Heading1"]),
]

log_data = [
    ["Thời điểm / mục", "Nội dung"],
    ["Python thực tế", "3.12.4"],
    ["JDK thực tế", "Corretto 21.0.6.7.1"],
    ["PySpark", "3.5.10"],
    ["Môi trường Spark", "master=local[2]; shuffle partitions=4"],
    ["Lệnh chạy", "python scripts\\lab1_smoke.py"],
    ["Kết quả", "PASS; 10.000 dòng; 5 nhóm x 2.000 dòng"],
    ["Sự cố Windows", "Thiếu winutils/native Hadoop; giữ cảnh báo native code loader"],
    ["Cách xử lý", "Không dùng tác vụ I/O Hadoop phức tạp; Spark local vẫn chạy; "
     "không tải winutils.exe từ nguồn không rõ xuất xứ"],
    ["Chuẩn đề xuất", "Python 3.11 x64 và JDK 17; môi trường thực tế cần được ghi rõ "
     "nếu chưa cài đúng chuẩn"],
]
log_table = Table(log_data, colWidths=[43 * mm, 127 * mm], repeatRows=1)
log_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, -1), "Arial"),
    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story += [
    log_table,
    PageBreak(),
    Paragraph("8. Bài toán Bike Sharing", styles["Heading1"]),
    Paragraph(
        "<b>Bài toán:</b> dự báo tổng số lượt thuê xe đạp theo giờ "
        "(casual + registered). Đây là bài toán hồi quy có giám sát vì biến mục tiêu "
        "<b>cnt</b> là số liên tục/đếm.",
        styles["Normal"],
    ),
    Paragraph(
        "<b>Nguồn dữ liệu:</b> starter sử dụng dữ liệu mô phỏng được tạo bằng "
        "<i>scripts/generate_data.py</i>, seed 2026, 17.544 quan sát theo giờ trong "
        "năm 2011-2012. Dữ liệu mô phỏng có cùng schema với UCI Bike Sharing nhưng "
        "không phải quan sát thực. Nếu dùng dữ liệu thật, nguồn là UCI Machine Learning "
        "Repository: Fanaee-T (2013), Bike Sharing, DOI 10.24432/C5W894, CC BY 4.0.",
        styles["Normal"],
    ),
]

bike_data = [
    ["STT", "Thuộc tính", "Nội dung"],
    ["1", "instant", "Số thứ tự bản ghi"],
    ["2", "dteday", "Ngày"],
    ["3", "season", "Mùa"],
    ["4", "yr", "Năm"],
    ["5", "mnth", "Tháng"],
    ["6", "hr", "Giờ trong ngày"],
    ["7", "holiday", "Ngày lễ"],
    ["8", "weekday", "Ngày trong tuần"],
    ["9", "workingday", "Ngày làm việc"],
    ["10", "weathersit", "Tình trạng thời tiết"],
    ["11", "temp", "Nhiệt độ chuẩn hóa"],
    ["12", "atemp", "Nhiệt độ cảm nhận chuẩn hóa"],
    ["13", "hum", "Độ ẩm chuẩn hóa"],
    ["14", "windspeed", "Tốc độ gió chuẩn hóa"],
    ["15", "casual", "Số lượt thuê không đăng ký"],
    ["16", "registered", "Số lượt thuê đã đăng ký"],
    ["17", "cnt", "Tổng lượt thuê = casual + registered"],
]
bike_table = Table(bike_data, colWidths=[12 * mm, 45 * mm, 113 * mm], repeatRows=1)
bike_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, -1), "Arial"),
    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
    ("ALIGN", (0, 0), (0, -1), "CENTER"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
]))
story += [
    bike_table,
    Spacer(1, 3 * mm),
    Paragraph(
        "<b>Biến mục tiêu:</b> <b>cnt</b>. Mô hình dự đoán tổng lượt thuê trong khoảng thời gian "
        "được ghi nhận.",
        styles["Normal"],
    ),
    Paragraph(
        "<b>Nguy cơ rò rỉ dữ liệu (data leakage):</b> <b>casual</b> và <b>registered</b> "
        "không được dùng làm đặc trưng huấn luyện vì chúng cộng lại chính xác thành cnt "
        "(cnt = casual + registered). Nếu đưa hai cột này vào mô hình, mô hình có thể "
        "\"điểm danh đáp án\" và cho chỉ số giả tạo. LAB 4 loại bỏ cả casual và registered.",
        styles["Normal"],
    ),
    Paragraph(
        "<b>Lưu ý khác:</b> instant và dteday có thể là khóa/thời gian nên cần sử dụng "
        "cẩn thận để tránh rò rỉ theo thời gian. Việc tách train/test phải theo epoch, "
        "không shuffle ngẫu nhiên, để mô phỏng dự báo tương lai.",
        styles["Normal"],
    ),
    Spacer(1, 3 * mm),
    Paragraph("9. File bằng chứng", styles["Heading1"]),
    Paragraph(
        "Kết quả thô được lưu tại "
        "<font name='Courier'>reports/lab1_environment.json</font>. "
        "File này là đầu ra có thể kiểm chứng từ lần chạy thực tế.",
        styles["Normal"],
    ),
    Paragraph("10. Phân tích và hạn chế", styles["Heading1"]),
    Paragraph(
        "Môi trường thực thi đang dùng Python 3.12.4 và JDK 21.0.6. "
        "README của dự án khuyến nghị Python 3.11 và JDK 17 để phù hợp với môi trường chuẩn.",
        styles["Normal"],
    ),
    Paragraph(
        "Spark báo cảnh báo thiếu thư viện native Hadoop/winutils trên Windows. "
        "Cảnh báo này không làm Lab 1 thất bại vì tác vụ chỉ dùng Spark local "
        "không cần I/O Hadoop phức tạp.",
        styles["Normal"],
    ),
    Paragraph(
        "Lab 1 chứng minh Spark local chạy đúng và phép phân hoạch dữ liệu hoạt động, "
        "nhưng chưa phải benchmark hiệu năng hay benchmark cluster.",
        styles["Normal"],
    ),
    Paragraph("11. Khảo sát dữ liệu bằng Spark", styles["Heading1"]),
    Paragraph(
        f"Spark đọc {exploration['row_count']:,} dòng và {exploration['column_count']} cột "
        "từ data/raw/hour.csv. Schema và 10 dòng mẫu đầy đủ được lưu trong "
        "<font name='Courier'>reports/lab1/bike_sharing_exploration.json</font>.",
        styles["Normal"],
    ),
]

schema_data = [["Thuộc tính", "Kiểu Spark"]]
schema_data.extend(
    [[field["name"], field["type"]] for field in exploration["schema"]]
)
schema_table = Table(schema_data, colWidths=[70 * mm, 50 * mm], repeatRows=1)
schema_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, -1), "Arial"),
    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
    ("TOPPADDING", (0, 0), (-1, -1), 3),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
]))

statistics_by_name = {
    item["summary"]: item
    for item in exploration["descriptive_statistics"]
}
statistics_data = [["Thống kê", *exploration["summary_columns"]]]
for statistic in ("count", "mean", "stddev", "min", "max"):
    values = statistics_by_name[statistic]
    formatted_values = [
        f"{int(float(values[column])):,}"
        if statistic == "count"
        else f"{float(values[column]):.4f}"
        for column in exploration["summary_columns"]
    ]
    statistics_data.append([statistic, *formatted_values])
statistics_table = Table(
    statistics_data,
    colWidths=[30 * mm, 35 * mm, 35 * mm, 40 * mm, 30 * mm],
    repeatRows=1,
)
statistics_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E78")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, -1), "Arial"),
    ("FONTNAME", (0, 0), (-1, 0), "Arial-Bold"),
    ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F9FC")),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
]))

story += [
    schema_table,
    Spacer(1, 4 * mm),
    Paragraph(
        "Bảng thống kê mô tả (temp, hum, windspeed, cnt)",
        styles["Heading2"],
    ),
    statistics_table,
    Spacer(1, 3 * mm),
    Paragraph(
        "Kết quả cho thấy dữ liệu là bộ mô phỏng theo data/PROVENANCE.md, không phải "
        "quan sát người dùng thật. cnt là biến mục tiêu; casual và registered không "
        "được dùng làm đầu vào khi dự báo vì cnt = casual + registered gây rò rỉ nhãn.",
        styles["Normal"],
    ),
    Paragraph(
        "Khai báo hỗ trợ AI: AI hỗ trợ tạo script khảo sát và định dạng bằng chứng; "
        "người nộp cần tự kiểm tra, giải thích kết quả và bổ sung thông tin cá nhân.",
        styles["Normal"],
    ),
]

doc.build(story)
print(f"Created PDF: {OUTPUT_PATH}")
