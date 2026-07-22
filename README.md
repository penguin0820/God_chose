# 骰子連鎖產生器

一個「擲骰子決定命運」的小工具：擲 D20 決定門檻 N、轉盤決定「以上/以下」，
再從你輸入的行為清單中隨機抽出兩個行為（條件成立時 / 不成立時各一個），
最後擲一顆新骰子驗證條件，決定要執行哪一個行為。

亂數來源優先使用 [Cloudflare League of Entropy](https://developers.cloudflare.com/network/league-of-entropy/)（drand 公開熵信標），連線失敗時自動退回本地安全亂數。

## 版本

- **網頁版**：[`index.html`](index.html) — 純 HTML/CSS/JS，無需安裝，部署在 GitHub Pages。每次開啟頁面只跟 drand 要一次種子，之後的擲骰都用本地 seeded PRNG，不需要每次都連網。
- **桌面版**：[`dice_game_gui.py`](dice_game_gui.py)（tkinter GUI）、[`dice_game.py`](dice_game.py)（純文字版），執行 `python dice_game_gui.py`。桌面版每次擲骰都會即時連線 drand。
