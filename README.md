# Flight Metadata Lookup

Streamlit app skeleton that fetches a flight number from AeroDataBox and normalizes the response into a simple flight metadata view.
The UI supports English, French, and Arabic.

## Setup

1. Create and activate a Python virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set the AeroDataBox RapidAPI key in Streamlit secrets or an environment variable:

```bash
set AERO_DATABOX_API_KEY=your_key
```

4. Run the app:

```bash
streamlit run app.py
```

## Notes

- AeroDataBox uses RapidAPI headers.
- The normalization layer is the only place that should know provider-specific response shapes.
- The app currently uses only AeroDataBox, as requested.
- The page language can be switched from the sidebar.
