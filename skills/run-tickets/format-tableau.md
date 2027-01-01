# Tableau format guide (.twb and .twbx)

Use this guide only when the chosen tool is Tableau.

## File formats and official XSD

Official docs read on 2027-01-01: [Tableau Packaged Workbooks](https://help.tableau.com/current/pro/desktop/en-us/save_savework_packagedworkbooks.htm) and [tableau/tableau-document-schemas](https://github.com/tableau/tableau-document-schemas).

- **`.twb`:** a plain-text XML file containing datasources, connections, calculations, worksheets, dashboards and layout, with no local data embedded.
- **`.twbx`:** a ZIP archive holding the `.twb` at the root and local CSV/text or `.hyper` data files inside a `Data/` folder.
- **Official XSD:** `tableau/tableau-document-schemas` (Apache 2.0) publishes baseline `.twb` XSD files organized by release folder `YYYY_R` (for example `2026_1/twb_2026.1.0.xsd`, matching `<workbook version='26.1'>`). Check the repository for the XSD matching the user's Tableau version before writing XML.

## Main XML structure

Official repo read on 2027-01-01: [tableau/tableau-document-schemas](https://github.com/tableau/tableau-document-schemas).

- **`<workbook>`:** root element with `version` and `original-version` matching the target XSD. Its first child is `<document-format-change-manifest>` with one `<ManifestByVersion />` inside, which replaces the long list of features. After it come `<datasources>`, `<worksheets>`, `<dashboards>` and `<windows>`. An older Tableau than this version cannot open the file, so ask which version the user has.
- **Names that start with `_.fcp.`:** workbooks saved by Tableau contain them. Do not write them yourself, because the XSD does not know them.
- **`<datasources>` and `<datasource>`:** define each data connection and its `<column>` metadata. Local CSV or text files use a `<connection class='textscan' ...>` element.
- **Calculated fields:** defined inside `<datasource>` as a `<column>` element containing `<calculation class='tableau' formula='...' />`. (Full per-visual XML attributes vary by chart type and were not confirmed beyond the XSD baseline; check the target XSD when building.)
- **Relative paths in `.twbx`:** point text connections to relative paths inside `Data/` (such as `Data/<folder>/<file>.csv`) so the packaged workbook opens on any machine without broken paths.

## What Tableau does not promise

Official repo read on 2027-01-01: [tableau/tableau-document-schemas](https://github.com/tableau/tableau-document-schemas).

- Tableau publishes the XSD as a supported baseline for building workbooks with code. But its technical support does not help when a valid file does not load.
- The XSD checks structure only. It does **not** check connection attributes, calculation formulas, or references to fields and sheets, so a valid file can still fail to open. Check these with a script.
- The XSD covers `.twb` only, not `.twbx`. Validate the `.twb` before you put it in the package.

## How to check

- Validate the `.twb` XML against the target XSD using Python `lxml.etree.XMLSchema` or `xmllint --noout --schema <twb.xsd> <file.twb>`. Record the XSD file name and version in the ticket.
- Parse the XML by script: verify that every field used in a worksheet, filter or calculation exists in its `<datasource>`, and for `.twbx`, verify that every relative data path exists inside the ZIP.
- Recompute every KPI in Python from `data/clean/` and compare with the reports.
- If the user has Tableau Cloud (June 2026 or later) or Server 2026.2, its REST API can test whether the workbook loads ("Validate Workbook"). This sends the workbook to their server, so mention it in the README and let the user do it.
- **Only a person with Tableau can confirm:** that Tableau Desktop opens the workbook without errors, reads the CSV files with the expected types and delimiters, evaluates every calculated field, renders charts without overlap, and updates visuals when filters change.
