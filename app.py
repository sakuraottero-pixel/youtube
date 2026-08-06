import os
from flask import Flask, request, jsonify, send_file
import yt_dlp

app = Flask(__name__)

# Railway বা ক্লাউড সার্ভারের জন্য /tmp ফোল্ডার ব্যবহার করা ভালো
DOWNLOAD_FOLDER = '/tmp/downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route('/')
def home():
    return "YouTube Audio Downloader is Running!"

@app.route('/download', methods=['GET'])
def download_audio():
    video_url = request.args.get('url')
    
    if not video_url:
        return jsonify({"error": "Please provide a YouTube URL using ?url="}), 400

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': f'{DOWNLOAD_FOLDER}/%(title)s.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
            filename = ydl.prepare_filename(info)
            mp3_filename = os.path.splitext(filename)[0] + '.mp3'
            
        return send_file(mp3_filename, as_attachment=True)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Railway এর পোর্ট ধরার জন্য os.environ.get ব্যবহার করা হয়েছে
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
