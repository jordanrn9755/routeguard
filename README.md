# RouteGuard

Weather intelligence for truck-route decisions. RouteGuard obtains alternatives from GraphHopper, samples actual road geometry at configured intervals, joins Open-Meteo hourly forecasts to each estimated arrival, and ranks only fully assessed, non-no-travel routes.

## Screenshots

![Route analysis desktop](docs/screenshots/routeguard-1440x900.png)

Additional verified responsive captures are in `docs/screenshots/`.

```mermaid
flowchart LR
UI[React + Vite] --> API[Django REST]
API --> GH[GraphHopper routing]
API --> OM[Open-Meteo forecast]
GH --> CP[Geometry checkpoints + ETA]
OM --> Risk[Deterministic risk engine]
CP --> Risk --> Rank[Lexicographic recommendation]
```

## Run locally

Copy `.env.example` to `.env`, add a GraphHopper API key, then run `docker compose up --build`. For development: install `backend/requirements.txt`, run `python manage.py runserver` in `backend`; run `npm install && npm run dev` in `frontend`.

GraphHopper is required for live routing; Open-Meteo and OpenFreeMap are used without browser-exposed secrets. The selected GraphHopper `car` profile is standard car routing, not truck-restriction-compliant routing; route results must not be presented as clearance, weight-limit, or official restriction compliance.

## Map and corridor weather

The interactive MapLibre map uses MapLibre demonstration tiles with visible attribution, renders GraphHopper GeoJSON alternatives, selected-route checkpoint popups, A/B markers, and native zoom/fit controls. The map’s weather field is a real, bounded corridor point field—not a synthetic gradient. The backend samples the returned road geometry plus lateral offsets (maximum 81 coordinates), uses Open-Meteo's documented multi-coordinate request support, caches each coordinate forecast, and returns 49 UTC forecast frames in one request. The slider only switches already returned frames; it never changes checkpoint ETA risk or the departure time.

## Safety implementation

Wind, rain, snow, strict load thresholds, unknown weather, distance-weighted exposure, and ranking are isolated in `backend/routing/services`. Rain and snow shared boundaries use the conservative higher category. Missing weather is Unknown and excludes a route. The heatmap frame and API endpoint are deliberately not yet implemented; the UI is a shell only, so this should be completed before submission.

## Tests

`cd backend && pytest routing/tests -q && python manage.py check` runs backend tests and Django checks. `cd frontend && npm run build` type-checks and produces the production bundle.

## Deployment

Set production `SECRET_KEY`, `ALLOWED_HOSTS`, and `GRAPHHOPPER_API_KEY`; deploy behind HTTPS/TLS reverse proxy. GraphHopper and Open-Meteo attribution and terms apply. Weather guidance is advisory, not a substitute for official restrictions.

### Render

`render.yaml` provisions a Docker Django API and a React static site. In the Render dashboard set `GRAPHHOPPER_API_KEY`, set `CORS_ALLOWED_ORIGINS` to the static-site HTTPS URL, and set `VITE_API_BASE` to the API HTTPS URL before building the static service. Render supplies `PORT`; the backend Docker entrypoint binds Gunicorn to it. The API health check is `/api/health/`; cold starts can delay the first analysis request.
