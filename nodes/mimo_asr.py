"""ComfyUI node for Xiaomi MiMo-V2.5-ASR."""

from __future__ import annotations

from comfyui_mimo_asr.language import LANGUAGE_TAGS
from comfyui_mimo_asr.paths import DEFAULT_MODEL_PATH, DEFAULT_TOKENIZER_PATH, resolve_paths
from comfyui_mimo_asr.runtime import MimoASRRuntime

_RUNTIME_CACHE = {}


class NigoMimoV25ASR:
    """Transcribe ComfyUI AUDIO inputs with the official MiMo-V2.5-ASR runtime."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "audio": ("AUDIO",),
                "language": (tuple(LANGUAGE_TAGS.keys()), {"default": "Auto"}),
                "source_root": ("STRING", {"default": ""}),
                "model_path": ("STRING", {"default": DEFAULT_MODEL_PATH}),
                "tokenizer_path": ("STRING", {"default": DEFAULT_TOKENIZER_PATH}),
                "cache_model": ("BOOLEAN", {"default": False}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("transcript",)
    FUNCTION = "transcribe"
    CATEGORY = "audio/asr"

    def transcribe(
        self,
        audio,
        language,
        source_root,
        model_path,
        tokenizer_path,
        cache_model,
    ):
        paths = resolve_paths(source_root, model_path, tokenizer_path)
        key = (paths.source_root, paths.model_path, paths.tokenizer_path)
        runtime = _RUNTIME_CACHE.get(key) if cache_model else None
        if runtime is None:
            runtime = MimoASRRuntime(paths)
            if cache_model:
                _RUNTIME_CACHE[key] = runtime

        try:
            return (runtime.transcribe(audio, language),)
        finally:
            if not cache_model:
                runtime.close()


NODE_CLASS_MAPPINGS = {
    "NigoMimoV25ASR": NigoMimoV25ASR,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "NigoMimoV25ASR": "MiMo V2.5 ASR",
}
