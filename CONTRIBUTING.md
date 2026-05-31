# Contributing

Contributions should keep this repository focused on the ComfyUI adapter layer.

## Local Checks

```bash
python3 -m unittest discover -s tests -v
```

## Guidelines

- Do not commit model weights, tokenizer weights, audio samples, transcripts, or generated media.
- Keep upstream MiMo code out of this repository unless license compatibility and attribution are reviewed first.
- Prefer small changes with tests for path handling, node metadata, and runtime behavior.
- Make error messages useful without leaking private local data beyond paths the user already supplied.
