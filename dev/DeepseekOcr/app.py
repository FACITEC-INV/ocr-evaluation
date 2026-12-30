from inference_config import MODEL, engine_options, generation_limit

# -----------------------------
# ocr_run.py
# -----------------------------
from vllm import LLM, SamplingParams
from vllm.model_executor.models.deepseek_ocr import NGramPerReqLogitsProcessor
from PIL import Image
from ci_parser import CIParser

# -----------------------------
# Initialize models
# -----------------------------
# DeepSeek OCR 2
llm = LLM(
    model=MODEL,
    **engine_options(),
    enable_prefix_caching=False,
    mm_processor_cache_gb=0,
    logits_processors=[NGramPerReqLogitsProcessor]
)

# Identity document parser
parser = CIParser()

# -----------------------------
# Prepare image and prompt
# -----------------------------
image_path = "input2/m02.jpg"
image_1 = Image.open(image_path).convert("RGB")

prompt = "<image>\n<|grounding|>Convert the document to markdown."
model_input = [
    {
        "prompt": prompt,
        "multi_modal_data": {"image": image_1}
    }
]

sampling_param = SamplingParams(
    temperature=0.0,
    max_tokens=generation_limit(),
    extra_args=dict(
        ngram_size=30,
        window_size=90,
        whitelist_token_ids={128821, 128822},  # whitelist: <td>, </td>
    ),
    skip_special_tokens=False,
)

# -----------------------------
# Run OCR
# -----------------------------
try:
    model_outputs = llm.generate(model_input, sampling_param)
except Exception as e:
    print(f"OCR generation error: {e}")
    model_outputs = []

# -----------------------------
# Parse results
# -----------------------------
all_results = []

for output in model_outputs:
    # Extract OCR text
    ocr_text = output.outputs[0].text

    # Parse using CIParser
    parsed = parser.parse(ocr_text)
    all_results.append({"raw": ocr_text, "parsed": parsed})

# -----------------------------
# Display structured results
# -----------------------------
for idx, person in enumerate(all_results, start=1):
    print(f"\n--- Person {idx} ---")
    for k, v in person.items():
        print(f"{k}: {v}")

# -----------------------------
# Close models
# -----------------------------
llm.shutdown()
parser.close()