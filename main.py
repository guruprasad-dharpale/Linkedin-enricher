from fastapi import FastAPI, HTTPException, Request # Added Request
from pydantic import BaseModel
from typing import List
import instructor
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Use the latest stable 2.0/2.5 flash string
client = instructor.from_provider(
    "google/gemini-2.0-flash", 
    api_key=os.getenv("GOOGLE_API_KEY")
)

# Keep your output structure exactly as it is
class LinkedInProfile(BaseModel):
    first_name: str
    last_name: str
    company_name: str
    designation: str
    profile_summary: str

@app.get("/")
def home():
    return {"message": "LinkedIn Sanitizer (Raw Input Mode) is Ready"}

@app.post("/sanitize")
async def sanitize_data(request: Request): # Changed to accept raw Request
    try:
     
        body_bytes = await request.body()
        raw_text = body_bytes.decode("utf-8")

        if not raw_text.strip():
            raise HTTPException(status_code=400, detail="Empty text provided")

        # 2. Pass the raw text directly to Gemini
        profiles = client.chat.completions.create(
            response_model=List[LinkedInProfile],
            max_retries=1,
            messages=[
                {"role": "system", "content": "Extract LinkedIn profiles from the following raw text. Split first/last names accurately."},
                {"role": "user", "content": raw_text}
            ]
        )
        return {"profiles": profiles, "count": len(profiles)}
        
    except Exception as e:
        # Detailed error for debugging
        raise HTTPException(status_code=500, detail=str(e))