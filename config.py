import os
from dotenv import load_dotenv

load_dotenv()

# telegram API
api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")

# limit of messages to scrape
message_limit = int(os.getenv("MESSAGE_LIMIT", 1000))

# downlaod media files or not
download_media = os.getenv("DOWNLOAD_MEDIA", "True").lower() == "true"

# folder for downloaded file
media_folder = os.getenv("MEDIA_FOLDER", "downloads")
