# PDF Layout Extraction Service

A FastAPI microservice that extracts layout information from PDF documents for PDF/UA accessibility remediation. The service identifies structural elements (headers, footers, headings, paragraphs, tables, figures) and returns JSON with bounding box coordinates and suggested PDF/UA tags.

## Features

- **PDF Layout Extraction** - Detects page structure, text blocks, headings, tables, and figures
- **Bounding Box Coordinates** - Returns precise positioning for each element (x1, y1, x2, y2)
- **PDF/UA Tag Suggestions** - Maps detected elements to accessibility tags (H1-H6, P, Table, Figure, Artifact)
- **File Validation** - Validates PDF format and file size (50MB limit)
- **Health Monitoring** - Built-in health check endpoint for container orchestration
- **REST API** - Simple JSON-based API for integration with Java/PDFBox services
- **Stateless Design** - No database, temporary files cleaned up after processing

## Prerequisites

- Python 3.10 or higher
- pip package manager
- (Optional) Virtual environment tool

## Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd pdf-layout-service
```

### 2. Create Virtual Environment (Recommended)
```bash
python3.10 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## Running the Service
### Development Mode (with auto-reload)
```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

## Production Mode (multiple workers with Gunicorn)
```bash
pip install gunicorn
gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

## API Documentation
Once running, access the interactive API documentation:

- Swagger UI: http://localhost:8000/docs

- ReDoc: http://localhost:8000/redoc

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Service information |
| GET | `/health` | Health check |
| POST | `/extract` | Upload PDF for layout extraction |


### POST /extract
#### Request:

- Method: POST

- Content-Type: multipart/form-data

- Field: file (PDF file)


### cURL Example:

```bash
curl -X POST http://localhost:8000/extract \
  -F "file=@/path/to/document.pdf" \
  -o output.json 
```

### Python Example
```python
import requests

url = "http://localhost:8000/extract"
file_path = "document.pdf"

with open(file_path, 'rb') as f:
    files = {'file': f}
    response = requests.post(url, files=files)
    data = response.json()
    print(f"Success: {data['success']}")
    print(f"Pages: {data['page_count']}")
    print(f"Filename: {data['filename']}")
```

### Response Format
```json
{
  "success": true,
  "filename": "document.pdf",
  "page_count": 5,
  "data": {
    "pages": [
      {
        "page_number": 1,
        "elements": [
          {
            "class": "page-header",
            "bbox": [45, 720, 550, 750],
            "text": "Annual Report 2025",
            "confidence": 0.97
          },
          {
            "class": "section-header",
            "bbox": [70, 680, 500, 700],
            "text": "Executive Summary",
            "level": 1,
            "confidence": 0.94
          },
          {
            "class": "text",
            "bbox": [70, 600, 500, 650],
            "text": "This report summarizes the financial performance...",
            "confidence": 0.96
          },
          {
            "class": "table",
            "bbox": [70, 400, 500, 550],
            "confidence": 0.82
          }
        ]
      }
    ]
  }
}
```

### Error Responses

| Status Code | Response |
|-------------|----------|
| 400 | `{"detail":"File must be PDF"}` |
| 413 | `{"detail":"File size exceeds 50MB limit"}` |
| 500 | `{"detail":"Extraction failed: [error message]"}` |


## Configuration
Set environment variables for production:

```bash
export PORT=8000
export HOST=0.0.0.0
export MAX_FILE_SIZE_MB=50
export LOG_LEVEL=info
```

## Docker Deployment
### Create Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build and Run
```bash
docker build -t pdf-layout-service .
docker run -p 8000:8000 pdf-layout-service
```

## Testing
### Health Check
```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy","service":"pdf-layout-extraction"}
```

## Extract Layout with Sample PDF
``` bash
# Create a simple test PDF (if you don't have one)
echo "Test document" > test.txt
pandoc test.txt -o test.pdf  # Requires pandoc installed

# Upload and extract
curl -X POST http://localhost:8000/extract \
  -F "file=@test.pdf" \
  -o result.json

# View formatted result
cat result.json | python -m json.tool | head -50
```

## Project Structure
```text
pdf-layout-service/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── .gitignore             # Git ignore rules
├── README.md              # This file
└── Dockerfile             # Docker configuration (optional)
```

## How It Works
- Receive PDF - Client uploads PDF via multipart form data
- Validate - Service checks file extension (.pdf) and size (≤50MB)
- Save Temporarily - PDF saved to disk with tempfile for processing
- Extract Layout - PyMuPDF4LLM analyzes document structure
- Parse Results - JSON string converted to Python dictionary
- Return Response - Structured layout data returned to client
- Clean Up - Temporary file deleted after processing (success or error)

## Architecture
This service is designed as a microservice in a larger accessibility remediation ecosystem:

``` text
┌─────────────┐     ┌──────────────────┐     ┌─────────────┐
│   Laravel   │────▶│   This Service   │────▶│    Java     │
│  (Frontend) │     │  (PDF Extraction)│     │   PDFBox    │
└─────────────┘     └──────────────────┘     └─────────────┘
         │                    │                      │
         ▼                    ▼                      ▼
   verapdf reports     Layout JSON           Tagged PDF
   (accessibility     (bounding boxes,     (PDF/UA compliant)
    issues)            structure)
```

## Performance

| Metric | Value |
|--------|-------|
| Processing Time | 2-10 seconds (10-page PDF) |
| Memory Usage | 200-300MB RAM |
| File Limit | 50MB per upload |
| Concurrency | 3-5 simultaneous requests (single worker) |


## View Logs
```bash
# Development mode shows detailed logs
uvicorn main:app --reload --log-level debug
```

#### Built with:

- FastAPI - Modern Python web framework
- PyMuPDF4LLM - PDF layout extraction
- Uvicorn - ASGI server