"""第 7、11 章：读取 Excel、Word、PDF 和 CSV 素材。"""

from sports_meet.readers import (
    read_all_results,
    read_csv,
    read_events,
    read_pdf_table,
    read_pdf_text,
    read_roster,
)


def test_read_roster_uses_named_sheet_and_keeps_row_numbers(data_dir):
    records = read_roster(data_dir / "报名表.xlsx")
    assert len(records) == 49
    assert records[0]["学号"] == "S-2026-001"
    assert records[0]["source"] == "报名表.xlsx 工作表 报名 第 2 行"
    # 末尾 5 行是异常数据，空的班级单元格读出来是 None。
    assert records[-3]["班级"] is None
    assert records[-1]["项目"] == "男子200米"
    assert records[-1]["source"] == "报名表.xlsx 工作表 报名 第 50 行"


def test_read_events_reads_only_project_table(data_dir):
    rows, rules = read_events(data_dir / "秩序册.docx")
    assert len(rows) == 6
    assert rows[0]["项目编号"] == "E101"
    assert rows[0]["校纪录"] == "11.40"
    assert rows[0]["source"] == "秩序册.docx 表 1 第 2 行"
    assert rules == {"比赛日期": "2026-04-18", "积分": {1: 5, 2: 3, 3: 1}}


def test_read_pdf_text_returns_records_from_both_pages(data_dir):
    records = read_pdf_text(data_dir / "成绩公告.pdf")
    assert len(records) == 14
    assert records[0] == {
        "学号": "S-2026-001",
        "项目": "男子100米",
        "成绩": "11.32",
        "source": "成绩公告.pdf 第 1 页 第 5 行",
    }
    assert records[-1]["项目"] == "女子立定跳远"
    assert records[-1]["source"] == "成绩公告.pdf 第 2 页 第 10 行"


def test_read_pdf_table_keeps_chinese_headers(data_dir):
    records = read_pdf_table(data_dir / "成绩表.pdf")
    assert len(records) == 6
    assert records[0]["运动员编号"] == "S-2026-003"
    assert records[0]["项目名称"] == "男子800米"
    assert records[0]["比赛成绩"] == "2:05.30"
    assert records[0]["source"] == "成绩表.pdf 第 1 页 表 1 第 2 行"


def test_read_csv_keeps_quoted_comma_and_line_numbers(data_dir):
    records = read_csv(data_dir / "终点记录.csv")
    assert len(records) == 29
    assert records[3]["备注"] == "起跑偏慢,已复核"
    assert records[3]["source"] == "终点记录.csv 第 5 行"
    assert records[-1]["学号"] == "S-2026-99"


def test_read_all_results_reports_missing_files_and_continues(tmp_path):
    (tmp_path / "终点记录.csv").write_text(
        "学号,项目,成绩\nS-2026-007,女子100米,13.10\n", encoding="utf-8-sig"
    )
    records, issues = read_all_results(tmp_path)
    assert len(records) == 1
    assert [issue.source for issue in issues] == ["成绩公告.pdf", "成绩表.pdf"]
    assert all(issue.category == "文件失败" for issue in issues)
