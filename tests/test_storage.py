"""第 7 章：用 JSON 保存和读取处理结果。"""

import pytest

from sports_meet.storage import load_snapshot, save_snapshot

ROWS = [{"学号": "S-2026-001", "成绩": 11.32, "破纪录": True}]
ISSUE_ROWS = [{
    "类别": "重复", "来源": "终点记录.csv 第 11 行", "原因": "与已有记录重复",
    "学号": "S-2026-001", "项目": "男子100米",
}]


def test_snapshot_round_trip(tmp_path):
    path = tmp_path / "snapshot.json"
    save_snapshot(path, ROWS, ISSUE_ROWS)
    rows, issue_rows = load_snapshot(path)
    assert rows == ROWS
    assert issue_rows == ISSUE_ROWS
    # 中文直接保存在文件里，不转成转义字符。
    assert "成绩明细" in path.read_text(encoding="utf-8")


def test_load_snapshot_rejects_broken_file(tmp_path):
    path = tmp_path / "snapshot.json"
    path.write_text("{不是 JSON", encoding="utf-8")
    with pytest.raises(ValueError, match="已损坏"):
        load_snapshot(path)

    path.write_text('{"成绩明细": []}', encoding="utf-8")
    with pytest.raises(ValueError, match="缺少必要的内容"):
        load_snapshot(path)
