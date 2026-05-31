# Security Policy

## Reporting

Please open a private security advisory or contact the maintainer before posting issues that include sensitive local paths, private audio, credentials, or model-serving details.

## Scope

Security support covers this ComfyUI adapter:

- Path handling and setup errors.
- Accidental inclusion of local files in reports.
- Unsafe logging or exception messages.
- Adapter code that could expose private workflow data.

Upstream MiMo model code, model weights, tokenizer weights, and official demo behavior should be reported to XiaomiMiMo.

## Data Handling

Do not upload private audio, transcripts, `.env` files, API keys, ComfyUI workflow dumps with secrets, or model weights when reporting bugs. Provide synthetic audio or redacted logs when possible.
