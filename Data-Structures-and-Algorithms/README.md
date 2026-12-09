# StyleRent - Interactive DSA Dashboard

An interactive Data Structures and Algorithms visualizer for the StyleRent apparel rental platform built with Python & Streamlit.

Phase 3 also includes an independent CSV analysis panel. Upload a CSV to view its dimensions, missing and duplicate rows, numeric summaries, categorical value counts, and a preview. Uploaded data does not replace the sample apparel dataset used by the existing algorithm demonstrations.

---

## 🚀 How to Run on Windows

### 1. Prerequisites
- **Python 3.8 to 3.12** installed on Windows.
- *(Important)* During Python installation, make sure the checkbox **"Add Python to PATH"** is checked.

---

### 2. Open Command Prompt or PowerShell in the Project Folder
1. Open File Explorer and navigate to the `StyleRent` folder.
2. Click in the address bar at the top, type `cmd` (or `powershell`), and press **Enter**.
   - *Alternatively*, open VS Code in this folder and open the integrated terminal (`Ctrl + \``).

---

### 3. (Optional but Recommended) Create & Activate Virtual Environment
```cmd
python -m venv venv
venv\Scripts\activate
```

---

### 4. Install Dependencies
Run the following command to install `streamlit` and `pandas`:

```cmd
pip install -r requirements.txt
```
*(Or install manually: `pip install streamlit pandas`)*

---

### 5. Launch the Dashboard
Run:

```cmd
streamlit run streamlit_dashboard.py
```

If Windows displays an error saying `'streamlit' is not recognized`, use:
```cmd
python -m streamlit run streamlit_dashboard.py
```

---

### 6. Open in Browser
Streamlit will automatically launch your default browser. If it doesn't, manually open:
```
http://localhost:8501
```

---

### 🛠️ Common Windows Troubleshooting
1. **PowerShell Script Execution Restriction**:
   If `venv\Scripts\activate` says `running scripts is disabled on this system`, run:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\venv\Scripts\activate
   ```
   Or simply use standard Command Prompt (`cmd`).

2. **Port already in use**:
   If port 8501 is busy, run on a different port:
   ```cmd
   streamlit run streamlit_dashboard.py --server.port 8502
   ```
