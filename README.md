# Nourish — SCIX Smart Food Waste Management System

This redesigned website follows the five demonstration sections and the uploaded SCIX project proposal.

## Run on Mac

1. Extract this ZIP file.
2. Open the folder in VS Code or Terminal.
3. Run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

4. Open http://127.0.0.1:5000

## Pages
- Overview dashboard
- Daily records (create, view, delete)
- Surplus board (update redistribution, recipient and pickup status)
- Organic waste management
- Insights and CSV export
- About the project and references

## Database
SQLite database `food_waste.db` is created automatically next to `app.py`.

## Demo data and limitations
- First launch inserts illustrative demo records. They are marked DEMO in Daily Records.
- The sample figures are not campus measurements or measured project impact.
- The prototype records and visualises information; it does not yet provide a validated AI forecast or automatic NGO matching.
- The app does not certify food as safe. A responsible provider must verify handling, time and suitability before donation.

## Upload to GitHub
Upload `app.py`, `requirements.txt`, the `templates` folder, and this README. For deployment, use a Python host that supports Flask (for example Render). SQLite on some free cloud hosts may be ephemeral; use persistent storage for a real pilot.
