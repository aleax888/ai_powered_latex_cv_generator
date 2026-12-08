# How to Write CV Data

CV data is stored in JSON files. Each field can define a `_type` that determines how the value is processed before being passed to the LaTeX templates.

The following field types are supported.

## Summary

| Type | Description |
|---|---|
| `raw` | Returns the value without additional processing |
| `date` | Formats a single date |
| `time_range` | Formats a date range or an ongoing period |
| `hyperlink` | Generates a LaTeX hyperlink |
| `inline_list` | Processes each value using a configurable template |
| `joined_list` | Joins multiple values into a single string |
| `snippet_list` | Renders multiple items using a reusable LaTeX snippet |
| `_prompt` | Optionally uses the local AI model to rewrite a field |
| `_selection_prompt` | Optionally selects list items by index without rewriting their contents |

## Projects

Project entries use `projects_list` and the `project_entry.snippet.tex` snippet. Each entry supports a project name, technology stack, short description, description, time range, and a list of related posts or links. Fields can use the standard resolvers, such as `joined_list`, `time_range`, and `hyperlink`.

```json
{
    "projects_list": {
        "_type": "snippet_list",
        "_snippet": "project_entry.snippet.tex",
        "items": [
            {
                "name": "Project name",
                "tech_stack": {
                    "_type": "joined_list",
                    "values": ["Python", "Jinja2"]
                },
                "description": "A short project description.",
                "short_description": "A concise summary of the project.",
                "time_range": {
                    "_type": "time_range",
                    "begin": "2025-01-15",
                    "end": null
                },
                "post_list": {
                    "_type": "joined_list",
                    "resolve": true,
                    "values": [
                        {
                            "_type": "hyperlink",
                            "url": "https://example.com/project",
                            "text": "Project page"
                        }
                    ]
                }
            }
        ]
    }
}
```

The generated section is `projects.tex`; include it in `latex/cv.tex` to render it in the CV.


## `raw`

The default field type. Returns the value directly without any additional processing.

```json
{
    "position": "Full-Stack Software Engineer"
}
```

You can also explicitly define the type:

```json
{
    "_type": "raw",
    "value": "Full-Stack Software Engineer"
}
```


## `date`

Formats a date using the project's date formatter.

```json
{
    "_type": "date",
    "date": "2026-01-15"
}
```


## `time_range`

Represents a period with a start and optional end date.

```json
{
    "_type": "time_range",
    "begin": "2026-01-15",
    "end": "2026-07-15"
}
```

If end is null, the field is rendered as Present.

You can also customize the separator between the dates:

```json
{
    "_type": "time_range",
    "template": " - ",
    "begin": "2026-01-15",
    "end": null
}
```


## `hyperlink`

Creates a LaTeX hyperlink using the provided URL and display text.

```json
{
    "_type": "hyperlink",
    "url": "https://example.com",
    "text": "Example"
}
```

This is rendered as a LaTeX \href command.


## `inline_list`

Processes a list of values using a configurable template for each item.

```json
{
    "_type": "inline_list",
    "values": [
        "Python",
        "FastAPI",
        "PostgreSQL"
    ]
}
```

By default, each item is processed using: \item {value}

You can provide a custom template:

```json
{
    "_type": "inline_list",
    "template": "* {value}",
    "values": [
        "Python",
        "FastAPI",
        "PostgreSQL"
    ]
}
```


## `joined_list`

Joins multiple values into a single string using a separator.

```json
{
    "_type": "joined_list",
    "values": [
        "Flutter",
        "FastAPI",
        "PostgreSQL"
    ]
}
```

The default separator is •.

You can customize it:

```json
{
    "_type": "joined_list",
    "separator": ", ",
    "values": [
        "Flutter",
        "FastAPI",
        "PostgreSQL"
    ]
}
```

If resolve is enabled, each value is resolved recursively before being joined.

```json
{
    "_type": "joined_list",
    "resolve": true,
    "separator": " • ",
    "values": [
        {
            "_type": "date",
            "date": "2026-01-15"
        },
        {
            "_type": "date",
            "date": "2026-07-15"
        }
    ]
}
```


## `snippet_list`

Renders a list of items using a reusable LaTeX snippet.

The `_snippet` field specifies the snippet file to use, while each object inside `items` contains the variables passed to the snippet.

```json
{
    "_type": "snippet_list",
    "_snippet": "experience_entry.snippet.tex",
    "items": [
        {
            "position": "Full-Stack Software Engineer",
            "company": {
                "_type": "hyperlink",
                "url": "https://example.com",
                "text": "Example"
            },
            "location": "AREQUIPA, PERÚ",
            "time_range": {
                "_type": "time_range",
                "begin": "2026-01-15",
                "end": "2026-07-15"
            }
        }
    ]
}
```

Each variable inside the snippet is resolved using the corresponding field type before being passed to the Jinja2 template.

For example, a company field with _type: "hyperlink" is resolved into a LaTeX hyperlink before being rendered by the snippet.

To select list entries with AI while preserving their original content, add `_selection_prompt` to a `snippet_list` or `inline_list` object. The list must use `items` or `values`. The prompt must return zero-based indexes in a `selected_indices` array. The resolver validates the indexes and returns the corresponding original entries unchanged.

```json
{
    "experience_list": {
        "_type": "snippet_list",
        "_snippet": "experience_entry.snippet.tex",
        "_selection_prompt": "select_relevant_experiences",
        "items": []
    }
}
```


## AI-Powered Fields

Any supported field can optionally use the `_prompt` property to rewrite its content with the local AI model. Use `_selection_prompt` when the model should choose list entries without changing their content.

```json
{
    "_type": "inline_list",
    "_selection_prompt": "select_relevant_bullet_points",
    "values": [
        "Developed a cross-platform application using Flutter.",
        "Implemented backend services using FastAPI."
    ]
}
```

The `_prompt` value corresponds to a prompt file located in the configured prompts directory: `resources/prompts/`

The prompt receives the field data and the job offer as context. The local Ollama model then rewrites the content according to the prompt.

This feature is optional. If _prompt is not specified, the field is processed normally according to its _type.

## ATS Keyword Layer

The optional `ats_profile` section generates job-specific search terms from a candidate evidence base and the configured job offer. The template places the white text in a zero-height vertical box, so it remains in the PDF text layer without adding a line or paragraph to the visible layout. It can still be exposed when someone selects or inspects the PDF text.

Keep `verified_skills`, `verified_experience`, and `verified_education` limited to information supported by the candidate's actual CV data. The `ats_keywords` prompt may use exact spelling and capitalization from the job offer when it matches that evidence; it must not add unsupported versions, credentials, or skills.

Configure the section in `resources/data/ats_profile.json` using the structure in [`docs/examples/data/ats_profile.json`](../examples/data/ats_profile.json). The pipeline renders it through `resources/templates/ats_profile.template.tex` and includes it from `latex/cv.tex`.
