# app.py
# Web-based GUI using Flask
# Run: python app.py  (development)
# Production: gunicorn app:app

import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

from calculator import MICROSCOPE_MAGNIFICATIONS, UNIT_CONVERSIONS, calculate_real_size
from database import init_db, save_calculation, get_all_calculations, get_calculations_by_user, delete_calculation

# ------------------------------------------------------------------ #
#  App Setup                                                           #
# ------------------------------------------------------------------ #
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
ALLOWED_EXTS  = {"png", "jpg", "jpeg", "bmp", "tiff", "gif", "webp"}

app = Flask(__name__)
app.config["UPLOAD_FOLDER"]    = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
init_db()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTS


# ------------------------------------------------------------------ #
#  Routes                                                              #
# ------------------------------------------------------------------ #
@app.route("/")
def index():
    microscopes = list(MICROSCOPE_MAGNIFICATIONS.keys())
    units       = list(UNIT_CONVERSIONS.keys())
    return render_template("index.html", microscopes=microscopes, units=units)


@app.route("/api/calculate", methods=["POST"])
def api_calculate():
    username    = request.form.get("username", "").strip()
    size_str    = request.form.get("measured_size", "").strip()
    micro_type  = request.form.get("microscope_type", "")
    output_unit = request.form.get("output_unit", "")
    image_file  = request.files.get("image")

    # Validation
    errors = []
    if not username:
        errors.append("Username is required.")
    if not size_str:
        errors.append("Measured size is required.")
    else:
        try:
            measured_size = float(size_str)
            if measured_size <= 0:
                errors.append("Measured size must be greater than zero.")
        except ValueError:
            errors.append("Measured size must be a valid number.")
    if micro_type not in MICROSCOPE_MAGNIFICATIONS:
        errors.append("Invalid microscope type.")
    if output_unit not in UNIT_CONVERSIONS:
        errors.append("Invalid output unit.")
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    # Save image
    image_filename = None
    if image_file and image_file.filename and allowed_file(image_file.filename):
        image_filename = secure_filename(image_file.filename)
        image_file.save(os.path.join(app.config["UPLOAD_FOLDER"], image_filename))

    # Calculate
    result = calculate_real_size(measured_size, micro_type, output_unit)

    # Persist
    record_id = save_calculation(
        username, micro_type, result["magnification"],
        measured_size, result["real_size"], result["unit_symbol"], image_filename
    )

    return jsonify({
        "success":       True,
        "record_id":     record_id,
        "username":      username,
        "microscope":    micro_type,
        "magnification": result["magnification"],
        "measured_size": measured_size,
        "real_size":     result["real_size"],
        "unit":          result["unit_symbol"],
        "formula":       result["formula_str"],
        "image_url":     f"/static/uploads/{image_filename}" if image_filename else None,
    })


@app.route("/api/history")
def api_history():
    username = request.args.get("username", "").strip()
    rows = get_calculations_by_user(username) if username else get_all_calculations()
    return jsonify({"success": True, "records": rows})


@app.route("/api/delete/<int:record_id>", methods=["DELETE"])
def api_delete(record_id):
    deleted = delete_calculation(record_id)
    return jsonify({"success": deleted})


@app.route("/api/microscopes")
def api_microscopes():
    return jsonify(MICROSCOPE_MAGNIFICATIONS)


@app.route("/api/units")
def api_units():
    return jsonify({k: v["symbol"] for k, v in UNIT_CONVERSIONS.items()})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
