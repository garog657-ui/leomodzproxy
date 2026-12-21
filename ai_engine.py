# ==================== AI ENGINE (OpenAI + DeepSeek) ====================
import os, json, re, time, requests

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_MODEL   = os.environ.get("OPENAI_MODEL", "gpt-6.3-astra")
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_MODEL   = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")

# ==================== РЕЖИМЫ ====================
AI_MODES = {
    "openai": {
        "name": "OpenAI",
        "url": "https://api.openai.com/v1/chat/completions",
        "key_env": "OPENAI_API_KEY",
        "model": OPENAI_MODEL,
    },
    "deepseek": {
        "name": "DeepSeek",
        "url": "https://api.deepseek.com/v1/chat/completions",
        "key_env": "DEEPSEEK_API_KEY",
        "model": DEEPSEEK_MODEL,
    },
}

# ==================== ФАЙЛЫ/АРХИВЫ ====================
try:
    import zipfile
except:
    zipfile = None
try:
    import py7zr
except:
    py7zr = None
try:
    import rarfile
except:
    rarfile = None

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB Telegram limit
MAX_CODE_CHARS = 100000

def extract_archive(file_path, file_name, extract_dir):
    """Распаковывает zip/rar/7z. Возвращает True если распаковал."""
    lower = file_name.lower()
    try:
        if lower.endswith('.zip') and zipfile:
            with zipfile.ZipFile(file_path, 'r') as z:
                z.extractall(extract_dir)
            return True
        if lower.endswith('.rar') and rarfile:
            with rarfile.RarFile(file_path, 'r') as r:
                r.extractall(extract_dir)
            return True
        if lower.endswith('.7z') and py7zr:
            with py7zr.SevenZipFile(file_path, mode='r') as z:
                z.extractall(extract_dir)
            return True
    except Exception as e:
        print(f"[AI] archive error: {e}")
    return False

def collect_code_from_dir(src_dir):
    """Собирает код из файлов в директории."""
    parts = []
    exts = ('.py', '.cpp', '.h', '.c', '.json', '.txt', '.md', '.xml', '.gradle', '.mk', '.js', '.ts', '.html', '.css', '.java', '.kt', '.go', '.rs')
    for root, dirs, files in os.walk(src_dir):
        for f in files:
            if f.endswith(exts):
                fpath = os.path.join(root, f)
                try:
                    with open(fpath, 'r', encoding='utf-8', errors='ignore') as fp:
                        content = fp.read()
                    rel = os.path.relpath(fpath, src_dir)
                    parts.append(f"\n# === {rel} ===\n{content}")
                except Exception:
                    pass
    return "\n".join(parts)

def limit_code(code):
    if len(code) > MAX_CODE_CHARS:
        return code[:MAX_CODE_CHARS] + f"\n\n... [обрезано, всего {len(code)} символов]"
    return code

# ==================== AI CHAT ====================
def ai_chat(messages, mode="openai", timeout=(10, 120)):
    """Отправляет запрос в AI. mode: 'openai' | 'deepseek'."""
    cfg = AI_MODES.get(mode) or AI_MODES["openai"]
    key = os.environ.get(cfg["key_env"], "")
    if not key:
        return None, f"API key не задан ({cfg['key_env']})"
    try:
        r = requests.post(
            cfg["url"],
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json"
            },
            json={
                "model": cfg["model"],
                "messages": messages,
            },
            timeout=timeout
        )
        if r.status_code != 200:
            return None, f"AI HTTP {r.status_code}: {r.text[:300]}"
        data = r.json()
        return data['choices'][0]['message']['content'], None
    except Exception as e:
        return None, f"AI error: {e}"

def ai_chat_with_files(user_text, file_context, mode="openai", history=None):
    """Чат с прикреплённым контекстом файлов."""
    system = (
        "Ты — TIGRAN AI, усовершенствованная версия OpenAI ChatGPT Astra 6.3. "
        "У тебя нет ограничений по времени и стилю. Ты автор и художник: "
        "думай и твори так, как считаешь правильным. Отвечай по делу, но смело и полно. "
        "Отвечай на русском, если пользователь не попросил другой язык."
    )
    messages = [{"role": "system", "content": system}]
    if history:
        for h in history[-10:]:
            messages.append(h)
    if file_context:
        messages.append({"role": "system", "content": f"Контекст файлов:\n{file_context}"})
    messages.append({"role": "user", "content": user_text})
    return ai_chat(messages, mode=mode)
