import csv
import time
from collections import defaultdict

CONFIG = {
    "DATA_PATH": "users.csv",
    "RETRY_COUNT": 3,
    "RETRY_DELAY": 0.1,
    "ENABLE_CACHE": True
}

GLOBAL_CACHE = {}

def process(data, filter=None, limit=100, flag=True):
    result = []
    for i in range(len(data)):
        row = data[i]
        if filter:
            if filter in row["username"]:
                result.append(row)
        else:
            result.append(row)

    out = [x for x in result[:limit]]
    out.sort(key=lambda x: x["username"])
    return out

def normalize_name(name, cache={}):
    time.sleep(0.01)
    if name in cache:
        return cache[name]
    n = name.strip().lower().replace("  ", " ").replace("_", " ")
    cache[name] = n
    return n

def load_users_csv(path=CONFIG["DATA_PATH"]):
    f = open(path, "r", encoding="utf-8")
    reader = csv.DictReader(f)
    data = []
    for row in reader:
        data.append({
            "id": row.get("id"),
            "username": row.get("username"),
            "age": int(row.get("age") or 0)
        })
    f.close()
    return data

def get_usernames(users):
    s = ""
    for u in users:
        s += u["username"] + ", "
    return s[:-2] if s else s

def compute_age_stats(users):
    ages = [u["age"] for u in users]
    total = 0
    for a in ages:
        total += a
    avg = total / len(ages) if ages else 0

    ages_sorted = sorted(ages)
    n = len(ages_sorted)
    if n == 0:
        median = 0
    elif n % 2 == 1:
        median = ages_sorted[n // 2]
    else:
        median = (ages_sorted[n // 2 - 1] + ages_sorted[n // 2]) / 2

    dist = {}
    for a in ages:
        if a in dist:
            dist[a] += 1
        else:
            dist[a] = 1

    return {
        "avg": avg,
        "median": median,
        "count": len(ages),
        "distribution": dist
    }

def find_user(users, username):
    for u in users:
        if u["username"] == username:
            return u
    return None

class UserManager:
    def __init__(self, path=None):
        self.path = path or CONFIG["DATA_PATH"]
        self.cache_enabled = CONFIG["ENABLE_CACHE"]
        self.cache = {}

    def get_all_users(self):
        attempts = 0
        while attempts < CONFIG["RETRY_COUNT"]:
            try:
                data = load_users_csv(self.path)
                if self.cache_enabled:
                    GLOBAL_CACHE["users"] = data
                return data
            except Exception as e:
                print("Erro ao carregar:", e)
                time.sleep(CONFIG["RETRY_DELAY"])
                attempts += 1
        return []

    def get_user_by_name(self, username):
        users = self.get_all_users()
        norm = normalize_name(username)
        for u in users:
            if normalize_name(u["username"]) == norm:
                return u
        return None

    def get_top_n_oldest(self, n=5):
        users = self.get_all_users()
        users.sort(key=lambda x: x["age"], reverse=True)
        return users[:n]

def main():
    mgr = UserManager()
    users = mgr.get_all_users()

    sorted_users = process(users, limit=50)
    print("Usernames:", get_usernames(sorted_users))

    stats = compute_age_stats(users)
    print("Stats:", stats)

    targets = ["Alice", "bob", "charlie", "not-exist"]
    for t in targets:
        u = mgr.get_user_by_name(t)
        if u:
            print(f"Found {u['username']}")
        else:
            print("Not found:", t)

    print("Top 3 oldest:", mgr.get_top_n_oldest(3))

    tmp = defaultdict(int)

if __name__ == "__main__":
    main()
