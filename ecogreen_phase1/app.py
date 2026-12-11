
import hmac
import os
import re
import secrets
import sqlite3
import uuid
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, session, url_for


from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from database import close_db, get_db, init_db


app = Flask(__name__)
app.config.from_object(Config)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)



# SQLite is built into Python. Flask already includes Werkzeug for password hashing.
init_db(app)
app.teardown_appcontext(close_db)

ALLOWED_CATEGORIES = {
    "Tree Planting",
    "Energy Saving",
    "Waste Reduction",
    "Water Conservation",
}
ALLOWED_IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
CATEGORY_CLASSES = {
    "Tree Planting": "tree-planting",
    "Energy Saving": "energy-saving",
    "Waste Reduction": "waste-reduction",
    "Water Conservation": "water-conservation",
}


def create_csrf_token():
    """Create or return the CSRF token associated with this browser session."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = create_csrf_token


@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")
    g.user = None

    if user_id is not None:
        g.user = get_db().execute(
            "SELECT id, full_name, email, eco_points FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()

        if g.user is None:
            session.clear()


@app.before_request
def protect_state_changes():
    if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
        return None

    expected_token = session.get("csrf_token", "")
    submitted_token = (
        request.form.get("csrf_token")
        or request.headers.get("X-CSRF-Token", "")
    )

    if not expected_token or not submitted_token or not hmac.compare_digest(
        expected_token,
        submitted_token,
    ):
        if request.path.startswith("/api/"):
            return jsonify(error="Your session token expired. Refresh the page and try again."), 400
        abort(400, description="Your session token expired. Refresh the page and try again.")

    return None


@app.context_processor
def inject_template_user():
    return {
        "current_user": g.get("user"),
        "username": g.user["full_name"] if g.get("user") else "EcoGreen Champion",
    }


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            if request.path.startswith("/api/"):
                return jsonify(error="Please log in to continue."), 401
            return redirect(url_for("login", next=request.path))
        return view(**kwargs)

    return wrapped_view


def format_time_label(value):
    try:
        created = datetime.strptime(value, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return "Recently"

    seconds = max(0, int((datetime.now(timezone.utc) - created).total_seconds()))
    if seconds < 60:
        return "Just now"
    if seconds < 3600:
        minutes = max(1, seconds // 60)
        return f"{minutes}m ago"
    if seconds < 86400:
        hours = max(1, seconds // 3600)
        return f"{hours}h ago"
    days = seconds // 86400
    if days == 1:
        return "Yesterday"
    if days < 30:
        return f"{days}d ago"
    return created.strftime("%d %b %Y")


def get_community_posts(user_id):
    db = get_db()
    rows = db.execute(
        """
        SELECT
            p.id,
            p.user_id,
            p.author_name,
            p.message,
            p.category,
            p.photo_path,
            p.created_at,
            p.initial_likes,
            p.initial_likes + (
                SELECT COUNT(*) FROM likes AS l WHERE l.post_id = p.id
            ) AS likes,
            EXISTS (
                SELECT 1 FROM likes AS own_like
                WHERE own_like.post_id = p.id AND own_like.user_id = ?
            ) AS liked_by_user,
            (
                SELECT COUNT(*) FROM comments AS c WHERE c.post_id = p.id
            ) AS comment_count
        FROM posts AS p
        ORDER BY datetime(p.created_at) DESC, p.id DESC
        """,
        (user_id,),
    ).fetchall()

    if not rows:
        return []

    post_ids = [row["id"] for row in rows]
    placeholders = ",".join("?" for _ in post_ids)
    comment_rows = db.execute(
        f"""
        SELECT c.id, c.post_id, c.body, c.created_at, u.full_name AS author_name
        FROM comments AS c
        JOIN users AS u ON u.id = c.user_id
        WHERE c.post_id IN ({placeholders})
        ORDER BY datetime(c.created_at), c.id
        """,
        post_ids,
    ).fetchall()

    comments_by_post = {post_id: [] for post_id in post_ids}
    for comment in comment_rows:
        comments_by_post[comment["post_id"]].append(
            {
                "id": comment["id"],
                "author_name": comment["author_name"],
                "body": comment["body"],
                "time_label": format_time_label(comment["created_at"]),
            }
        )

    posts = []
    for row in rows:
        post = dict(row)
        post["initial"] = post["author_name"][:1].upper()
        post["time"] = format_time_label(post["created_at"])
        post["category_class"] = CATEGORY_CLASSES.get(post["category"], "tree-planting")
        post["photo_url"] = (
            url_for("static", filename=post["photo_path"])
            if post["photo_path"]
            else None
        )
        post["comments"] = comments_by_post[post["id"]]
        posts.append(post)

    return posts


def get_post_for_user(post_id, user_id):
    rows = get_community_posts(user_id)
    for post in rows:
        if post["id"] == post_id:
            return post
    return None


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if g.user is not None:
        return redirect(url_for("home"))

    form_values = {"firstname": "", "email": ""}
    field_errors = {}

    if request.method == "POST":
        full_name = request.form.get("firstname", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        repeated_password = request.form.get("repeat-password", "")
        form_values = {"firstname": full_name, "email": email}

        if not full_name:
            field_errors["firstname"] = "Full Name must be filled."
        elif len(full_name) > 80:
            field_errors["firstname"] = "Name must be 80 characters or fewer."
        elif len(full_name) < 3:
            field_errors["firstname"] = "Name must be at least 3 characters long."

        if not email:
            field_errors["email"] = "Email must be filled."
        elif len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            field_errors["email"] = "Enter a valid email address."

        if not password:
            field_errors["password"] = "Enter a valid password."
        elif len(password) < 8:
            field_errors["password"] = "Password must contain at least 8 characters."

        if not repeated_password:
            field_errors["repeat-password"] = "This field must be filled."
        elif password and password != repeated_password:
            mismatch_message = "Passwords do not match."
            field_errors["password"] = mismatch_message
            field_errors["repeat-password"] = mismatch_message

        if field_errors:
            flash("Please correct the highlighted fields.", "error")
        else:
            db = get_db()
            try:
                cursor = db.execute(
                    """
                    INSERT INTO users (full_name, email, password_hash)
                    VALUES (?, ?, ?)
                    """,
                    (full_name, email, generate_password_hash(password)),
                )
                db.commit()
            except sqlite3.IntegrityError:
                field_errors["email"] = "An account with that email already exists. Log in instead."
                flash(field_errors["email"], "error")
            else:
                session.clear()
                session["user_id"] = cursor.lastrowid
                session["csrf_token"] = secrets.token_urlsafe(32)
                session.permanent = True
                flash("Your EcoGreen account has been created.", "success")
                return redirect(url_for("home"))

    return render_template(
        "signup.html",
        field_errors=field_errors,
        form_values=form_values,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if g.user is not None:
        return redirect(url_for("home"))

    form_values = {"email": ""}
    field_errors = {}

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        form_values = {"email": email}

        if not email:
            field_errors["email"] = "This field must be filled."
        elif len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            field_errors["email"] = "Enter a valid email address."

        if not password:
            field_errors["password"] = "This field must be filled."

        if field_errors:
            flash("Please correct the highlighted fields.", "error")
        else:
            user = get_db().execute(
                "SELECT id, password_hash FROM users WHERE email = ? COLLATE NOCASE",
                (email,),
            ).fetchone()

            if user is None or not check_password_hash(user["password_hash"], password):
                mismatch_message = "Email and password do not match."
                field_errors["email"] = mismatch_message
                field_errors["password"] = mismatch_message
                flash(mismatch_message, "error")
            else:
                session.clear()
                session["user_id"] = user["id"]
                session["csrf_token"] = secrets.token_urlsafe(32)
                session.permanent = True
                flash("Welcome back to EcoGreen.", "success")
                return redirect(url_for("home"))

    return render_template(
        "login.html",
        field_errors=field_errors,
        form_values=form_values,
    )


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Main application pages
# ---------------------------------------------------------------------------

@app.route("/")
@login_required
def home():
    dashboard_data = {
        "username": g.user["full_name"],
        "country": "Kenya",
        "available_points": g.user["eco_points"],
        "green_distance": 11.6,
        "co2_saved": 1.7,
        "local_context": [
            {"value": "4.2 t/yr", "label": "Household CO₂", "note": "Illustrative reference"},
            {"value": "27%", "label": "Recycling", "note": "Illustrative reference"},
            {"value": "58%", "label": "Green commute", "note": "Illustrative reference"},
        ],
        "challenges": [
            {
                "category": "Tree planting",
                "title": "Miyawaki micro-forest",
                "description": "Plant a native grove — like the Alliance High School Miyawaki forest.",
            },
            {
                "category": "Waste reduction",
                "title": "Plastic recovery drive",
                "description": "Collect and recycle 5 kg of plastic under your county waste framework.",
            },
            {
                "category": "Green transport",
                "title": "Boda-free week",
                "description": "Replace 3 motorised trips with walking or cycling around town.",
            },
        ],
        "missions": [
            {"title": "Avoid 5 kg CO₂ this week", "progress": "2 kg / 5 kg", "percent": 65, "icon": "♧"},
            {"title": "Use public transport 3 times", "progress": "0 / 3 trips", "percent": 0, "icon": "▤"},
            {"title": "Walk or cycle 10 km", "progress": "0 km / 10 km", "percent": 0, "icon": "⌁"},
        ],
        "nearby_partners": [
            {"name": "Java House — Sarit", "offer": "10% off any meal", "points": 800, "icon": "☕"},
            {"name": "Carrefour — TRM Mall", "offer": "KES 200 grocery voucher", "points": 1500, "icon": "🛒"},
            {"name": "Naivas — CBD", "offer": "Free bicycle service", "points": 1200, "icon": "🛍"},
            {"name": "Total Energies — Westlands", "offer": "Free bike check-up", "points": 500, "icon": "⛽"},
            {"name": "Bata — Kenyatta Ave", "offer": "15% off walking shoes", "points": 2000, "icon": "👟"},
            {"name": "GreenBikes — Ngong Rd", "offer": "KES 50 off bike rental", "points": 600, "icon": "🚲"},
        ],
        "rewards": [
            {"name": "Healthy drink", "provider": "Green Café", "points": 250, "icon": "🥤"},
            {"name": "100MB Data Bundle", "provider": "Safaricom", "points": 500, "icon": "📶"},
            {"name": "Market voucher", "provider": "EcoMart", "points": 600, "icon": "🛍"},
            {"name": "Transit pass", "provider": "City Transit", "points": 1000, "icon": "🎟"},
            {"name": "1GB Data Bundle", "provider": "Safaricom", "points": 2000, "icon": "📱"},
        ],
        "recent_journeys": [
            {"mode": "Cycling", "distance": "0.10 km", "duration": "3 min", "points": "+0", "icon": "🚲"},
            {"mode": "Walking", "distance": "0.10 km", "duration": "5 min", "points": "+0", "icon": "🚶"},
            {"mode": "Walking", "distance": "0.00 km", "duration": "1 min", "points": "+0", "icon": "🚶"},
            {"mode": "Walking", "distance": "0.00 km", "duration": "2 min", "points": "+0", "icon": "🚶"},
            {"mode": "Walking", "distance": "0.00 km", "duration": "1 min", "points": "+0", "icon": "🚶"},
        ],
    }

    return render_template("index.html", active_page="home", **dashboard_data)


@app.route("/community")
@login_required
def community():
    return render_template(
        "community.html",
        active_page="community",
        community_posts=get_community_posts(g.user["id"]),
    )


@app.route("/leaderboard")
@login_required
def leaderboard():
    podium_members = [
        {
            "name": g.user["full_name"],
            "points": g.user["eco_points"],
            "rank": 2,
            "position_label": "2nd",
            "medal": "second",
            "medal_icon": "🥈",
            "is_current_user": True,
        },
        {
            "name": "Anonymous",
            "points": 50,
            "rank": 1,
            "position_label": "1st",
            "medal": "first",
            "medal_icon": "👑",
            "is_current_user": False,
        },
        {
            "name": "khaembalik2011",
            "points": 5,
            "rank": 3,
            "position_label": "3rd",
            "medal": "third",
            "medal_icon": "🥉",
            "is_current_user": False,
        },
    ]
    other_members = [
        {"rank": 4, "name": "Onesmus N.", "points": 5},
        {"rank": 5, "name": "christine O.", "points": 0},
        {"rank": 6, "name": "mamicod520", "points": 0},
        {"rank": 7, "name": "liz_khaemba2011", "points": 0},
        {"rank": 8, "name": "dadarita22", "points": 0},
        {"rank": 9, "name": "veronjenga960", "points": 0},
        {"rank": 10, "name": "Felix K.", "points": -16},
    ]
    return render_template(
        "leaderboard.html",
        active_page="leaderboard",
        podium_members=podium_members,
        other_members=other_members,
    )


@app.route("/convert")
@login_required
def convert():
    exchange_rate = 1.45
    available_points = g.user["eco_points"]
    cash_tiers = [
        {"points": points, "value": points * exchange_rate}
        for points in [100, 250, 500, 1000, 2500, 5000, 10000]
    ]
    earning_rates = [
        {"mode": "Walking", "points": 6.7},
        {"mode": "Cycling", "points": 2.0},
        {"mode": "Public Transport", "points": 1.0},
    ]
    return render_template(
        "convert.html",
        active_page="convert",
        available_points=available_points,
        green_km=11.6,
        co2_saved=1.7,
        exchange_rate=exchange_rate,
        cash_tiers=cash_tiers,
        earning_rates=earning_rates,
    )


@app.route("/notifications")
@login_required
def notifications():
    notification_items = [
        {
            "id": 1,
            "title": "Time to move!",
            "message": "You haven't tracked a green journey in a while. Start earning EcoPoints now!",
            "time_label": "3h ago",
        },
        {
            "id": 2,
            "title": "Time to move!",
            "message": "You haven't tracked a green journey in a while. Start earning EcoPoints now!",
            "time_label": "27d ago",
        },
        {
            "id": 3,
            "title": "Time to move!",
            "message": "You haven't tracked a green journey in a while. Start earning EcoPoints now!",
            "time_label": "31d ago",
        },
        {
            "id": 4,
            "title": "Time to move!",
            "message": "You haven't tracked a green journey in a while. Start earning EcoPoints now!",
            "time_label": "37d ago",
        },
        {
            "id": 5,
            "title": "Time to move!",
            "message": "You haven't tracked a green journey in a while. Start earning EcoPoints now!",
            "time_label": "42d ago",
        },
        {
            "id": 6,
            "title": "Time to move!",
            "message": "You haven't tracked a green journey in a while. Start earning EcoPoints now!",
            "time_label": "43d ago",
        },
        {
            "id": 7,
            "title": "Time to move!",
            "message": "You haven't tracked a green journey in a while. Start earning EcoPoints now!",
            "time_label": "43d ago",
        },
    ]
    return render_template(
        "notifications.html",
        notification_items=notification_items,
        active_page="notifications",
    )


@app.route("/settings")
@login_required
def settings():
    return render_template(
        "settings.html",
        active_page="settings",
        user_email=g.user["email"],
    )


# ---------------------------------------------------------------------------
# Community API: posts, likes and comments
# ---------------------------------------------------------------------------

@app.route("/api/community/posts", methods=["POST"])
@login_required
def create_community_post():
    message = request.form.get("message", "").strip()
    category = request.form.get("category", "").strip()

    if not message or len(message) > 280:
        return jsonify(error="Your post must be between 1 and 280 characters."), 400
    if category not in ALLOWED_CATEGORIES:
        return jsonify(error="Choose a valid action category."), 400

    photo = request.files.get("photo")
    photo_path = None
    saved_photo_path = None

    if photo and photo.filename:
        extension = os.path.splitext(photo.filename)[1].lower()
        expected_mime = ALLOWED_IMAGE_TYPES.get(extension)
        if expected_mime is None or photo.mimetype != expected_mime:
            return jsonify(error="Use a JPG, PNG, WEBP or GIF image."), 400

        filename = f"{uuid.uuid4().hex}{extension}"
        saved_photo_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        photo.save(saved_photo_path)
        photo_path = f"uploads/community/{filename}"

    db = get_db()
    try:
        cursor = db.execute(
            """
            INSERT INTO posts (user_id, author_name, message, category, photo_path)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                g.user["id"],
                g.user["full_name"],
                message,
                category,
                photo_path,
            ),
        )
        db.commit()
    except Exception:
        db.rollback()
        if saved_photo_path and os.path.exists(saved_photo_path):
            os.remove(saved_photo_path)
        raise

    post = get_post_for_user(cursor.lastrowid, g.user["id"])
    return jsonify(post=post), 201


@app.route("/api/community/posts/<int:post_id>/like", methods=["POST"])
@login_required
def toggle_post_like(post_id):
    db = get_db()
    post = db.execute(
        "SELECT id, initial_likes FROM posts WHERE id = ?",
        (post_id,),
    ).fetchone()
    if post is None:
        return jsonify(error="That community post no longer exists."), 404

    existing_like = db.execute(
        "SELECT 1 FROM likes WHERE post_id = ? AND user_id = ?",
        (post_id, g.user["id"]),
    ).fetchone()

    if existing_like:
        db.execute(
            "DELETE FROM likes WHERE post_id = ? AND user_id = ?",
            (post_id, g.user["id"]),
        )
        liked = False
    else:
        db.execute(
            "INSERT INTO likes (post_id, user_id) VALUES (?, ?)",
            (post_id, g.user["id"]),
        )
        liked = True

    db.commit()
    like_count = db.execute(
        "SELECT initial_likes + (SELECT COUNT(*) FROM likes WHERE post_id = ?) AS total FROM posts WHERE id = ?",
        (post_id, post_id),
    ).fetchone()["total"]
    return jsonify(liked=liked, like_count=like_count)


@app.route("/api/community/posts/<int:post_id>/comments", methods=["POST"])
@login_required
def add_post_comment(post_id):
    data = request.get_json(silent=True) or {}
    body = str(data.get("body", "")).strip()

    if not body or len(body) > 500:
        return jsonify(error="Your comment must be between 1 and 500 characters."), 400

    db = get_db()
    post_exists = db.execute(
        "SELECT id FROM posts WHERE id = ?",
        (post_id,),
    ).fetchone()
    if post_exists is None:
        return jsonify(error="That community post no longer exists."), 404

    cursor = db.execute(
        "INSERT INTO comments (post_id, user_id, body) VALUES (?, ?, ?)",
        (post_id, g.user["id"], body),
    )
    db.commit()

    comment = db.execute(
        """
        SELECT c.id, c.body, c.created_at, u.full_name AS author_name
        FROM comments AS c
        JOIN users AS u ON u.id = c.user_id
        WHERE c.id = ?
        """,
        (cursor.lastrowid,),
    ).fetchone()
    comment_count = db.execute(
        "SELECT COUNT(*) FROM comments WHERE post_id = ?",
        (post_id,),
    ).fetchone()[0]

    return jsonify(
        comment={
            "id": comment["id"],
            "body": comment["body"],
            "author_name": comment["author_name"],
            "time_label": format_time_label(comment["created_at"]),
        },
        comment_count=comment_count,
    ), 201


@app.route("/api/feedback", methods=["POST"])
@login_required
def save_feedback():
    data = request.get_json(silent=True) or {}
    rating = data.get("rating")
    message = str(data.get("message", "")).strip()
    is_public = bool(data.get("is_public", False))

    if rating is not None and (type(rating) is not int or rating < 1 or rating > 5):
        return jsonify(error="Choose a rating from one to five stars."), 400
    if len(message) > 1000:
        return jsonify(error="Feedback must be 1,000 characters or fewer."), 400
    if rating is None and not message:
        return jsonify(error="Choose a star rating or enter feedback first."), 400

    db = get_db()
    db.execute(
        """
        INSERT INTO feedback (user_id, rating, message, is_public)
        VALUES (?, ?, ?, ?)
        """,
        (g.user["id"], rating, message, int(is_public)),
    )
    db.commit()
    return jsonify(message="Thank you. Your feedback has been saved."), 201


@app.errorhandler(413)
def request_too_large(_error):
    if request.path.startswith("/api/"):
        return jsonify(error="The uploaded file is too large. Maximum size is 5 MB."), 413
    return "The uploaded file is too large. Maximum size is 5 MB.", 413


if __name__ == "__main__":
    app.run(debug=True)
