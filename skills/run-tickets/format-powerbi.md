# Power BI format guide (.pbip)

Use this guide only when the chosen tool is Power BI. Power BI Desktop runs on Windows only.

## Project structure

Official docs read on 2027-01-01: [Power BI Desktop projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview), [Report folder](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report), and [Semantic model folder](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset).

- **`<name>.pbip` (optional):** root pointer file; Desktop can also open `definition.pbir` directly.
- **`<name>.Report/`:** requires `definition.pbir` (pointing to the semantic model via `byPath`) and the `definition/` folder (PBIR). In it, `version.json`, `report.json` and `pages/<id>/page.json` are required, and each visual needs `pages/<id>/visuals/<id>/visual.json`. `pages/pages.json` (page order) is optional, but write it, or the pages may open in another order. Do not create `.pbi/`: it holds settings of one computer.
- **Folder and object names in PBIR:** letters, digits, underscores and hyphens only.
- **`<name>.SemanticModel/`:** requires `definition.pbism` and **either** `definition/` (TMDL, default) **or** `model.bim` (TMSL). The two formats are mutually exclusive. Optional: `diagramLayout.json`, `.pbi/cache.abf`, `.pbi/localSettings.json`.
- **`.platform`:** optional for local Desktop opening, required for Microsoft Fabric Git integration (stores item type, display name and `logicalId`).

## Official JSON schemas

Official repo read on 2027-01-01: [microsoft/json-schemas](https://github.com/microsoft/json-schemas).

- Schemas live under `fabric/pbip/`, `fabric/item/report/` and `fabric/item/semanticModel/`. Each type of file has its own schema and version, such as `report/definition/page`, `report/definition/report` and `report/definition/versionMetadata`. List the folder to find the newest version, because they change often.
- A schema refers to other schemas by relative path, so keep the folder structure when you load them for validation.
- Every JSON file's `$schema` property pins its exact version (for example `https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json` or `.../visualContainer/<version>/schema.json`). Always match the file structure to the pinned schema version.

## TMDL, data path and visuals

Official docs read on 2027-01-01: [TMDL overview](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview), [PBIR format](https://learn.microsoft.com/en-us/power-bi/developer/embedded/project-enhanced-report-format), and [Power Query File.Contents](https://learn.microsoft.com/en-us/powerquery-m/file-contents).

- **Encoding and indentation:** save all project files as **UTF-8 without BOM**. TMDL uses **single-tab** indentation (object at level 1, properties at level 2, multi-line expressions at level 3; triple backticks disable indentation rules inside a block).
- **Identity and relationships:** give every table, column and measure a unique UUID `lineageTag`. Define relationships in `relationships.tmdl` with `fromColumn` and `toColumn`.
- **Data folder parameter:** Power Query `File.Contents` requires an **absolute path**. Define a text parameter in `expressions.tmdl` (`meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]`) and concatenate file names with `&`, so the user updates one path if the folder moves.
- **Measures:** write KPIs as DAX `measure` blocks with a `formatString`.
- **Minimal valid `visual.json`:** requires `$schema`, unique `name`, `position` (`x`, `y`, `z`, `height`, `width`, `tabOrder`), and `visual.visualType` (add `query` and `objects` for data-bound visuals).
- **Names and limits:** exact character limits for TMDL and PBIR names were not confirmed in the docs read; keep names short and unique, and quote names with spaces in single quotes in TMDL.

## Desktop version and preview options

PBIR is generally available and is the default report format, so a current release of Power BI Desktop needs no preview option. Which release was the first is not confirmed. Tell the user in `dashboard/powerbi/README.md` to use a current release.

Windows limits a path to 260 characters by default, so keep folder and table names short.

## How to check without Windows

- Validate every JSON file against its `$schema` from `microsoft/json-schemas` using Python `jsonschema`.
- Parse TMDL and PBIR files by script: verify UTF-8 without BOM, tab indentation, unique `lineageTag` values, and that every table, column and measure named in any relationship or visual exists.
- Recompute every DAX measure in Python from `data/clean/` and compare with the reports.
- **Only a person on Windows can confirm:** that Power BI Desktop opens and refreshes the `.pbip` without errors, DAX matches the Python checks, visuals do not overlap, and cross-filtering works.
