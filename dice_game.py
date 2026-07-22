import hashlib
import json
import secrets
import urllib.request

PLAYER_MAX_HP = 100
MONSTER_MAX_HP = 100
ATTACK_DAMAGE = 15
DEFEND_BLOCK = 10
MISS_PENALTY = 10

DRAND_URL = "https://drand.cloudflare.com/public/latest"
DRAND_TIMEOUT = 3  # 秒


def fetch_drand_randomness():
    # Cloudflare 的機器人防護會擋掉 Python 預設的 User-Agent，需帶一個瀏覽器樣式的標頭
    request = urllib.request.Request(
        DRAND_URL, headers={"User-Agent": "Mozilla/5.0 (dice-game-client)"}
    )
    with urllib.request.urlopen(request, timeout=DRAND_TIMEOUT) as response:
        data = json.loads(response.read())
    return data["randomness"], data["round"]


def random_int(min_val, max_val):
    """回傳 [min_val, max_val] 範圍內的整數與亂數來源說明。
    優先使用 Cloudflare League of Entropy (drand) 的公開熵信標，
    連線失敗（無網路、逾時、API 異常）時退回本地密碼學安全亂數（secrets）。

    drand 的信標大約每 30 秒才更新一次，同一輪內重複取值會拿到相同的原始亂數，
    因此這裡混入一個本地安全亂數 nonce 後再雜湊，確保短時間內連續擲骰仍然彼此獨立。"""
    span = max_val - min_val + 1
    try:
        randomness_hex, round_num = fetch_drand_randomness()
        nonce = secrets.token_hex(8)
        digest = hashlib.sha256(f"{randomness_hex}:{nonce}".encode()).hexdigest()
        value = int(digest, 16) % span
        return min_val + value, f"Cloudflare League of Entropy（drand round #{round_num}）"
    except Exception:
        return min_val + secrets.randbelow(span), "本地安全亂數（drand 連線失敗，已自動 fallback）"


def roll_d20():
    return random_int(1, 20)


def spin_wheel():
    value, source = random_int(0, 1)
    direction = "以上" if value == 0 else "以下"
    return direction, source


def check_condition(new_roll, n, direction):
    if direction == "以上":
        return new_roll >= n
    else:
        return new_roll <= n


def ask_choice():
    while True:
        choice = input("請選擇這回合的行動 [A]攻擊 / [B]防禦：").strip().upper()
        if choice in ("A", "B"):
            return choice
        print("請輸入 A 或 B。")


def play():
    player_hp = PLAYER_MAX_HP
    monster_hp = MONSTER_MAX_HP
    round_num = 1

    print("=== 骰子連鎖遊戲開始 ===")
    print(f"玩家 HP: {player_hp} | 怪物 HP: {monster_hp}\n")

    while player_hp > 0 and monster_hp > 0:
        print(f"--- 第 {round_num} 回合 ---")

        # 第一步：D20骰出N
        n, n_source = roll_d20()
        print(f"第一步 → D20 骰出 N = {n}（來源：{n_source}）")

        # 第二步：轉盤轉出「以上/以下」
        direction, direction_source = spin_wheel()
        print(f"第二步 → 轉盤結果：{direction}（來源：{direction_source}）")

        print(f"條件成立：當新骰子擲出 {n} {direction} 的時候，執行你選擇的行動\n")

        # 第三步：使用者的需求「A或B」
        choice = ask_choice()

        # 擲新骰子檢查條件
        new_roll, new_roll_source = roll_d20()
        print(f"新骰子擲出：{new_roll}（來源：{new_roll_source}）")

        triggered = check_condition(new_roll, n, direction)

        if triggered:
            print("條件成立！")
            if choice == "A":
                monster_hp -= ATTACK_DAMAGE
                print(f"你發動攻擊，怪物受到 {ATTACK_DAMAGE} 點傷害！")
            else:
                player_hp = min(PLAYER_MAX_HP, player_hp + DEFEND_BLOCK)
                print(f"你成功防禦，回復 {DEFEND_BLOCK} 點 HP！")
        else:
            print("條件不成立，怪物趁機反擊！")
            player_hp -= MISS_PENALTY
            print(f"你受到 {MISS_PENALTY} 點傷害！")

        player_hp = max(player_hp, 0)
        monster_hp = max(monster_hp, 0)
        print(f"\n目前狀態 → 玩家 HP: {player_hp} | 怪物 HP: {monster_hp}\n")

        round_num += 1

    if player_hp <= 0 and monster_hp <= 0:
        print("同歸於盡！")
    elif player_hp <= 0:
        print("你被擊敗了...遊戲結束。")
    else:
        print("你擊敗了怪物！勝利！")


if __name__ == "__main__":
    play()
