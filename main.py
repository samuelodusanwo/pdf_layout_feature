from fastapi import FastAPI, UploadFile, File, HTTPException
import pymupdf4llm
import tempfile
import os
import logging
import json

app = FastAPI(title="PDF Layout Extraction Service")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.get("/")
async def root():
    return {
        "service": "PDF Layout Extraction",
        "endpoints": {
            "GET /health": "Health check",
            "POST /extract": "Upload PDF for layout extraction"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "pdf-layout-extraction"}

@app.post("/extract")
async def extract_layout(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be PDF")
    
    logger.info(f"Processing: {file.filename}")
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name
    
    try:
        # pymupdf4llm.to_json() returns a STRING
        json_string = pymupdf4llm.to_json(tmp_path)
        
        # Parse the string into a dictionary
        result_dict = json.loads(json_string)
        
        return {
            "success": True,
            "filename": file.filename,
            "page_count": len(result_dict.get("pages", [])),
            "data": result_dict
        }
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Invalid JSON output from parser")
    except Exception as e:
        logger.error(f"Failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")
    finally:
        os.unlink(tmp_path)
        logger.info(f"Cleaned up: {tmp_path}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)