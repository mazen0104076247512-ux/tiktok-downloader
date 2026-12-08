import yt_dlp


def download_tiktok(url, output_folder="downloads"):
    ydl_opts = {
        "outtmpl": f"{output_folder}/%(title).50s_%(id)s.%(ext)s",
        "format": "best",
        "noplaylist": True,
        "quiet": False,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print("جاري جلب بيانات الفيديو والتحميل...")
            ydl.download([url])
            print("تم التحميل بنجاح!")
    except Exception as e:
        print(f"حدث خطأ أثناء التحميل: {e}")


if __name__ == "__main__":
    video_url = input("أدخل رابط فيديو تيك توك: ").strip()
    if video_url:
        download_tiktok(video_url)