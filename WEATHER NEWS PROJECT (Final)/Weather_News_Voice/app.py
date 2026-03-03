from flask import Flask, render_template, request, jsonify
import requests
import pyttsx3
import os
import uuid
import time

app = Flask(__name__)

api_key = "b13989793f184149a91141538230103"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/weather", methods=["POST"])
def weather():
    city = request.form.get("city")

    if not city:
        return jsonify({"error": "Please enter a city name."})

    url = f"https://api.weatherapi.com/v1/current.json?key={api_key}&q={city}"

    try:
        response = requests.get(url)
        response.raise_for_status()
        weather_data = response.json()

        temp_c = weather_data["current"]["temp_c"]

        message = f"The current weather in {city} is {temp_c} degrees Celsius."

        # 🔥 Proper Voice Generation
        engine = pyttsx3.init()
        engine.setProperty("rate", 170)

        # Always use Flask static folder path
        static_folder = app.static_folder

        if not os.path.exists(static_folder):
            os.makedirs(static_folder)

        filename = f"weather_{uuid.uuid4().hex}.wav"
        filepath = os.path.join(static_folder, filename)

        engine.save_to_file(message, filepath)
        engine.runAndWait()
        engine.stop()

        # 🔥 Wait until file is fully written
        timeout = 5
        start_time = time.time()
        while not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
            if time.time() - start_time > timeout:
                return jsonify({"error": "Voice generation failed."})
            time.sleep(0.1)

        return jsonify({
            "message": message,
            "audio": f"/static/{filename}"
        })

    except requests.exceptions.RequestException:
        return jsonify({"error": "Error fetching data. Please try again."})
    except KeyError:
        return jsonify({"error": "Invalid city name."})

if __name__ == "__main__":
    app.run(debug=True)