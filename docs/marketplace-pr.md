# Plugin Submission

## Plugin information

- **Author**: peacefullmind
- **Plugin name**: imagesv2
- **Version**: 0.0.1
- **Source repository**: https://github.com/peacefullmind/imagesv2-dify-plugin
- **Contact**: support@imagesv2.ai

## Submission type

- [x] New plugin
- [ ] Version update

## What changed

New tool plugin for the imagesv2.ai image generation API (GPT Image 2, GPT Image 2.5 / 2.6, Nano Banana, Seedream). It adds two tools:

- **GPT Image 2 Text to Image**: prompt in, 1 to 4 images out (image files plus a JSON message with permanent image URLs, task id and credits used).
- **GPT Image 2 Image Edit**: takes up to 9 input files and an instruction, uploads the files to the user's imagesv2.ai account and returns the edited / composed images.

Credential: one imagesv2.ai API key (secret-input), validated against `GET https://imagesv2.ai/api/v1/me`. Generation is asynchronous on the API side; the tool polls the task for up to 5 minutes. Usage is billed to the user's own imagesv2.ai credit balance.

## Risk level

- [ ] Low risk
- [x] Medium risk
- [ ] High risk

Medium because the Image Edit tool uploads user-provided files to an external service (imagesv2.ai).

## Required checks

- [x] I have read and followed the [Marketplace submission requirements](https://github.com/langgenius/dify-plugins/blob/main/docs/plugin-submission-requirements.md).
- [x] I have read and comply with the [Plugin Development Guidelines](https://docs.dify.ai/en/develop-plugin/publishing/standards/contributor-covenant-code-of-conduct).
- [x] I tested this plugin on Dify Community Edition and Dify Cloud, or documented any limitation below.
- [x] The package contains only files needed at runtime.
- [x] The package does not contain secrets, local credentials, `.env` files, `.git` directories, virtual environments, caches, logs, or IDE files.
- [x] The package does not contain executables or bundled binaries, or I explained why they are required below.
- [x] The plugin README includes setup steps, usage instructions, required APIs or credentials, connection requirements, and the source repository link.
- [x] The plugin includes `PRIVACY.md` or a hosted privacy policy, and `manifest.yaml` references it.
- [x] All user-facing text is primarily in English, with any localized README files following the [i18n guidance](https://docs.dify.ai/en/develop-plugin/features-and-specs/plugin-types/multilingual-readme).

## Security and privacy notes

- File handling: the Image Edit tool reads the bytes of user-provided input files and uploads them to `https://imagesv2.ai/api/v1/uploads` (JPEG, PNG, WebP, GIF, AVIF, HEIC; validated by magic bytes server-side).
- Outbound network: only `imagesv2.ai` and `r2.imagesv2.ai` (declared in `manifest.yaml` `network.domains`). No arbitrary URL fetching: the API only accepts image URLs hosted on imagesv2.ai.
- Credentials: the API key is sent only in the `Authorization` header to imagesv2.ai and is never logged or returned in tool output.
- No command execution, code execution, SQL, SSH, browser automation or payment actions. Users top up credits on the imagesv2.ai website, outside Dify.

## Local validation

```
dify plugin package ./imagesv2-dify-plugin            # dify-plugin-daemon CLI v0.6.15
python3 validator/validate-difypkg.py imagesv2-0.0.1.difypkg --output-dir ./report   # dify-marketplace-toolkit
```

Result: all blocking checks PASS (package_contents, package_secrets, package_binaries, manifest_metadata, readme_metadata, package_dependencies, python_compile). Warnings reviewed: `access_domains` (imagesv2.ai, declared), `python_safety` (Authorization header built for outbound requests only), `prohibited_financial_activity` (mentions of credit usage; the plugin performs no payments).

Functional test on self-hosted Dify Community Edition 1.20.0 (Docker), plugin installed from the `.difypkg` with remote debugging used during development, against a local imagesv2 API instance (mock image provider):

- Credential validation: a valid key is accepted; an unknown key is rejected with `invalid_api_key`.
- GPT Image 2 Text to Image in a workflow: 1:1 (1024x1024) and 2:3 (1024x1536) jobs created, polled to success, image files returned to Dify, credits charged at web prices.
- GPT Image 2 Image Edit in a workflow: an uploaded JPEG is read from Dify, uploaded to the imagesv2 account, used as `image_urls`; job succeeded.
- Insufficient credits: the tool node fails with `insufficient_credits` and a top-up link.
- Template workflow (start, two LLM prompt writers, two Text to Image nodes, end) runs end to end.
- Self-hosted note: Image Edit needs `FILES_URL` set on the Dify API service (documented in the README).
- Live API check: one real `gpt-image-2` low quality generation against `https://imagesv2.ai/api/v1` with a production key succeeded, was polled to completion and charged 10 credits; a revoked key returns 401.

## Reviewer notes

- Limitation: tested on Dify Community Edition 1.20.0 only. Not yet tested on Dify Cloud; the plugin uses only standard tool APIs and outbound HTTPS to imagesv2.ai.

- `IMAGESV2_API_BASE` environment variable exists only to point the client at a local development server; production users never set it.
- API documentation: https://imagesv2.ai/gpt-image-2-api
