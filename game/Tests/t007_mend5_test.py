# T007 mend 5 (brief T007-sw-mend-5): a check with no player. It reads the data files the game loads
# (Plugins/DelveDeeperContent/Content/Data) and applies the rules-2 formulas, the same arithmetic as
# DDRules.cpp (copied here, NOT a call into the compiled game). It prints, beside each rules-2 number:
#   shop price at charisma 8, 10, 16 (wpn_sword and arm_mail, the stock prices);
#   passive notice chance at level 1 for each trap plate, for WIS 10, 14 and 16 (careful and wise heroes);
#   each monster's max HP as loaded (hp_r2 when present, plus mod(con)) and its per-second sight-notice chance.
# Result: Tests/t007_mend5_result.txt (the wrapper prints it). No unreal module is needed.
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "Plugins", "DelveDeeperContent", "Content", "Data")
RESULT = os.path.join(HERE, "t007_mend5_result.txt")
out = []


def say(msg):
    out.append(str(msg))
    print("[T007MEND5] " + str(msg))


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig") as fh:
        return json.load(fh)


def mod(stat):
    return math.floor((stat - 10) / 2)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def buy_price(base, cha_mod, cfg):
    adj = clamp(cfg["shop_pct_per_mod"] * cha_mod, -cfg["shop_max_pct"], cfg["shop_max_pct"])
    return (base * (100 - adj) + 99) // 100  # ceil, as BuyPriceFor


def notice_passive(wis, level, notice_r2):
    return clamp(5 + 4 * mod(wis) + 2 * (level - 1) - 5 * notice_r2, 0, 40)


def sight_notice(wis):
    return clamp(25 + 5 * mod(wis), 5, 60)


def monster_max_hp(mon):
    hp = mon["hp_r2"] if "hp_r2" in mon else mon["hp"]
    return max(1, hp + mod(mon["con"]))


def main():
    rules = load("rules.json")
    cfg = rules["charisma"]
    stock = {s["id"]: s for s in load("shop_stock.json")["stock"]}
    items = {i["id"]: i for i in load("items.json")["items"]}
    traps = load("traps.json")["traps"]
    mons = load("monsters.json")["monsters"]

    say("T007 mend 5 check (no player). Data read from Plugins/DelveDeeperContent/Content/Data. Formulas as rules-2.md.")
    say("Charisma block as loaded: " + json.dumps(cfg, sort_keys=True))
    say("")
    say("SHOP PRICE (buy, shown = paid). Base = stock price in shop_stock.json. rules-2 formula: ceil(base x (1 - adj/100)), adj = clamp(2m, -10, +10).")
    for item_id in ("wpn_sword", "arm_mail"):
        base = stock[item_id]["price"]
        for cha in (8, 10, 16):
            m = mod(cha)
            say("  %s base %d  CHA %d (mod %+d, adj %+d%%): buy %d" % (
                item_id, base, cha, m, clamp(2 * m, -10, 10), buy_price(base, m, cfg)))
    say("  rules-2 expected: wpn_sword 15 / 14 / 14; arm_mail 19 / 18 / 17.")
    say("  note: at CHA 16 the 14-gold sword still costs 14 (13.16 rounds up); the charisma discount shows only on higher prices.")
    say("")
    say("TRAP NOTICE (passive, walking past) at level 1. rules-2: clamp(5 + 4 mod(WIS) + 2(L-1) - 5 notice_r2, 0, 40).")
    for t in traps:
        nr2 = t["difficulty"].get("notice_r2", 0)
        for wis, label in ((10, "WIS 10"), (14, "WIS 14 careful"), (16, "WIS 16 wise")):
            say("  %s (%s, notice_r2 %d) %s: %d%%" % (t["id"], t["type"], nr2, label, notice_passive(wis, 1, nr2)))
    say("  rules-2 expected: trap_02 careful 13%, wise 17% (walking past). The plate springs whether noticed or not.")
    say("  note: only trap_02 is in traps.json; the two other places are in work/T007/design/places.md, not in the data.")
    say("")
    say("MONSTER HP as loaded: max HP = (hp_r2 if present, else hp) + mod(con). rules-2 expected: bandit_boss 45; others unchanged (con 10 gives 0).")
    for mon in mons:
        say("  %s (%s): hp %d%s, con %d -> max HP %d; wis %d -> sight-notice %d%% per second" % (
            mon["id"], mon["name"], mon["hp"],
            (", hp_r2 %d" % mon["hp_r2"]) if "hp_r2" in mon else "",
            mon["con"], monster_max_hp(mon), mon["wis"], sight_notice(mon["wis"])))
    say("  rules-2 wis: mon_1 8, mon_2 10, mon_3 12, bandit 10, bandit_boss 12.")
    say("")
    say("CHARISMA, other uses (formula only): talk-past pass chance = clamp(20 + 10m, 0, 90): CHA 8 -> %d%%, CHA 10 -> %d%%, CHA 16 -> %d%%. NOT WIRED in game (no talk action)." % (
        clamp(20 + 10 * mod(8), 0, 90), clamp(20 + 10 * mod(10), 0, 90), clamp(20 + 10 * mod(16), 0, 90)))

    with open(RESULT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")


main()
