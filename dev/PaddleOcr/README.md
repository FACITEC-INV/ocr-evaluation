# PaddleOCR-VL-1.6

`api.py` and `app.py` select `PaddleOCRVL(pipeline_version="v1.6")`. The experiment author confirmed the model identifier `PaddlePaddle/PaddleOCR-VL-1.6`, recorded in `model_registry.json`. Use a dedicated GPU environment with a PaddleOCR version supporting that pipeline, its compatible framework dependencies, FastAPI, Uvicorn, python-multipart, and fuzzywuzzy. Validate installation and model loading on the target server.

```sh
uvicorn api:app --host 127.0.0.1 --port 8000
```

The API returns `json`, a list of entries with `parsed_texts` and `markdown_texts`, plus benchmark metrics. Structured fields use the English schema documented in the root README. Prediction output is consumed inside the timed interval. Temporary uploaded images are removed after processing.

For local inference, provide a private image at the path configured in `app.py`, then run `python app.py`. Local-script markdown exclusions differ from the API's configuration, as specified in those files.

Historical results remain unchanged. Store measurements from a new checkpoint in a separate output directory and update evaluator labels and paths explicitly. The historical experiment evaluator uses `resultado/paddleocr` and does not infer checkpoint versions.

No model download or GPU inference is implied by unit or syntax checks. See [shared instructions](../README.md).
