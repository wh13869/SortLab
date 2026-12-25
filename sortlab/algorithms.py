"""六种排序算法的事件生成器。

约定：
    1. 算法先完成数组修改（交换或写入），再 yield 对应事件；
    2. 控制器只消费事件、更新统计与高亮，不再修改数组；
    3. 每个算法都可以独立调用 `run_sort` 做正确性测试。

这样做的好处是：排序算法可以单独测试，界面只是“观察者”。
"""

from collections.abc import Callable, Generator, Iterator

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
from .metadata import ALGORITHM_ORDER


def bubble_sort(a: list[int]) -> Iterator[Event]:
    """冒泡排序：相邻元素比较，较大者向右移动。"""

    n = len(a)
    if n <= 1:
        if n == 1:
            yield MarkSorted(0)
        return

    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            yield CodeLine(3)
            yield Compare(j, j + 1)
            if a[j] > a[j + 1]:
                yield CodeLine(4)
                a[j], a[j + 1] = a[j + 1], a[j]
                yield Swap(j, j + 1)
                swapped = True
        yield MarkSorted(n - 1 - i)
        if not swapped:
            # 没有发生交换，说明剩下的部分已经有序。
            break


def selection_sort(a: list[int]) -> Iterator[Event]:
    """选择排序：每轮选出未排序区的最小值，放到已排序区末尾。"""

    n = len(a)
    if n <= 1:
        if n == 1:
            yield MarkSorted(0)
        return

    for i in range(n - 1):
        min_idx = i
        yield MinIndex(min_idx)
        for j in range(i + 1, n):
            yield CodeLine(3)
            yield Compare(j, min_idx)
            if a[j] < a[min_idx]:
                min_idx = j
                yield CodeLine(4)
                yield MinIndex(min_idx)
        if min_idx != i:
            yield CodeLine(6)
            a[i], a[min_idx] = a[min_idx], a[i]
            yield Swap(i, min_idx)
        yield MarkSorted(i)


def insertion_sort(a: list[int]) -> Iterator[Event]:
    """插入排序：把当前元素插入前面已经排序好的前缀。"""

    n = len(a)
    if n <= 1:
        if n == 1:
            yield MarkSorted(0)
        return

    for i in range(1, n):
        j = i
        while j > 0:
            yield CodeLine(2)
            yield Compare(j - 1, j)
            if a[j - 1] > a[j]:
                yield CodeLine(3)
                a[j - 1], a[j] = a[j], a[j - 1]
                yield Swap(j - 1, j)
                j -= 1
            else:
                break
        yield MarkSorted(i)


def _partition(a: list[int], low: int, high: int) -> Generator[Event, None, int]:
    """快速排序的 Lomuto 划分：返回基准元素的最终位置。"""

    pivot = a[high]
    yield CodeLine(6)
    yield Pivot(high)
    i = low - 1
    for j in range(low, high):
        yield CodeLine(9)
        yield Compare(j, high)
        if a[j] <= pivot:
            i += 1
            if i != j:
                yield CodeLine(11)
                a[i], a[j] = a[j], a[i]
                yield Swap(i, j)
    if i + 1 != high:
        yield CodeLine(12)
        a[i + 1], a[high] = a[high], a[i + 1]
        yield Swap(i + 1, high)
    yield MarkSorted(i + 1)
    return i + 1


def _quick_sort(a: list[int], low: int, high: int) -> Iterator[Event]:
    """快速排序的递归部分。"""

    if low > high:
        return
    if low == high:
        yield MarkSorted(low)
        return

    yield ActiveRange(low, high)
    pivot_idx = yield from _partition(a, low, high)
    yield from _quick_sort(a, low, pivot_idx - 1)
    yield from _quick_sort(a, pivot_idx + 1, high)


def quick_sort(a: list[int]) -> Iterator[Event]:
    """快速排序入口。"""

    if not a:
        return
    yield from _quick_sort(a, 0, len(a) - 1)


def _merge(a: list[int], left: int, mid: int, right: int) -> Iterator[Event]:
    """把 a[left..mid] 和 a[mid+1..right] 两个有序段合并。"""

    left_part = a[left : mid + 1]
    right_part = a[mid + 1 : right + 1]
    i = j = 0
    k = left

    yield ActiveRange(left, right)

    while i < len(left_part) and j < len(right_part):
        yield CodeLine(11)
        yield CompareValues(left_part[i], right_part[j])
        if left_part[i] <= right_part[j]:
            yield CodeLine(12)
            a[k] = left_part[i]
            yield SetValue(k, left_part[i])
            i += 1
        else:
            yield CodeLine(14)
            a[k] = right_part[j]
            yield SetValue(k, right_part[j])
            j += 1
        k += 1

    yield CodeLine(16)
    while i < len(left_part):
        a[k] = left_part[i]
        yield SetValue(k, left_part[i])
        i += 1
        k += 1

    while j < len(right_part):
        a[k] = right_part[j]
        yield SetValue(k, right_part[j])
        j += 1
        k += 1


def _merge_sort(a: list[int], left: int, right: int) -> Iterator[Event]:
    """归并排序的递归部分。"""

    if left >= right:
        return
    mid = (left + right) // 2
    yield from _merge_sort(a, left, mid)
    yield from _merge_sort(a, mid + 1, right)
    yield from _merge(a, left, mid, right)


def merge_sort(a: list[int]) -> Iterator[Event]:
    """归并排序入口。"""

    if not a:
        return
    yield from _merge_sort(a, 0, len(a) - 1)


def _sift_down(a: list[int], root: int, size: int) -> Iterator[Event]:
    """调整大顶堆：把 root 向下调整到合适位置。"""

    while True:
        child = 2 * root + 1
        if child >= size:
            break

        if child + 1 < size:
            yield CodeLine(9)
            yield Compare(child, child + 1)
            if a[child + 1] > a[child]:
                child += 1

        yield CodeLine(11)
        yield Compare(root, child)
        if a[root] < a[child]:
            yield CodeLine(12)
            a[root], a[child] = a[child], a[root]
            yield Swap(root, child)
            root = child
        else:
            break


def heap_sort(a: list[int]) -> Iterator[Event]:
    """堆排序：先建大顶堆，再反复把堆顶换到末尾。"""

    n = len(a)
    if n <= 1:
        if n == 1:
            yield MarkSorted(0)
        return

    for i in range(n // 2 - 1, -1, -1):
        yield from _sift_down(a, i, n)

    for end in range(n - 1, 0, -1):
        yield CodeLine(4)
        a[0], a[end] = a[end], a[0]
        yield Swap(0, end)
        yield MarkSorted(end)
        yield from _sift_down(a, 0, end)


ALGORITHM_RUNNERS: dict[str, Callable[[list[int]], Iterator[Event]]] = {
    "bubble": bubble_sort,
    "selection": selection_sort,
    "insertion": insertion_sort,
    "quick": quick_sort,
    "merge": merge_sort,
    "heap": heap_sort,
}

# 确保元数据中的顺序和实际算法一一对应。
assert set(ALGORITHM_ORDER) == set(ALGORITHM_RUNNERS)


def run_sort(key: str, values: list[int]) -> list[int]:
    """测试辅助函数：执行某个算法并返回排序后的列表。"""

    result = list(values)
    runner = ALGORITHM_RUNNERS[key]
    for _event in runner(result):
        pass
    return result
