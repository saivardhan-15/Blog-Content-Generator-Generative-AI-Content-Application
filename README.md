# Blog-Content-Generator-Generative-AI-Content-Application

Bloggenesis is a small Streamlit application that generates blog drafts with a locally run language model. It uses `llama-cpp-python` to run a quantized Qwen2.5 1.5B Instruct model, so inference happens on the computer running the app rather than through a hosted AI API.

## Features

- Generate a blog draft from a topic.
- Choose a target audience: Researcher, Data Scientist, Common People, or Student.
- Choose a topic domain to guide the writing.
- Select a target length from 100 to 450 words.
- View the generated draft as it streams, then download it as a Markdown file.
- See basic generation metrics, including elapsed time, word count, words per second, and system RAM usage.
- Stop generation and keep the partial draft, or clear the current output.

## Requirements

- Python 3.10 or newer is recommended.
- The Qwen2.5 1.5B Instruct model in GGUF format, quantized as Q4_K_M.
- Enough available memory to load the model. The exact requirement depends on the operating system and other running applications.

The model weights are not included in this repository. Obtain a compatible GGUF model and save it at this exact path:

```text
models/qwen2.5-1.5b-instruct-q4_k_m.gguf
```

Only use model files you are authorized to download and use. The application currently runs inference on the CPU; it sets a context window of 1,024 tokens and uses up to four physical CPU cores.

## Setup

Clone the repository and enter its folder:

```bash
git clone https://github.com/saivardhan-15/Blog-Content-Generator-Generative-AI-Content-Application.git
cd Blog-Content-Generator-Generative-AI-Content-Application
```

Create and activate a virtual environment:

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS or Linux**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Place the model file at the path above, then launch the app:

```bash
streamlit run app.py
```

Streamlit will print a local URL (usually `http://localhost:8501`) to open in your browser.

## Using the app

1. Enter a blog topic.
2. Select the target word count, audience, and topic domain.
3. Select **Generate Blog** and wait for the local model to produce the draft.
4. Download the result as a `.md` file, or clear it before starting another draft.

The generated draft is formatted with a title and concise paragraphs. Review and fact-check generated text before publishing.

## Troubleshooting

- **Model file not found:** Confirm the filename and location are exactly `models/qwen2.5-1.5b-instruct-q4_k_m.gguf`, relative to the project root.
- **Dependency installation fails:** `llama-cpp-python` may need a compatible prebuilt wheel or a local C/C++ build toolchain for your platform.
- **Generation is slow or memory is limited:** CPU inference speed depends on your hardware. Close other memory-intensive applications or use a machine with more available RAM.
