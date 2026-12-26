# PhishGuard

Checks URLs, emails, messages, QR codes, voice recordings and whole websites for signs of phishing. It has a FastAPI backend, a React dashboard and a Chrome extension.

## State of the project

This is a prototype. Trained models are not in the repository, so a fresh clone scores URLs and text with hand-written rules. The training scripts in `backend/scripts/` fall back to synthetic data when no real dataset is present, and a model trained that way is only good for a demo. The settings contain WhatsApp tokens, but there is no WhatsApp endpoint yet.

## Run

You need Docker, Python 3.11 and Node 18 or newer.

```sh
cp .env.example .env                     # read by Docker Compose
cp .env.example backend/.env             # read by the API when run by hand
docker compose up -d postgres redis

cd backend
python3.11 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # large: includes PyTorch
playwright install chromium              # for the deep crawl
uvicorn app.main:app --reload            # http://localhost:8000/docs
```

QR decoding also needs the `zbar` library, and voice analysis needs `ffmpeg`.

Dashboard, in a second terminal:

```sh
cd dashboard
npm ci
npm run dev
```

Extension: open `chrome://extensions`, turn on Developer mode, choose **Load unpacked** and pick the `extension` folder. It talks to `http://localhost:8000`.

## API

All paths start with `/api/v1`.

| Endpoint | Checks |
|---|---|
| `POST /analyze/url` | One URL, with VirusTotal (if a key is set) and domain age |
| `POST /analyze/email` | Subject and body, and up to three links in it |
| `POST /analyze/text` | Any message |
| `POST /crawl/site` | Opens the page in Chromium and looks at its scripts, forms, requests and redirects |
| `POST /qr/decode` | The URL inside a QR code image |
| `POST /voice/analyze` | A recording, transcribed with Whisper |
| `GET /dashboard/stats`, `GET /dashboard/detections` | Logged results |
| `POST /feedback`, `GET /health` | Corrections and service status |

A score of 70 or more is `PHISHING`, 40 to 69 is `SUSPICIOUS`, and anything lower is `SAFE`.

The deep crawl is skipped when the URL itself scores under 30. It refuses private and local addresses, including ones reached by a redirect or by a script on the page. The address is looked up before the browser connects, so a host that changes its DNS answer in between could still get past. Run the crawler on a network without sensitive services.

## Before putting it online

The API has no login. `docker-compose.yml` and `docker-compose.prod.yml` contain default passwords, so set `POSTGRES_PASSWORD`, `MINIO_ROOT_PASSWORD` and `SECRET_KEY` yourself.

## Tests

```sh
cd backend
pip install pytest
python -m pytest tests
```

The tests need no database and no network.
