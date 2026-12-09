from flask import Flask, render_template

from config import Config




app = Flask(__name__)
app.config.from_object(Config)

@app.route("/")
def home():
    return render_template("index.html", active_page="home")

@app.route("/community")
def community():
    return render_template(
        "placeholder.html",
        active_page="community",
        page_title="Community Canvas",
        page_description="Share environmental actions and see what the community is doing.",
    )

@app.route("/leaderboard")
def leaderboard():
    return render_template(
        "placeholder.html",
        active_page="leaderboard",
        page_title="Leaderboard",
        page_description="See how EcoGreen members rank by their environmental impact.",
    )

@app.route("/convert")
def convert():
    return render_template(
        "placeholder.html",
        active_page="convert",
        page_title="EcoPoints Converter",
        page_description="Explore EcoPoints value, earning rates, and available point tiers.",
    )

@app.route("/notifications")
def notifications():
    return render_template(
        "placeholder.html",
        active_page="notifications",
        page_title="Notifications",
        page_description="Your activity updates and EcoGreen announcements will appear here.",
    )

@app.route("/settings")
def settings():
    return render_template(
        "placeholder.html",
        active_page="settings",
        page_title="Settings",
        page_description="Manage your EcoGreen preferences and account options.",
    )




if __name__ == "__main__":    
    app.run(debug=True)
