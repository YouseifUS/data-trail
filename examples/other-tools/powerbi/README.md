# Shop orders 2025 dashboard

A Power BI report for the two owners, with two pages:

1. **Delivery:** how often orders were late in each city.
2. **Sales:** revenue and units by category and by month.

The data is fixed to 2025. All money is in EGP and includes VAT.

The files were created and checked by code. Nobody has opened them in Power BI yet, so treat the first opening as a test.

## 1. What you need

A Windows PC with a current release of Power BI Desktop. No preview option should be needed.

## 2. Copy the files to the PC

Copy the folders `dashboard/` and `data/clean/`, keeping them in the same places relative to each other, into a folder with a short path such as `C:\shop`. Windows limits the length of a path.

`data/clean/customers.csv` holds postal codes, which often point to one customer, so do not share that folder. The dashboard does not load them. After a refresh and save, the project folder also holds a copy of the loaded data, so share it only with people who may see that data.

## 3. Open and load

1. Open `dashboard/shop.pbip` with Power BI Desktop.
2. On the **Home** tab, select **Transform data**, then **Edit parameters**. Set `DataFolder` to the full path of `data/clean` on that PC, for example `C:\shop\data\clean`.
3. Select **Apply changes** if Power BI asks, then **Refresh**. The visuals stay empty until the first refresh.
4. Save.

If the folder moves later, change `DataFolder` again and refresh.

## 4. Steps to do by hand

None are required if the next check passes.

Check the chart **Revenue by month for each category** on the Sales page. It should show five panels, one per category, each in its own colour. The code puts `category` in both the **Legend** and the **Small multiples** field to get the colours. This has not been tried in Power BI Desktop.

- If there is one panel instead of five: select the chart and drag `category` from the `products` table to its **Small multiples** field.
- If the chart shows an error: remove `category` from its **Legend** field. The panels then share one colour.

## 5. What to check by eye

- The file opens and refreshes without errors.
- No visual or note overlaps another, and all text is readable. Look in particular at the three numbers on the card and the labels in the five small panels.
- Clicking a city or a category filters or highlights the other visuals on the page.
- In the monthly charts, August is between July and September and reads "Aug (incomplete)".

## 6. Numbers you should see

| Page | What | Number |
|---|---|---|
| Delivery | Aswan late rate | 39.5% late (45 of 114) |
| Delivery | Tanta late rate | 24.9% |
| Delivery | Late rate, all orders | 18.1% |
| Sales | Total revenue | 5,928,350.25 |
| Sales | Total units sold | 6,234 |
| Sales | November revenue | 583,180.50 |

These are the numbers with nothing selected. If one differs, do not use the dashboard, and report which one.

## For whoever maintains the files

- `python3 dashboard/build.py` creates the project again. It **overwrites changes made by hand** in Power BI Desktop, so copy the folder first if you have edited the report.
- `python3 dashboard/check.py` checks the files against `data/clean/` and the reports. It needs an internet connection the first time, to download Microsoft's file schemas. It cannot run the Power BI formulas.
- The notes under the visuals are fixed text. They are correct only for the 2025 data.
