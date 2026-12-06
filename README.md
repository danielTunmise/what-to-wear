# What to Wear

A small website for checking today's weather and getting clothing suggestions. Type your city and see the temperature, a sun or rain icon, and suggestions such as coat, light jacket, t-shirt, umbrella, sunglasses, and water. It uses real weather from the free Open-Meteo service. Works on your phone. No accounts or API keys required.

## Requirements

- Python 3
- Flask
- python-dotenv

## Install dependencies

```bash
pip install flask python-dotenv
```

## Run the server

```bash
python app.py
```

The Flask app runs on port 5000 and is bound to `0.0.0.0`.

## Open on your phone

Connect your phone to the same Wi-Fi as the computer running the app, then open:

```
http://<host-ip>:5000
```

Replace `<host-ip>` with the computer's local IP address, for example `http://192.168.1.42:5000`.

## Access note

Access is local-only. Port 5000 is bound to `0.0.0.0` so phones on the same Wi-Fi can reach it. No keys are required.

## Run tests

```bash
python -m unittest discover -s . -p 'test*.py'
```
