import os

from quotes_api.app import app

if __name__ == "__main__":
    # Режим налагодження вмикається лише явно: set FLASK_DEBUG=1
    app.run(host="127.0.0.1", port=5000, debug=os.environ.get("FLASK_DEBUG") == "1")