import random

SUITS = ("♠", "♥", "♦", "♣")
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
CARD_VALUES = {
    "A": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6,
    "7": 7, "8": 8, "9": 9, "10": 10, "J": 10, "Q": 10, "K": 10
}


def create_deck():
    deck = []
    for suit in SUITS:
        for rank in RANKS:
            deck.append((suit, rank))

    for i in range(len(deck) - 1, 0, -1):
        j = random.randint(0, i)
        deck[i], deck[j] = deck[j], deck[i]
    return deck


def draw_card(deck):
    if len(deck) == 0:
        print("  [系統提示] 牌堆已抽完，自動重新洗入新牌組...")
        deck.extend(create_deck())
    return deck.pop()


def calculate_score(hand):
    total = 0
    ace_count = 0

    for card in hand:
        rank = card[1]
        total += CARD_VALUES[rank]
        if rank == "A":
            ace_count += 1

    while total + 10 <= 21 and ace_count > 0:
        total += 10
        ace_count -= 1

    return total


def format_hand(hand, hide_first=False):
    if hide_first and len(hand) > 0:
        visible_cards = [f"[{s}{r}]" for s, r in hand[1:]]
        return "[ ?? ] " + " ".join(visible_cards)
    return " ".join([f"[{s}{r}]" for s, r in hand])


def get_valid_bet(current_chips):
    while True:
        raw_input = input(f"請輸入本局下注籌碼（1 ~ {current_chips}，輸入 0 取消）: ").strip()

        if not raw_input.isdigit():
            print("  [輸入錯誤] 請輸入正整數數字（不可為空白、負數或文字）！")
            continue

        bet = int(raw_input)

        if bet == 0:
            return 0

        if bet > current_chips:
            print(f"  [籌碼不足] 您目前只有 {current_chips} 籌碼，請重新下注！")
            continue

        return bet


def get_valid_choice(prompt, valid_options):
    while True:
        choice = input(prompt).strip().upper()
        if choice in valid_options:
            return choice
        print(f"  [無效指令] 請輸入有效的選項：{' / '.join(valid_options)}")


def play_round(deck, player_stats, history):
    if player_stats["chips"] <= 0:
        print("\n[提醒] 您的籌碼已歸零！請先於主選單選擇「3. 補充籌碼」再開始遊戲。")
        return

    print("\n" + "=" * 50)
    print(f"第 {len(history) + 1} 局開始｜目前籌碼：{player_stats['chips']}")
    print("=" * 50)

    bet = get_valid_bet(player_stats["chips"])
    if bet == 0:
        print("已取消本局，返回主選單。")
        return

    player_hand = [draw_card(deck), draw_card(deck)]
    dealer_hand = [draw_card(deck), draw_card(deck)]

    player_score = calculate_score(player_hand)
    dealer_score = calculate_score(dealer_hand)

    print(f"\n莊家手牌：{format_hand(dealer_hand, hide_first=True)}")
    print(f"您的手牌：{format_hand(player_hand)}  (目前點數：{player_score})")

    is_player_bj = (player_score == 21 and len(player_hand) == 2)
    is_dealer_bj = (dealer_score == 21 and len(dealer_hand) == 2)

    player_busted = (player_score > 21)
    if player_busted:
        print("  -> 開局兩張牌即超過 21 點，直接爆牌！")

    if not is_player_bj and not player_busted:
        while True:
            can_double = (len(player_hand) == 2 and player_stats["chips"] >= bet * 2)

            if can_double:
                action = get_valid_choice(
                    "\n請選擇操作 [H]要牌 / [S]停牌 / [D]加倍下注: ",
                    ("H", "S", "D")
                )
            else:
                action = get_valid_choice(
                    "\n請選擇操作 [H]要牌 / [S]停牌: ",
                    ("H", "S")
                )

            match action:
                case "H":
                    new_card = draw_card(deck)
                    player_hand.append(new_card)
                    player_score = calculate_score(player_hand)
                    print(f"  -> 您抽到了 [{new_card[0]}{new_card[1]}]")
                    print(f"  -> 您的手牌：{format_hand(player_hand)}  (目前點數：{player_score})")

                    if player_score > 21:
                        print("  -> 超過 21 點，爆牌！")
                        player_busted = True
                        break
                    elif player_score == 21:
                        print("  -> 剛好 21 點，自動停牌！")
                        break

                case "D":
                    bet *= 2
                    new_card = draw_card(deck)
                    player_hand.append(new_card)
                    player_score = calculate_score(player_hand)
                    print(f"  -> 加倍下注成功！本局總下注提升為 {bet}")
                    print(f"  -> 您補抽最後一張牌 [{new_card[0]}{new_card[1]}]")
                    print(f"  -> 您的手牌：{format_hand(player_hand)}  (目前點數：{player_score})")

                    if player_score > 21:
                        print("  -> 超過 21 點，爆牌！")
                        player_busted = True
                    break

                case "S":
                    print("  -> 您選擇停牌。")
                    break

    print("\n--- 莊家亮牌 ---")
    print(f"莊家手牌：{format_hand(dealer_hand)}  (點數：{dealer_score})")

    if not player_busted and not is_player_bj:
        while dealer_score < 17:
            new_card = draw_card(deck)
            dealer_hand.append(new_card)
            dealer_score = calculate_score(dealer_hand)
            print(f"莊家補牌：[{new_card[0]}{new_card[1]}] -> {format_hand(dealer_hand)} (點數：{dealer_score})")

    print("\n--- 本局結算 ---")
    if is_player_bj and is_dealer_bj:
        result = "平手"
        chip_change = 0
        player_stats["draws"] += 1
        print("雙方同時 Blackjack！本局平手，退還籌碼。")
    elif is_player_bj:
        result = "勝(BJ)"
        chip_change = round(bet * 1.5)
        player_stats["wins"] += 1
        player_stats["streak"] += 1
        print(f"BLACKJACK！您以 1.5 倍賠率大獲全勝，贏得 {chip_change} 籌碼！")
    elif player_busted:
        result = "敗(爆牌)"
        chip_change = -bet
        player_stats["losses"] += 1
        player_stats["streak"] = 0
        print(f"您爆牌了，損失 {bet} 籌碼。")
    elif dealer_score > 21:
        result = "勝(莊爆)"
        chip_change = bet
        player_stats["wins"] += 1
        player_stats["streak"] += 1
        print(f"莊家爆牌！您贏得 {chip_change} 籌碼！")
    elif player_score > dealer_score:
        result = "勝"
        chip_change = bet
        player_stats["wins"] += 1
        player_stats["streak"] += 1
        print(f"點數勝出（{player_score} vs {dealer_score}）！贏得 {chip_change} 籌碼！")
    elif player_score < dealer_score:
        result = "敗"
        chip_change = -bet
        player_stats["losses"] += 1
        player_stats["streak"] = 0
        print(f"點數落敗（{player_score} vs {dealer_score}），損失 {bet} 籌碼。")
    else:
        result = "平手"
        chip_change = 0
        player_stats["draws"] += 1
        print(f"雙方同為 {player_score} 點，本局平手！")

    player_stats["chips"] += chip_change
    player_stats["max_streak"] = (
        player_stats["streak"]
        if player_stats["streak"] > player_stats["max_streak"]
        else player_stats["max_streak"]
    )
    print(f"目前剩餘籌碼：{player_stats['chips']}")

    history.append({
        "round": len(history) + 1,
        "bet": bet,
        "player_score": player_score,
        "dealer_score": dealer_score,
        "result": result,
        "change": chip_change,
        "chips_after": player_stats["chips"]
    })


def show_stats(player_stats, history):
    total_games = player_stats["wins"] + player_stats["losses"] + player_stats["draws"]
    win_rate = (player_stats["wins"] / total_games * 100) if total_games > 0 else 0.0

    print("\n" + "=" * 56)
    print(f"{'戰績統計報表':^48}")
    print("=" * 56)
    print(f"玩家名稱：{player_stats['name']:<12}  目前籌碼：{player_stats['chips']}")
    print(f"總對戰數：{total_games:<12}  最高連勝：{player_stats['max_streak']} 場")
    print(
        f"戰績分布：{player_stats['wins']} 勝 / "
        f"{player_stats['losses']} 敗 / "
        f"{player_stats['draws']} 和  (勝率：{win_rate:.1f}%)"
    )

    if len(history) > 0:
        print("-" * 56)
        print("最近 5 局對戰紀錄：")
        print(f"{'局數':<6}{'下注':>6}{'玩家點數':>10}{'莊家點數':>10}{'結果':>10}{'損益':>8}")
        for rec in history[-5:]:
            sign_change = f"{rec['change']:+d}"
            print(
                f"#{rec['round']:<5}{rec['bet']:>6}"
                f"{rec['player_score']:>10}{rec['dealer_score']:>10}"
                f"{rec['result']:>10}{sign_change:>8}"
            )
    else:
        print("-" * 56)
        print("尚無對戰紀錄，快開始第一局吧！")
    print("=" * 56)


def export_report(player_stats, history):
    filename = "blackjack_report.txt"
    total_games = player_stats["wins"] + player_stats["losses"] + player_stats["draws"]
    win_rate = (player_stats["wins"] / total_games * 100) if total_games > 0 else 0.0

    with open(filename, mode="w", encoding="utf-8") as fstream:
        print("=== 21點（Blackjack）戰績報表 ===", file=fstream)
        print(f"玩家名稱：{player_stats['name']}", file=fstream)
        print(f"最終籌碼：{player_stats['chips']}", file=fstream)
        print(
            f"總局數：{total_games}（{player_stats['wins']}勝 {player_stats['losses']}敗 {player_stats['draws']}和）",
            file=fstream
        )
        print(
            f"勝率：{win_rate:.1f}%｜最高連勝：{player_stats['max_streak']} 場",
            file=fstream
        )
        print("-" * 55, file=fstream)
        print(
            f"{'局數':<6}{'下注':>6}{'玩家':>6}{'莊家':>6}{'結果':>10}{'損益':>8}{'餘額':>8}",
            file=fstream
        )

        for rec in history:
            print(
                f"#{rec['round']:<5}{rec['bet']:>6}{rec['player_score']:>6}"
                f"{rec['dealer_score']:>6}{rec['result']:>10}{rec['change']:+8d}{rec['chips_after']:>8}",
                file=fstream
            )

    print(f"\n[成功] 戰績報表已匯出至「{filename}」！")


def main():
    print("*" * 50)
    print(f"{'歡迎來到 21點（Blackjack）對戰系統':^38}")
    print("*" * 50)

    player_name = input("請輸入玩家名稱（直接按 Enter 預設為 Player）: ").strip()
    if not player_name:
        player_name = "Player"

    wins = losses = draws = streak = max_streak = 0
    player_stats = {
        "name": player_name,
        "chips": 1000,
        "wins": wins,
        "losses": losses,
        "draws": draws,
        "streak": streak,
        "max_streak": max_streak
    }

    history = []
    deck = None

    while True:
        print(f"\n【主選單】玩家：{player_stats['name']}｜目前籌碼：{player_stats['chips']}")
        print("  1. 開始新局")
        print("  2. 查看戰績與歷史紀錄")
        print("  3. 補充籌碼（+500）")
        print("  4. 匯出戰績報表（.txt）")
        print("  5. 離開遊戲")

        menu_choice = get_valid_choice("請選擇功能 (1-5): ", ("1", "2", "3", "4", "5"))

        match menu_choice:
            case "1":
                if not deck or len(deck) < 15:
                    print("\n[系統] 正在洗入全新 52 張撲克牌組...")
                    deck = create_deck()
                play_round(deck, player_stats, history)

            case "2":
                show_stats(player_stats, history)

            case "3":
                player_stats["chips"] += 500
                print(f"\n[系統] 已補充 500 籌碼！目前籌碼：{player_stats['chips']}")

            case "4":
                export_report(player_stats, history)

            case "5":
                print(f"\n感謝遊玩，{player_stats['name']}！最終籌碼：{player_stats['chips']}。")
                break


if __name__ == "__main__":
    main()
