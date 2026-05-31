import unittest

from comfyui_mimo_asr.language import clean_transcript, resolve_language_tag


class LanguageTests(unittest.TestCase):
    def test_resolves_supported_language_tags(self):
        self.assertEqual(resolve_language_tag("Auto"), "")
        self.assertEqual(resolve_language_tag("Chinese"), "<chinese>")
        self.assertEqual(resolve_language_tag("English"), "<english>")

    def test_rejects_unknown_language(self):
        with self.assertRaisesRegex(ValueError, "Unsupported language"):
            resolve_language_tag("Klingon")

    def test_cleans_echoed_language_tags(self):
        self.assertEqual(clean_transcript(" <chinese>你好<english> "), "你好")


if __name__ == "__main__":
    unittest.main()
