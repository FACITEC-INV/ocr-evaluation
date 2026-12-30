# MinerU2.5-Pro OCR

`api.py` and `app.py` use `opendatalab/MinerU2.5-Pro-2605-1.2B` with `MinerUClient`, the `vllm-engine` backend, and `MinerULogitsProcessor`. Use a dedicated CUDA environment and verify dependency compatibility on the target server.

```sh
python -m pip install "mineru-vl-utils[vllm]" fastapi uvicorn python-multipart pillow pandas fuzzywuzzy
uvicorn api:app --host 127.0.0.1 --port 8000
```

`POST /ocr/` accepts multipart field `file` and returns `raw_text`, structured fields under `json`, and benchmark metrics. Structured fields use the English schema documented in the root README. `/benchmark/` is an alias of the same operation.

For local inference, provide your own image at `input/image.jpg`, then run `python app.py`. The script extracts OCR blocks, joins their text content, and parses identity fields. Input documents and sample identities are not distributed.

The checkpoint name is independent of MinerU product release numbering. Compatibility with installed `mineru-vl-utils` and vLLM versions must be checked on the server. Save new measurements separately and adapt the evaluator configuration before combining them with historical `resultado/mineru` results. The experiment author confirmed this checkpoint for the published results. Public labels use `MinerU2.5-Pro`; the old `MinerU2.5` family label remains a compatibility alias in `model_registry.json`.

See [shared instructions](../README.md) for metric definitions, privacy considerations, and clients. GPU loading and inference require separate validation.
