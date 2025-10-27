Student Skill Recommender API

This is a Flask backend that connects to a MySQL database and provides JSON responses for a frontend application. It helps recommend learning platforms, missing skills, progress, and internships for students.

Setup Instructions

1. Install dependencies using:
pip install -r requirements.txt

2. Update database credentials in dbconnect.py:
user="root"
password="yourpassword"
database="students"

3. Run the server:
python server.py

4. The API will be available at:
http://127.0.0.1:5000

CORS is enabled, so you can connect from JavaScript directly.

Data Format

All requests and responses use JSON.

Example input:
{
  "user_skills": ["Python", "Flask"],
  "field_name": "Web Development",
  "education": "Graduation",
  "location": "Remote",
  "limit": 5
}

Example output:
{
  "field_name": "Web Development",
  "missing_skills": ["JavaScript", "HTML"]
}

If no data is found, the API returns an empty list.

API Endpoints

1. /fields (GET)
Returns all available fields.

Output:
{ "field_names": ["AI", "Web Development", "Data Science"] }

If no data:
{ "field_names": [] }

2. /platforms (GET)
Returns platforms where a skill can be learned.

Input (query):
/platforms?skill_name=Python

Output:
[
  {
    "platform_name": "Coursera",
    "platform_url": "https://coursera.org",
    "platform_type": "Online Course"
  }
]

If skill_name is missing:
{ "error": "Missing or empty 'skill_name' parameter" }

If no platforms found:
[]

3. /missing_skills (POST)
Compares user skills with required skills and returns missing ones.

Input:
{ "user_skills": ["Python", "Flask"], "field_name": "Web Development" }

Output:
{ "field_name": "Web Development", "missing_skills": ["JavaScript", "HTML"] }

If field_name is not provided:
{
  "missing_skills_per_field": {
    "AI": ["TensorFlow", "Pandas"],
    "Web Development": ["HTML", "CSS"]
  }
}

If user_skills is not a list:
{ "error": "'user_skills' must be a list" }

4. /references (POST)
Returns learning platforms for missing skills in a field.

Input:
{ "user_skills": ["Python"], "field_name": "AI" }

Output:
{
  "field_name": "AI",
  "references": [
    ["TensorFlow", [{ "platform_name": "Coursera", "platform_url": "https://coursera.org" }]],
    ["PyTorch", [{ "platform_name": "Udemy", "platform_url": "https://udemy.com" }]]
  ]
}

If field_name is missing:
{ "error": "Missing or empty 'field_name'" }

If no platforms found:
Empty arrays for each missing skill

5. /progress (POST)
Calculates progress percentage based on known vs required skills.

Input:
{ "user_skills": ["Python", "Flask"], "field_name": "Web Development" }

Output:
{ "Web Development": 60.0 }

If field_name is not provided:
{
  "AI": 40.0,
  "Web Development": 60.0,
  "Data Science": 20.0
}

If no skills found:
Progress is 0

6. /internships (POST)
Returns internships matching skills, education, field, and location.

Input:
{
  "user_skills": ["Python", "Data Analysis"],
  "education": "Graduation",
  "field_name": "Data Science",
  "location": "Remote",
  "limit": 5
}

Output:
[
  {
    "internship_id": 1,
    "title": "Data Analyst Intern",
    "company": "Tech Corp",
    "skills": ["Python", "SQL", "Excel"],
    "fields": ["Data Science"],
    "missing_skills": [
      {
        "skill": "SQL",
        "platforms": [
          { "platform_name": "Coursera", "platform_url": "https://coursera.org" }
        ]
      }
    ]
  }
]

If no filters:
Returns general internships (up to the limit)

If none found:
Returns an empty list

Education levels are matched automatically (e.g. Postgraduate includes Graduation and 12th)

General Notes

- All responses are in JSON
- Invalid or missing data returns empty lists or error messages
- CORS is enabled for frontend access
- Works with fetch and Axios requests in JavaScript
