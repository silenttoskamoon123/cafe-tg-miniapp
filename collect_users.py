import os
import requests
import sys

TOKEN = os.environ.get("BOT_TOKEN")
DB_FILE = "users.txt"

if not TOKEN:
    print("ОШИБКА: BOT_TOKEN не найден.")
    sys.exit(1)

def load_users():
    """Читает существующие ID из файла users.txt"""
    if not os.path.exists(DB_FILE):
        return set()
    with open(DB_FILE, "r") as f:
        return set(int(line.strip()) for line in f if line.strip())

def save_users(users_set):
    """Сохраняет обновленный список ID в файл"""
    with open(DB_FILE, "w") as f:
        for uid in sorted(users_set):
            f.write(f"{uid}\n")

def main():
    print("Запуск сбора пользователей...")
    known_users = load_users()
    initial_count = len(known_users)
    
    # Запрашиваем обновления
    url = f"https://api.telegram.org/bot{TOKEN}/getUpdates?limit=100"
    try:
        response = requests.get(url, timeout=15).json()
    except Exception as e:
        print(f"ОШИБКА сети: {e}")
        sys.exit(1)
        
    if not response.get("ok"):
        print(f"ОШИБКА API: {response}")
        sys.exit(1)
        
    updates = response.get("result", [])
    new_users_found = 0
    
    for update in updates:
        if "message" in update:
            chat_id = update["message"]["chat"]["id"]
            if chat_id not in known_users:
                known_users.add(chat_id)
                new_users_found += 1
                print(f"[+] Новый пользователь: {chat_id}")

    # Сохраняем в файл только если есть изменения
    if new_users_found > 0:
        save_users(known_users)
        print(f"Добавлено новых: {new_users_found}. Всего: {len(known_users)}")
        # Этот принт нужен для YAML, чтобы он понял, что были изменения
        print("CHANGES_MADE")
    else:
        print(f"Новых нет. Всего: {initial_count}")

if __name__ == "__main__":
    main()
