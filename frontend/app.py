import socket
import threading
import time
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_from_directory

import cpp_bridge

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "Vaultify_3D_Assets"

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/assets/<path:filename>")
def serve_3d_assets(filename: str):
    return send_from_directory(str(ASSETS_DIR), filename)


@app.route("/api/load", methods=["POST", "GET"])
def api_load():
    try:
        data = cpp_bridge.load_all_data()
        data["history"] = cpp_bridge.read_access_history()
        return jsonify(data)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/register", methods=["POST"])
def api_register():
    payload = request.get_json(silent=True) or {}
    try:
        data = cpp_bridge.register_user(
            payload.get("id", ""),
            payload.get("name", ""),
            payload.get("role", ""),
        )
        return jsonify(data)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/changerole", methods=["POST"])
def api_changerole():
    payload = request.get_json(silent=True) or {}
    try:
        data = cpp_bridge.change_user_role(
            payload.get("id", ""),
            payload.get("role", ""),
        )
        return jsonify(data)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/check", methods=["POST"])
def api_check():
    payload = request.get_json(silent=True) or {}
    try:
        data = cpp_bridge.check_access(
            payload.get("userId", ""),
            payload.get("resource", ""),
        )
        return jsonify(data)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/history", methods=["GET"])
def api_history():
    return jsonify({"ok": True, "history": cpp_bridge.read_access_history()})


@app.route("/api/detect", methods=["POST"])
def api_detect():
    try:
        return jsonify(cpp_bridge.run_detection())
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/search", methods=["POST"])
def api_search():
    payload = request.get_json(silent=True) or {}
    mode = payload.get("mode", "id")
    query = str(payload.get("query", "")).strip()
    try:
        if mode == "id":
            return jsonify(cpp_bridge.search_by_id(query))
        if mode == "name":
            return jsonify(cpp_bridge.search_by_name(query))
        if mode == "locked":
            return jsonify(cpp_bridge.search_locked_binary(query))
        return jsonify({"ok": False, "error": f"Unknown search mode: {mode}"}), 400
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/sort/users", methods=["POST"])
def api_sort_users():
    payload = request.get_json(silent=True) or {}
    key = payload.get("key", "id")
    try:
        return jsonify(cpp_bridge.sort_users(key))
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/sort/alerts", methods=["POST"])
def api_sort_alerts():
    try:
        return jsonify(cpp_bridge.sort_alerts())
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/heatmap", methods=["GET", "POST"])
def api_heatmap():
    try:
        return jsonify(cpp_bridge.get_heatmap())
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/report/export", methods=["POST"])
def api_report_export():
    try:
        return jsonify(cpp_bridge.export_security_report())
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.route("/api/report/open", methods=["POST"])
def api_report_open():
    return jsonify(cpp_bridge.open_report_in_os())


def _find_free_port(preferred: int = 5055) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", preferred))
            return preferred
        except OSError:
            s.bind(("127.0.0.1", 0))
            return s.getsockname()[1]


def main():
    port = _find_free_port(5055)
    url = f"http://127.0.0.1:{port}"

    try:
        import webview  # type: ignore

        server_thread = threading.Thread(
            target=lambda: app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False),
            daemon=True,
        )
        server_thread.start()
        time.sleep(0.4)
        webview.create_window(
            "VAULTIFY // Powerpuff Girls RBAC & Threat Detection Simulator",
            url,
            width=1380,
            height=860,
            min_size=(1100, 700),
            background_color="#FFFDF7",
        )
        webview.start()
    except ImportError:
        print(f"[Vaultify] PyWebView not installed; launching in desktop browser at {url}")
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
