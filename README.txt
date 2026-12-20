RecoMind - Updated Premium Sage & Cream UI

1. Extract the ZIP.
2. Open the RecoMind_Updated folder in VS Code.
3. Open Terminal in this folder.
4. Run:
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py

Keep these two CSV files beside app.py:
- association_rules_evaluation.csv
- purchase_data.csv

The .streamlit/config.toml file forces Streamlit's light theme.
The sidebar uses dark green with white text, while the main area and form controls use a light cream/white palette.
