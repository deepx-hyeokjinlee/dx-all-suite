<div align="center">

# dxstudio (Beta)

**DEEPX NPU development in one browser workspace — from model to running app, without the CLI.**

[![Docs](https://img.shields.io/badge/docs-Tech%20Docs-blue)](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/Installation_and_Launch/)
![Status](https://img.shields.io/badge/status-Beta-orange)

</div>

![The dxstudio hub — the prompt box, the tool cards, the DX-M1 widget and the "Measured on DX-M1" card.](img/hub.png)

dxstudio puts the DEEPX SDK into one web workspace: browse models, compile, run inference and
streaming pipelines, benchmark, monitor the NPU and build apps with an AI agent — all launched from a
single hub, in a multilingual UI.

- **Describe it, run it** — type a request in the hub. Studio suggests a tool route or an agent plan, and nothing runs until you choose.
- **Works without hardware** — every tool opens without an NPU or SDK and tells you what is missing, instead of showing made-up results.
- **No pip install step** — the base package uses only the Python standard library and sets itself up on first launch.

## What You Need

Studio sits inside `dx-all-suite`, next to `dx-runtime` and `dx-compiler`, and uses their SDKs for real work.

| | |
|---|---|
| **Open and browse every tool** | Python 3.8–3.14 only |
| **Compile models** | DX-COM (`dx-compiler`) |
| **Run NPU inference** | A DEEPX NPU with its driver, DX-RT, and prepared models in `dx-runtime/dx_app` |
| **Run dxstream pipelines** | System GStreamer and PyGObject, plus the DX-STREAM plugin and models (installed from dxstream → Setup) |
| **Live dxapp views (camera, RTSP, Graph Live)** | `xvfb`, `libxcb1` and Pillow (`python3-pil`) |
| **Graph Composer** | dxapp graph runners (`multi_model_graph_sync` / `multi_model_graph_async`); Pillow and `ffmpeg` for frame editing |
| **dxcloud on AWS** | The optional `boto3` extra and AWS credentials |

Full details → [Installation and Launch](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/Installation_and_Launch/)

## Quick Start

On Linux (Ubuntu 20.04–26.04 LTS, Debian 12 / 13) with Python 3.8–3.14:

```bash
cd dx-all-suite/dxstudio
./launcher.sh
```

Your browser opens to the hub (or open the address it prints). Wait for the boot screen to finish — it starts every tool for you.
Then click any tool on the hub. Options such as `--port` and `--no-browser` → [Development Guide](docs/development.md)

## Tools

| Tool | What it does | Guide |
|---|---|---|
| **dxapp** | NPU inference on images, video, camera or RTSP; Run Demo, live multi-stream, benchmark and compare, and Graph Composer for multi-model workflows | [Guide](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/DX_App/) |
| **dxstream** | Real-time GStreamer vision-AI pipelines with live playback (WebRTC, or MJPEG from another computer) | [Guide](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/DX_Stream/) |
| **dxmodelzoo** | Browse the DEEPX model catalog by task; inspect artifacts, examples and metrics | [Guide](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/DX_Model_Zoo/) |
| **dxcompiler** | ONNX → `.dxnn` with a config wizard, quantization tuning and diagnosis | [Guide](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/DX_Compiler/) |
| **dxedgeguide** | Recommends the NPU board and host for your workload from real benchmarks | [Guide](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/DX_EdgeGuide/) |
| **dxbenchmark** | Browse and compare NPU throughput, latency and multi-stream results | [Guide](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/DX_Benchmark/) |
| **dxmonitor** | Live NPU and system telemetry: temperature, clock, utilization, versions | [Guide](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/DX_Monitor/) |
| **dxagent** | Describe an NPU app in plain language and have a coding agent build it | [Guide](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/DX_Agent_Dev/) |
| **dxcloud** | DEEPX on AWS Marketplace and cloud ONNX → `.dxnn` compile | [Guide](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/DX_Edge_AWS/) |

The hub also opens the **SDK Library** (DEEPX docs and brochures in-app), a **chat assistant** for SDK
questions and a first-visit **Tutorial Mode** → [The Hub](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/The_Hub/)

## Module Names and Upgrades

Each tool uses the same `dx` name for its Python package, directory, page header and launcher route:
`dxapp`, `dxstream`, `dxmodelzoo`, `dxcompiler`, `dxedgeguide`, `dxbenchmark`, `dxmonitor`, `dxagent`, `dxcloud`.
For example, open `/dxedgeguide/` or run `python -m dxedgeguide.server`.

Existing launcher bookmarks (`/app`, `/stream`, `/zoo`, `/compiler`, `/planner`, `/benchmark`,
`/dx_monitor`, `/agent`, `/cloud`) continue to work and open the canonical route. Query parameters and
fragments are retained. Existing module results and state under `outputs` and `var` remain accessible,
and per-module chat history is copied on first use of the new name. Existing settings take precedence.

SDK directories such as `dx-runtime/dx_app`, `dx-runtime/dx_stream`, `dx-compiler` and `dx-modelzoo`
remain valid integration paths. Existing environment variable names also remain supported.

## Runtime Management

Studio can install and switch the DEEPX runtime (DX-RT and NPU driver) from **dxstream → Setup**,
using a pinned list of verified versions:

- Packages are installed only when you explicitly authorize it, and only after their SHA-256 digest matches.
- Studio never modifies `dx-runtime` sources, and rolls back to the previous verified runtime if validation fails.
- After installing or changing the driver, reboot, then run the **DX-Runtime Dependencies** and
  **NPU Linux Driver** steps in **Setup** again before starting inference.

How profiles, validation and rollback work → [Development Guide](docs/development.md#managed-runtime-profiles)

## Documentation & Support

- **User Guide** — [Installation and Launch](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/Installation_and_Launch/) · [The Hub](https://developer.deepx.ai/tech-docs/DX-AllSuite/ai-studio/The_Hub/) · one chapter per tool (see the Tools table above)
- **Developer Guide** — [Architecture](docs/architecture.md) (launcher, module servers, proxy, ports) · [Development](docs/development.md) (venv, env vars, i18n, runtime profiles) · [Testing](docs/testing.md) (test layers and gates)
- For technical questions, please ask in the DEEPX Developer Community: https://community.deepx.ai/c/support/5

Copyright © DEEPX Co., Ltd.
