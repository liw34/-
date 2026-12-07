"""测试共用设置：让测试能导入 sports_meet 包，并提供课堂素材夹具。"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sports_meet.parsers import parse_notice  # noqa: E402
from sports_meet.readers import read_all_results, read_events, read_roster  # noqa: E402
from sports_meet.services import (  # noqa: E402
    apply_corrections,
    build_events,
    build_roster,
    import_results,
    rank_all,
)

DATA_DIR = ROOT / "data"


@pytest.fixture
def data_dir():
    """课堂素材目录。"""
    return DATA_DIR


@pytest.fixture
def context():
    """读取课堂素材，返回 (events, rules, athletes, results, issues)。

    issues 是报名、读取和成绩校验阶段的异常，不含更正通知的异常。
    每个测试都重新读取素材，测试之间互不影响。
    """
    event_rows, rules = read_events(DATA_DIR / "秩序册.docx")
    events = build_events(event_rows)
    athletes, issues = build_roster(read_roster(DATA_DIR / "报名表.xlsx"), events)
    records, read_issues = read_all_results(DATA_DIR)
    results, result_issues = import_results(records, athletes, events)
    return events, rules, athletes, results, issues + read_issues + result_issues


@pytest.fixture
def ranked_rows(context):
    """应用更正通知并排名后的明细行。"""
    events, rules, athletes, results, _issues = context
    notice = (DATA_DIR / "更正通知.txt").read_text(encoding="utf-8")
    apply_corrections(results, parse_notice(notice), events)
    return rank_all(results, athletes, events, rules["积分"])
