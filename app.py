
import os
import uuid
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from services.listing_service import generate_listing

app = Flask(__name__)

# Configuration
app.config["SECRET_KEY"] = "listingforge-secret-key"
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({
        "status": "success",
        "message": "ListingForge backend is running!"
    })


# Image Upload
@app.route("/upload", methods=["POST"])
def upload_image():

    if "product_image" not in request.files:
        return jsonify({"error": "No image selected"}), 400

    file = request.files["product_image"]

    if file.filename == "":
        return jsonify({"error": "Please select an image"}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": "Only PNG, JPG, JPEG and WEBP images are allowed"
        }), 400

    filename = secure_filename(file.filename)
    unique_filename = f"{uuid.uuid4().hex}_{filename}"

    file.save(
        os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)
    )

    return jsonify({
        "status": "success",
        "message": "Product image uploaded successfully!",
        "filename": unique_filename
    })


# AI Product Listing Generation
@app.route("/generate-listing", methods=["POST"])
def generate_product_listing():

    data = request.get_json(silent=True) or {}

    product_details = data.get("product_details", "").strip()

    if not product_details:
        return jsonify({
            "status": "error",
            "message": "Please enter product details."
        }), 400

    try:
        ai_result = generate_listing(product_details)

        if ai_result.startswith("AI Error:"):
            return jsonify({
                "status": "error",
                "message": ai_result
            }), 502

        return jsonify({
            "status": "success",
            "message": "Product listing generated successfully!",
            "listing": ai_result
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
