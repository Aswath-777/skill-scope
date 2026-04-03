import requests
from bs4 import BeautifulSoup
import sqlite3

DB_FILE = 'courses.db'

def get_db():
    """Return a SQLite connection with row factory."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def scrape_courses():
    """
    Scrapes the first 5 Python articles from GeeksforGeeks,
    saves them in the database, and returns a list of inserted courses.
    """
    url = "https://www.geeksforgeeks.org/python-programming-language/"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
    except requests.RequestException as e:
        print("Error fetching page:", e)
        return []  # Return empty list on failure

    soup = BeautifulSoup(response.text, "html.parser")

    # Example: Find first 5 article titles and links
    articles = soup.find_all("h2")[:5]  # you can adjust the selector if needed
    scraped_courses = []

    conn = get_db()
    cursor = conn.cursor()

    for article in articles:
        title = article.text.strip()
        link_tag = article.find("a")
        link = link_tag['href'] if link_tag else url  # fallback to main page
        image_url = "default.png"  # placeholder; can enhance later

        # Insert into database
        cursor.execute(
            "INSERT INTO courses (title, url, platform, image_url) VALUES (?, ?, ?, ?)",
            (title, link, "GeeksforGeeks", image_url)
        )

        scraped_courses.append({
            "title": title,
            "url": link,
            "platform": "GeeksforGeeks",
            "image_url": image_url
        })

    conn.commit()
    conn.close()

    return scraped_courses  # always return a list
