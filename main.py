# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client, Client
import config
import agents

# إعداد اتصال قاعدة البيانات السحابية
supabase_client: Client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)

app = FastAPI(
    title="🛡️ CyberGuard AI Core - API Dashboard",
    description="The Autonomous Cyber Threat Intelligence Backend API",
    version="1.0.0"
)

class ThreatReportRequest(BaseModel):
    report_text: str

@app.post("/api/v1/analyze-threat")
async def analyze_threat_endpoint(payload: ThreatReportRequest):
    incoming_report = payload.report_text
    
    print(f"\n📥 [API Request]: Received a new threat log for evaluation.")
    
    # 1. استدعاء طبقة الحماية (Guardrail)
    guard_status = agents.run_guardrail_agent(incoming_report)
    if "ATTACK_DETECTED" in guard_status:
        print("🚨 [API Alert]: Prompt Injection blocked via API Guardrail!")
        raise HTTPException(status_code=400, detail="Security Violation: Prompt Injection Attack Detected!")
        
    # 2. استدعاء طبقة التحليل (Analyzer)
    try:
        extracted_data = agents.run_analyzer_agent(incoming_report)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Extraction Error: {str(e)}")
    
    # 3. طبقة الحفظ السحابي في Supabase
    db_payload = {
        "software_name": str(extracted_data.get("software", "Unknown")),
        "vulnerability_version": str(extracted_data.get("version", "Unknown")),
        "vulnerability_type": str(extracted_data.get("type", "Unknown"))
    }
    
    try:
        supabase_client.from_("detected_vulnerabilities").insert(db_payload).execute()
        print("✅ [API Success]: Results logged to Cloud DB.")
        
        return {
            "status": "APPROVED_AND_LOGGED",
            "security_verdict": "SAFE",
            "extracted_intelligence": extracted_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database Logging Error: {str(e)}")

@app.get("/")
def read_root():
    return {"message": "🛡️ CyberGuard AI Core API is Live and Protecting!"}