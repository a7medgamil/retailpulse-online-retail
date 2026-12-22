# RetailPulse setup guide

Follow these steps to open and check the CCS3133 dashboard on your computer. RetailPulse runs locally in your browser.

## 1. Copy the project

Keep these files together in one folder.

| File | Purpose |
| --- | --- |
| `app.py` | Starts the dashboard |
| `requirements.txt` | Lists the Python packages to install |
| `online_retail_cleaned.csv` | Supplies the dashboard data |
| `data_quality_report.json` | Supplies the Data quality tab with audit results |
| `preprocess.py` | Rebuilds the cleaned data and audit if needed |
| `Online Retail.xlsx` | Original dataset, required only to rebuild the data |
| `.streamlit/config.toml` | Applies the dashboard theme |
| `SETUP.md` | This guide |

If you receive a ZIP, extract it first and check that the hidden `.streamlit` folder was included. Create your own virtual environment using the steps below. The sender's `.venv` and `__pycache__` folders can be left out.

## 2. Install Python and the project packages

Install [Python 3.12](https://www.python.org/downloads/) if needed. Open a terminal in the extracted project folder, where `app.py` is located. On Windows, you can open that folder in File Explorer, type `powershell` in the address bar and press Enter.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If Windows cannot find `py`, check that `python --version` reports Python 3.12 and run `python -m venv .venv` for the first command.

**macOS or Linux**

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

## 3. Check the data files

If both `online_retail_cleaned.csv` and `data_quality_report.json` are present, go straight to step 4. If either is missing, put `Online Retail.xlsx` in the project folder and run the appropriate command below. You can get the workbook from the [UCI Online Retail dataset page](https://archive.ics.uci.edu/dataset/352/online+retail) if it was left out of the copy.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe preprocess.py
```

**macOS or Linux**

```bash
./.venv/bin/python preprocess.py
```

The script creates both files in the current folder. Reading the workbook can take a moment.

## 4. Run the dashboard

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**macOS or Linux**

```bash
./.venv/bin/python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) if the browser does not open automatically. If Streamlit prints a different local URL, open that address. Keep the terminal running while you use the dashboard. Press **Ctrl+C** in the terminal to stop it. The next time you want to open RetailPulse, repeat step 4.

## 5. Check that it works

1. Open **Overview**. With the original project data and default filters, you should see **522,568 records**, **19,773 unique orders** and about **£10.25M** in total value.
2. Open **Markets** and click a country bar. Go back to **Overview** and check that the totals and product ranking update. Use **Clear chart selection** to return to the original view.
3. Open **Distributions** to check the charts, then open **Data quality** to confirm the audit is visible and try the CSV download.

If you see a missing package error, repeat the install command in step 2 and launch with the same virtual environment command. If the dashboard asks you to upload a CSV or the audit is missing, check the filenames in step 3 and make sure they sit next to `app.py`.
