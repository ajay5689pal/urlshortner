from flask import Flask, request, redirect, render_template, jsonify
from models import db, URL
from config import Config
import string, random
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Create DB
with app.app_context():
    db.create_all()

def generate_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# Create Short URL
@app.route('/shorten', methods=['POST'])
def shorten():
    data = request.json
    original_url = data.get('url')
    custom_code = data.get('custom')
    
    if custom_code:
        existing = URL.query.filter_by(short_code=custom_code).first()
        if existing:
            return jsonify({"error": "Custom code already taken"}), 400
        short_code = custom_code
    else:
        short_code = generate_code()

    new_url = URL(original_url=original_url, short_code=short_code)
    db.session.add(new_url)
    db.session.commit()

    return jsonify({
        "short_url": request.host_url + short_code
    })

# Redirect
@app.route('/<code>')
def redirect_url(code):
    url = URL.query.filter_by(short_code=code).first()
    
    if not url:
        return "URL not found", 404

    if url.expiry and datetime.utcnow() > url.expiry:
        return "Link expired", 410

    url.clicks += 1
    db.session.commit()

    return redirect(url.original_url)

# Analytics
@app.route('/stats/<code>')
def stats(code):
    url = URL.query.filter_by(short_code=code).first()
    
    if not url:
        return jsonify({"error": "Not found"}), 404

    return jsonify({
        "original_url": url.original_url,
        "clicks": url.clicks,
        "created_at": url.created_at
    })

if __name__ == '__main__':
    app.run(debug=True)