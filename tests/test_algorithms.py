"""排序算法与控制器的基础测试。

运行方式：
    python -m unittest discover -s tests -v
"""

import random
import unittest

from sortlab.algorithms import ALGORITHM_RUNNERS, run_sort
from sortlab.controller import SortController
from sortlab.events import CodeLine, Compare, Done, MarkSorted, Swap
from sortlab.metadata import ALGORITHM_ORDER, ALGORITHMS


class AlgorithmCorrectnessTest(unittest.TestCase):
    """验证六种算法在各种输入上的正确性。"""

    def test_all_metadata_keys_match_runners(self) -> None:
        self.assertEqual(set(ALGORITHM_ORDER), set(ALGORITHM_RUNNERS))
        self.assertEqual(set(ALGORITHM_ORDER), set(ALGORITHMS))

    def test_empty_and_single(self) -> None:
        for key in ALGORITHM_ORDER:
            with self.subTest(algorithm=key, size=0):
                self.assertEqual(run_sort(key, []), [])
            with self.subTest(algorithm=key, size=1):
                self.assertEqual(run_sort(key, [7]), [7])

    def test_edge_cases(self) -> None:
        cases = {
            "sorted": [1, 2, 3, 4, 5, 6, 7, 8],
            "reversed": [8, 7, 6, 5, 4, 3, 2, 1],
            "duplicates": [5, 1, 5, 2, 2, 9, 1, 5],
            "all_equal": [4, 4, 4, 4, 4],
        }
        for key in ALGORITHM_ORDER:
            for name, values in cases.items():
                with self.subTest(algorithm=key, case=name):
                    self.assertEqual(run_sort(key, values), sorted(values))

    def test_random_arrays(self) -> None:
        rng = random.Random(20261225)
        for key in ALGORITHM_ORDER:
            for size in (2, 3, 5, 10, 25, 50):
                for _ in range(5):
                    values = [rng.randint(-20, 100) for _ in range(size)]
                    with self.subTest(algorithm=key, size=size):
                        self.assertEqual(run_sort(key, values), sorted(values))

    def test_input_not_mutated(self) -> None:
        values = [5, 3, 9, 1, 7]
        for key in ALGORITHM_ORDER:
            original = list(values)
            with self.subTest(algorithm=key):
                run_sort(key, original)
                self.assertEqual(original, values)

    def test_events_are_emitted(self) -> None:
        values = [3, 1, 2]
        for key in ALGORITHM_ORDER:
            with self.subTest(algorithm=key):
                events = list(ALGORITHM_RUNNERS[key](list(values)))
                self.assertGreater(len(events), 0)
                self.assertTrue(
                    any(isinstance(e, (Compare, Swap, CodeLine, MarkSorted)) for e in events)
                )


class ControllerTest(unittest.TestCase):
    """验证控制器能把事件流消费完，并得到排序结果。"""

    def test_controller_run_to_completion(self) -> None:
        values = [9, 4, 7, 1, 8, 2, 6, 3, 5]
        for key in ALGORITHM_ORDER:
            with self.subTest(algorithm=key):
                controller = SortController(values, key)
                guard = 0
                while not controller.done and guard < 20000:
                    controller.step()
                    guard += 1
                self.assertTrue(controller.done)
                self.assertEqual(controller.array, sorted(values))
                self.assertEqual(controller.sorted_count, len(values))
                self.assertGreater(controller.comparisons, 0)
                self.assertGreater(controller.steps, 0)
                self.assertIsNone(controller.highlight)
                self.assertEqual(controller.status, "排序完成！")

    def test_controller_skips_code_lines(self) -> None:
        controller = SortController([4, 1, 3, 2], "bubble")
        first_event = controller.step()
        self.assertIsNotNone(first_event)
        self.assertIsNotNone(controller.current_line)

    def test_controller_returns_done_at_end(self) -> None:
        controller = SortController([2, 1], "insertion")
        last = None
        guard = 0
        while not controller.done and guard < 1000:
            last = controller.step()
            guard += 1
        self.assertIsInstance(last, Done)

    def test_unknown_algorithm_raises(self) -> None:
        with self.assertRaises(ValueError):
            SortController([1, 2, 3], "not-a-real-algorithm")


if __name__ == "__main__":
    unittest.main()
