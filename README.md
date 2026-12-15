# 21點（Blackjack）對戰與戰績統計系統

這是一個使用 **Python 3.10+** 開發的終端機 21 點對戰與戰績統計系統，採用模組化函式架構設計，支援標準 21 點規則、輸入防呆機制、即時勝率追蹤與純文字戰績報表匯出。

## 核心功能

- **標準對戰引擎**：支援要牌（Hit）、停牌（Stand）、加倍下注（Double Down）、莊家暗牌與未滿 17 點自動補牌，以及起手 Blackjack 1.5 倍賠率結算。
- **動態算分與自動洗牌**：手寫 Fisher-Yates 洗牌演算法；多張 A 超過 21 點時自動逐張降為 1 點防爆；牌堆見底自動補入新牌。
- **嚴謹輸入防呆**：攔截空白、非數字、負數、無效指令與超額下注，確保程式穩定不當機。
- **戰績統計與報表匯出**：即時計算勝率、最高連勝與近五局明細，並可一鍵匯出 `blackjack_report.txt` 純文字紀錄檔。

## 執行環境

- Python **3.10** 或以上版本（程式中使用 `match...case` 語法）
- 無需安裝額外第三方套件（僅使用內建 `random` 模組）

## 快速開始

1. 下載或複製本專案：
   ```bash
   git clone https://github.com/<你的帳號>/<專案名稱>.git
   cd <專案名稱>
   ```

2. 執行主程式：
   ```bash
   python message.py
   ```
   *(若你已將檔案重新命名為 `blackjack.py`，請改執行 `python blackjack.py`)*

## 程式架構

本專案將功能切分為四大模組與主程式控制中心：

- **模組 1（牌組與計分）**：`create_deck()`、`draw_card()`、`calculate_score()`、`format_hand()`
- **模組 2（輸入防呆）**：`get_valid_bet()`、`get_valid_choice()`
- **模組 3（核心對戰）**：`play_round()`
- **模組 4（報表匯出）**：`show_stats()`、`export_report()`
- **主程式入口**：`main()` 負責選單派發與狀態維護
