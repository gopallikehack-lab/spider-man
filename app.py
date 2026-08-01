import os
import requests
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ==========================================
# CONFIG — Environment Variables
# ==========================================

HF_TOKEN = os.environ.get('HF_TOKEN', '')
HF_DATASET = "gopallikehack/Spidy"

MOVIE_TITLE = "Spider-Man: Brand New Day"
MOVIE_POSTER = "https://i.ibb.co/NnbfFytN/Horizontal-Spider-Man-e54dc360-22c0-11f1-8a01-2f0d4e0eb1bd-1.jpg"

# ==========================================
# FUNCTIONS
# ==========================================

def get_movie_file():
    """Get movie file from HF dataset"""
    try:
        headers = {}
        if HF_TOKEN:
            headers["Authorization"] = f"Bearer {HF_TOKEN}"
        
        response = requests.get(
            f"https://huggingface.co/api/datasets/{HF_DATASET}/files",
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            files = response.json()
            for file in files:
                if file.get('type') == 'file':
                    filename = file.get('path', '')
                    if filename.endswith(('.mp4', '.mkv', '.avi', '.mov')):
                        file_url = f"https://huggingface.co/datasets/{HF_DATASET}/resolve/main/{filename}"
                        if HF_TOKEN:
                            file_url += f"?token={HF_TOKEN}"
                        return {
                            "success": True,
                            "filename": filename,
                            "url": file_url,
                            "size": file.get('size', 0)
                        }
        
        return {"success": False, "error": "No video file found"}
        
    except Exception as e:
        return {"success": False, "error": str(e)}

# ==========================================
# ROUTES
# ==========================================

@app.route('/')
def index():
    return render_template('index.html', 
                         title=MOVIE_TITLE, 
                         poster=MOVIE_POSTER)

@app.route('/api/stream')
def stream_info():
    result = get_movie_file()
    if result.get('success'):
        return jsonify({
            "success": True,
            "url": result['url'],
            "filename": result['filename'],
            "title": MOVIE_TITLE,
            "poster": MOVIE_POSTER
        })
    else:
        return jsonify({
            "success": False,
            "error": result.get('error', 'Failed to load movie')
        })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
