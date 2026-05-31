"""ComfyUI entry point for the MiMo V2.5 ASR adapter."""

from .nodes.mimo_asr import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
