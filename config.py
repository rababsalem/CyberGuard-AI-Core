 # config.py
import os
from dotenv import load_dotenv

# تحميل المتغيرات من ملف .env المخفي
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = "llama-3.1-8b-instant"

SUPABASE_URL = "https://eoyfodnbogyhnsxvosqs.supabase.co"
SUPABASE_KEY = os.getenv("SUPABASE_KEY")