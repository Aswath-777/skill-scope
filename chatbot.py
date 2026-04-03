from flask import Blueprint, request, jsonify

chatbot_bp = Blueprint('chatbot', __name__)

# Example courses for each category
COURSES = {
    "python": [
        "Python Fundamentals",
        "web development using python",
        "Python Data Structures",
        "Data Science with Python",
        "Python for Everybody",
        "Advanced Python"   
    ],
    "web": [
        "HTML & CSS Basics",
        "Fullstack Web Development",
        "JavaScript Essentials"
    ],
    "sql": [
        "SQL for Beginners",
        "Database Management",
        "Advanced SQL Queries"
    ]
}

@chatbot_bp.route('/chatbot', methods=['POST'])
def chatbot():
    """
    Receives a message from the user and returns relevant courses.
    """
    data = request.get_json()
    user_msg = data.get('message', '').lower()

    response = "Sorry, I don’t understand. Try asking about Python, Web Development, or SQL!"

    # Check keywords in user message
    if "python" in user_msg:
        response = "Here are some Python courses you might like:\n- " + "\n- ".join(COURSES["python"])
    elif "html" in user_msg or "css" in user_msg or "web" in user_msg:
        response = "Check out these Web Development courses:\n- " + "\n- ".join(COURSES["web"])
    elif "sql" in user_msg or "database" in user_msg:
        response = "Here are some SQL and Database courses:\n- " + "\n- ".join(COURSES["sql"])

    return jsonify({"response": response})
