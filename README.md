# CV Generator — Documentación del Proyecto

Pipeline para generar un CV en LaTeX de forma automatizada usando Python y Jinja2.

---

## Estructura del proyecto

```
cv-generator/
│
├── data/                        # JSONs de cada sección del CV
│   ├── summary.json
│   ├── experience.json
│   ├── education.json
│   ├── skills.json
│   └── writing.json
│
├── templates/                   # Plantillas LaTeX principales
│   ├── cv.tex                   # Plantilla raíz que ensambla secciones
│   ├── experience.tex
│   ├── education.tex
│   ├── skills.tex
│   ├── writing.tex
│   └── snippets/                # Sub-plantillas para items de listas
│       ├── cventry.tex
│       ├── cveducation.tex
│       ├── cvskill.tex
│       └── cvwriting.tex
│
├── output/                      # Archivos generados (no versionar)
│
├── services/
│   ├── jinja_service.py         # Renderizado de plantillas
│   └── data_service.py          # Carga y resolución de JSONs
│
└── README.md
```

---

## Servicios

### `Jinja2Service`

Gestiona el entorno Jinja2 y expone los métodos del pipeline.

- **Delimitadores:** `<< variable >>` (en lugar de `{{ }}` para evitar conflictos con LaTeX)
- **`render(template_dir, template_file, variables)`** → `str`
- **`save(content, output_dir, output_file)`** → `Path`
- **`render_and_save(...)`** → método principal del pipeline, combina los dos anteriores

### `DataService`

Carga un JSON de sección y resuelve cada campo al string que Jinja2 necesita.

- **`load(json_file, template_dir)`** → `dict` listo para pasar a `Jinja2Service`
- Los campos sin `_type` se pasan como strings directamente
- Los campos con `_type` se resuelven según su tipo (ver sección de tipos)

**Uso del pipeline:**
```python
variables = DataService.load(Path("data/experience.json"), Path("templates"))
Jinja2Service.render_and_save(
    template_dir=Path("templates"),
    template_file="experience.tex",
    variables=variables,
    output_dir=Path("output"),
    output_file="experience.tex",
)
```

---

## Reglas para escribir Templates

### Plantillas principales (`templates/*.tex`)

- Usan `<< variable >>` como marcas de sustitución
- Cada marca debe coincidir exactamente con una key del JSON de su sección
- El contenido que reemplace la marca ya llega renderizado desde `DataService`

```latex
% ✅ Correcto
\begin{cventries}
    << experience >>
\end{cventries}

% ❌ Incorrecto — no anidar marcas dentro de marcas
\begin{cventries}
    << << experience >> >>
\end{cventries}
```

### Snippets (`templates/snippets/*.tex`)

- Son sub-plantillas para un único item de una lista
- Sus marcas deben coincidir con las keys de cada objeto dentro de `"items"` en el JSON
- El nombre del archivo del snippet debe declararse en el JSON bajo `"snippet"`
- No deben contener lógica de iteración — esa responsabilidad es del `DataService`

```latex
% templates/snippets/cventry.tex
\cventry
{<< position >>}
{\href{<< company_link >>}{<< company_name >>}}
{<< location >>}
{<< begin_date >> • << end_date >>}
{
    \begin{cvitems}
        << point_list >>
    \end{cvitems}
}
```

> **Nota:** Los separadores hardcodeados en el snippet (como ` • ` entre fechas) son válidos
> cuando el separador es fijo por diseño. Usar `joined_template_list` cuando el separador
> debe ser configurable por dato.

---

## Reglas para escribir JSONs

### Principio general

Cada JSON corresponde a una sección del CV. Sus keys deben coincidir con las marcas
de la plantilla de esa sección. El valor de cada key puede ser:

- Un **string directo** (se transcribe tal cual)
- Un **objeto con `_type`** (se resuelve según las reglas del tipo)

```json
{
  "marca_simple": "valor directo",
  "marca_compleja": {
    "_type": "tipo_de_resolución",
    ...
  }
}
```

---

### Tipos disponibles

#### `raw`

Para cuando el valor necesita estar envuelto en un objeto pero es un string simple.
Equivalente a escribir el string directamente; preferir la forma directa.

```json
"nombre": { "_type": "raw", "value": "Juan Pérez" }

// Equivalente (forma preferida):
"nombre": "Juan Pérez"
```

---

#### `inline_list`

Lista de items donde cada uno se formatea con un patrón y se separa por salto de línea.
Usar para listas de items en bloque, como los puntos de experiencia laboral.

**Campos:**
- `"template"`: patrón de formato; usa `{value}` como placeholder
- `"values"`: lista de strings

```json
"point_list": {
  "_type": "inline_list",
  "template": "\\item {value}",
  "values": [
    "Diseñé el sistema de CI/CD",
    "Reduje el tiempo de build en 40%"
  ]
}
```

**Output generado:**
```
\item Diseñé el sistema de CI/CD
\item Reduje el tiempo de build en 40%
```

---

#### `joined_list`

Lista de strings simples unidos por un separador configurable.
Usar para listas en línea donde cada item no necesita formato propio.

**Campos:**
- `"separator"`: string separador
- `"values"`: lista de strings

```json
"skill_name_list": {
  "_type": "joined_list",
  "separator": " • ",
  "values": ["Python", "SQL", "Bash"]
}
```

**Output generado:**
```
Python • SQL • Bash
```

---

#### `joined_template_list`

Lista de items donde cada uno tiene múltiples variables y se formatea con un patrón,
luego se une con un separador. Usar para listas en línea con items estructurados.

**Campos:**
- `"template"`: patrón con marcas `<< variable >>` por cada variable del item
- `"separator"`: string separador
- `"items"`: lista de objetos con las variables del patrón

```json
"post_list": {
  "_type": "joined_template_list",
  "template": "\\href{<< post_link >>}{<< platform_name >>}",
  "separator": " • ",
  "items": [
    { "post_link": "https://medium.com/...", "platform_name": "Medium" },
    { "post_link": "https://dev.to/...",    "platform_name": "Dev.to" }
  ]
}
```

**Output generado:**
```
\href{https://medium.com/...}{Medium} • \href{https://dev.to/...}{Dev.to}
```

---

#### `snippet_list`

Lista de items donde cada uno se renderiza usando un snippet LaTeX completo.
Es el tipo principal para secciones con estructura compleja (experiencia, educación, etc.).

**Campos:**
- `"snippet"`: nombre del archivo en `templates/snippets/`
- `"items"`: lista de objetos; las keys de cada objeto deben coincidir con las marcas del snippet
- Los valores dentro de cada item pueden ser cualquier tipo (resolución recursiva)

```json
"experience": {
  "_type": "snippet_list",
  "snippet": "cventry.tex",
  "items": [
    {
      "position": "Senior Developer",
      "company_name": "Acme Corp",
      "company_link": "https://acme.com",
      "location": "Remote",
      "begin_date": "Jan 2022",
      "end_date": "Present",
      "point_list": {
        "_type": "inline_list",
        "template": "\\item {value}",
        "values": ["Diseñé el sistema de CI/CD"]
      }
    }
  ]
}
```

---

## JSONs de cada sección

### `summary.json`
Sin estructura — valor directo.
```json
{ "summary": "Texto del resumen profesional." }
```

### `experience.json`
`snippet_list` → snippet `cventry.tex`. El campo `point_list` es `inline_list`.

### `education.json`
`snippet_list` → snippet `cveducation.tex`. El campo `description` es string directo.

### `skills.json`
`snippet_list` → snippet `cvskill.tex`. El campo `skill_name_list` es `joined_list`.

### `writing.json`
`snippet_list` → snippet `cvwriting.tex`. El campo `post_list` es `joined_template_list`.

---

## Guía para agregar una nueva sección

1. Crear `templates/nueva_seccion.tex` con las marcas `<< variable >>`
2. Si la sección tiene items, crear `templates/snippets/cvnuevo.tex`
3. Crear `data/nueva_seccion.json` respetando las reglas de tipos
4. Si los datos del item requieren un tratamiento no cubierto, agregar un nuevo `_type`
   en `DataService`: definir el handler y registrarlo en el dict `handlers`
5. Agregar la sección al pipeline principal

### Agregar un nuevo `_type` a `DataService`

```python
# 1. Definir el handler
@staticmethod
def _resolve_nuevo_tipo(field: dict, template_dir: Path) -> str:
    ...

# 2. Registrarlo en el dict handlers dentro de _resolve()
handlers = {
    ...
    "nuevo_tipo": DataService._resolve_nuevo_tipo,
}
```

---

## Convenciones

| Elemento | Convención |
|---|---|
| Nombres de archivos | `snake_case` |
| Keys en JSON | `snake_case`, deben coincidir exactamente con las marcas del template |
| Marcas en templates | `<< snake_case >>` con espacios internos |
| Snippets | prefijo `cv` + nombre descriptivo (`cventry.tex`, `cvskill.tex`) |
| Backslashes en JSON | escapar siempre (`\\item`, `\\href`) |
| Separadores fijos | hardcodear en el snippet |
| Separadores variables | usar `joined_list` o `joined_template_list` con `"separator"` |