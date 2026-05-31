"""Audio conversion helpers for ComfyUI AUDIO inputs."""

from __future__ import annotations


def comfy_audio_to_mono_tensor(audio: dict):
    """Convert a ComfyUI AUDIO dict into a mono 1-D torch tensor."""
    if not isinstance(audio, dict) or "waveform" not in audio:
        raise TypeError("Expected a ComfyUI AUDIO dict with a 'waveform' entry.")

    import torch

    waveform = audio["waveform"]
    if not torch.is_tensor(waveform):
        waveform = torch.as_tensor(waveform)

    waveform = waveform.detach().cpu().float()
    if waveform.ndim == 3:
        waveform = waveform[0].mean(dim=0)
    elif waveform.ndim == 2:
        waveform = waveform.mean(dim=0)
    elif waveform.ndim != 1:
        raise ValueError(f"Unsupported waveform shape with {waveform.ndim} dimensions.")
    return waveform.contiguous()


def resample_if_needed(waveform, source_rate: int, target_rate: int):
    """Resample a mono torch tensor when ComfyUI and MiMo sample rates differ."""
    if source_rate == target_rate:
        return waveform
    try:
        import torchaudio.functional as F
    except Exception as exc:
        raise RuntimeError(
            "Input audio sample rate differs from the MiMo tokenizer rate and torchaudio "
            "is not available for resampling."
        ) from exc
    return F.resample(waveform, source_rate, target_rate)
