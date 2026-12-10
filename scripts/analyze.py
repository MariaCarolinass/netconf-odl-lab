"""Resuma as medições RESTCONF e gere um gráfico opcional com Matplotlib."""

import argparse
import csv
import json
from math import ceil, isfinite, nan
from pathlib import Path
from statistics import mean, median


def operation_stats(rows):
    attempted = [row for row in rows if row["elapsed_ms"]]
    successful = [float(row["elapsed_ms"]) for row in attempted if row["success"] == "1"]
    if any(not isfinite(value) or value < 0 for value in successful):
        raise ValueError("Latência inválida no CSV.")
    stats = {
        "attempted": len(attempted),
        "successful": len(successful),
        "failed": len(attempted) - len(successful),
        "skipped": len(rows) - len(attempted),
        "success_rate": len(successful) / len(attempted) if attempted else None,
    }
    if successful:
        stats.update(mean_ms=mean(successful), median_ms=median(successful),
                     p95_ms=sorted(successful)[ceil(0.95 * len(successful)) - 1])
    return stats


def summarize(rows):
    if not rows:
        raise ValueError("CSV sem operações medidas.")
    index = {(row["iteration"], row["operation"]): row for row in rows}
    if len(index) != len(rows):
        raise ValueError("CSV com operação duplicada no mesmo ciclo.")
    iterations = sorted({int(row["iteration"]) for row in rows})
    if iterations != list(range(1, len(iterations) + 1)):
        raise ValueError("O CSV precisa registrar os ciclos sequenciais a partir de 1.")
    for row in rows:
        if row["operation"] not in {"PUT", "GET"} or row["success"] not in {"0", "1"}:
            raise ValueError("Operação ou resultado inválido no CSV.")
    confirmed = 0
    incomplete = 0
    for cycle in iterations:
        put = index.get((str(cycle), "PUT"), {})
        get = index.get((str(cycle), "GET"), {})
        confirmed += put.get("success") == get.get("success") == "1"
        incomplete += not put.get("elapsed_ms") or not get.get("elapsed_ms")
    return {
        "run_id": rows[0]["run_id"],
        "first_request_utc": rows[0]["utc_timestamp"],
        "last_request_utc": rows[-1]["utc_timestamp"],
        "measurement": "Tempo de ida e volta RESTCONF local em milissegundos",
        "p95_method": "nearest rank (ceil(0.95 * N))",
        "cycles": {"attempted": len(iterations), "confirmed": confirmed,
                   "incomplete": incomplete, "consistency": confirmed / len(iterations)},
        "operations": {
            verb: operation_stats([row for row in rows if row["operation"] == verb])
            for verb in ("PUT", "GET")
        },
        "all_operations": operation_stats(rows),
    }


def plot(path, rows, summary):
    from matplotlib.figure import Figure

    figure = Figure(figsize=(8.4, 4.6), layout="constrained")
    ax = figure.subplots()
    for verb, color, marker in (("PUT", "#275798", "o"), ("GET", "#b24d28", "s")):
        selected = [row for row in rows if row["operation"] == verb]
        if not any(row["success"] == "1" for row in selected):
            continue
        ax.plot([int(row["iteration"]) for row in selected],
                [float(row["elapsed_ms"]) if row["success"] == "1" else nan for row in selected],
                label=verb, color=color, marker=marker, markersize=3.6, linewidth=1.4)
    if not ax.lines:
        raise ValueError("Nenhuma operação bem-sucedida para plotar.")
    figure.suptitle("Tempo de ida e volta RESTCONF por ciclo")
    ax.set(xlabel="Ciclo medido", ylabel="Latência (ms)", ylim=(0, None),
           xlim=(0.5, summary["cycles"]["attempted"] + 0.5))
    ax.xaxis.get_major_locator().set_params(integer=True)
    ax.grid(axis="y", alpha=0.24)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    date = summary["first_request_utc"][:10]
    ax.set_title(f"{date} · {summary['run_id']} · metrics.csv", loc="left", fontsize=8)
    figure.savefig(path, dpi=200)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--plot", action="store_true", help="Gere latency.png com Matplotlib.")
    args = parser.parse_args()
    try:
        with (args.run / "metrics.csv").open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        summary = summarize(rows)
        (args.run / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
                                              encoding="utf-8")
        if args.plot:
            plot(args.run / "latency.png", rows, summary)
    except ImportError:
        parser.exit(1, "Gráfico indisponível. Instale Matplotlib no ambiente local ou omita --plot.\n")
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Análise interrompida. {error}\n")


if __name__ == "__main__":
    main()
