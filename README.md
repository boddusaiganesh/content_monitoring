# 🛡️ Content Monitoring & Flagging System

## 🌟 Overview
A robust **Django REST API** system designed to monitor diverse content sources for specific keywords, intelligently flagging relevant items based on an advanced scoring and exact/partial matching logic.

## 💻 Tech Stack
- **Language:** Python 3.x
- **Framework:** Django 5.x
- **API Engine:** Django REST Framework (DRF)
- **Database:** SQLite (default)

---

## 🚀 Setup Instructions

1. **Clone the repository** (or navigate to the project directory):
   ```bash
   cd content_monitoring
   ```

2. **Set up a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows, use: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Start the development server:**
   ```bash
   python manage.py runserver
   ```

---

## 🏗️ Architecture

The application is structured thoughtfully to separate business logic from the web layer:
- `views.py` — Thin HTTP layer handling serialization and response formatting.
- `services/scanner.py` — Orchestrates the entire scan and flagging pipeline.
- `services/matcher.py` — Pure domain functions for keyword matching and scoring.
- `services/content_fetcher.py` — Connects to external data sources (mock or real) to fetch and upsert content.
- `models.py` — Data layer enforcing uniqueness constraints.
- `serializers.py` — Input validation and output serialization.

---

## 📊 How It Works

### Data Source
By default, the application consumes a mock JSON dataset located at `monitoring/mock_data.json` to simulate real-world incoming content streams.

### Scoring System
When a scan is triggered, content is graded against registered keywords using the following matrix:

| Condition | Match Example | Score |
|-----------|---------------|-------|
| **Exact match in title** | Whole-word boundary match (`\bkeyword\b`) | `100` |
| **Partial match in title** | Substring present, but not a whole word | `70` |
| **Match in body** | Present anywhere in the body text | `40` |
| **No match** | Missing completely | `0` |

### Smart Suppression Logic
When a flag is reviewed and marked as **"irrelevant"**, the system snapshots the `ContentItem`'s `last_updated` timestamp. 
- On subsequent scans, if the item hasn't been updated, the flag remains suppressed. 
- If the item's `last_updated` value has increased (indicating the content changed), the flag resets to `pending` for fresh review.

### Assumptions & Trade-offs
- **Case Insensitivity:** Keywords are normalized to lowercase upon creation.
- **Whole-word accuracy:** "Exact match" specifically refers to whole-word boundaries, preventing false positives (e.g., "span" will not incorrectly flag "spa").
- **Deduplication:** Robust unique constraints on `(title, source)` for content, and `(keyword, content_item)` for flags prevent duplicate entries.
- **Synchronous execution:** Scans are synchronous for simplicity in this version (a production environment would likely offload this to Celery/Redis).
- **Authentication:** Currently open; no auth required.

---

## 🔌 API Reference & Usage

### 1. Register a Target Keyword
Add a keyword to begin monitoring content matching it.
```bash
curl -X POST http://localhost:8000/api/keywords/ \
  -H "Content-Type: application/json" \
  -d '{"name": "django"}'
```

### 2. Trigger a System Scan
Pull from the data source and generate scores/flags.
```bash
curl -X POST http://localhost:8000/api/scan/ \
  -H "Content-Type: application/json" \
  -d '{"source": "mock"}'
```

### 3. List All Flags
Retrieve flags, with optional filtering.
```bash
# Get all flags
curl http://localhost:8000/api/flags/

# Filter by pending status
curl http://localhost:8000/api/flags/?status=pending
```

### 4. Review & Update a Flag Status
Mark a specific flag as "irrelevant" based on human review.
```bash
curl -X PATCH http://localhost:8000/api/flags/1/ \
  -H "Content-Type: application/json" \
  -d '{"status": "irrelevant"}'
```

---

## 🧪 Testing

The codebase includes a comprehensive test suite covering the scoring logic, API endpoints, and model constraints.
```bash
python manage.py test monitoring
```