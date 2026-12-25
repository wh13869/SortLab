"""六种排序算法的元数据（名称、复杂度、稳定性、伪代码）。

界面右侧的“算法信息”和“伪代码”面板都从这里读取数据，
避免在界面代码里硬编码算法介绍。
"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AlgorithmInfo:
    """一个排序算法的展示信息。"""

    key: str
    name: str
    english_name: str
    best: str
    average: str
    worst: str
    space: str
    stable: bool
    description: str
    pseudocode: tuple[str, ...]


ALGORITHMS: dict[str, AlgorithmInfo] = {
    "bubble": AlgorithmInfo(
        key="bubble",
        name="冒泡排序",
        english_name="Bubble Sort",
        best="O(n)",
        average="O(n²)",
        worst="O(n²)",
        space="O(1)",
        stable=True,
        description="相邻元素两两比较，较大的元素逐步“冒”到未排序区末尾；如果某一轮没有发生交换，可以提前结束。",
        pseudocode=(
            "for i in range(n - 1):",
            "    swapped = False",
            "    for j in range(n - 1 - i):",
            "        if a[j] > a[j + 1]:",
            "            swap(a[j], a[j + 1])",
            "            swapped = True",
            "    if not swapped: break",
            "return",
        ),
    ),
    "selection": AlgorithmInfo(
        key="selection",
        name="选择排序",
        english_name="Selection Sort",
        best="O(n²)",
        average="O(n²)",
        worst="O(n²)",
        space="O(1)",
        stable=False,
        description="每一轮从未排序区中找出最小值，放在已排序区的末尾；比较次数固定，交换次数较少。",
        pseudocode=(
            "for i in range(n - 1):",
            "    min_idx = i",
            "    for j in range(i + 1, n):",
            "        if a[j] < a[min_idx]:",
            "            min_idx = j",
            "    if min_idx != i:",
            "        swap(a[i], a[min_idx])",
            "return",
        ),
    ),
    "insertion": AlgorithmInfo(
        key="insertion",
        name="插入排序",
        english_name="Insertion Sort",
        best="O(n)",
        average="O(n²)",
        worst="O(n²)",
        space="O(1)",
        stable=True,
        description="把当前元素插入到前面已经排好序的序列中，过程类似整理手中的扑克牌；对近乎有序的数据很高效。",
        pseudocode=(
            "for i in range(1, n):",
            "    j = i",
            "    while j > 0 and a[j - 1] > a[j]:",
            "        swap(a[j - 1], a[j])",
            "        j -= 1",
            "return",
        ),
    ),
    "quick": AlgorithmInfo(
        key="quick",
        name="快速排序",
        english_name="Quick Sort",
        best="O(n log n)",
        average="O(n log n)",
        worst="O(n²)",
        space="O(log n)",
        stable=False,
        description="选择最右侧元素作为基准，把小于等于基准的元素放到左侧，再递归处理左右两个子序列。",
        pseudocode=(
            "def quick_sort(a, low, high):",
            "    if low < high:",
            "        p = partition(a, low, high)",
            "        quick_sort(a, low, p - 1)",
            "        quick_sort(a, p + 1, high)",
            "def partition(a, low, high):",
            "    pivot = a[high]",
            "    i = low - 1",
            "    for j in range(low, high):",
            "        if a[j] <= pivot:",
            "            i += 1",
            "            swap(a[i], a[j])",
            "    swap(a[i + 1], a[high])",
            "    return i + 1",
        ),
    ),
    "merge": AlgorithmInfo(
        key="merge",
        name="归并排序",
        english_name="Merge Sort",
        best="O(n log n)",
        average="O(n log n)",
        worst="O(n log n)",
        space="O(n)",
        stable=True,
        description="把序列不断二分，直到每个子序列只有一个元素，再把两个有序子序列合并成一个更大的有序序列。",
        pseudocode=(
            "def merge_sort(a, left, right):",
            "    if left >= right: return",
            "    mid = (left + right) // 2",
            "    merge_sort(a, left, mid)",
            "    merge_sort(a, mid + 1, right)",
            "    merge(a, left, mid, right)",
            "def merge(a, left, mid, right):",
            "    L = a[left:mid + 1]",
            "    R = a[mid + 1:right + 1]",
            "    i = j = 0; k = left",
            "    while i < len(L) and j < len(R):",
            "        if L[i] <= R[j]:",
            "            a[k] = L[i]; i += 1",
            "        else:",
            "            a[k] = R[j]; j += 1",
            "        k += 1",
            "    copy remaining elements...",
        ),
    ),
    "heap": AlgorithmInfo(
        key="heap",
        name="堆排序",
        english_name="Heap Sort",
        best="O(n log n)",
        average="O(n log n)",
        worst="O(n log n)",
        space="O(1)",
        stable=False,
        description="先把数组建成大顶堆，再反复把堆顶最大值交换到末尾，并重新调整剩余元素为堆。",
        pseudocode=(
            "def heap_sort(a):",
            "    for i in range(n // 2 - 1, -1, -1):",
            "        sift_down(a, i, n)",
            "    for end in range(n - 1, 0, -1):",
            "        swap(a[0], a[end])",
            "        sift_down(a, 0, end)",
            "def sift_down(a, root, size):",
            "    while 2 * root + 1 < size:",
            "        child = 2 * root + 1",
            "        if child + 1 < size and a[child + 1] > a[child]:",
            "            child += 1",
            "        if a[root] < a[child]:",
            "            swap(a[root], a[child])",
            "            root = child",
            "        else: break",
        ),
    ),
}

ALGORITHM_ORDER: tuple[str, ...] = (
    "bubble",
    "selection",
    "insertion",
    "quick",
    "merge",
    "heap",
)


def get_info(key: str) -> AlgorithmInfo:
    """根据算法 key 获取展示信息。"""

    return ALGORITHMS[key]
