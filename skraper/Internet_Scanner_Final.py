import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import asyncio
import aiohttp
import aiofiles
from bs4 import BeautifulSoup
import re
import os
import json
import random
import threading
import shutil
from datetime import datetime
from urllib.parse import urljoin, urlparse

# ===================== НАСТРОЙКИ =====================
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:132.0) Gecko/20100101 Firefox/132.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_7_1) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.6778.69 Mobile Safari/537.36",
]

PROXY_SOURCES = [
    "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all",
    "https://www.proxy-list.download/api/v1/get?type=http",
    "https://www.proxy-list.download/api/v1/get?type=https",
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
    "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt",
    "https://raw.githubusercontent.com/ShardaX/proxy-list/main/http.txt",
]

EMAIL_REGEX = r'[\w\.-]+@[\w\.-]+\.\w+'
PHONE_REGEX = r'(\+?\d[\d\-\s\(\)\s]{7,}\d)'
EMAIL_PASS_REGEX = r'([\w\.-]+@[\w\.-]+\.\w+)[:\s|,;]\s*([^\s<>"\'\n]{4,})'
URL_PASS_REGEX = r'(https?://[^\s:]+)[:\s|,;]\s*([^\s<>"\'\n]{4,})'
FILE_EXT = ["pdf","doc","docx","xls","xlsx","zip","rar","7z","jpg","jpeg","png","txt","sql","db","bak","gz","tar","log"]

PROXIES = []
scan_results = {"emails": set(), "phones": set(), "files": set(), "email_pass": set(), "url_pass": set()}
scan_active = False
current_session = None

# ===================== GUI =====================
root = tk.Tk()
root.title("Интернет Сканер v5.0 FINAL — Работает везде")
root.geometry("1280x1000")
root.configure(bg="#0d0d0d")

tk.Label(root, text="ИНТЕРНЕТ СКАНЕР v5.0", font=("Courier", 24, "bold"), fg="#00ff00", bg="#0d0d0d").pack(pady=20)

frame_top = tk.Frame(root, bg="#0d0d0d")
frame_top.pack(pady=10)
tk.Label(frame_top, text="URL:", fg="white", bg="#0d0d0d", font=("Arial", 12)).pack(side=tk.LEFT)
entry_url = tk.Entry(frame_top, width=85, font=("Arial", 11))
entry_url.pack(side=tk.LEFT, padx=10)
tk.Label(frame_top, text="Глубина:", fg="white", bg="#0d0d0d", font=("Arial", 12)).pack(side=tk.LEFT)
entry_depth = tk.Entry(frame_top, width=8, font=("Arial", 11))
entry_depth.insert(0, "3")
entry_depth.pack(side=tk.LEFT, padx=5)

frame_checks = tk.Frame(root, bg="#0d0d0d")
frame_checks.pack(pady=10)
var_emails = tk.BooleanVar(value=True)
var_phones = tk.BooleanVar(value=True)
var_files = tk.BooleanVar(value=True)
var_download = tk.BooleanVar(value=False)
var_js = tk.BooleanVar(value=True)

tk.Checkbutton(frame_checks, text="Emails", variable=var_emails, fg="#00ffff", bg="#0d0d0d").grid(row=0,column=0,padx=40)
tk.Checkbutton(frame_checks, text="Телефоны", variable=var_phones, fg="#00ffff", bg="#0d0d0d").grid(row=0,column=1,padx=40)
tk.Checkbutton(frame_checks, text="Файлы", variable=var_files, fg="#00ffff", bg="#0d0d0d").grid(row=0,column=2,padx=40)
tk.Checkbutton(frame_checks, text="Скачивать файлы", variable=var_download, fg="#ff9500", bg="#0d0d0d").grid(row=1,column=0,padx=40,pady=10)
tk.Checkbutton(frame_checks, text="Парсить .js", variable=var_js, fg="#ffff00", bg="#0d0d0d").grid(row=1,column=1,padx=40,pady=10)

frame_btn = tk.Frame(root, bg="#0d0d0d")
frame_btn.pack(pady=20)
btn_scan = tk.Button(frame_btn, text="НАЧАТЬ СКАНИРОВАНИЕ", width=28, bg="#00aa00", fg="white", font=("Arial", 12, "bold"))
btn_scan.pack(side=tk.LEFT, padx=12)
btn_stop = tk.Button(frame_btn, text="ОСТАНОВИТЬ", width=18, bg="#aa0000", fg="white", font=("Arial", 12, "bold"), state=tk.DISABLED)
btn_stop.pack(side=tk.LEFT, padx=12)
btn_save = tk.Button(frame_btn, text="СОХРАНИТЬ РЕЗУЛЬТАТЫ", width=28, bg="#0066cc", fg="white", font=("Arial", 12, "bold"))
btn_save.pack(side=tk.LEFT, padx=12)
btn_proxy = tk.Button(frame_btn, text="ОБНОВИТЬ ПРОКСИ", width=22, bg="#8a2be2", fg="white", font=("Arial", 11, "bold"))
btn_proxy.pack(side=tk.LEFT, padx=12)

proxy_label = tk.Label(frame_btn, text="Прокси: 0", fg="#00ff00", bg="#0d0d0d", font=("Arial", 10))
proxy_label.pack(side=tk.LEFT, padx=40)

progress = ttk.Progressbar(root, orient="horizontal", length=900, mode="determinate")
progress.pack(pady=10)

stats_text = scrolledtext.ScrolledText(root, width=120, height=8, bg="#0a0a0a", fg="#00ff00", font=("Consolas", 11))
stats_text.pack(pady=5)

output = scrolledtext.ScrolledText(root, width=150, height=28, bg="#000000", fg="#00ff00", font=("Consolas", 10))
output.pack(pady=10, padx=10)

# ===================== СЕССИЯ =====================
async def create_session():
    global current_session
    headers = {"User-Agent": random.choice(USER_AGENTS)}
    timeout = aiohttp.ClientTimeout(total=30)
    connector = aiohttp.TCPConnector(limit_per_host=20, ssl=False)
    current_session = aiohttp.ClientSession(headers=headers, timeout=timeout, connector=connector)

async def close_session():
    global current_session
    if current_session:
        await current_session.close()
        current_session = None

async def fetch(url):
    if not current_session:
        return None
    proxy = random.choice(PROXIES) if PROXIES else None
    try:
        async with current_session.get(url, proxy=proxy, ssl=False) as resp:
            if resp.status == 200:
                return await resp.text()
            else:
                output.insert(tk.END, f"[!] {resp.status} — {url}\n")
                return None
    except Exception as e:
        return None

# ===================== ПАРСИНГ =====================
def extract_data(text):
    if var_emails.get():
        for m in re.finditer(EMAIL_REGEX, text, re.I):
            e = m.group().lower()
            if e not in scan_results["emails"]:
                scan_results["emails"].add(e)
                output.insert(tk.END, f"Email: {e}\n")
    if var_phones.get():
        for m in re.finditer(PHONE_REGEX, text):
            p = m.group()
            if p not in scan_results["phones"]:
                scan_results["phones"].add(p)
                output.insert(tk.END, f"Телефон: {p}\n")
    for m in re.finditer(EMAIL_PASS_REGEX, text, re.I):
        pair = f"{m.group(1)}:{m.group(2)}"
        if pair not in scan_results["email_pass"]:
            scan_results["email_pass"].add(pair)
            output.insert(tk.END, f"Email:Pass: {pair}\n")
    for m in re.finditer(URL_PASS_REGEX, text):
        pair = f"{m.group(1)}:{m.group(2)}"
        if pair not in scan_results["url_pass"]:
            scan_results["url_pass"].add(pair)
            output.insert(tk.END, f"URL:Pass: {pair}\n")

async def parse_page(url):
    global scan_active
    if not scan_active:
        return set()

    text = await fetch(url)
    if not text:
        return set()

    soup = BeautifulSoup(text, "html.parser")
    extract_data(text)

    links = set()
    files = set()
    js_links = set()

    for a in soup.find_all("a", href=True):
        full = urljoin(url, a["href"])
        if full.startswith("http"):
            links.add(full)
        if any(a["href"].lower().endswith("." + ext) for ext in FILE_EXT):
            files.add(full)

    for script in soup.find_all("script", src=True):
        js = urljoin(url, script["src"])
        if js.endswith(".js"):
            js_links.add(js)

    if var_files.get() and files:
        scan_results["files"].update(files)
        output.insert(tk.END, f"Файлы ({len(files)})\n")

    if var_js.get():
        for js in list(js_links)[:15]:
            if not scan_active:
                break
            js_text = await fetch(js)
            if js_text:
                extract_data(js_text)

    if var_download.get() and files:
        os.makedirs("Downloaded", exist_ok=True)
        for file_url in files:
            if not scan_active:
                break
            try:
                name = os.path.basename(file_url.split("?")[0])[:150]
                path = os.path.join("Downloaded", name)
                async with current_session.get(file_url, ssl=False) as r:
                    if r.status == 200:
                        f = await aiofiles.open(path, "wb")
                        await f.write(await r.read())
                        await f.close()
            except:
                pass

    output.insert(tk.END, f"Готово → {url} │ E: {len(scan_results['emails'])} │ F: {len(scan_results['files'])}\n")
    output.see(tk.END)
    root.update()
    update_stats()
    return links

# ===================== КРАУЛЕР =====================
async def crawler(start_url, max_depth):
    global scan_active
    await create_session()
    scan_active = True
    visited = set()
    queue = [(start_url, 0)]

    while queue and scan_active:
        url, depth = queue.pop(0)
        if url in visited or depth > max_depth:
            continue
        visited.add(url)

        new_links = await parse_page(url)
        if depth < max_depth:
            for link in new_links:
                if urlparse(link).netloc == urlparse(start_url).netloc and link not in visited:
                    queue.append((link, depth + 1))

        await asyncio.sleep(random.uniform(0.3, 1.4))

    await close_session()
    scan_active = False
    output.insert(tk.END, "\nСКАНИРОВАНИЕ ЗАВЕРШЕНО!\n")
    output.see(tk.END)
    btn_scan.config(state=tk.NORMAL)
    btn_stop.config(state=tk.DISABLED)

# ===================== ПРОКСИ =====================
async def test_proxy(proxy):
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as s:
            async with s.get("http://httpbin.org/ip", proxy=proxy, ssl=False) as r:
                return r.status == 200
    except:
        return False

async def update_proxies():
    global PROXIES
    btn_proxy.config(state=tk.DISABLED)
    output.insert(tk.END, "[+] Загрузка свежих прокси...\n")
    progress['value'] = 0
    progress['maximum'] = len(PROXY_SOURCES)
    all_proxies = set()

    async with aiohttp.ClientSession() as session:
        for i, url in enumerate(PROXY_SOURCES):
            try:
                async with session.get(url, timeout=15, ssl=False) as r:
                    text = await r.text()
                    for line in text.splitlines():
                        line = line.strip()
                        if ':' in line and not line.startswith('#'):
                            all_proxies.add(f"http://{line}")
            except:
                pass
            progress['value'] = i + 1
            root.update()

    output.insert(tk.END, f"[+] Получено {len(all_proxies)} прокси, проверяю живые...\n")
    root.update()

    live = []
    for proxy in list(all_proxies)[:1500]:
        if await test_proxy(proxy):
            live.append(proxy)

    PROXIES = live if live else [None]
    random.shuffle(PROXIES)
    proxy_label.config(text=f"Прокси: {len(PROXIES)} живых")
    output.insert(tk.END, f"[+] Готово! Живых прокси: {len(PROXIES)}\n\n")
    btn_proxy.config(state=tk.NORMAL)
    root.update()

def thread_proxy():
    threading.Thread(target=lambda: asyncio.run(update_proxies()), daemon=True).start()

btn_proxy.config(command=thread_proxy)

# ===================== СТАТИСТИКА =====================
def update_stats():
    stats_text.config(state=tk.NORMAL)
    stats_text.delete(1.0, tk.END)
    stats_text.insert(tk.END, f"Emails        │ {len(scan_results['emails'])}\n")
    stats_text.insert(tk.END, f"Телефоны     │ {len(scan_results['phones'])}\n")
    stats_text.insert(tk.END, f"Файлы        │ {len(scan_results['files'])}\n")
    stats_text.insert(tk.END, f"Email:Pass    │ {len(scan_results['email_pass'])}\n")
    stats_text.insert(tk.END, f"URL:Pass      │ {len(scan_results['url_pass'])}\n")
    stats_text.config(state=tk.DISABLED)

# ===================== СОХРАНЕНИЕ =====================
def save_results():
    if not any(scan_results.values()):
        messagebox.showinfo("Инфо", "Нет результатов для сохранения")
        return

    folder = os.path.join(os.path.expanduser("~"), "Desktop", f"Scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    os.makedirs(folder, exist_ok=True)

    with open(os.path.join(folder, "results.json"), "w", encoding="utf-8") as f:
        json.dump({k: list(v) for k, v in scan_results.items()}, f, indent=4, ensure_ascii=False)

    with open(os.path.join(folder, "results.txt"), "w", encoding="utf-8") as f:
        f.write(f"Сканирование от {datetime.now()}\nURL: {entry_url.get()}\n{'='*60}\n\n")
        for name, key in [("EMAILS", "emails"), ("ТЕЛЕФОНЫ", "phones"), ("ФАЙЛЫ", "files"), ("EMAIL:ПАРОЛЬ", "email_pass"), ("URL:ПАРОЛЬ", "url_pass")]:
            if scan_results[key]:
                f.write(f"=== {name} ===\n")
                f.write("\n".join(scan_results[key]) + "\n\n")

    if os.path.exists("Downloaded"):
        for file in os.listdir("Downloaded"):
            shutil.copy(os.path.join("Downloaded", file), folder)

    output.insert(tk.END, f"\nСОХРАНЕНО → {folder}\n")
    output.see(tk.END)
    messagebox.showinfo("Готово", f"Сохранено на рабочий стол:\n{folder}")
    os.startfile(folder)

btn_save.config(command=save_results)

# ===================== ЗАПУСК =====================
def start_scan():
    global scan_active
    if scan_active:
        return
    url = entry_url.get().strip()
    if not url.startswith(("http://", "https://")):
        messagebox.showerror("Ошибка", "Введите полный URL с http:// или https://")
        return

    for k in scan_results:
        scan_results[k].clear()
    output.delete(1.0, tk.END)
    output.insert(tk.END, f"Запуск сканирования: {url}\nГлубина: {entry_depth.get()}\nПрокси: {len(PROXIES)}\n\n")
    update_stats()
    btn_scan.config(state=tk.DISABLED)
    btn_stop.config(state=tk.NORMAL)

    depth = int(entry_depth.get() or "1") - 1
    threading.Thread(target=lambda: asyncio.run(crawler(url, depth)), daemon=True).start()

def stop_scan():
    global scan_active
    scan_active = False
    btn_stop.config(state=tk.DISABLED)

btn_scan.config(command=start_scan)
btn_stop.config(command=stop_scan)

# ===================== СТАРТ =====================
thread_proxy()
update_stats()
root.mainloop()