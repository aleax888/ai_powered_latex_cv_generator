# How to Create a New Template

To create a new template, write your LaTeX code and use Jinja2 syntax for dynamic content.

The project uses custom delimiters for Jinja2:

| Type      | Start | End   |
| --------- | ----- | ----- |
| Variables | `<<`  | `>>`  |
| Blocks    | `<#`  | `#>`  |
| Comments  | `<##` | `##>` |

### Example

```latex
<## Section title ##>
\cvsection{Experience}

<## Content ##>
\begin{cventries}
<# for experience in experience_list #>
    << experience | indent (4) >>
<# endfor #>
\end{cventries}
```

Use these delimiters whenever you need to insert dynamic data or control the rendering logic of your LaTeX template.

When creating a new template, make sure the variables and data structures used by the template match the JSON data provided to the application.

# How to Create a New Snippet

Snippets work similarly to templates. Create a LaTeX snippet and use the project's Jinja2 custom delimiters to insert dynamic content.

### Example

```latex
\cventry{<< position >>}{<< company >>}{<< location >>}{<< time_range >>}
{
    << tech_stack >>
    \vspace{0.5cm}
    \begin{cvitems}
    <#- for bullet_point in bullet_point_list #>
        << bullet_point >>
    <#- endfor #>
    \end{cvitems}
}
```

Snippets can be used to define reusable pieces of LaTeX code that are rendered dynamically using the data provided by the application.

Make sure that the variables used in the snippet match the available data structures in your JSON files.