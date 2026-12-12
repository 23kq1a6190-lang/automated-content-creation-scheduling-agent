import time
from datetime import datetime
from database import init_db, get_due_posts
from publisher import publish

def main():
    init_db()
    print("Content scheduler is running. Press Ctrl+C to stop.")
    while True:
        now = datetime.now().astimezone().isoformat(timespec="seconds")
        for post in get_due_posts(now):
            try:
                publish(post)
            except Exception as error:
                print(f"Error processing post #{post['id']}: {error}")
        time.sleep(15)

if __name__ == "__main__":
    main()
