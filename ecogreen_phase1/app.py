from flask import Flask, render_template

from config import Config



"""Create and configure the EcoGreen Flask application."""
app = Flask(__name__)
app.config.from_object(Config)

@app.route("/")
def home():
     
    dashboard_data = {
        "username": "Raymond",
        "country": "Kenya",
        "available_points": 55,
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

    return render_template(
        "index.html",
        active_page="home",
        **dashboard_data,
    )

@app.route("/community")
def community():
        community_posts = [
            {
                "name": "Felix Kihiu",
                "initial": "F",
                "time": "Today",
                "category": "Tree Planting",
                "category_class": "tree-planting",
                "message": "I planted a tree during Mazingira day in THE ALLIANCE HIGH SCHOOL.",
                "likes": 1,
            },
            {
                "name": "David Mwangi",
                "initial": "D",
                "time": "Today",
                "category": "Energy Saving",
                "category_class": "energy-saving",
                "message": "Switched our dorm to LED bulbs and cut evening power use by a third.",
                "likes": 17,
            },
            {
                "name": "Brian Otieno",
                "initial": "B",
                "time": "Today",
                "category": "Tree Planting",
                "category_class": "tree-planting",
                "message": "Planted 12 indigenous seedlings behind the science block — our Miyawaki micro-forest is taking root! 🌱",
                "likes": 34,
            },
            {
                "name": "Wangui Kamau",
                "initial": "W",
                "time": "Today",
                "category": "Waste Reduction",
                "category_class": "waste-reduction",
                "message": "Led a clean-up at the school gate and took 8 kg of plastic to the county recycling point.",
                "likes": 21,
            },
        ]

        return render_template(
            "community.html",
            active_page="community",
            username="raymondkioko2010",
            community_posts=community_posts,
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
