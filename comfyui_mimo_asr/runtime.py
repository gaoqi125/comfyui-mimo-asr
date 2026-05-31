"""Lazy runtime wrapper around the official Xiaomi MiMo-V2.5-ASR API."""

from __future__ import annotations

import gc
import sys
from pathlib import Path

from .audio import comfy_audio_to_mono_tensor, resample_if_needed
from .language import clean_transcript, resolve_language_tag
from .paths import MimoPaths, require_existing_paths


def _patch_transformers_generation(source_root: str):
    """Patch upstream classes for newer Transformers generation APIs when needed."""
    if source_root:
        sys.path.insert(0, str(Path(source_root)))

    try:
        import torch
        from transformers.generation import GenerationMixin
        from transformers.generation.utils import ALL_CACHE_NAMES

        import src.mimo_audio.mimo_audio as mimo_audio_mod
        import src.mimo_audio.modeling_mimo_audio as modeling_mimo_audio
        from src.mimo_audio_tokenizer import MiMoAudioTokenizer
    except Exception:
        from src.mimo_audio.mimo_audio import MimoAudio

        return MimoAudio

    class PatchedMiMoAudioForCausalLM(modeling_mimo_audio.MiMoAudioForCausalLM, GenerationMixin):
        def _update_model_kwargs_for_generation(
            self,
            outputs,
            model_kwargs,
            is_encoder_decoder=False,
            num_new_tokens=1,
        ):
            for possible_cache_name in ALL_CACHE_NAMES:
                if possible_cache_name in outputs:
                    cache_name = (
                        "past_key_values"
                        if possible_cache_name in ("past_buckets_states", "mems")
                        else possible_cache_name
                    )
                    model_kwargs[cache_name] = getattr(outputs, possible_cache_name)
                    break

            if "token_type_ids" in model_kwargs:
                token_type_ids = model_kwargs["token_type_ids"]
                model_kwargs["token_type_ids"] = torch.cat(
                    [token_type_ids, token_type_ids[:, -1].unsqueeze(-1)],
                    dim=-1,
                )

            mask_name = "decoder_attention_mask" if is_encoder_decoder else "attention_mask"
            if mask_name in model_kwargs:
                attention_mask = model_kwargs[mask_name]
                model_kwargs[mask_name] = torch.cat(
                    [attention_mask, attention_mask.new_ones((attention_mask.shape[0], 1))],
                    dim=-1,
                )

            if model_kwargs.get("use_cache", True):
                model_kwargs["cache_position"] = model_kwargs["cache_position"][-1:] + num_new_tokens
            else:
                past_positions = model_kwargs.pop("cache_position")
                new_positions = torch.arange(
                    past_positions[-1] + 1,
                    past_positions[-1] + num_new_tokens + 1,
                    dtype=past_positions.dtype,
                ).to(past_positions.device)
                model_kwargs["cache_position"] = torch.cat((past_positions, new_positions))
            return model_kwargs

        def _has_unfinished_sequences(
            self,
            this_peer_finished,
            synced_gpus,
            device,
            cur_len=None,
            max_length=None,
        ):
            if max_length is not None and cur_len is not None and cur_len >= max_length:
                return False
            return not this_peer_finished

    modeling_mimo_audio.MiMoAudioForCausalLM = PatchedMiMoAudioForCausalLM
    mimo_audio_mod.MiMoAudioForCausalLM = PatchedMiMoAudioForCausalLM
    PatchedMiMoAudioForCausalLM._supports_cache_class = True
    PatchedMiMoAudioForCausalLM.all_tied_weights_keys = {}
    PatchedMiMoAudioForCausalLM._initialize_missing_keys = lambda self, is_quantized: None
    MiMoAudioTokenizer.all_tied_weights_keys = {}
    MiMoAudioTokenizer._initialize_missing_keys = lambda self, is_quantized: None
    return mimo_audio_mod.MimoAudio


class MimoASRRuntime:
    """Small wrapper that keeps heavy MiMo imports out of ComfyUI startup."""

    def __init__(self, paths: MimoPaths):
        require_existing_paths(paths)
        MimoAudio = _patch_transformers_generation(paths.source_root)
        self._model = MimoAudio(paths.model_path, paths.tokenizer_path)

    def transcribe(self, audio: dict, language: str) -> str:
        waveform = comfy_audio_to_mono_tensor(audio)
        sample_rate = int(audio.get("sample_rate", 0) or 0)
        target_rate = int(self._model.mimo_audio_tokenizer.config.sampling_rate)
        if sample_rate <= 0:
            raise ValueError("ComfyUI AUDIO input did not include a valid sample_rate.")
        waveform = resample_if_needed(waveform, sample_rate, target_rate)
        text = self._model.asr_sft(waveform, audio_tag=resolve_language_tag(language))
        return clean_transcript(text)

    def close(self) -> None:
        model = getattr(self, "_model", None)
        if model is not None:
            del self._model
        gc.collect()
        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass
