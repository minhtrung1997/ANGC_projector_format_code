import re
import unittest

from local_function.convert_contents import main, reorder_priority_sections


def extract_section_headers(text):
    return re.findall(r'(?m)^\[([^\[\]\n]+)\]', text)


class TestConvertContentsReordering(unittest.TestCase):
    def test_moves_intro_tag_outro_to_beginning_with_region_2(self):
        raw_input = """
[1]
Verse 1 EN
Line 2 EN
[region 2]
Verse 1 VI
Line 2 VI
[chorus]
Chorus EN
[region 2]
Chorus VI
[tag]
Tag EN
[region 2]
Tag VI
[intro]
Intro EN
[region 2]
Intro VI
[ending]
Outro EN
[region 2]
Outro VI
"""
        result = main(raw_input, "Sample Song")

        self.assertEqual(
            extract_section_headers(result),
            ["Intro", "Tag", "Outro", "Verse", "Chorus"],
        )
        for expected in (
            "Intro EN",
            "Intro VI",
            "Tag EN",
            "Tag VI",
            "Outro EN",
            "Outro VI",
            "Verse 1 EN",
            "Verse 1 VI",
            "Line 2 EN",
            "Line 2 VI",
            "Chorus EN",
            "Chorus VI",
        ):
            self.assertIn(expected, result)

    def test_partial_priority_sections_single_region(self):
        raw_input = """[1]
Verse line 1
Verse line 2

[chorus]
Chorus line 1

[ending]
Outro line 1"""
        result = main(raw_input, "Single Region Song")

        self.assertEqual(
            extract_section_headers(result),
            ["Outro", "Verse", "Chorus"],
        )
        self.assertIn("[Outro]\nOutro line 1\n\n[Verse]\nVerse line 1", result)
        self.assertIn("[Chorus]\nChorus line 1", result)

    def test_preserves_order_when_no_priority_sections(self):
        raw_input = """
[1]
Verse 1 EN
[region 2]
Verse 1 VI
[chorus]
Chorus EN
[region 2]
Chorus VI
"""
        result = main(raw_input, "No Priority Song")

        self.assertEqual(extract_section_headers(result), ["Verse", "Chorus"])
        self.assertIn("Verse 1 EN\nVerse 1 VI", result)
        self.assertIn("Chorus EN\nChorus VI", result)

    def test_handles_case_insensitive_and_explicit_outro_tag(self):
        raw_input = """[1]
Verse body

[OUTRO]
Outro body

[TAG]
Tag body

[INTRO]
Intro body"""
        result = main(raw_input, "Mixed Case Song")

        self.assertEqual(
            extract_section_headers(result),
            ["Intro", "Tag", "Outro", "Verse"],
        )
        self.assertIn("Intro body", result)
        self.assertIn("Tag body", result)
        self.assertIn("Outro body", result)
        self.assertIn("Verse body", result)

    def test_handles_content_without_section_headers(self):
        text = "Plain lyrics line 1\nPlain lyrics line 2\n"
        self.assertEqual(reorder_priority_sections(text), text)
        self.assertEqual(reorder_priority_sections(""), "")

    def test_preserves_duplicate_priority_sections_and_preamble(self):
        text = (
            "Song Header\n"
            "[Verse]\nVerse body\n\n"
            "[Tag]\nFirst tag\n\n"
            "[Outro]\nOutro body\n\n"
            "[Tag]\nSecond tag\n\n"
            "[Intro]\nIntro body\n\n"
        )
        result = reorder_priority_sections(text)

        self.assertTrue(result.startswith("Song Header\n[Intro]\n"))
        self.assertEqual(
            extract_section_headers(result),
            ["Intro", "Tag", "Tag", "Outro", "Verse"],
        )
        self.assertLess(result.index("First tag"), result.index("Second tag"))


if __name__ == "__main__":
    unittest.main()
