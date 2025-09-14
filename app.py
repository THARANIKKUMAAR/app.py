from flask import Flask, render_template_string, jsonify
from flask_sqlalchemy import SQLAlchemy
import random, datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///traffic.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# Database Model
class TrafficLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    signal_name = db.Column(db.String(50))
    traffic_volume = db.Column(db.Integer)
    green_time = db.Column(db.Integer)
    timestamp = db.Column(db.DateTime)

# Junction with 4 signals
signals = {
    "Signal A": {"traffic": 0, "green_time": 30},
    "Signal B": {"traffic": 0, "green_time": 30},
    "Signal C": {"traffic": 0, "green_time": 30},
    "Signal D": {"traffic": 0, "green_time": 30},
}

# AI Optimization Logic
def optimize_signals(signals):
    total_traffic = sum([signals[s]["traffic"] for s in signals])
    if total_traffic == 0:
        return signals
    for s in signals:
        # Proportional green time (min 10 sec)
        signals[s]["green_time"] = max(
            10, int((signals[s]["traffic"] / total_traffic) * 120)
        )
    return signals

# Dashboard HTML (inline)
dashboard_html = """
<!DOCTYPE html>
<html>
<head>
    <title>Smart Traffic Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f7f7f7; text-align: center; }
        .signal-card {
            display: inline-block; background: #fff; padding: 15px; margin: 10px;
            border-radius: 12px; box-shadow: 0 2px 6px rgba(0,0,0,0.1); width: 200px;
        }
    </style>
</head>
<body>
    <h2>🚦 Smart Traffic Management System</h2>
    <div id="signals"></div>

    <script>
    async function fetchTraffic() {
        let response = await fetch("/get_traffic");
        let data = await response.json();
        let signalsDiv = document.getElementById("signals");
        signalsDiv.innerHTML = "";
        for (let signal in data) {
            signalsDiv.innerHTML += `
                <div class="signal-card">
                    <h3>${signal}</h3>
                    <p>Traffic Volume: ${data[signal].traffic}</p>
                    <p>Green Time: ${data[signal].green_time} sec</p>
                </div>
            `;
        }
    }
    setInterval(fetchTraffic, 3000);
    fetchTraffic();
    </script>
</body>
</html>
"""

@app.route("/")
def dashboard():
    return render_template_string(dashboard_html)

@app.route("/get_traffic")
def get_traffic():
    # Simulate random traffic
    for s in signals:
        signals[s]["traffic"] = random.randint(10, 100)
    optimize_signals(signals)

    # Save to DB
    for s, data in signals.items():
        log = TrafficLog(
            signal_name=s,
            traffic_volume=data["traffic"],
            green_time=data["green_time"],
            timestamp=datetime.datetime.now()
        )
        db.session.add(log)
    db.session.commit()

    return jsonify(signals)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
