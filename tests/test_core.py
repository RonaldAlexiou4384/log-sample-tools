import unittest

from log_sample_tools import sample_lines, sample_text


class SampleLinesTests(unittest.TestCase):
    def test_empty_input(self):
        self.assertEqual(sample_lines([]), [])

    def test_single_line(self):
        self.assertEqual(sample_lines(["only"]), ["only"])

    def test_two_lines_both_kept(self):
        self.assertEqual(sample_lines(["a", "b"]), ["a", "b"])

    def test_short_input_kept_whole(self):
        lines = ["a", "b", "c", "d"]
        self.assertEqual(sample_lines(lines, max_middle=5), lines)

    def test_boundary_exactly_max_middle_plus_two(self):
        lines = ["a", "b", "c", "d", "e", "f", "g"]
        # 7 == 5 + 2, so everything is kept.
        self.assertEqual(sample_lines(lines, max_middle=5), lines)

    def test_first_and_last_always_present(self):
        lines = [str(i) for i in range(100)]
        sampled = sample_lines(lines, max_middle=3)
        self.assertEqual(sampled[0], "0")
        self.assertEqual(sampled[-1], "99")

    def test_middle_bounded(self):
        lines = [str(i) for i in range(100)]
        sampled = sample_lines(lines, max_middle=3)
        # first + at most 3 middle + last
        self.assertLessEqual(len(sampled), 5)
        self.assertGreaterEqual(len(sampled), 2)

    def test_max_middle_zero_keeps_only_ends(self):
        lines = ["a", "b", "c", "d"]
        self.assertEqual(sample_lines(lines, max_middle=0), ["a", "d"])

    def test_negative_max_middle_raises(self):
        with self.assertRaises(ValueError):
            sample_lines(["a", "b", "c"], max_middle=-1)

    def test_sampling_is_deterministic(self):
        lines = [str(i) for i in range(50)]
        self.assertEqual(sample_lines(lines, 4), sample_lines(lines, 4))

    def test_accepts_generator(self):
        gen = (str(i) for i in range(10))
        sampled = sample_lines(gen, max_middle=2)
        self.assertEqual(sampled[0], "0")
        self.assertEqual(sampled[-1], "9")


class SampleTextTests(unittest.TestCase):
    def test_round_trip_short(self):
        text = "a\nb\nc\n"
        self.assertEqual(sample_text(text, max_middle=5), text)

    def test_trailing_newline_preserved(self):
        text = "\n".join(str(i) for i in range(20)) + "\n"
        out = sample_text(text, max_middle=2)
        self.assertTrue(out.endswith("\n"))

    def test_no_trailing_newline_preserved(self):
        text = "\n".join(str(i) for i in range(20))
        out = sample_text(text, max_middle=2)
        self.assertFalse(out.endswith("\n"))

    def test_empty_text(self):
        self.assertEqual(sample_text("", max_middle=3), "")

    def test_first_and_last_lines_in_output(self):
        text = "\n".join(str(i) for i in range(30))
        out = sample_text(text, max_middle=2)
        out_lines = out.split("\n")
        self.assertEqual(out_lines[0], "0")
        self.assertEqual(out_lines[-1], "29")


if __name__ == "__main__":
    unittest.main()
