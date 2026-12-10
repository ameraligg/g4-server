from flask import Flask, request, jsonify
import requests, re, json, os, time
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, unquote
from datetime import datetime

app = Flask(__name__)
headers = {"User-Agent": "Mozilla/5.0"}
CHAT_FILE = "chats.json"

def load_chats():
    if os.path.exists(CHAT_FILE):
        try:
            with open(CHAT_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []
    return []

def save_chat(q, answer):
    chats = load_chats()
    now = time.time()
    chats = [c for c in chats if now - c.get("time", now) < 7*24*60*60]
    chats.append({"q": q, "answer": answer, "time": now, "date": str(datetime.now())})
    with open(CHAT_FILE, "w", encoding="utf-8") as f:
        json.dump(chats, f, ensure_ascii=False)

@app.route("/")
def home():
    return "G4 Server شغال!"

@app.route("/ask", methods=["GET", "POST"])
def ask():
    data = request.get_json(silent=True) or {}
    q = data.get("q") or request.args.get("q") or ""
    if not q:
        return jsonify({"answer": "اكتب سؤالك"})
    try:
        r = requests.get("https://lite.duckduckgo.com/lite/", params={"q": q}, headers=headers, timeout=20)
        soup = BeautifulSoup(r.text, "html.parser")
        results = []
        for a in soup.select("a.result-link")[:5]:
            raw = a.get("href")
            real = unquote(parse_qs(urlparse(raw).query).get("uddg", [raw])[0])
            title = a.get_text().strip()
            m = re.findall(r'(\d[\d,]*)\s*(جنيه|EGP|LE)', title)
            price = m[0][0] + " جنيه" if m else "السعر جوه الموقع"
            results.append({"title": title, "url": real, "price": price})
        save_chat(q, results)
        return jsonify({"answer": results})
    except Exception as e:
        return jsonify({"answer": f"حصلت مشكلة: {e}"})

@app.route("/chats")
def chats():
    return jsonify(load_chats())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
