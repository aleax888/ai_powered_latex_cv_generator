# AI-Powered LaTeX CV Generator

Generate professional CVs from JSON data using LaTeX, with the option to rewrite selected fields using a local AI model.

## Description

A flexible CV generator that creates professional resumes from structured JSON data using LaTeX.

The project separates content from presentation, allowing you to define your CV information in a simple JSON format and automatically generate a polished, consistent PDF through LaTeX. It also includes an AI-powered feature that uses ollama to rewrite selected sections of the CV, making it possible to tailor descriptions and professional experiences.

The goal of this project is to provide a reproducible and privacy-friendly workflow for generating and maintaining professional CVs, combining the flexibility of structured data, the quality of LaTeX-based document generation, and the capabilities of local AI.

![CV Preview](sample.png)

## Features
* Generate professional CVs from structured JSON data.
* Use LaTeX for consistent and customizable document formatting.
* Keep CV content and presentation logic separated.
* Rewrite selected fields using a locally hosted AI model.
* Customize descriptions and professional experiences with AI.
* Run the entire workflow locally for greater privacy and control.
* Easily adapt the generated CV to different profiles or use cases.


## Technologies

- Python
- Jinja2
- Ollama
- JSON
- LaTeX
- Batch Scripts

## Requirements

- [Python](https://www.python.org/downloads/) dependencies listed in [`requirements.txt`](requirements.txt).
- [LaTeX](https://www.latex-project.org/get/) installed and available in the system PATH.
- [Ollama](https://ollama.com/) installed with a local model ready to use (e.g. [`gemma4`](https://ollama.com/library/gemma4)).

## Installation

#### 1. Clone the repository:
```bash
git clone https://github.com/aleax888/ai_powered_latex_cv_generator
cd ai_powered_latex_cv_generator
```

#### 2. Create and activate a virtual environment:
```bash
python -m venv venv
# widows
venv\Scripts\activate
# linux/macos
source venv/bin/activate
```

#### 3. Install the Python dependencies:
```bash
pip install -r requirements.txt
```
  
> Make sure you have Python, LaTeX, and Ollama installed on your system.

## Configuration

Fill in the `.json` files with your own CV [data](resources\data) and copy and paste an [job offer](resources\job_offer.txt).

For a quick test, you can copy the example files provided in the [`docs/examples/data`](docs/examples/data/summary.json) directory and run the project with the sample data in `resources\data`.

If you want to customize the CV using your own LaTeX project or template, check the customization guide available in [`how_to_use_custom_latex_project.md`](docs\guides\how_to_use_custom_latex_project.md).



## Environment Variables

Copy the example:

```bash
cp .env.example .env
```

Configure the variables if is needed

| Variable            | Required | Description                                         | Example                   |
| ------------------- | -------- | --------------------------------------------------- | ------------------------- |
| `TEMPLATE_DIR`      | Yes      | Directory containing reusable LaTeX templates       | `resources/templates`     |
| `SNIPPETS_DIR`      | Yes      | Directory containing reusable LaTeX snippets        | `resources/snippets`      |
| `PROMPT_DIR`        | Yes      | Directory containing AI prompts                     | `resources/prompts`       |
| `DATA_DIR`          | Yes      | Directory containing CV data files                  | `resources/data`          |
| `OUTPUT_DIR`        | Yes      | Directory where generated LaTeX sections are stored | `latex/sections`          |
| `JOB_OFFER_PATH`    | Yes      | Path to the job offer file used for customization   | `resources/job_offer.txt` |
| `BUILD_HISTORY_DIR` | Yes      | Directory used to store build history               | `resources/build_history` |
| `OLLAMA_MODEL`      | Yes      | Ollama model used for AI-powered rewriting          | `gemma4`                  |
| `OLLAMA_HOST`       | Yes      | URL of the local Ollama server                      | `http://localhost:11434`  |

<!-- ========================================================= -->
<!-- 12. USO                                                    -->
<!-- ========================================================= -->

## Usage

Run the application from the project root:

```bash
python app/main.py
```

The application will generate or update the LaTeX files based on your configuration and data.

> After running the application, compile the LaTeX project to generate the final PDF if needed.

## Proyect structure
 
```text
ai_enhanced_cv/
├── app/
│   ├── debug/
│   ├── errors/
│   ├── format/
│   ├── services/
│   ├── tests/
│   ├── validations/
│   ├── config.py
│   ├── main.py
│   └── pipeline.py
├── docs/
│   ├── examples/
│   └── guides/
├── latex/
├── resources/
│   ├── build_history/
│   ├── data/
│   ├── prompts/
│   │   ├── bullet_point_list.prompt.md
│   │   └── summary.prompt.md
│   ├── snippets/
│   ├── templates/
│   └── job_offer.txt
├── .env
├── .gitignore
├── README.md
└── requirements.txt
```


| Directory / File           | Description                                                                   |
| -------------------------- | ----------------------------------------------------------------------------- |
| `app/`                     | Main application source code                                                  |
| `app/debug/`               | Debugging utilities and message definitions                                   |
| `app/errors/`              | Error handling                                                                |
| `app/format/`              | Data formatting utilities                                                     |
| `app/services/`            | Core services for AI, data management, field resolution, and Jinja2 rendering |
| `app/tests/`               | Automated tests                                                               |
| `app/validations/`         | Data validation logic                                                         |
| `app/config.py`            | Application configuration and environment variable handling                   |
| `app/main.py`              | Application entry point                                                       |
| `app/pipeline.py`          | Main CV generation pipeline                                                   |
| `docs/`                    | Project documentation                                                         |
| `docs/examples`            | Usage examples                                                                |
| `docs/guides`              | Customization and usage guides                                                |
| `latex/`                   | LaTeX project files and generated CV sections                                 |
| `resources/`               | Application resources and configuration files                                 |
| `resources/build_history/` | Build history                                                                 |
| `resources/data/`          | CV data files                                                                 |
| `resources/prompts/`       | AI prompts used for content rewriting                                         |
| `resources/snippets/`      | Reusable LaTeX snippets                                                       |
| `resources/templates/`     | Reusable LaTeX templates                                                      |
| `resources/job_offer.txt`  | Job offer content used for CV customization                                   |
| `.env`                     | Local environment configuration                                               |
| `.gitignore`               | Files and directories excluded from version control                           |
| `README.md`                | Project documentation                                                         |
| `requirements.txt`         | Python project dependencies                                                   |

## Architecture

The project follows a simple three-layer architecture:

```mermaid
flowchart LR
    A[Data<br/>JSON files]
    C[Rendering<br/>Jinja2 + LaTeX]
    A --> B{AI Enhancement?}
    B -->|Yes| E[Local LLM<br/>Ollama]
    B -->|No| C
    E --> C
    C --> D[Output<br>Generated CV PDF]
```

## Roadmap

- [x] Latex generation
- [x] AI enhancement
- [ ] Build history
- [ ] Testing


## Documentation

- [How to use a custom LaTeX project?](docs/guides/how_to_use_custom_latex_project.md)
- [How to create a new template or snippet?](docs/guides/how_to_create_a_new_template_or_snippet.md)
- [How to write data?](docs/guides/how_to_write_data.md)

## Acknowledgements

This project was inspired by and built upon the excellent work of [Awesome-CV](https://github.com/posquit0/Awesome-CV).

Special thanks to the authors and contributors of Awesome-CV for providing an outstanding LaTeX template for creating professional CVs.