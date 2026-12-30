# OCR services and batch clients

Start one server per model from its project directory:

```sh
uvicorn api:app --host 127.0.0.1 --port 8000
```

`POST /ocr/` accepts an image in multipart field `file`. `/benchmark/` is an alias for the same operation; `benchmark:app` imports the same service. Both return model-specific OCR output and a `benchmark` object with `load_time_s`, `gpu_load_peak_mb`, `inference_time_s`, and `gpu_inference_peak_mb`. Metrics also remain at the response root for compatibility.

From the repository root:

```sh
python test_deepseekocr/batch_ocr_to_csv.py --input /private/images --output /private/deepseek --api-url http://127.0.0.1:8000/ocr/
python test_mineru/batch_ocr_to_csv.py --input /private/images --output /private/mineru --api-url http://127.0.0.1:8000/ocr/
python test_paddleocr/batch_ocr_to_csv.py --input /private/images --output /private/paddleocr --api-url http://127.0.0.1:8000/ocr/
```

Alternatively run `ocr_benchmark.py` in the corresponding client directory. Explicit relative paths start at the working directory. Without options, input defaults to the repository's local `ci` directory and output to the client directory. Output directories are created automatically. Repeating a run replaces the CSV files in that output directory.

Clients retain the historical filenames `resultados.csv`, `resultados_raw.csv`, and `ocr_benchmark_TIMESTAMP.xlsx`, with `Resultados` and `Promedios` sheets. CSV field names are English. Failures are recorded and excluded from metric averages. Dependencies: `requests pandas openpyxl`.

Inference timing includes consuming PaddleOCR's lazy output and excludes field parsing. Model loading includes the parser. Without CUDA, reported GPU memory is zero. GPU observations cover the device and may include other processes. Inference peaks are sampled every 10 ms and subtract the memory observed before model loading. Despite their historical `_mb` names, values represent MiB. `gpu_load_peak_mb` represents the resident difference after loading, rather than the peak during loading. Earlier benchmarks that omitted parsing setup or lazy output consumption are not directly comparable.

DeepSeek clients print full REST response bodies, and PaddleOCR clients print raw OCR text. Those logs and all generated outputs may contain personal data; keep them private.

The evaluation tools are maintained only in [mediciones](../mediciones/README.md).
