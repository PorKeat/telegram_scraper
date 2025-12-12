import os
import re
import csv
import time
import sys
from collections import Counter
from telethon import TelegramClient
from config import api_id, api_hash, message_limit, download_media, media_folder

if download_media and not os.path.exists(media_folder):
    os.makedirs(media_folder)

client = TelegramClient("session_name", api_id, api_hash)

# Loading animation
def loading(text, duration=1.5):
    print(text, end="", flush=True)
    for _ in range(5):
        print(".", end="", flush=True)
        time.sleep(duration / 5)
    print("")

# Progress bar
def progress(current, total):
    percent = int((current / total) * 100)
    bar = "#" * (percent // 5)
    space = " " * (20 - len(bar))
    sys.stdout.write(f"\rScraping messages: [{bar}{space}] {percent}%")
    sys.stdout.flush()
    if current == total:
        print(" ✔")

def looks_like_name(text):
    if not text:
        return False
    if not re.match(r"^[A-Za-zក-៝ ]+$", text.strip()):
        return False
    words = text.split()
    return 1 <= len(words) <= 3

async def main():
    loading("Loading your Telegram dialogs")

    dialogs = await client.get_dialogs()

    print("\nSelect type to scrape:")
    print("1: Group")
    print("2: Chat")
    type_choice = input("Enter 1 or 2: ").strip()

    if type_choice == "1":
        loading("Loading your groups")
        groups = [d for d in dialogs if d.is_group or d.is_channel]

        print("\nYour groups/channels:")
        for i, g in enumerate(groups):
            print(f"{i}: {g.name}")

        idx = int(input("\nSelect a group: "))
        chat = groups[idx]

    elif type_choice == "2":
        loading("Loading your private chats")
        chats = [d for d in dialogs if not d.is_group and not d.is_channel]

        print("\nYour private chats:")
        for i, c in enumerate(chats):
            print(f"{i}: {c.name}")

        idx = int(input("\nSelect a chat: "))
        chat = chats[idx]

    else:
        print("Invalid choice.")
        return

    print(f"\nScraping messages from: {chat.name}\n")
    loading("Fetching messages")

    messages = await client.get_messages(chat, limit=message_limit)
    total = len(messages)
    names = []

    # Scraping with progress bar
    for i, msg in enumerate(messages, start=1):
        progress(i, total)

        if looks_like_name(msg.text):
            name = msg.text.strip().upper()
            names.append(name)

            # download media
            if download_media and msg.media:
                filename = f"{media_folder}/{name.replace(' ','_')}_{msg.id}"
                await client.download_media(msg, filename)

    print("\n\nProcessing results...\n")

    name_count = Counter(names)

    print(f"{'NAME':<20} COUNT")
    print("-" * 30)
    for name, count in name_count.items():
        print(f"{name:<20} {count}")

    with open("student_names.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["NAME", "COUNT"])
        for name, count in name_count.items():
            writer.writerow([name, count])

    print("\n✅ Done! CSV saved as student_names.csv")
    if download_media:
        print(f"📁 Media downloaded to folder: {media_folder}")

with client:
    client.loop.run_until_complete(main())
