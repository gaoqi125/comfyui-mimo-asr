import unittest

import nodes.mimo_asr as mimo_node


class FakeRuntime:
    instances = []

    def __init__(self, paths):
        self.paths = paths
        self.closed = False
        FakeRuntime.instances.append(self)

    def transcribe(self, audio, language):
        return f"{language}:{self.paths.model_path}:{audio['sample_rate']}"

    def close(self):
        self.closed = True


class NodeTests(unittest.TestCase):
    def setUp(self):
        self._old_runtime = mimo_node.MimoASRRuntime
        self._old_cache = dict(mimo_node._RUNTIME_CACHE)
        mimo_node.MimoASRRuntime = FakeRuntime
        mimo_node._RUNTIME_CACHE.clear()
        FakeRuntime.instances.clear()

    def tearDown(self):
        mimo_node.MimoASRRuntime = self._old_runtime
        mimo_node._RUNTIME_CACHE.clear()
        mimo_node._RUNTIME_CACHE.update(self._old_cache)

    def test_node_exposes_comfyui_metadata(self):
        self.assertEqual(mimo_node.NigoMimoV25ASR.RETURN_TYPES, ("STRING",))
        self.assertEqual(mimo_node.NigoMimoV25ASR.FUNCTION, "transcribe")
        self.assertIn("NigoMimoV25ASR", mimo_node.NODE_CLASS_MAPPINGS)

    def test_transcribe_closes_uncached_runtime(self):
        node = mimo_node.NigoMimoV25ASR()

        result = node.transcribe(
            {"waveform": object(), "sample_rate": 16000},
            "Auto",
            "",
            "/models/asr",
            "/models/tokenizer",
            False,
        )

        self.assertEqual(result, ("Auto:/models/asr:16000",))
        self.assertTrue(FakeRuntime.instances[0].closed)
        self.assertEqual(mimo_node._RUNTIME_CACHE, {})

    def test_transcribe_reuses_cached_runtime(self):
        node = mimo_node.NigoMimoV25ASR()
        audio = {"waveform": object(), "sample_rate": 16000}

        first = node.transcribe(audio, "Chinese", "/src", "/model", "/tok", True)
        second = node.transcribe(audio, "Chinese", "/src", "/model", "/tok", True)

        self.assertEqual(first, ("Chinese:/model:16000",))
        self.assertEqual(second, ("Chinese:/model:16000",))
        self.assertEqual(len(FakeRuntime.instances), 1)
        self.assertFalse(FakeRuntime.instances[0].closed)


if __name__ == "__main__":
    unittest.main()
