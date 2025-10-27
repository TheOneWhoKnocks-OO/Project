from flask import Flask, request, jsonify
from flask_cors import CORS
from recommender import (   
    getPlatformsBySkill,
    get_missing_skills,
    getReferences,
    generate_student_progress,
    get_internships,
    getAllFields
)

app = Flask(__name__)
CORS(app)

@app.route("/fields", methods=["GET"])
def fields():
    results = getAllFields()
    return jsonify(results if results else [])

@app.route("/platforms", methods=["GET"])
def platforms():
    skill_name = request.args.get("skill_name")

    if not skill_name or skill_name.strip() == "":
        return jsonify({"error": "Missing or empty 'skill_name' parameter"}), 400

    results = getPlatformsBySkill(skill_name)
    return jsonify(results if results else [])

@app.route("/missing_skills", methods=["POST"])
def missing_skills():
    data = request.get_json(silent=True) or {}
    user_skills = data.get("user_skills") or []
    field_name = data.get("field_name")

    if not isinstance(user_skills, list):
        return jsonify({"error": "'user_skills' must be a list"}), 400

    if field_name:
        missing = get_missing_skills(user_skills, field_name)
        return jsonify({"field_name": field_name, "missing_skills": missing})
    else:
        missing = get_missing_skills(user_skills)
        return jsonify({"missing_skills_per_field": missing})

@app.route("/references", methods=["POST"])
def references():
    data = request.get_json(silent=True) or {}
    user_skills = data.get("user_skills") or []
    field_name = data.get("field_name")

    if not isinstance(user_skills, list):
        return jsonify({"error": "'user_skills' must be a list"}), 400

    if not field_name or field_name.strip() == "":
        return jsonify({"error": "Missing or empty 'field_name'"}), 400

    refs = getReferences(user_skills, field_name)
    return jsonify({"field_name": field_name, "references": refs})

@app.route("/progress", methods=["POST"])
def progress():
    data = request.get_json(silent=True) or {}
    user_skills = data.get("user_skills") or []
    field_name = data.get("field_name", "")

    if not isinstance(user_skills, list):
        return jsonify({"error": "'user_skills' must be a list"}), 400

    progress = generate_student_progress(user_skills, field_name or "")
    return jsonify(progress)

@app.route("/internships", methods=["POST"])
def internships():
    data = request.get_json(silent=True) or {}
    user_skills = data.get("user_skills") or []
    education = data.get("education")
    field_name = data.get("field_name")
    location = data.get("location")
    limit = data.get("limit")

    if not isinstance(user_skills, list):
        return jsonify({"error": "'user_skills' must be a list"}), 400

    results = get_internships(user_skills, education, field_name, location, limit)
    return jsonify(results)

if __name__ == "__main__":
    app.run(debug=True)
