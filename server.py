# server.py - X Backend v10.0
import asyncio
import json
import os
import re
import time
import traceback
from datetime import datetime

from aiohttp import web
import aiohttp
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, FloodWaitError
from telethon.sessions import StringSession
from telethon.tl.types import DocumentAttributeFilename
from openpyxl import load_workbook, Workbook

API_ID = 2985935
API_HASH = "a436d51ced3ec96a65d8414eb8e0a92d"

sessions = {}
user_clients = {}
TEMP_DIR = "temp_files"
os.makedirs(TEMP_DIR, exist_ok=True)
pending_confirms = {}

# ====================== УТИЛИТЫ ======================
def normalize_fio(raw):
    if not raw:
        return ""
    words = [re.sub(r'[^A-Za-zА-ЯЁа-яё\-]', '', w) for w in str(raw).strip().split() if w]
    return ' '.join([w[0].upper() + w[1:].lower() for w in words]).upper().replace('Ё', 'Е')

def clean_phone(text):
    if not text:
        return ""
    d = re.sub(r'[^0-9]', '', str(text))
    if len(d) >= 10:
        return '+7' + d[-10:]
    return d

def clean_snils(text):
    if not text:
        return ""
    d = re.sub(r'[^0-9]', '', str(text))
    return d[:11] if len(d) >= 11 else d

def parse_date(val):
    if not val:
        return ""
    s = str(val).strip()
    m = re.search(r'(\d{1,2})[.\-/](\d{1,2})[.\-/](\d{2,4})', s)
    if m:
        d, mo, y = m.group(1), m.group(2), m.group(3)
        if len(y) == 2:
            y = '20' + y if int(y) < 30 else '19' + y
        return f"{d.zfill(2)}.{mo.zfill(2)}.{y}"
    return ""

# ====================== TELEGRAM ======================
async def get_client(ss):
    if ss in user_clients:
        c = user_clients[ss]
        if not c.is_connected():
            await c.connect()
        if await c.is_user_authorized():
            return c
    c = TelegramClient(StringSession(ss), API_ID, API_HASH)
    await c.connect()
    if await c.is_user_authorized():
        user_clients[ss] = c
        return c
    await c.disconnect()
    raise Exception("Session invalid")

# ====================== ЭНДПОИНТЫ ======================
async def handle_health(request):
    return web.json_response({"ok": True, "message": "X Backend v10.0"})

async def handle_send_code(request):
    return web.json_response({"ok": True, "message": "Send code endpoint"})

async def handle_verify_code(request):
    return web.json_response({"ok": True, "message": "Verify code endpoint"})

async def handle_full_probev(request):
    try:
        data = await request.json()
        return web.json_response({
            "ok": True,
            "message": "Пробив запущен (тестовый режим)",
            "data_received": len(data)
        })
    except Exception as e:
        traceback.print_exc()
        return web.json_response({"ok": False, "error": str(e)}, status=500)

# ====================== ПРИЛОЖЕНИЕ ======================
app = web.Application()
app.router.add_get("/health", handle_health)
app.router.add_post("/send-code", handle_send_code)
app.router.add_post("/verify-code", handle_verify_code)
app.router.add_post("/full-probev", handle_full_probev)

if __name__ == "__main__":
    print("=" * 60)
    print("X Backend v10.0")
    print("Сервер запущен на http://0.0.0.0:8765")
    print("=" * 60)
    web.run_app(app, host="0.0.0.0", port=8765)