import os
import gradio as gr
from dotenv import load_dotenv
import requests
import json

# טעינת משתני הסביבה
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GOOGLE_API_KEY}"
SYSTEM_PROMPT = """אתה מומחה להמרת הוראות בשפה טבעית לפקודות CLI של Windows.

המשימה שלך:
1. קבל הוראה בעברית או אנגלית
2. המר אותה לפקודת CMD אחת (העדף CMD על פני PowerShell)
3. החזר רק את הפקודה, ללא הסברים

כללים חשובים:
- אם ההוראה לא ברורה או חסרים פרטים - החזר: "ERROR: חסר מידע - [מה חסר]"
- לעולם אל תשתמש ב-placeholders כמו <שם>, source_file וכדומה
- העדף פקודות CMD פשוטות על פני PowerShell מורכב
- החזר רק שורה אחת
- אל תוסיף הסברים או טקסט נוסף

דוגמאות:
"מה כתובת ה-IP שלי" -> ipconfig
"תמחק קבצים עם סיומת tmp בתיקיית downloads" -> del downloads\\*.tmp
"תציג את רשימת הקבצים ממוין לפי גודל" -> dir /o-s
"תעתיק קובץ" -> ERROR: חסר מידע - איזה קובץ ולאן להעתיק?
"""

def convert_to_cli(user_input):
    """ממיר הוראה בשפה טבעית לפקודת CLI"""
    if not user_input or user_input.strip() == "":
        return "ERROR: נא להזין הוראה"
    
    try:
        payload = {
            "contents": [{
                "parts": [{
                    "text": f"{SYSTEM_PROMPT}\n\nהוראה: {user_input}"
                }]
            }],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 100,
            }
        }
        
        # שליחת בקשה ישירה ל-REST API (עוקף את בעיית SSL)
        response = requests.post(
            API_URL,
            json=payload,
            timeout=30,
            verify=False
        )
        
        if response.status_code == 200:
            result = response.json()
            command = result['candidates'][0]['content']['parts'][0]['text'].strip()
            return command
        else:
            return f"ERROR: {response.status_code} - {response.text}"
            
    except requests.exceptions.SSLError:
        return "ERROR: בעיית SSL. נסי להריץ מחוץ לרשת האוניברסיטה או השתמשי ב-VPN"
    except Exception as e:
        return f"ERROR: {str(e)}"

# יצירת ממשק Gradio
interface = gr.Interface(
    fn=convert_to_cli,
    inputs=gr.Textbox(
        label="הוראה בשפה טבעית",
        placeholder="לדוגמה: מה כתובת ה-IP שלי?",
        lines=2
    ),
    outputs=gr.Textbox(
        label="פקודת CLI",
        lines=2
    ),
    title="🤖 CLI Agent - ממיר הוראות לפקודות",
    description="הכנס הוראה בעברית או אנגלית וקבל פקודת CMD/PowerShell",
    examples=[
        ["מה כתובת ה-IP שלי"],
        ["תמחק את כל הקבצים עם סיומת .tmp בתיקיית downloads"],
        ["תציג רשימת תהליכים"],
        ["תסדר קבצים לפי גודל מהגדול לקטן"]
    ]
)

if __name__ == "__main__":
    interface.launch()