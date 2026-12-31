from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import requests
import json
import os
import uuid
import threading
import hashlib

app = Flask(__name__)
CORS(app)

API_KEY = os.environ.get("API_KEY", "sk-hub-B37PxEzBjy9GK43EWd7smExnQrFDFkfS")
BASE_URL = "https://api.claudehub.fun"

MODEL_ECO_TEXT = "deepseek-v4.1-flash"
MODEL_VISION = "gemini-flash-3.8"
MODEL_NORMAL = "claude-sonnet-5-5"

PROFILE_FILE = "profile.json"
CHATS_FILE = "chats.json"
USAGE_FILE = "usage.json"
USERS_FILE = "users.json"
PROMO_FILE = "promos.json"

PRICES = {
    "deepseek-v4.1-flash": (0.01, 0.01),
    "gemini-flash-3.8": (0.05, 0.10),
    "claude-sonnet-5-5": (0.40, 0.40),
    "qwen-3.8-max": (0.06, 0.09),
}

FREE_LIMIT = 50_000

def load_json(file, default):
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def profile_text(p):
    if not p:
        return ""
    return "Известно о пользователе: " + "; ".join([f"{k}: {v}" for k, v in p.items()])

@app.after_request
def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return resp

@app.route("/")
def index():
    return send_file("omni.html")

@app.route("/icon.png")
def icon():
    if os.path.exists("icon.png"):
        return send_file("icon.png")
    return "", 404

def call_model(model, messages):
    try:
        r = requests.post(
            f"{BASE_URL}/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json={"model": model, "messages": messages},
            timeout=15
        )
    except Exception as e:
        return None, str(e), 0
    if r.status_code != 200:
        return None, r.text, 0
    data = r.json()
    content = data["choices"][0]["message"]["content"]
    tokens = data.get("usage", {}).get("total_tokens", 0)
    return content, None, tokens

def calc_cost(model, tokens):
    if model in PRICES:
        inp, out = PRICES[model]
        avg = (inp + out) / 2
        return round(tokens / 1_000_000 * avg, 6)
    return 0

def update_usage(tokens, cost):
    usage = load_json(USAGE_FILE, {"used_tokens": 0, "spent": 0})
    usage["used_tokens"] = usage.get("used_tokens", 0) + tokens
    usage["spent"] = round(usage.get("spent", 0) + cost, 6)
    save_json(USAGE_FILE, usage)
    return usage

def get_remaining():
    usage = load_json(USAGE_FILE, {"used_tokens": 0})
    return FREE_LIMIT - usage.get("used_tokens", 0)

# ===== АККАУНТЫ =====
def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def find_user_by_token(token):
    users = load_json(USERS_FILE, {})
    for email, u in users.items():
        if u.get("token") == token:
            return email, u
    return None, None

@app.route("/register", methods=["POST"])
def register():
    data = request.json
    email = data.get("email", "").strip().lower()
    pw = data.get("password", "")
    if not email or not pw:
        return jsonify({"error": "Нужны email и пароль"}), 400
    users = load_json(USERS_FILE, {})
    if email in users:
        return jsonify({"error": "Такой пользователь уже есть"}), 400
    token = str(uuid.uuid4())
    users[email] = {"password": hash_pw(pw), "token": token, "chats": [], "usage": {"used_tokens": 0, "spent": 0}}
    save_json(USERS_FILE, users)
    return jsonify({"token": token, "email": email})

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email", "").strip().lower()
    pw = data.get("password", "")
    users = load_json(USERS_FILE, {})
    u = users.get(email)
    if not u or u.get("password") != hash_pw(pw):
        return jsonify({"error": "Неверный email или пароль"}), 401
    return jsonify({"token": u["token"], "email": email})

@app.route("/me")
def me():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    email, u = find_user_by_token(token)
    if not u:
        return jsonify({"error": "Не авторизован"}), 401
    return jsonify({"email": email, "usage": u.get("usage", {})})

# ===== ЧАТЫ =====
@app.route("/chats", methods=["GET"])
def chats_list():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    email, u = find_user_by_token(token)
    if not u:
        return jsonify([])
    chats = load_json(CHATS_FILE, {})
    result = []
    for cid in u.get("chats", []):
        msgs = chats.get(cid, [])
        title = "Новый чат"
        for m in msgs:
            if isinstance(m, dict) and m.get("role") == "user":
                title = m["content"][:30]
                break
        result.append({"id": cid, "title": title})
    return jsonify(result)

@app.route("/chats", methods=["POST"])
def chats_new():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    email, u = find_user_by_token(token)
    if not u:
        return jsonify({"error": "Не авторизован"}), 401
    chats = load_json(CHATS_FILE, {})
    cid = str(uuid.uuid4())[:8]
    chats[cid] = []
    save_json(CHATS_FILE, chats)
    users = load_json(USERS_FILE, {})
    users[email].setdefault("chats", []).append(cid)
    save_json(USERS_FILE, users)
    return jsonify({"id": cid})

@app.route("/chats/<cid>", methods=["GET"])
def chat_get(cid):
    chats = load_json(CHATS_FILE, {})
    return jsonify(chats.get(cid, []))

@app.route("/balance")
def balance():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    email, u = find_user_by_token(token)
    if not u:
        return jsonify({"remaining": FREE_LIMIT})
    usage = u.get("usage", {"used_tokens": 0, "spent": 0})
    return jsonify({
        "used_tokens": usage.get("used_tokens", 0),
        "remaining": FREE_LIMIT - usage.get("used_tokens", 0),
        "spent": usage.get("spent", 0)
    })

# ===== ПРОМОКОДЫ =====
@app.route("/promo", methods=["POST"])
def promo():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    email, u = find_user_by_token(token)
    if not u:
        return jsonify({"error": "Не авторизован"}), 401
    code = request.json.get("code", "").strip().upper()
    promos = load_json(PROMO_FILE, {})
    if code not in promos:
        return jsonify({"error": "Промокод не найден"}), 400
    if email in promos[code].get("used_by", []):
        return jsonify({"error": "Вы уже использовали этот код"}), 400
    bonus = promos[code].get("bonus", 100000)
    users = load_json(USERS_FILE, {})
    users[email]["usage"]["used_tokens"] = max(0, users[email]["usage"].get("used_tokens", 0) - bonus)
    promos[code].setdefault("used_by", []).append(email)
    save_json(USERS_FILE, users)
    save_json(PROMO_FILE, promos)
    return jsonify({"ok": True, "bonus": bonus})

@app.route("/chat", methods=["POST"])
def chat():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    email, u = find_user_by_token(token)
    if not u:
        return jsonify({"reply": "Нужно войти в аккаунт."})

    data = request.json
    message = data.get("message", "")
    reason = data.get("reason", "basic")
    image = data.get("image")
    cid = data.get("chat_id") or "default"
    mode = data.get("mode", "eco")
    model = data.get("model") or MODEL_ECO_TEXT
    role = data.get("role", "Обычный чат")

    usage_u = u.get("usage", {"used_tokens": 0, "spent": 0})
    if FREE_LIMIT - usage_u.get("used_tokens", 0) <= 0:
        return jsonify({"reply": "Бесплатные 50 000 токенов закончились."})

    chats = load_json(CHATS_FILE, {})
    if cid not in chats:
        chats[cid] = []
    if cid not in u.get("chats", []):
        u.setdefault("chats", []).append(cid)

    profile = load_json(PROFILE_FILE, {})
    sys_text = profile_text(profile)

    if role and role != "Обычный чат":
        sys_text += f"\n\nТы — {role}. Отвечай в соответствующем стиле."

    if reason == "basic":
        sys_text += "\n\nОтвечай кратко и по делу."
    elif reason == "medium":
        sys_text += "\n\nПеред ответом кратко подумай, но не показывай рассуждение."
    elif reason == "hard":
        sys_text += "\n\nПеред ответом подробно рассуждай по шагам, покажи ход мыслей, затем дай итоговый ответ."

    # ===== ЧЕРТЁЖ =====
    if "чертёж" in message.lower() or "начерти" in message.lower():
        draw_prompt = f"""Ты — генератор чертежей. Верни ТОЛЬКО SVG-код (без markdown, без пояснений).
Пользователь: {message}
Нарисуй простой чертёж: прямоугольник с размерами (ширина/высота), линии чёрные на белом фоне, размер 400x300.
Формат: <svg width="400" height="300" xmlns="http://www.w3.org/2000/svg"> ... </svg>"""
        svg, err, tokens = call_model(MODEL_NORMAL, [{"role": "user", "content": draw_prompt}])
        if err:
            return jsonify({"reply": f"Ошибка чертежа: {err}"})
        cost = calc_cost(MODEL_NORMAL, tokens)
        usage = update_usage(tokens, cost)
        chats[cid].append({"role": "user", "content": message})
        chats[cid].append({"role": "assistant", "content": "[Чертёж]\n" + svg})
        save_json(CHATS_FILE, chats)
        return jsonify({
            "reply": "[Чертёж]\n" + svg,
            "tokens": tokens,
            "cost": cost,
            "remaining": FREE_LIMIT - usage["used_tokens"]
        })

    # ===== ФОТО =====
    if image:
        vision_messages = [{
            "role": "user",
            "content": [
                {"type": "text", "text": (sys_text + "\n" + (message or "Опиши картинку")).strip()},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image}"}}
            ]
        }]
        content, err, tokens = call_model(MODEL_VISION, vision_messages)
        if err:
            return jsonify({"reply": f"Ошибка vision: {err}"})
        cost = calc_cost(MODEL_VISION, tokens)
        usage = update_usage(tokens, cost)
        chats[cid].append({"role": "user", "content": message or "[Фото]"})
        chats[cid].append({"role": "assistant", "content": content})
        save_json(CHATS_FILE, chats)
        return jsonify({"reply": content, "tokens": tokens, "cost": cost, "remaining": FREE_LIMIT - usage["used_tokens"]})

    # ===== ЭКО =====
    if mode == "eco":
        messages = [{"role": "user", "content": (sys_text + "\n" + message).strip()}]
        content, err, tokens = call_model(model, messages)
        if err:
            return jsonify({"reply": f"Ошибка: {err}"})
        cost = calc_cost(model, tokens)
        usage = update_usage(tokens, cost)
        chats[cid].append({"role": "user", "content": message})
        chats[cid].append({"role": "assistant", "content": content})
        save_json(CHATS_FILE, chats)
        return jsonify({"reply": content, "tokens": tokens, "cost": cost, "remaining": FREE_LIMIT - usage["used_tokens"]})

    # ===== ОБЫЧНЫЙ (3 ИИ + объединение) =====
    model_list = ["claude-sonnet-5-5", "deepseek-v4.1-flash", "qwen-3.8-max"]
    results = {}

    def worker(m):
        c, e, t = call_model(m, [{"role": "user", "content": (sys_text + "\n" + message).strip()}])
        results[m] = (c, e, t)

    threads = [threading.Thread(target=worker, args=(m,)) for m in model_list]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    answers = []
    total_tokens = 0
    for m in model_list:
        c, e, t = results.get(m, (None, "нет ответа", 0))
        if c:
            answers.append(c)
            total_tokens += t

    if not answers:
        return jsonify({"reply": "Все ИИ не ответили. Попробуйте позже."})

    joined = "\n\n".join([f"Ответ {i+1}:\n{a}" for i, a in enumerate(answers)])
    synth_prompt = f"""Вопрос: {message}

{joined}

Объедини всё лучшее из этих ответов в один итоговый ответ.
- Сохрани все важные факты и детали.
- Убери повторы и противоречия.
- Сделай ответ структурированным и понятным.
Пиши на русском."""
    final, err, syn_tokens = call_model(MODEL_NORMAL, [{"role": "user", "content": synth_prompt}])
    if err:
        final = answers[0]
    total_tokens += syn_tokens
    cost = calc_cost(MODEL_NORMAL, total_tokens)
    usage = update_usage(total_tokens, cost)

    chats[cid].append({"role": "user", "content": message})
    chats[cid].append({"role": "assistant", "content": final})
    save_json(CHATS_FILE, chats)

    return jsonify({"reply": final, "tokens": total_tokens, "cost": cost, "remaining": FREE_LIMIT - usage["used_tokens"]})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
