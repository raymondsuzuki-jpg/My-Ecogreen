from flask import Flask, render_template

from config import Config



"""Create and configure the EcoGreen Flask application."""
app = Flask(__name__)
app.config.from_object(Config)

username ="Raymond"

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
    podium_members = [
        {
            "name": "raymondkioko2010",
            "points": 9,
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
        username="raymondkioko2010",
        podium_members=podium_members,
        other_members=other_members,
    )

@app.route("/convert")
def convert():
    exchange_rate = 1.45
    available_points = 55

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
        'convert.html',
        active_page='convert',
        available_points=available_points,
        green_km=11.6,
        co2_saved=1.7,
        exchange_rate=exchange_rate,
        cash_tiers=cash_tiers,
        earning_rates=earning_rates,
    )


# IMPORTANT:
# If app.py already contains a function named convert(), do not leave two functions
# registered on /convert. Replace the old route's body or remove the old route first.
# Values above are screenshot-matching demo data. We will replace them with database
# values and real transaction validation during the backend phase.


@app.route("/notifications")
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
def settings():
    return render_template(
        "placeholder.html",
        active_page="settings",
        page_title="Settings",
        page_description="Manage your EcoGreen preferences and account options.",
    )



if __name__ == "__main__":
    app.run(debug=True)
