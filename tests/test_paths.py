import os
import unittest

from comfyui_mimo_asr.paths import DEFAULT_MODEL_PATH, DEFAULT_TOKENIZER_PATH, resolve_paths


class PathTests(unittest.TestCase):
    def setUp(self):
        self._old_env = os.environ.copy()
        for key in ("MIMO_ASR_SOURCE_ROOT", "MIMO_ASR_MODEL_PATH", "MIMO_AUDIO_TOKENIZER_PATH"):
            os.environ.pop(key, None)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._old_env)

    def test_uses_defaults_when_fields_and_env_are_empty(self):
        paths = resolve_paths("", "", "")

        self.assertEqual(paths.source_root, "")
        self.assertEqual(paths.model_path, DEFAULT_MODEL_PATH)
        self.assertEqual(paths.tokenizer_path, DEFAULT_TOKENIZER_PATH)

    def test_fields_override_environment(self):
        os.environ["MIMO_ASR_SOURCE_ROOT"] = "/env/source"
        os.environ["MIMO_ASR_MODEL_PATH"] = "/env/model"
        os.environ["MIMO_AUDIO_TOKENIZER_PATH"] = "/env/tokenizer"

        paths = resolve_paths("/field/source", "/field/model", "/field/tokenizer")

        self.assertEqual(paths.source_root, "/field/source")
        self.assertEqual(paths.model_path, "/field/model")
        self.assertEqual(paths.tokenizer_path, "/field/tokenizer")

    def test_environment_fills_blank_fields(self):
        os.environ["MIMO_ASR_SOURCE_ROOT"] = "/env/source"
        os.environ["MIMO_ASR_MODEL_PATH"] = "/env/model"
        os.environ["MIMO_AUDIO_TOKENIZER_PATH"] = "/env/tokenizer"

        paths = resolve_paths("", "", "")

        self.assertEqual(paths.source_root, "/env/source")
        self.assertEqual(paths.model_path, "/env/model")
        self.assertEqual(paths.tokenizer_path, "/env/tokenizer")


if __name__ == "__main__":
    unittest.main()
