# DeepSeek-OCR 2

`api.py` and `app.py` use `deepseek-ai/DeepSeek-OCR-2`. The API returns a `json` list containing `raw`, `parsed`, and output diagnostics, together with benchmark metrics, the model name, and configuration.

Use a dedicated GPU environment with compatible vLLM, PyTorch, Pillow, FastAPI, Uvicorn, python-multipart, and fuzzywuzzy. The existing integration targets the vLLM offline recipe and imports `NGramPerReqLogitsProcessor` from its DeepSeek module. Dependency and checkpoint compatibility must be checked on the inference server.

```sh
uvicorn api:app --host 127.0.0.1 --port 8000
```

For local inference, provide your own image at the path configured in `app.py`, then run `python app.py`. Input images are not distributed.

## Sequential inference configuration

`inference_config.py` is shared by the API and local script. Defaults use one GPU, one image per prompt, one concurrent sequence, a vLLM memory fraction of 0.85, and a maximum of 8192 generated tokens. Environment overrides:

- `DEEPSEEK_GPU_MEMORY_UTILIZATION`
- `DEEPSEEK_MAX_NUM_SEQS`
- `DEEPSEEK_MAX_TOKENS`

Restart the API after changing variables. Smaller token limits may truncate documents and do not guarantee faster responses. Memory and concurrency settings are local choices, not a guarantee against out-of-memory errors. The grounding prompt, temperature, n-gram processor, and benchmark procedure remain unchanged.

## Diagnostics and evaluation

The client prints the request URL, HTTP status, and full response body. It rejects incompatible responses rather than silently saving empty dictionaries. Diagnostics include raw character count, finish reason, grounding-tag presence, and empty parsed fields. Raw text without grounding tags can produce empty parsed fields because the parser expects tagged text.

The experiment author confirmed `deepseek-ai/DeepSeek-OCR-2` for the published results. Public labels now use DeepSeek-OCR 2, with legacy input aliases supported by `model_registry.json`. Local experiment paths retain `resultado/deepseek`. Store future checkpoint runs separately; the current relabeling does not recalculate existing results.

Model loading and real GPU inference require target-server validation. See [shared instructions](../README.md).
