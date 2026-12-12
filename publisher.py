from datetime import datetime
from database import set_post_status

def publish(post):
    """
    Safe demonstration adapter.
    It does not contact social-media platforms.
    Add official, approved platform API logic here when credentials and permissions exist.
    """
    note = (
        f"DEMO ONLY: scheduled item #{post['id']} for {post['platform']} was processed locally. "
        "No social media account was contacted."
    )
    set_post_status(
        post["id"], "published_demo", note,
        datetime.now().astimezone().isoformat(timespec="seconds")
    )
    print(note)
