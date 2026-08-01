import os
import requests
from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

# ==========================================
# CONFIG
# ==========================================

HF_TOKEN = os.environ.get('HF_TOKEN', '')
HF_DATASET = "gopallikehack/Spidy"

MOVIE_TITLE = "Spider-Man: Brand New Day"
MOVIE_POSTER = "https://i.ibb.co/NnbfFytN/Horizontal-Spider-Man-e54dc360-22c0-11f1-8a01-2f0d4e0eb1bd-1.jpg"
MOVIE_YEAR = "2026"
MOVIE_RATING = "⭐ 4.8/5"
MOVIE_GENRE = "Action • Adventure • Sci-Fi"

# ==========================================
# FUNCTIONS
# ==========================================

def get_movie_file():
    """Get movie file from HF dataset with debug"""
    try:
        headers = {}
        if HF_TOKEN:
            headers["Authorization"] = f"Bearer {HF_TOKEN}"
        
        # Log for debugging
        print(f"[DEBUG] Fetching files from HF dataset: {HF_DATASET}")
        
        response = requests.get(
            f"https://huggingface.co/api/datasets/{HF_DATASET}/files",
            headers=headers,
            timeout=30
        )
        
        print(f"[DEBUG] HF API Status: {response.status_code}")
        
        if response.status_code == 200:
            files = response.json()
            print(f"[DEBUG] Found {len(files)} files")
            
            for file in files:
                print(f"[DEBUG] File: {file.get('path', '')} - Type: {file.get('type', '')}")
                if file.get('type') == 'file':
                    filename = file.get('path', '')
                    # Check for video extensions
                    if filename.lower().endswith(('.mp4', '.mkv', '.avi', '.mov', '.webm')):
                        file_url = f"https://huggingface.co/datasets/{HF_DATASET}/resolve/main/{filename}"
                        if HF_TOKEN:
                            file_url += f"?token={HF_TOKEN}"
                        return {
                            "success": True,
                            "filename": filename,
                            "url": file_url,
                            "size": file.get('size', 0)
                        }
            return {"success": False, "error": "No video file found in dataset"}
        else:
            return {"success": False, "error": f"HF API Error: {response.status_code}"}
        
    except Exception as e:
        return {"success": False, "error": str(e)}

# ==========================================
# ROUTES
# ==========================================

@app.route('/')
def index():
    return render_template('index.html', 
                         title=MOVIE_TITLE, 
                         poster=MOVIE_POSTER,
                         year=MOVIE_YEAR,
                         rating=MOVIE_RATING,
                         genre=MOVIE_GENRE,
                         telegram="@GpSirEra")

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

@app.route('/api/proxy')
def proxy_stream():
    """Proxy streaming with range support"""
    url = request.args.get('url')
    if not url:
        return jsonify({"error": "No URL provided"}), 400
    
    try:
        headers = {}
        if HF_TOKEN:
            headers["Authorization"] = f"Bearer {HF_TOKEN}"
        
        range_header = request.headers.get('Range', '')
        if range_header:
            headers['Range'] = range_header
        
        response = requests.get(url, headers=headers, stream=True, timeout=60)
        
        return Response(
            stream_with_context(response.iter_content(chunk_size=8192)),
            status=response.status_code,
            headers=dict(response.headers)
        )
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/debug')
def debug():
    """Debug endpoint to check HF dataset"""
    result = get_movie_file()
    return jsonify(result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
