from flask import Flask, render_template, request, send_file
import yt_dlp
import os
import uuid

app = Flask(__name__)

DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        url = request.form.get("url")
        format_type = request.form.get("format")

        unique_id = str(uuid.uuid4())

        output_template = os.path.join(
            DOWNLOAD_FOLDER,
            f"{unique_id}.%(ext)s"
        )

        if format_type == "mp3":

            ydl_opts = {
                "format": "bestaudio/best",
                "outtmpl": output_template,
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            }

        else:

            ydl_opts = {
                "format": "bestvideo+bestaudio/best",
                "outtmpl": output_template,
                "merge_output_format": "mp4"
            }

        try:

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            files = os.listdir(DOWNLOAD_FOLDER)

            for file in files:

                if unique_id in file:

                    return send_file(
                        os.path.join(DOWNLOAD_FOLDER, file),
                        as_attachment=True
                    )

        except Exception as e:
            return f"Erreur : {str(e)}"

    return render_template("index.html")

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 8080))

    app.run(
        host="0.0.0.0",
        port=port
    )
