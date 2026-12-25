"""排序控制器：消费算法事件，维护界面所需的全部状态。

控制器不依赖 Tkinter，因此可以在命令行和单元测试中单独运行。
它只负责“状态”，不负责“画图”：
    - 比较 / 交换 / 写入次数；
    - 当前高亮、基准、最小值、活动区间；
    - 已就位的位置集合；
    - 当前伪代码行和状态提示。
"""

from .algorithms import ALGORITHM_RUNNERS
from .events import (
    ActiveRange,
    CodeLine,
    Compare,
    CompareValues,
    Done,
    Event,
    MarkSorted,
    MinIndex,
    Pivot,
    SetValue,
    Swap,
)
from .metadata import AlgorithmInfo, get_info


class SortController:
    """一个排序过程的“状态机”。"""

    def __init__(self, array: list[int], algorithm_key: str):
        if algorithm_key not in ALGORITHM_RUNNERS:
            raise ValueError(f"未知算法：{algorithm_key}")

        # 控制器自己持有一份数组副本，算法会直接修改它。
        self.array = list(array)
        self.initial_array = list(array)
        self.algorithm_key = algorithm_key
        self.info: AlgorithmInfo = get_info(algorithm_key)
        self._runner = ALGORITHM_RUNNERS[algorithm_key]
        self._generator = None

        self.done = False
        self.comparisons = 0
        self.swaps = 0
        self.writes = 0
        self.steps = 0

        self.sorted_indices: set[int] = set()
        self.highlight: tuple[int, int] | None = None
        self.highlight_kind: str | None = None  # compare / swap / write
        self.pivot_index: int | None = None
        self.min_index: int | None = None
        self.active_range: tuple[int, int] | None = None
        self.current_line: int | None = None
        self.status = "点击“开始”运行当前算法。"

    # ------------------------------------------------------------------
    # 只读派生属性
    # ------------------------------------------------------------------
    @property
    def n(self) -> int:
        return len(self.array)

    @property
    def moves(self) -> int:
        """移动次数：一次交换算 2 次移动，一次写入算 1 次移动。"""

        return self.swaps * 2 + self.writes

    @property
    def sorted_count(self) -> int:
        return len(self.sorted_indices)

    @property
    def progress(self) -> float:
        if not self.array:
            return 1.0
        return self.sorted_count / len(self.array)

    # ------------------------------------------------------------------
    # 事件处理
    # ------------------------------------------------------------------
    def step(self) -> Event | None:
        """推进一个“可见事件”。

        CodeLine 和 ActiveRange 只是状态更新，不占用动画帧；
        控制器会循环读取，直到遇到一个需要用户看到的操作事件，
        或者算法结束返回 Done。
        """

        if self.done:
            return None

        if self._generator is None:
            self._generator = self._runner(self.array)

        while True:
            try:
                event = next(self._generator)
            except StopIteration:
                self._finish()
                return Done()

            if isinstance(event, CodeLine):
                self.current_line = event.line
                continue

            if isinstance(event, ActiveRange):
                self.active_range = (event.left, event.right)
                continue

            self._apply(event)
            return event

    def _apply(self, event: Event) -> None:
        """更新统计与高亮状态。"""

        if isinstance(event, Compare):
            self.comparisons += 1
            self.steps += 1
            self.highlight = (event.i, event.j)
            self.highlight_kind = "compare"
            self.status = (
                f"比较 a[{event.i}]={self.array[event.i]} "
                f"与 a[{event.j}]={self.array[event.j]}"
            )

        elif isinstance(event, CompareValues):
            self.comparisons += 1
            self.steps += 1
            self.highlight = None
            self.highlight_kind = None
            self.status = f"比较临时数组中的 {event.left} 与 {event.right}"

        elif isinstance(event, Swap):
            self.swaps += 1
            self.steps += 1
            self.highlight = (event.i, event.j)
            self.highlight_kind = "swap"
            self.min_index = None
            self.status = (
                f"交换位置 {event.i} 与 {event.j}"
                f"（a[{event.i}]={self.array[event.i]}，"
                f"a[{event.j}]={self.array[event.j]}）"
            )

        elif isinstance(event, SetValue):
            self.writes += 1
            self.steps += 1
            self.highlight = (event.index, event.index)
            self.highlight_kind = "write"
            self.status = f"写入 a[{event.index}] = {event.value}"

        elif isinstance(event, MarkSorted):
            self.sorted_indices.add(event.index)
            self.highlight = None
            self.highlight_kind = None
            self.pivot_index = None
            self.min_index = None
            self.status = f"位置 {event.index} 已经就位"

        elif isinstance(event, Pivot):
            self.pivot_index = event.index
            self.highlight = None
            self.highlight_kind = None
            self.status = f"选择 a[{event.index}]={self.array[event.index]} 作为基准"

        elif isinstance(event, MinIndex):
            self.min_index = event.index
            self.highlight = None
            self.highlight_kind = None
            self.status = f"当前最小值位置：{event.index}"

        elif isinstance(event, Done):
            self._finish()

        else:
            # 目前不会走到这里，保留分支便于以后扩展新事件。
            self.status = f"未知事件：{type(event).__name__}"

    def _finish(self) -> None:
        """算法结束：所有位置都变成已就位。"""

        self.sorted_indices = set(range(len(self.array)))
        self.highlight = None
        self.highlight_kind = None
        self.pivot_index = None
        self.min_index = None
        self.active_range = None
        self.current_line = None
        self.done = True
        self.status = "排序完成！"
