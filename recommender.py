from dbconnect import makeConn

def getAllFields():
    conn = makeConn()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT DISTINCT field_name
        FROM fields
    """)
    fields = [row[0] for row in cur.fetchall()]  # extract only field_name from each tuple

    cur.close()
    conn.close()

    return {"field_names": fields}

        

def getPlatformsBySkill(skill_name):
    conn = makeConn()
    cur = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT lp.platform_name, lp.platform_url, lp.platform_type
            FROM LearningPlatform lp
            JOIN Skills s ON lp.skill_id = s.skill_id
            WHERE s.skill_name = %s
        """
        cur.execute(query, (skill_name,))
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def get_missing_skills(user_skills, field_name=None):
    user_skills_set = set(user_skills)
    conn = makeConn()
    cur = conn.cursor()

    if field_name:
        cur.execute("""
            SELECT s.skill_name
            FROM skills s
            JOIN field_skills fs ON s.skill_id = fs.skill_id
            JOIN fields f ON fs.field_id = f.field_id
            WHERE f.field_name = %s
        """, (field_name,))
        field_skills = {row[0] for row in cur.fetchall()}
        cur.close()
        conn.close()
        return list(field_skills - user_skills_set)
    else:
        cur.execute("SELECT field_id, field_name FROM fields")
        fields = cur.fetchall()
        missing_per_field = {}
        for field_id, f_name in fields:
            cur.execute("""
                SELECT s.skill_name
                FROM skills s
                JOIN field_skills fs ON s.skill_id = fs.skill_id
                WHERE fs.field_id = %s
            """, (field_id,))
            field_skills = {row[0] for row in cur.fetchall()}
            missing_per_field[f_name] = list(field_skills - user_skills_set)
        cur.close()
        conn.close()
        return missing_per_field

def getReferences(user_skills, field_name):
    missing_skills = get_missing_skills(user_skills, field_name)
    references = []
    for skill in missing_skills:
        platforms = getPlatformsBySkill(skill)
        references.append([skill, platforms])
    return references

def generate_student_progress(user_skills, field_name=None):
    user_skills_set = set(user_skills)
    progress_report = {}
    conn = makeConn()
    cur = conn.cursor()

    if field_name:
        cur.execute("""
            SELECT s.skill_name
            FROM skills s
            JOIN field_skills fs ON s.skill_id = fs.skill_id
            JOIN fields f ON fs.field_id = f.field_id
            WHERE f.field_name = %s
        """, (field_name,))
        field_skills = {row[0] for row in cur.fetchall()}
        progress = (len(user_skills_set & field_skills) / len(field_skills) * 100) if field_skills else 0
        progress_report[field_name] = round(progress, 2)
    else:
        cur.execute("SELECT field_id, field_name FROM fields")
        fields = cur.fetchall()
        for field_id, f_name in fields:
            cur.execute("""
                SELECT s.skill_name
                FROM skills s
                JOIN field_skills fs ON s.skill_id = fs.skill_id
                WHERE fs.field_id = %s
            """, (field_id,))
            field_skills = {row[0] for row in cur.fetchall()}
            progress = (len(user_skills_set & field_skills) / len(field_skills) * 100) if field_skills else 0
            progress_report[f_name] = round(progress, 2)

    cur.close()
    conn.close()
    return progress_report

def get_internships(user_skills=None, education=None, field_name=None, location=None, limit=5):
    user_skills = user_skills or []
    user_skills_set = set(user_skills)

    conn = makeConn()
    cur = conn.cursor(dictionary=True)

    params = []
    query = """
        SELECT 
            i.*,
            GROUP_CONCAT(DISTINCT s.skill_name) AS skills,
            GROUP_CONCAT(DISTINCT f.field_name) AS fields
        FROM internships i
        LEFT JOIN internship_skills isk ON i.internship_id = isk.internship_id
        LEFT JOIN skills s ON isk.skill_id = s.skill_id
        LEFT JOIN internship_fields ifld ON i.internship_id = ifld.internship_id
        LEFT JOIN fields f ON ifld.field_id = f.field_id
    """

    filters = []

    if user_skills:
        placeholders = ",".join(["%s"] * len(user_skills))
        filters.append(f"i.internship_id IN ( \
            SELECT isk.internship_id \
            FROM internship_skills isk \
            JOIN skills s2 ON isk.skill_id = s2.skill_id \
            WHERE s2.skill_name IN ({placeholders}) \
        )")
        params.extend(user_skills)

    if field_name:
        filters.append("i.internship_id IN ( \
            SELECT ifld.internship_id \
            FROM internship_fields ifld \
            JOIN fields f2 ON ifld.field_id = f2.field_id \
            WHERE f2.field_name = %s \
        )")
        params.append(field_name)

    if education:
        education_map = {
            "Postgraduate": ["Postgraduate", "Graduation", "12th", "10th", "Any"],
            "Graduation": ["Graduation", "12th", "10th", "Any"],
            "Diploma": ["Diploma", "12th", "10th", "Any"],
            "12th": ["12th", "10th", "Any"],
            "10th": ["10th", "Any"],
            "Any": ["Any"]
        }
        edu_values = education_map.get(education, [education])
        placeholders = ",".join(["%s"] * len(edu_values))
        filters.append(f"i.eligibility IN ({placeholders})")
        params.extend(edu_values)

    if location:
        filters.append("i.location = %s")
        params.append(location)

    if filters:
        query += " WHERE " + " AND ".join(filters)

    query += " GROUP BY i.internship_id"
    query += " ORDER BY i.end_date ASC"

    if limit:
        query += " LIMIT %s"
        params.append(limit)

    cur.execute(query, tuple(params))
    results = cur.fetchall()
    cur.close()
    conn.close()


    for row in results:
        row["skills"] = row["skills"].split(",") if row["skills"] else []
        row["fields"] = row["fields"].split(",") if row["fields"] else []

        missing = list(set(row["skills"]) - user_skills_set)

        references = []
        for skill in missing:
            platforms = getPlatformsBySkill(skill)  
            references.append({
                "skill": skill,
                "platforms": platforms
            })

        row["missing_skills"] = references

    return results
