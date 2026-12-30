"""Render descriptive figures using only the public numerical artifacts."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def render(artifacts, output):
    artifacts, output = Path(artifacts), Path(output)
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"svg.hashsalt": "ocr-evaluation", "font.size": 10})
    table = pd.read_csv(artifacts / "summaries/by_transformation.csv")
    for prefix in ["real", "synthetic"]:
        subset = table.loc[table.dataset.eq(prefix+"_augmented")]
        figure, axes = plt.subplots(1, 2, figsize=(12, 4.5), constrained_layout=True)
        for metric, axis, label in [("ned_overall", axes[0], "Mean NED (lower is better)"), ("EMA_overall", axes[1], "Exact field matches (%)")]:
            for model, part in subset.groupby("model", sort=True):
                part = part.sort_values("transformation")
                axis.plot(part.transformation, part[metric], marker="o", label=model)
            axis.set_ylabel(label); axis.set_xlabel("Transformation (mild severity)")
            axis.grid(alpha=.25); axis.set_ylim(bottom=0)
        axes[1].set_ylim(0, 100)
        axes[0].legend(fontsize=8)
        figure.suptitle(prefix.title()+" augmented documents: descriptive means")
        figure.savefig(output / (prefix+"_transformations.svg"), metadata={"Date": None})
        plt.close(figure)
    benchmarks = pd.read_csv(artifacts / "results/per_image_benchmarks.csv")
    benchmarks = benchmarks.loc[benchmarks.valid.eq(True)]
    figure, axes = plt.subplots(1, 2, figsize=(12, 4.5), constrained_layout=True)
    order = sorted(benchmarks.model.unique())
    for axis, metric, label in [(axes[0], "inference_time_s", "Inference time (seconds)"), (axes[1], "gpu_inference_peak_mb", "Device GPU peak (MiB)")]:
        axis.boxplot([benchmarks.loc[benchmarks.model.eq(model), metric] for model in order], tick_labels=order, showfliers=False)
        axis.set_ylabel(label); axis.grid(axis="y", alpha=.25)
    figure.suptitle("All base datasets: recorded per-image computational measurements")
    figure.savefig(output / "computational_performance.svg", metadata={"Date": None})
    plt.close(figure)
    for path in output.glob("*.svg"):
        path.write_text("\n".join(line.rstrip() for line in path.read_text(encoding="utf-8").splitlines())+"\n", encoding="utf-8")
    print("Generated three descriptive SVG figures; no new significance tests performed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts", type=Path, default=Path("artifacts"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/figures"))
    args = parser.parse_args()
    render(args.artifacts, args.output)
