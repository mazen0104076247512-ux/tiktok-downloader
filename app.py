import os
import re
import uuid
from flask import Flask, render_template, request, send_file, after_this_request
import yt_dlp

app = Flask(__name__)
DOWNLOAD_FOLDER = "temp_downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)


def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "", name)


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    if request.method == "POST":
        url = request.form.get("url", "").strip()
        if not url:
            error = "يرجى إدخال رابط الفيديو أولاً."
            return render_template("index.html", error=error)

        unique_id = str(uuid.uuid4())[:8]
        output_template = os.path.join(
            DOWNLOAD_FOLDER, f"{unique_id}_%(title).40s.%(ext)s"
        )

        ydl_opts = {
            "outtmpl": output_template,
            "format": "best",
            "noplaylist": True,
            "quiet": True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                downloaded_file = ydl.prepare_filename(info)

                # التأكد من وجود الملف الفعلي بعد التحميل
                if not os.path.exists(downloaded_file):
                    for f in os.listdir(DOWNLOAD_FOLDER):
                        if f.startswith(unique_id):
                            downloaded_file = os.path.join(DOWNLOAD_FOLDER, f)
                            break

                clean_title = sanitize_filename(info.get("title", "tiktok_video"))[:50]
                ext = os.path.splitext(downloaded_file)[1] or ".mp4"
                download_name = f"{clean_title}{ext}"

            @after_this_request
            def remove_file(response):
                try:
                    if os.path.exists(downloaded_file):
                        os.remove(downloaded_file)
                except Exception:
                    pass
                return response

            return send_file(
                downloaded_file,
                as_attachment=True,
                download_name=download_name,
            )

        except Exception as e:
            error = f"تعذر تحميل الفيديو. تأكد من صحة الرابط. ({str(e)})"

    return render_template("index.html", error=error)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)