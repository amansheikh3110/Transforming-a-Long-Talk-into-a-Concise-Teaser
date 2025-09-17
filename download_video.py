import yt_dlp
import os

def list_formats(url):
    ydl_opts = {'listformats': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

def download_video(url, output_path=r"C:\Users\amans.AMAN\Downloads\Internship Project", format_code="best"):
    try:
        if not os.path.exists(output_path):
            os.makedirs(output_path)

        ydl_opts = {
            'format': format_code,
            'outtmpl': f"{output_path}/%(title)s.%(ext)s",
            'noplaylist': True,
        }

        print(f"Downloading video in format: {format_code}")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print("Download Completed!")

    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    video_url = input("Enter Video URL: ")

    print("\nFetching available formats...\n")
    list_formats(video_url)

    chosen_format = input("\nEnter the format code you want to download: ")
    if not chosen_format.strip():
        chosen_format = "best" 

    download_video(video_url, format_code=chosen_format)