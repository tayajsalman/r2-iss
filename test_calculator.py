from itertools import product
import unittest

from calculator import calculate_iss_stage, calculate_r2_iss, determine_r2_iss_stage


class PublishedCriteriaTests(unittest.TestCase):
    def test_iss_cutoffs(self):
        for b2m, albumin, expected in [
            (3.499, 3.5, ("I", 0)), (3.499, 3.499, ("II", 1)),
            (3.5, 3.5, ("II", 1)), (5.499, 4.0, ("II", 1)),
            (5.5, 4.0, ("III", 1.5)), (5.5, 3.0, ("III", 1.5)),
        ]:
            with self.subTest(b2m=b2m, albumin=albumin):
                self.assertEqual(calculate_iss_stage(b2m, albumin), expected)

    def test_all_48_complete_pattern_combinations(self):
        grades = ("I", "II", "II", "III", "III", "III", "IV", "IV", "IV", "IV", "IV")
        for (beta, alb, base), (value, limit, high), (d, t, q) in product(
            [(3, 4, 0), (4, 4, 2), (5.5, 4, 3)],
            [(250, 250, 0), (250, 249.9, 2)],
            list(product([False, True], repeat=3)),
        ):
            half_points = base + high + 2 * d + 2 * t + q
            with self.subTest(beta=beta, ldh_uln=limit, del17p=d, t414=t, gain1q=q):
                result = calculate_r2_iss(beta, alb, value, limit, d, t, q)
                self.assertEqual(result.total_points, half_points / 2)
                self.assertEqual(result.r2_iss_stage.split()[1], grades[half_points])

    def test_lab_specific_ldh(self):
        for result, limit, points in [(240, 280, 0), (280, 280, 0), (280.001, 280, 1),
                                      (220, 200, 1), (249.999, 250, 0)]:
            self.assertEqual(calculate_r2_iss(3, 4, result, limit, False, False, False).ldh_points,
                             points)

    def test_does_not_stage_missing_or_invalid_data(self):
        complete = [3, 4, 200, 250, False, False, False]
        for index, replacement in [(i, None) for i in range(7)] + [
            (0, -1), (1, float("nan")), (2, float("inf")), (3, 0), (6, "Unknown"),
        ]:
            values = complete.copy()
            values[index] = replacement
            with self.subTest(index=index, replacement=replacement):
                with self.assertRaises(ValueError):
                    calculate_r2_iss(*values)
        for invalid in [-1, 0.1, 5.5]:
            with self.assertRaises(ValueError):
                determine_r2_iss_stage(invalid)


if __name__ == "__main__":
    unittest.main()
