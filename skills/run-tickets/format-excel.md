# Excel format guide (.xlsx)

Use this guide only when the chosen tool is Excel.

## Python libraries

Official docs read on 2027-01-01: [XlsxWriter](https://xlsxwriter.readthedocs.io/working_with_tables.html), [XlsxWriter sparklines](https://xlsxwriter.readthedocs.io/working_with_sparklines.html), [XlsxWriter data validation](https://xlsxwriter.readthedocs.io/working_with_data_validation.html), [XlsxWriter conditional formatting](https://xlsxwriter.readthedocs.io/working_with_conditional_formatting.html), [XlsxWriter charts](https://xlsxwriter.readthedocs.io/working_with_charts.html), and [openpyxl](https://openpyxl.readthedocs.io/en/stable/).

- **XlsxWriter** creates new `.xlsx` files only. It supports charts, Excel tables (`add_table`), data validation, conditional formatting, and sparklines. It does **not** support slicers (list slicers as a manual step in `dashboard/excel/README.md` if needed). Prefer it for building a new dashboard from scratch.
- **openpyxl** reads and edits existing `.xlsx` files, and is ideal for reading back and checking a file. When resaving an existing file, it can drop features it does not model (such as sparklines, slicers or complex charts) and does not resize tables or update formulas when rows change.

## Filters without pivot tables

To let the user filter without pivot tables or slicers, put a data validation dropdown list (`'validate': 'list'`) in a filter cell and drive KPIs and summary tables with `SUMIFS`, `COUNTIFS` and `AVERAGEIFS` over Excel tables (using structured references such as `Orders[revenue]`).

## Formula pitfalls

Official docs read on 2027-01-01: [XlsxWriter formulas](https://xlsxwriter.readthedocs.io/working_with_formulas.html) and [XlsxWriter dynamic arrays](https://xlsxwriter.readthedocs.io/working_with_dynamic_arrays.html).

- **English and commas:** always store US English function names and comma separators in the file, regardless of the user's locale.
- **`_xlfn.` prefix:** functions added in Excel 2010 or later (such as `STDEV.S`, `XLOOKUP`, `FILTER`, `UNIQUE`) need the `_xlfn.` prefix in the XML unless mapped automatically.
- **Dynamic arrays:** use `write_dynamic_array_formula()` without `{}` braces. Legacy CSE array formulas use `write_array_formula()` with `{}`. Dynamic array formulas do not spill inside Excel tables.
- **Cached values:** neither XlsxWriter nor openpyxl evaluates formulas. XlsxWriter writes `0` as the cached result by default unless you pass `value=...`. Compute every formula result in Python and pass it as `value`, or recalculate with LibreOffice (`soffice --headless`) if installed.

## Sheet and table name rules

Official docs read on 2027-01-01: [Rename a worksheet](https://support.microsoft.com/en-us/office/rename-a-worksheet-3f1f7148-ee83-404d-8ef0-9ff99fbad1f9) and [Overview of Excel tables](https://support.microsoft.com/en-us/office/overview-of-excel-tables-7ab0bb7d-3a9e-4b56-a3c9-6c94334e492c).

- **Sheet names:** at most 31 characters, not blank, no `\`, `/`, `?`, `*`, `:`, `[` or `]`, cannot start or end with `'`, and cannot be `History`.
- **Table names:** at most 255 characters, unique across the workbook (case-insensitive), must start with a letter, `_` or `\`, no spaces, cannot be `C`, `c`, `R` or `r`, and cannot look like a cell reference (such as `Z100` or `R1C1`).

## How to check

- Re-open the `.xlsx` with `openpyxl` twice (`data_only=False` for formulas, `data_only=True` for cached values). Verify every formula points to existing sheets, tables and columns, and that no cell holds an error value (`#REF!`, `#NAME?`, `#VALUE!`, `#N/A`, `#DIV/0!`).
- Recompute each KPI in Python for at least two filter choices and compare with the workbook values.

## Schema validation (ECMA-376)

Official docs read on 2027-01-01: [OpenXmlValidator](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.validation.openxmlvalidator).

- The official validator against ECMA-376 / ISO 29500 is `OpenXmlValidator` in the .NET Open XML SDK (`DocumentFormat.OpenXml`).
- Without .NET installed, check that the file is a valid ZIP, parses cleanly in `openpyxl`, and recalculates cleanly in LibreOffice if available. Record in the ticket that full ECMA-376 schema validation was not run.
