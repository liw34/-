"""比赛项目、运动员、成绩和异常的业务对象。

学生任务：补全本文件中标注 TODO 的函数，其余代码已提供。
"""
from sys import excepthook

from conda.testing.helpers import record


class Event:
    """比赛项目基类。子类决定成绩的排序方向和优劣判断。"""

    category = "通用"  # 类属性，由子类覆盖

    def __init__(self, event_id, name, gender, unit, record=None):
        self.event_id = event_id
        self.name = name
        self.gender = gender
        self.unit = unit
        self.__record = None
        self.set_record(record)

    def get_record(self):
        """返回校纪录，未设置时为 None。"""
        return self.__record

    def set_record(self, value):
        """设置校纪录。空值保存为 None；不是正数时抛出 ValueError。

        提示：先把 value 转成字符串并去掉首尾空白，为空时保存 None。
        否则用 float() 转换，转换失败或结果不大于 0 时抛出 ValueError。
        """
        # TODO 1
        if value is None or str(value).strip() == "":
            self.__record = None
            return
        try:
            num = float(value)
        except ValueError as e:
            raise ValueError (f"输入的值不对：{value}") from None
        if num <= 0:
            raise ValueError("校纪录必须是正数")
        self.__record = num


    def sort_desc(self):
        """抽象方法：按成绩排序时是否降序。由子类实现。"""
        pass

    def is_better(self, value, other):
        """抽象方法：判断成绩 value 是否优于 other。由子类实现。"""
        pass

    def format_value(self, value):
        """选做：把成绩数值转换成便于阅读的文字。"""
        return f"{value:.2f} {self.unit}"

    def __str__(self):
        return (
            f"{self.event_id} {self.name}"
            f"（{self.category}，{self.gender}，单位：{self.unit}）"
        )

    @classmethod
    def create(cls, row):
        """类方法：根据项目设置表的一行创建对应子类的对象。

        row 是字典，包含项目编号、项目名称、类别、性别、单位和校纪录。
        类别未知时抛出 ValueError。

        提示：先取出 row["类别"]。径赛创建 TrackEvent，田赛创建 FieldEvent，
        其他类别抛出 ValueError("未知的项目类别：xxx")。
        创建对象时依次传入项目编号、项目名称、性别、单位和校纪录。
        """
        # TODO 6
        category = row["类别"]
        if category == "径赛":
            event_cls = TrackEvent
        elif category == "田赛":
            event_cls = FieldEvent
        else:
            raise ValueError(f"未知的项目类别：{category}")
        return event_cls(
            row["项目编号"], row["项目名称"], row["性别"], row["单位"], row["校纪录"]
        )
    @staticmethod
    def points_for_rank(rank, points_rule):
        """静态方法：按名次返回积分。积分规则中没有这个名次时返回 0。

        提示：points_rule 是 {名次: 积分} 字典，用 dict.get(名次, 0)。
        """
        # TODO 7
        return points_rule.get(rank, 0)


class TrackEvent(Event):
    """径赛项目：成绩是时间（秒），数值越小越好。"""

    category = "径赛"

    def sort_desc(self):
        """重写父类方法：径赛按成绩升序排列，返回 False。"""
        # TODO 2
        return False
    def is_better(self, value, other):
        """重写父类方法：径赛成绩越小越好，返回 value < other 的比较结果。"""
        # TODO 3
        return value < other

    def format_value(self, value):
        """选做：把秒数显示成“分秒”文字，不足一分钟时只显示秒。

        例如 125.3 显示为 2分05.30秒，11.32 显示为 11.32秒。

        提示：用 // 求分钟数，用减法求剩余秒数，用 f-string 保留两位小数。
        """
        # 选做
        if value < 60:
            return f"{value:.2f}秒"
        minutes = int(value // 60)
        seconds = value % 60
        return f"{minutes}分{seconds:05.2f}秒"

class FieldEvent(Event):
    """田赛项目：成绩是距离（米），数值越大越好。"""

    category = "田赛"

    def sort_desc(self):
        """重写父类方法：田赛按成绩降序排列，返回 True。"""
        # TODO 4
        return True

    def is_better(self, value, other):
        """重写父类方法：田赛成绩越大越好，返回 value > other 的比较结果。"""
        # TODO 5
        return value > other


class Athlete:
    """运动员：学号、姓名、班级、性别，以及已报名的项目编号列表。"""

    def __init__(self, student_id, name, class_name, gender):
        self.student_id = student_id
        self.name = name
        self.class_name = class_name
        self.gender = gender
        self.event_ids = []

    def __str__(self):
        return f"{self.student_id} {self.name}（{self.class_name}，{self.gender}）"


class Result:
    """一条通过校验的成绩。"""

    def __init__(self, student_id, event_id, value, source):
        self.student_id = student_id
        self.event_id = event_id
        self.value = value
        self.source = source

    def __str__(self):
        return f"{self.student_id} {self.event_id} {self.value:.2f}（{self.source}）"


class Issue:
    """一条异常记录：类别、来源、原因，以及已知的学号和项目。"""

    def __init__(self, category, source, reason, student_id="", event=""):
        self.category = category
        self.source = source
        self.reason = reason
        self.student_id = student_id
        self.event = event

    def to_dict(self):
        """返回用于导出和保存的字典。"""
        return {
            "类别": self.category,
            "来源": self.source,
            "原因": self.reason,
            "学号": self.student_id,
            "项目": self.event,
        }

    def __str__(self):
        return f"【{self.category}】{self.source}：{self.reason}"
