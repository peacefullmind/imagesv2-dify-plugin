# Product Ad Image Generator (Dify workflow template)

Inputs: product name, selling points, style. Two LLM nodes write an image prompt each, then the imagesv2 **GPT Image 2 Text to Image** tool renders a square product main image (1:1) and a portrait social ad creative (2:3) with a headline.

- `product-ad-image-generator.src.yml`: template source. Replace `__LLM_PROVIDER__` / `__LLM_MODEL__` / `__LLM_PLUGIN__` with your LLM and `__IMAGESV2_PLUGIN__` with the installed plugin identifier, or import it in Dify Studio and pick the models there.
- `product-ad-image-generator.local-test.*`: the version exported after an end-to-end run on self-hosted Dify 1.20 (it uses a local mock LLM, so switch the LLM nodes to your own model after import).

Get an API key at https://imagesv2.ai/settings/apikeys?utm_source=dify. More product image tools: https://gptimage25.app/?utm_source=dify
