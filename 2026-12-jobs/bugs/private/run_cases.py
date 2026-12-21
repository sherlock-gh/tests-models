"""Private cases. Do not copy to subject workspaces or expose process output."""
import importlib.util
import sys

CASES = {
    'to_base': [((1, 2), '1'), ((32, 2), '100000'), ((35, 36), 'Z'), ((100, 16), '64')],
    'find_in_sorted': [(([], 3), -1), (([2], 1), -1), (([2], 3), -1), (([1, 3, 5, 7], 7), 3), (([1, 3, 5], 4), -1)],
    'max_sublist_sum': [(([],), 0), (([-4, 3],), 3), (([2, -8, 4, 5, -2, 1],), 9), (([-2, -1],), 0)],
    'gcd': [((0, 0), 0), ((0, 9), 9), ((18, 12), 6), ((14, 25), 1)],
    'powerset': [(([],), [[]]), (([1, 2],), [[], [2], [1], [1, 2]]), (([1, 2, 3],), [[], [3], [2], [2, 3], [1], [1, 3], [1, 2], [1, 2, 3]])],
    'levenshtein': [(('', ''), 0), (('abc', 'abc'), 0), (('ab', 'ac'), 1), (('abc', 'axc'), 1), (('ab', 'ba'), 2)],
    'get_factors': [((1,), []), ((7,), [7]), ((72,), [2, 2, 2, 3, 3]), ((49,), [7, 7])],
    'bucketsort': [(([], 0), []), (([0, 0, 3, 1], 4), [0, 0, 1, 3]), (([5], 6), [5])],
    'mergesort': [(([],), []), (([7],), [7]), (([3, -1, 3, 0],), [-1, 0, 3, 3])],
    'sieve': [((1,), []), ((3,), [2, 3]), ((10,), [2, 3, 5, 7])],
    'pascal': [((1,), [[1]]), ((3,), [[1], [1, 1], [1, 2, 1]]), ((4,), [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]])],
    'quicksort': [(([],), []), (([2, 2],), [2, 2]), (([3, 1, 3, -1, 1],), [-1, 1, 1, 3, 3])],
}


def main():
    item, filename = sys.argv[1:]
    try:
        spec = importlib.util.spec_from_file_location('solution', filename)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        function = getattr(module, item)
        for args, expected in CASES[item]:
            actual = function(*args)
            # Power-set ordering is not part of its upstream specification.
            if item == 'powerset':
                actual = sorted(map(tuple, actual))
                expected = sorted(map(tuple, expected))
            if actual != expected:
                return 1
    except Exception:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
