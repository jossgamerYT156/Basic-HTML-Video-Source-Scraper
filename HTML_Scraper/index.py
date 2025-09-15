import time
import threading
import webbrowser
import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

link = ""  # link to scrape goes here.
# output html file name, auto timestamped to avoid overwrite
outfile = f"videos_{datetime.datetime.now():%Y%m%d_%H%M%S}.html"

# Flag for stopping loop
stop_flag = False


def key_listener():
    """Listen for 's' key to stop scraping loop."""
    global stop_flag
    while True:
        key = input().strip().lower()
        if key == "s":
            stop_flag = True
            break


def is_video_link(url: str) -> bool:
    """Check if a URL looks like a video file."""
    video_exts = [".mp4", ".webm", ".ogg", ".m3u8"]
    return any(url.lower().endswith(ext) for ext in video_exts)


def collect_links(driver, collected):
    """Collect only <video> and <source> links into set."""
    for video in driver.find_elements(By.TAG_NAME, "video"):
        if (src := video.get_attribute("src")):
            collected.add(src)

        for source in video.find_elements(By.TAG_NAME, "source"):
            if (s := source.get_attribute("src")):
                collected.add(s)

    return collected


def generate_video_grid(infile="collected_links.txt", out=outfile):
    """Generate HTML grid page of collected video links."""
    with open(infile, "r", encoding="utf-8") as f:
        links = [line.strip() for line in f if line.strip()]

    html_start = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Video Grid</title>
<style>
  body {
    background: #111;
    color: #eee;
    font-family: sans-serif;
    margin: 0;
    padding: 0;
  }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 10px;
    padding: 10px;
  }
  video {
    width: 100%;
    max-height: 240px;
    background: #000;
  }
</style>
</head>
<body>
<h2 style="padding:10px;">Collected Videos</h2>
<div class="grid">
"""

    html_end = """
</div>
</body>
</html>
"""

    video_tags = "\n".join(
        [f'  <video src="{link}" controls loading="lazy"></video>' for link in links]
    )

    with open(out, "w", encoding="utf-8") as f:
        f.write(html_start + video_tags + html_end)

    print(f"Generated {out} with {len(links)} videos.")


def main(url, max_cycles=50):
    global stop_flag

    options = Options()
    # comment this out if you want to see the browser
    # options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")

    driver = webdriver.Chrome(service=Service(), options=options)
    driver.get(url)

    time.sleep(1)
    driver.execute_script("window.scrollBy(0, 50);")  # simulate Enter
    time.sleep(0.5)
    driver.execute_script("window.scrollBy(0, window.innerHeight);")  # first scroll

    collected = set()

    listener_thread = threading.Thread(target=key_listener, daemon=True)
    listener_thread.start()

    print("Started collecting links. Press 's' + Enter to stop.")

    count = 0
    while not stop_flag and count < max_cycles:
        collect_links(driver, collected)
        driver.execute_script("window.scrollBy(0, window.innerHeight * 2);")
        time.sleep(5)
        collect_links(driver, collected)
        count += 1

    driver.quit()

    with open("collected_links.txt", "w", encoding="utf-8") as f:
        for link in collected:
            f.write(link + "\n")

    print(f"Saved {len(collected)} links as plain text to collected_links.txt")

    choice = input("Save collected links to html? (y/n): ").strip().lower()
    if choice == "y":
        generate_video_grid()


if __name__ == "__main__":
    main(link)
