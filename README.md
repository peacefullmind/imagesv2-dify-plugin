# imagesv2 - GPT Image 2 AI Image Generator for Dify

Generate product photos, ad creatives, posters and illustrations inside your Dify apps and workflows with **GPT Image 2**, GPT Image 2.5 / 2.6, Nano Banana and Seedream, powered by [imagesv2.ai](https://imagesv2.ai/?utm_source=dify).

- **Text to Image**: turn a prompt into one to four images.
- **Image Edit**: upload product shots or references and place them in a new scene, swap backgrounds, restyle or combine photos.
- One API key, pay-as-you-go credits, the same prices as the imagesv2.ai web app. No separate model accounts to set up.

## Setup

1. Create a free account at [imagesv2.ai](https://imagesv2.ai/?utm_source=dify).
2. Open [Settings > API Keys](https://imagesv2.ai/settings/apikeys?utm_source=dify), click **Create** and copy the key (starts with `sk-`).
3. In Dify, install **imagesv2** from the Marketplace, open **Tools > imagesv2 > Authorize**, paste the key and save. The key is checked against your account balance.
4. Add the **GPT Image 2 Text to Image** or **GPT Image 2 Image Edit** tool to an Agent, Chatflow or Workflow.

New accounts get 3 trial credits, enough for one image at Low quality (the default) with a GPT Image model. Images from accounts without a purchase carry a small watermark; any [credit pack](https://imagesv2.ai/pricing?utm_source=dify) removes it.

## Connection requirements

- Outbound HTTPS from the Dify plugin runtime to `imagesv2.ai` (API) and `r2.imagesv2.ai` (generated image files).
- An imagesv2.ai API key with available credits. No other model provider accounts are needed.
- Generation is asynchronous; the tool polls for up to 5 minutes, so keep the Dify plugin request timeout at 360 seconds or more on self-hosted installs.
- Image Edit on self-hosted Dify: set `FILES_URL` (for example `http://your-dify-host`) in the API service environment so the plugin can read uploaded files. Without it Dify passes relative file links and the tool reports "Invalid file URL".

## Tools

### GPT Image 2 Text to Image

| Parameter | Description |
| --- | --- |
| Prompt | What to create. Be specific about subject, setting, lighting, style and any text to render. |
| Model | GPT Image 2 (default), GPT Image 2.6 Flare / Sunburst, GPT Image 2.5 Flare / Sunburst, Nano Banana 2.1, Nano Banana Pro, Seedream 5.5 |
| Aspect ratio | 1:1, 3:2, 2:3 or Auto |
| Quality | Low (default), Medium, High (GPT Image models) |
| Number of images | 1 to 4 (GPT Image models) |
| Transparent background | PNG with alpha (GPT Image models) |

### GPT Image 2 Image Edit

Same options plus **Input images** (up to 9 files). The images are uploaded to your imagesv2.ai account and used as references.

### Outputs

Each tool returns the generated image files, plus a JSON message with `image_urls`, `task_id`, `model`, `credits_cost` and `watermarked`. Image URLs are permanent links you can pass to later nodes.

## Pricing

Credits per image at default settings: GPT Image 2 low 10 / medium 30 / high 110, GPT Image 2.6 from 20, Nano Banana 2.1 20, Nano Banana Pro 70, Seedream 5.5 10. Editing adds a small surcharge per reference image. Failed generations are refunded automatically. Full price list: [API docs](https://imagesv2.ai/gpt-image-2-api?utm_source=dify).

## Troubleshooting

- `invalid_api_key`: the key was deleted or mistyped. Create a new one in [Settings > API Keys](https://imagesv2.ai/settings/apikeys?utm_source=dify).
- `insufficient_credits`: on a new account, set Quality to Low and Number of images to 1 to use the 3-credit first image. Otherwise top up on the [pricing page](https://imagesv2.ai/pricing?utm_source=dify).
- `rate_limited`: more than 20 generation requests per minute on one key. Wait and retry.
- Slow responses: high quality GPT Image 2 can take up to about 2 minutes per image.

## Links

- Website: [imagesv2.ai](https://imagesv2.ai/?utm_source=dify)
- API documentation: [imagesv2.ai/gpt-image-2-api](https://imagesv2.ai/gpt-image-2-api?utm_source=dify)
- Source code: [github.com/peacefullmind/imagesv2-dify-plugin](https://github.com/peacefullmind/imagesv2-dify-plugin)
- Privacy policy: [PRIVACY.md](PRIVACY.md) and [imagesv2.ai/privacy-policy](https://imagesv2.ai/privacy-policy)
- Support: support@imagesv2.ai
