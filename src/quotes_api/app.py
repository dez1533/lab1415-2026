import json
import os
import random
from typing import Any, Dict, List, Optional
from flask import Flask, jsonify, render_template_string, request


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "quotes.json")

DEFAULT_QUOTES: List[Dict[str, Any]] = [
    {
        "id": 1,
        "quote": "Simplicity is prerequisite for reliability.",
        "author": "Edsger W. Dijkstra",
        "category": "programming",
    },
    {
        "id": 2,
        "quote": "First, solve the problem. Then, write the code.",
        "author": "John Johnson",
        "category": "programming",
    },
    {
        "id": 3,
        "quote": "The best way to predict the future is to invent it.",
        "author": "Alan Kay",
        "category": "innovation",
    },
    {
        "id": 4,
        "quote": "Stay hungry, stay foolish.",
        "author": "Steve Jobs",
        "category": "motivation",
    },
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="uk">
<head>
  <meta charset="UTF-8" />
  <title>API випадкових цитат — Варіант 8</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 780px; margin: 40px auto; padding: 0 16px; background: #f6f7f9; color: #1f2937; }
    .card { background: #fff; border-radius: 10px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 20px; }
    button { background: #2563eb; color: #fff; border: none; padding: 10px 16px; border-radius: 6px; cursor: pointer; font-size: 14px; }
    button:hover { background: #1d4ed8; }
    select, input { padding: 8px 10px; border: 1px solid #cbd5e1; border-radius: 6px; margin-right: 8px; }
    .quote-text { font-size: 20px; font-style: italic; margin-bottom: 8px; }
    .meta { color: #4b5563; font-size: 14px; }
    code { background: #f1f5f9; padding: 2px 6px; border-radius: 4px; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Сервіс випадкових цитат (REST API)</h1>
    <p>Тема №8 (Варіант 8) — генерація випадкових цитат із фільтрацією за автором або категорією та збереженням у JSON.</p>
    <div>
      <select id="categorySelect">
        <option value="">Усі категорії</option>
        {% for cat in categories %}
        <option value="{{ cat }}">{{ cat }}</option>
        {% endfor %}
      </select>
      <input id="authorInput" type="text" placeholder="Фільтр за автором..." />
      <button onclick="loadRandomQuote()">Отримати цитату</button>
    </div>
    <div id="quoteBox" style="margin-top: 20px;">
      <div class="quote-text">"{{ initial.quote }}"</div>
      <div class="meta">— {{ initial.author }} [{{ initial.category }}]</div>
    </div>
  </div>
  <div class="card">
    <h3>Основні ендпоінти REST API</h3>
    <ul>
      <li><code>GET /api/health</code> — перевірка стану сервісу</li>
      <li><code>GET /api/quotes</code> — список усіх цитат (підтримує <code>?author=...</code> та <code>?category=...</code>)</li>
      <li><code>GET /api/quotes/random</code> — випадкова цитата з опційною фільтрацією</li>
      <li><code>GET /api/categories</code> — перелік доступних категорій</li>
      <li><code>POST /api/quotes</code> — додавання нової цитати (JSON: <code>quote</code>, <code>author</code>, <code>category</code>)</li>
      <li><code>DELETE /api/quotes/<id></code> — видалення цитати за ID</li>
    </ul>
  </div>
  <script>
    async function loadRandomQuote() {
      const cat = encodeURIComponent(document.getElementById("categorySelect").value.trim());
      const author = encodeURIComponent(document.getElementById("authorInput").value.trim());
      const params = new URLSearchParams();
      if (cat) params.append("category", cat);
      if (author) params.append("author", author);
      const url = "/api/quotes/random" + (params.toString() ? "?" + params.toString() : "");
      const res = await fetch(url);
      const data = await res.json();
      const box = document.getElementById("quoteBox");
      if (!res.ok) {
        box.innerHTML = `<div class="meta" style="color:#dc2626;">${data.error || "Помилка запиту"}</div>`;
        return;
      }
      box.innerHTML = `<div class="quote-text">"${data.quote}"</div><div class="meta">— ${data.author} [${data.category}]</div>`;
    }
  </script>
</body>
</html>
"""


def load_quotes(file_path: str = DATA_FILE) -> List[Dict[str, Any]]:
    if not os.path.exists(file_path):
        save_quotes(DEFAULT_QUOTES, file_path)
        return [dict(item) for item in DEFAULT_QUOTES]
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        return []
    return data


def save_quotes(quotes: List[Dict[str, Any]], file_path: str = DATA_FILE) -> None:
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(quotes, f, ensure_ascii=False, indent=2)


def get_next_id(quotes: List[Dict[str, Any]]) -> int:
    if not quotes:
        return 1
    return max(int(item.get("id", 0)) for item in quotes) + 1


def filter_quotes(
    quotes: List[Dict[str, Any]],
    author: Optional[str] = None,
    category: Optional[str] = None,
) -> List[Dict[str, Any]]:
    result = quotes
    if category and category.strip():
        target_cat = category.strip().lower()
        result = [q for q in result if str(q.get("category", "")).lower() == target_cat]
    if author and author.strip():
        target_author = author.strip().lower()
        result = [q for q in result if target_author in str(q.get("author", "")).lower()]
    return result


def pick_random_quote(
    quotes: List[Dict[str, Any]],
    author: Optional[str] = None,
    category: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    candidates = filter_quotes(quotes, author=author, category=category)
    if not candidates:
        return None
    return random.choice(candidates)


def create_app(data_file: str = DATA_FILE) -> Flask:
    app = Flask(__name__)
    app.config["DATA_FILE"] = data_file

    @app.get("/")
    def index():
        quotes = load_quotes(app.config["DATA_FILE"])
        categories = sorted({str(q.get("category", "")).strip() for q in quotes if q.get("category")})
        initial = random.choice(quotes) if quotes else {
            "quote": "Цитат ще немає.",
            "author": "Система",
            "category": "general",
        }
        return render_template_string(HTML_TEMPLATE, categories=categories, initial=initial)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "quotes-api", "variant": 8}), 200

    @app.get("/api/quotes")
    def list_quotes():
        author = request.args.get("author")
        category = request.args.get("category")
        quotes = load_quotes(app.config["DATA_FILE"])
        filtered = filter_quotes(quotes, author=author, category=category)
        return jsonify({"count": len(filtered), "quotes": filtered}), 200

    @app.get("/api/quotes/random")
    def random_quote():
        author = request.args.get("author")
        category = request.args.get("category")
        quotes = load_quotes(app.config["DATA_FILE"])
        chosen = pick_random_quote(quotes, author=author, category=category)
        if chosen is None:
            return jsonify({"error": "Цитат за заданими критеріями не знайдено"}), 404
        return jsonify(chosen), 200

    @app.get("/api/categories")
    def list_categories():
        quotes = load_quotes(app.config["DATA_FILE"])
        categories = sorted({str(q.get("category", "")).strip() for q in quotes if q.get("category")})
        return jsonify({"count": len(categories), "categories": categories}), 200

    @app.post("/api/quotes")
    def add_quote():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Очікується валідний JSON-об'єкт"}), 400
        quote_text = str(payload.get("quote", "")).strip()
        author = str(payload.get("author", "")).strip()
        category = str(payload.get("category", "general")).strip() or "general"
        if not quote_text or not author:
            return jsonify({"error": "Поля 'quote' та 'author' є обов'язковими"}), 400

        quotes = load_quotes(app.config["DATA_FILE"])
        new_item = {
            "id": get_next_id(quotes),
            "quote": quote_text,
            "author": author,
            "category": category,
        }
        quotes.append(new_item)
        save_quotes(quotes, app.config["DATA_FILE"])
        return jsonify(new_item), 201

    @app.delete("/api/quotes/<int:quote_id>")
    def remove_quote(quote_id: int):
        quotes = load_quotes(app.config["DATA_FILE"])
        remaining = [q for q in quotes if int(q.get("id", -1)) != quote_id]
        if len(remaining) == len(quotes):
            return jsonify({"error": f"Цитату з id={quote_id} не знайдено"}), 404
        save_quotes(remaining, app.config["DATA_FILE"])
        return jsonify({"status": "deleted", "id": quote_id}), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)