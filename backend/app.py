import importlib
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

from experiments.transistor import transistor_bp

load_dotenv()

ALLOWED_EXPERIMENTS = frozenset({
    "lcr",
    "diffraction",
    "fermi",
    "planck",
    "photodiode",
    "na_optical_fibre",
    "bendingloss",
    "blackbox",
    "energygap",
    "dielectric",
    "transistor",
})


def _parse_allowed_origins() -> str | list[str]:
    raw_origins = os.environ.get("ALLOWED_ORIGINS", "*").strip()
    if not raw_origins or raw_origins == "*":
        return "*"
    origins = [origin.strip().rstrip("/") for origin in raw_origins.split(",") if origin.strip()]
    return origins or "*"


app = Flask(__name__)

CORS(
    app,
    resources={
        r"/*": {
            "origins": _parse_allowed_origins(),
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
        }
    },
)

app.register_blueprint(transistor_bp)
app.register_blueprint(transistor_bp, url_prefix="/api", name="transistor_api")


@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "service": "CircuitSphere Virtual Physics Lab API",
        "status": "ok",
        "experiments": sorted(ALLOWED_EXPERIMENTS),
    })


@app.route("/health", methods=["GET"])
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


@app.route("/api/experiments", methods=["GET"])
def list_experiments():
    return jsonify({"experiments": sorted(ALLOWED_EXPERIMENTS)}), 200


@app.route("/api/<experiment_name>", methods=["POST"])
def api_experiment(experiment_name: str):
    if experiment_name not in ALLOWED_EXPERIMENTS:
        return jsonify({"error": "Experiment module not found"}), 404

    data = request.get_json(silent=True)
    if data is None:
        data = {}
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    try:
        module = importlib.import_module(f"experiments.{experiment_name}")
        func_name = f"compute_{experiment_name}_response"
        func = getattr(module, func_name)
        result = func(**data)
        return jsonify(result)
    except ImportError:
        return jsonify({"error": "Experiment module not found"}), 404
    except AttributeError:
        return jsonify({"error": f"Compute function {func_name} not found in experiment module"}), 400
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
