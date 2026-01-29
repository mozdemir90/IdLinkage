# MatchMaker – Similarity & Risk Detection System

MatchMaker is a small prototype project for detecting potentially risky or duplicate identities by comparing a new person record against a synthetic database of 10,000+ people.

The project is built around:
- **Python** for data generation and matching logic
- **Streamlit** for the web UI
- **Faker** to generate realistic dummy identities
- **RapidFuzz** to compute fuzzy similarity scores
- **Pandas** for data manipulation and reporting

---

## Project Structure

- `dummy.py`  
  Generates a synthetic dataset of people (ID, first name, last name, nationality, birth date, mother’s name, father’s name, profession) and saves it as `dummy_veri.xlsx` (and/or CSV). Uses locale-aware Faker configuration so names roughly match the nationality.

- `fuzzy.py`  
  Command-line style script that loads the dummy dataset and runs a fuzzy similarity analysis for a hard‑coded test person against the full database using RapidFuzz. Prints any high‑risk matches to the console.

- `app.py`  
  Streamlit web application:
  - Lets the user enter a **new person** (name, surname, nationality, birth date, mother’s name, father’s name, profession).
  - Compares this record to all rows in `dummy_veri.xlsx`.
  - Calculates a weighted similarity score using:
    - Name & surname (including swapped name/surname check)
    - Birth date (year / month / day scored separately)
    - Mother’s name
    - Father’s name
    - Profession
    - Nationality
  - Flags high‑risk matches (above the main threshold) and also shows “near‑miss” matches slightly below the threshold.
  - Displays results in a table and a simple bar chart.

- `assets/style.css`  
  Optional additional CSS for custom styling (currently minimal; main alert styling is injected directly in `app.py`).

---

## Requirements

- Python **3.9+**

Python packages (install via `pip`):

- `streamlit`
- `pandas`
- `faker`
- `rapidfuzz`
- `openpyxl` (for reading/writing Excel files)

Example installation:

```bash
pip install streamlit pandas faker rapidfuzz openpyxl
```

If you prefer, you can create and activate a virtual environment first:

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install streamlit pandas faker rapidfuzz openpyxl
```

---

## How to Run

### 1. Generate the dummy dataset

From the project root:

```bash
cd /Users/your-user/your-path/IdLinkage  # adjust path as needed
python3 dummy.py
```

This will create (or overwrite) `dummy_veri.xlsx` in the project directory.

### 2. Run the Streamlit web app

```bash
streamlit run app.py
```

Then open the URL that Streamlit prints in the terminal (usually `http://localhost:8501`).

In the UI:
- Fill in the person’s details.
- Adjust the similarity **threshold** from the sidebar.
- Click **“Sistemi Tara”** to see:
  - High‑risk matches (above threshold) with a blinking red alert.
  - Near‑threshold matches listed together with their similarity scores.

### 3. (Optional) Run the CLI fuzzy test

```bash
python3 fuzzy.py
```

This will run the same core similarity logic for a hard‑coded test user and print matching rows to the console.

---

## Pushing the Project to GitHub

Because GitHub authentication uses your personal credentials, you should run the git commands **locally** in your own terminal. Below is a typical workflow; replace the URL and branch name with your own.

### 1. Initialize git (if not already initialized)

```bash
cd /Users/your-user/your-path/IdLinkage
git init
```

### 2. Add a remote pointing to your GitHub repository

Create an empty repository on GitHub (without adding a README), then copy its URL, e.g.:

```bash
git remote add origin https://github.com/<your-username>/<your-repo>.git
```

If `origin` already exists, update it instead:

```bash
git remote set-url origin https://github.com/<your-username>/<your-repo>.git
```

### 3. Commit and push

```bash
git add .
git commit -m "Initial MatchMaker similarity & risk detection app"

# If your default branch is 'main':
git branch -M main
git push -u origin main

# (or use 'master' if your repo uses that)
```

Git will prompt you for your GitHub credentials / token if needed. After this, your project will be visible on GitHub under the repository you created.


