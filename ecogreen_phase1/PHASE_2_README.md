# EcoGreen Phase 2 — Dashboard frontend

This patch extends the Phase 1 Flask project with the first screenshot-based dashboard recreation.

## Files in this patch

- `app.py`: Uses `@app.route` consistently and passes screenshot-inspired demo data to the home template.
- `templates/base.html`: Shared desktop sidebar, mobile bottom navigation, and user greeting.
- `templates/index.html`: Home dashboard structure and sections.
- `static/css/dashboard.css`: Dashboard-only styles. The existing `static/css/style.css` is intentionally not replaced.
- `static/js/dashboard.js`: Chart tabs, demo messages, transfer amount validation, share button, and Leaflet map.
- `tests/test_app.py`: Updated route and dashboard checks.

## Apply the patch safely

1. Make a copy of your working EcoGreen project folder first.
2. Extract this patch into your existing project folder.
3. Allow it to replace `app.py`, `templates/base.html`, and `templates/index.html`.
4. Allow it to add `static/css/dashboard.css` and `static/js/dashboard.js`.
5. Replace `tests/test_app.py` with the included version.
6. **Keep your existing `static/css/style.css` unchanged.** The new dashboard stylesheet is loaded after it, so your Phase 1 CSS refinements remain in place.

## Run

Activate your existing virtual environment and run:

```powershell
python app.py
```

Open `http://127.0.0.1:5000`.

To run the tests:

```powershell
python -m unittest discover -s tests -v
```

## Important limitations at this phase

- The dashboard uses demonstration values and sample listings.
- The map uses Leaflet 1.9.4 and OpenStreetMap tiles. Internet access is required for map assets and tiles.
- The map markers are sample points around central Nairobi, not verified partner locations.
- Trip tracking, redemptions, premium subscriptions, and EcoPoints transfers are not connected to a backend.
- The transfer form performs browser-side checks only. It does not transfer points.
- Authentication and SQLite persistence are intentionally deferred.

Before public deployment, review OpenStreetMap's tile usage policy and use a tile provider suited to the application's expected traffic.
