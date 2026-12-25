"""排序过程中的事件定义。

设计思路：
    每个排序算法都写成一个生成器函数。算法在完成一次实际状态修改后，
    yield 一个事件；控制器只负责消费事件、更新统计与高亮状态，不再修改数组。

这样可以把“算法逻辑”和“界面逻辑”分开：
    - algorithms.py 只关心排序是否正确；
    - controller.py 只关心事件和界面状态；
    - ui.py 只关心把状态画出来。
"""

from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True, slots=True)
class Compare:
    """比较两个下标对应的元素。"""

    i: int
    j: int


@dataclass(frozen=True, slots=True)
class CompareValues:
    """比较两个临时值（归并排序合并两个临时数组时使用）。"""

    left: int
    right: int


@dataclass(frozen=True, slots=True)
class Swap:
    """交换两个下标对应的元素（数组已经被算法交换完成）。"""

    i: int
    j: int


@dataclass(frozen=True, slots=True)
class SetValue:
    """把一个位置写入新值（归并排序使用）。"""

    index: int
    value: int


@dataclass(frozen=True, slots=True)
class MarkSorted:
    """标记一个位置已经就位。"""

    index: int


@dataclass(frozen=True, slots=True)
class Pivot:
    """标记当前基准元素的位置（快速排序）。"""

    index: int


@dataclass(frozen=True, slots=True)
class MinIndex:
    """标记当前最小值的位置（选择排序）。"""

    index: int


@dataclass(frozen=True, slots=True)
class ActiveRange:
    """标记当前正在处理的区间（快速排序、归并排序）。"""

    left: int
    right: int


@dataclass(frozen=True, slots=True)
class CodeLine:
    """标记当前执行到伪代码的第几行（从 0 开始）。"""

    line: int


@dataclass(frozen=True, slots=True)
class Done:
    """一轮排序结束。"""


Event = Union[
    Compare,
    CompareValues,
    Swap,
    SetValue,
    MarkSorted,
    Pivot,
    MinIndex,
    ActiveRange,
    CodeLine,
    Done,
]
