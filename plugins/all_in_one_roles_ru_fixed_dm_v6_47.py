# ba_meta require api 9
import json
import math
import os
import random
import re
import traceback
import urllib.parse
import urllib.request
import threading
import queue
import babase
import bauiv1 as bui
import bascenev1 as bs

try:
    from bascenev1lib.actor.bomb import Bomb
except Exception:
    Bomb = None

try:
    from bascenev1lib.actor.powerupbox import PowerupBox
except Exception:
    PowerupBox = None

DEFAULT_ROLES = {
    "pb-ВПИШИТЕ_СВОЙ_ID": "owner",
}

try:
    USER_DIR = babase.app.env.python_directory_user
except Exception:
    USER_DIR = os.path.dirname(os.path.abspath(__file__))

ROLES_FILE = os.path.join(USER_DIR, "custom_roles_api9.json")
TRANS_CACHE_FILE = os.path.join(USER_DIR, "auto_translate_cache_ru.json")

ROLE_CONFIG = {
    "owner": {"title": "ВЛАДЕЛЕЦ", "color": (1.0, 0.2, 0.2), "level": 3},
    "admin": {"title": "АДМИН", "color": (1.0, 0.15, 0.15), "level": 2},
    "vip":   {"title": "VIP", "color": (1.0, 0.85, 0.0), "level": 1},
}

ROLE_ALIASES = {
    "owner": "owner", "владелец": "owner", "создатель": "owner", "хост": "owner",
    "admin": "admin", "админ": "admin", "администратор": "admin", "модер": "admin",
    "vip": "vip", "вип": "vip", "премиум": "vip",
    "none": "none", "del": "none", "снять": "none", "нет": "none", "удалить": "none", "игрок": "none",
}

BOMB_ALIASES = {
    "ice": "ice", "лед": "ice", "лёд": "ice", "ледяные": "ice",
    "sticky": "sticky", "липучки": "sticky", "липкие": "sticky",
    "impact": "impact", "ударные": "impact", "удар": "impact",
    "tnt": "tnt", "тнт": "tnt", "динамит": "tnt",
    "normal": "normal", "обычные": "normal", "стандарт": "normal",
}

EXACT_DICT = {
    "Deathmatch": "Бой насмерть",
    "Free-for-All": "Каждый сам за себя",
    "Teams": "Командная игра",
    "Co-op": "Кооператив",
    "Capture the Flag": "Захват флага",
    "King of the Hill": "Царь горы",
    "Elimination": "На выбывание",
    "Race": "Гонка",
    "Hockey": "Хоккей",
    "Football": "Футбол",
    "Keep Away": "Удержание",
    "Chosen One": "Избранный",
    "Meteor Shower": "Метеоритный дождь",
    "Onslaught": "Натиск",
    "Runaround": "Оборона",
    "Easter Egg Hunt": "Охота за яйцами",
    "Assault": "Штурм",
    "Conquest": "Завоевание",
    "Epic": "Эпический режим",
    "Zombie": "Зомби",
    "Zombies": "Зомби",
    "Infection": "Заражение",
    "Hide and Seek": "Прятки",
    "Hot Potato": "Горячая картошка",
    "Dodgeball": "Вышибалы",
    "Volleyball": "Волейбол",
    "Basketball": "Баскетбол",
    "Parkour": "Паркур",
    "Survival": "Выживание",
    "Boss Battle": "Битва с боссом",
    "Gun Game": "Гонка вооружений",
    "One in the Chamber": "Один в обойме",
    "Spleef": "Сплиф",
    "TNT Run": "ТНТ Ран",
    "Super Smash": "Супер Смэш",
    "GO!": "ВПЕРЁД!",
    "Go!": "Вперёд!",
    "Ready": "Готов",
    "Ready?": "Готовы?",
    "Set": "Внимание",
    "Fight!": "В бой!",
    "Round": "Раунд",
    "Final Round": "Финальный раунд",
    "Overtime": "Овертайм",
    "Overtime!": "Овертайм!",
    "Sudden Death": "Внезапная смерть",
    "Sudden Death!": "Внезапная смерть!",
    "Time's Up!": "Время вышло!",
    "Time Up!": "Время вышло!",
    "Time Limit": "Лимит времени",
    "Score": "Счёт",
    "Scores": "Счёт",
    "High Score": "Рекорд",
    "New High Score!": "Новый рекорд!",
    "Kills": "Убийства",
    "Deaths": "Смерти",
    "Lives": "Жизни",
    "Wave": "Волна",
    "Level": "Уровень",
    "Stage": "Этап",
    "Lap": "Круг",
    "Laps": "Круги",
    "Goal!": "Гол!",
    "GOAL!": "ГОЛ!",
    "Touchdown!": "Тачдаун!",
    "Flag Captured!": "Флаг захвачен!",
    "Flag Returned!": "Флаг возвращён!",
    "Flag Dropped!": "Флаг потерян!",
    "Victory!": "Победа!",
    "Defeat!": "Поражение!",
    "Draw!": "Ничья!",
    "Tie!": "Ничья!",
    "Game Over": "Игра окончена",
    "Game Over!": "Игра окончена!",
    "Winner": "Победитель",
    "Winners": "Победители",
    "Blue Wins!": "Синие победили!",
    "Red Wins!": "Красные победили!",
    "Team Blue": "Синяя команда",
    "Team Red": "Красная команда",
    "Blue Team": "Синяя команда",
    "Red Team": "Красная команда",
    "Waiting for players...": "Ожидание игроков...",
    "Waiting for host...": "Ожидание хоста...",
    "Paused": "Пауза",
    "Resume": "Продолжить",
    "Quit": "Выйти",
    "Leave Game": "Покинуть игру",
    "End Game": "Завершить игру",
    "Play Again": "Играть снова",
    "Next Round": "Следующий раунд",
    "Spectating": "Наблюдение",
    "Spectator": "Наблюдатель",
    "Settings": "Настройки",
    "Plugin Settings": "Настройки плагина",
    "Plugins": "Плагины",
    "Enable": "Включить",
    "Disable": "Выключить",
    "Enabled": "Включено",
    "Disabled": "Выключено",
    "Save": "Сохранить",
    "Cancel": "Отмена",
    "Close": "Закрыть",
    "Back": "Назад",
    "Reset": "Сбросить",
    "Reset to Default": "Сбросить по умолчанию",
    "Default": "По умолчанию",
    "Apply": "Применить",
    "Done": "Готово",
    "Confirm": "Подтвердить",
    "Delete": "Удалить",
    "Add": "Добавить",
    "Remove": "Убрать",
    "Edit": "Изменить",
    "Search": "Поиск",
    "Help": "Помощь",
    "Info": "Информация",
    "About": "О плагине",
    "Version": "Версия",
    "Author": "Автор",
    "Credits": "Авторы",
    "Language": "Язык",
    "Color": "Цвет",
    "Colors": "Цвета",
    "Red": "Красный",
    "Green": "Зеленый",
    "Blue": "Синий",
    "Yellow": "Желтый",
    "White": "Белый",
    "Black": "Черный",
    "Orange": "Оранжевый",
    "Purple": "Фиолетовый",
    "Pink": "Розовый",
    "Cyan": "Голубой",
    "Rainbow": "Радужный",
    "Speed": "Скорость",
    "Size": "Размер",
    "Scale": "Масштаб",
    "Volume": "Громкость",
    "Sound": "Звук",
    "Sounds": "Звуки",
    "Music": "Музыка",
    "Effects": "Эффекты",
    "Particles": "Частицы",
    "Custom": "Свой",
    "Mode": "Режим",
    "Game Mode": "Режим игры",
    "Players": "Игроки",
    "Player": "Игрок",
    "Bots": "Боты",
    "Bot": "Бот",
    "Admin": "Админ",
    "Owner": "Владелец",
    "Moderator": "Модератор",
    "Kick": "Кикнуть",
    "Ban": "Забанить",
    "Mute": "Заглушить",
    "Unmute": "Разглушить",
    "Kill": "Убить",
    "Heal": "Вылечить",
    "Freeze": "Заморозить",
    "Shield": "Щит",
    "Gloves": "Перчатки",
    "Boxing Gloves": "Боксерские перчатки",
    "Ice Bombs": "Ледяные бомбы",
    "Sticky Bombs": "Липучки",
    "Impact Bombs": "Ударные бомбы",
    "Land Mines": "Мины",
    "Triple Bombs": "Тройные бомбы",
    "Health": "Здоровье",
    "Curse": "Проклятие",
    "Powerups": "Бонусы",
    "Bombs": "Бомбы",
    "Camera": "Камера",
    "Controls": "Управление",
    "HUD": "Интерфейс",
    "Chat": "Чат",
    "Commands": "Команды",
    "Server": "Сервер",
    "Host": "Хост",
    "Client": "Клиент",
    "Mod Manager": "Менеджер модов",
    "Plugin Manager": "Менеджер плагинов",
    "Download": "Скачать",
    "Install": "Установить",
    "Uninstall": "Удалить мод",
    "Update": "Обновить",
    "Updated": "Обновлено",
    "Loading...": "Загрузка...",
    "Error": "Ошибка",
    "Success": "Успешно",
    "Warning": "Внимание",
    "ON": "ВКЛ",
    "OFF": "ВЫКЛ",
    "Yes": "Да",
    "No": "Нет",
    "True": "Да",
    "False": "Нет",
}

REGEX_COMPILED = [
    (re.compile(r"^Round\s+(\d+)$", re.I), r"Раунд \1"),
    (re.compile(r"^Wave\s+(\d+)$", re.I), r"Волна \1"),
    (re.compile(r"^Level\s+(\d+)$", re.I), r"Уровень \1"),
    (re.compile(r"^Stage\s+(\d+)$", re.I), r"Этап \1"),
    (re.compile(r"^Lap\s+(\d+)\s*/\s*(\d+)$", re.I), r"Круг \1 / \2"),
    (re.compile(r"^Score:\s*(.+)$", re.I), r"Счёт: \1"),
    (re.compile(r"^Kills:\s*(.+)$", re.I), r"Убийства: \1"),
    (re.compile(r"^Lives:\s*(.+)$", re.I), r"Жизни: \1"),
    (re.compile(r"^Time:\s*(.+)$", re.I), r"Время: \1"),
    (re.compile(r"^(.+)\s+wins!$", re.I), r"\1 побеждает!"),
    (re.compile(r"^(.+)\s+scored!$", re.I), r"\1 забивает гол!"),
    (re.compile(r"^(.+)\s+captured the flag!$", re.I), r"\1 захватил флаг!"),
    (re.compile(r"^(.+)\s+dropped the flag!$", re.I), r"\1 уронил флаг!"),
    (re.compile(r"^(.+)\s+returned the flag!$", re.I), r"\1 вернул флаг!"),
    (re.compile(r"^(.+)\s+is the Chosen One!$", re.I), r"\1 — Избранный!"),
    (re.compile(r"^(.+)\s+joined the game\.?$", re.I), r"\1 вошёл в игру."),
    (re.compile(r"^(.+)\s+left the game\.?$", re.I), r"\1 вышел из игры."),
    (re.compile(r"^Starting in\s+(\d+)\.{0,3}$", re.I), r"Старт через \1..."),
    (re.compile(r"^Next round in\s+(\d+)\.{0,3}$", re.I), r"Следующий раунд через \1..."),
]

INSTANT_WORDS = {
    "enable": "включить", "disable": "выключить", "enabled": "вкл", "disabled": "выкл",
    "settings": "настройки", "plugin": "плагин", "plugins": "плагины", "player": "игрок",
    "players": "игроки", "color": "цвет", "speed": "скорость", "size": "размер",
    "show": "показать", "hide": "скрыть", "custom": "свой", "default": "стандарт",
    "reset": "сброс", "save": "сохранить", "close": "закрыть", "back": "назад",
    "random": "случайно", "infinite": "бесконечно", "damage": "урон", "radius": "радиус",
    "time": "время", "gravity": "гравитация", "jump": "прыжок", "bomb": "бомба",
    "bombs": "бомбы", "powerup": "бонус", "shield": "щит", "name": "имя",
    "tag": "тег", "chat": "чат", "message": "сообщение", "command": "команда",
    "commands": "команды", "version": "версия", "author": "автор", "select": "выбрать",
    "change": "изменить", "mode": "режим", "team": "команда", "score": "счёт",
}
INSTANT_WORD_RE = re.compile(r"\b(" + "|".join(re.escape(k) for k in INSTANT_WORDS.keys()) + r")\b", re.I)
LATIN_RE = re.compile(r"[a-zA-Z]")
CYRILLIC_RE = re.compile(r"[а-яёА-ЯЁ]")


def load_trans_cache():
    cache = {}
    if os.path.exists(TRANS_CACHE_FILE):
        try:
            with open(TRANS_CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    cache.update(data)
        except Exception:
            pass
    for k, v in EXACT_DICT.items():
        cache[k] = v
    return cache


TRANSLATION_CACHE = load_trans_cache()
EXACT_LOWER = {k.lower(): v for k, v in EXACT_DICT.items()}
PENDING_SET = set()
TRANS_QUEUE = queue.Queue()
CACHE_DIRTY = False

ACTIVE_TEXT_NODES = []
ACTIVE_UI_TEXT_WIDGETS = []
ACTIVE_UI_BUTTON_WIDGETS = []
ACTIVE_UI_CHECKBOX_WIDGETS = []
AUTO_TRANSLATE_ENABLED = True


def save_trans_cache():
    global CACHE_DIRTY
    if not CACHE_DIRTY:
        return
    try:
        snapshot = dict(TRANSLATION_CACHE)
        with open(TRANS_CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, ensure_ascii=False, indent=2)
        CACHE_DIRTY = False
    except Exception:
        pass


def is_protected_string(stripped):
    slen = len(stripped)
    if slen < 2 or slen > 350:
        return True
    if not LATIN_RE.search(stripped):
        return True
    if CYRILLIC_RE.search(stripped):
        return True
    if stripped.startswith(("pb-", "http://", "https://", "/", "!", "?", "ba_", "ВЛАДЕЛЕЦ\n", "АДМИН\n", "VIP\n")) or stripped.endswith(".py"):
        return True
    if any(m in stripped for m in (": !", ": /", ": ?", " !setrole", " /setrole", " !роль", " /роль")):
        return True
    if "." in stripped and " " not in stripped:
        return True
    return False


def _translate_batch_request(batch_list):
    global CACHE_DIRTY
    if not batch_list:
        return
    sep = "\n|||\n"
    joined = sep.join(batch_list)
    try:
        q = urllib.parse.quote(joined)
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=ru&dt=t&q={q}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            raw_json = resp.read().decode("utf-8")
            parsed = json.loads(raw_json)
            if isinstance(parsed, list) and parsed and isinstance(parsed[0], list):
                full_tr = "".join(part[0] for part in parsed[0] if part and part[0])
                parts_tr = full_tr.split("|||")
                if len(parts_tr) == len(batch_list):
                    for orig_item, tr_item in zip(batch_list, parts_tr):
                        clean_tr = tr_item.strip()
                        TRANSLATION_CACHE[orig_item] = clean_tr if clean_tr else orig_item
                    CACHE_DIRTY = True
                    return
    except Exception:
        pass

    for item in batch_list:
        try:
            q = urllib.parse.quote(item)
            url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=ru&dt=t&q={q}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                parsed = json.loads(resp.read().decode("utf-8"))
                tr = "".join(part[0] for part in parsed[0] if part and part[0]).strip()
                TRANSLATION_CACHE[item] = tr if tr else item
                CACHE_DIRTY = True
        except Exception:
            TRANSLATION_CACHE[item] = item


def _translation_worker_loop():
    while True:
        first_item = TRANS_QUEUE.get()
        batch = [first_item]
        while len(batch) < 12:
            try:
                nxt = TRANS_QUEUE.get_nowait()
                batch.append(nxt)
            except queue.Empty:
                break
        try:
            _translate_batch_request(batch)
        finally:
            for item in batch:
                PENDING_SET.discard(item)
                TRANS_QUEUE.task_done()


for _ in range(4):
    threading.Thread(target=_translation_worker_loop, daemon=True).start()


def fast_word_fallback(text):
    def repl(match):
        w = match.group(0)
        tr = INSTANT_WORDS.get(w.lower(), w)
        return tr.capitalize() if w[0].isupper() else tr
    return INSTANT_WORD_RE.sub(repl, text)


def translate_string(raw):
    if not AUTO_TRANSLATE_ENABLED or not isinstance(raw, str):
        return raw

    cached = TRANSLATION_CACHE.get(raw)
    if cached is not None:
        return cached

    stripped = raw.strip()
    if is_protected_string(stripped):
        return raw

    cached_s = TRANSLATION_CACHE.get(stripped)
    if cached_s is not None:
        res = raw.replace(stripped, cached_s)
        TRANSLATION_CACHE[raw] = res
        return res

    low = stripped.lower()
    if low in EXACT_LOWER:
        res = raw.replace(stripped, EXACT_LOWER[low])
        TRANSLATION_CACHE[raw] = res
        return res

    for rx, repl in REGEX_COMPILED:
        new_str, count = rx.subn(repl, stripped)
        if count > 0:
            res = raw.replace(stripped, new_str)
            TRANSLATION_CACHE[raw] = res
            return res

    if stripped not in PENDING_SET:
        PENDING_SET.add(stripped)
        TRANS_QUEUE.put(stripped)

    return fast_word_fallback(raw)


def load_roles():
    roles = dict(DEFAULT_ROLES)
    if os.path.exists(ROLES_FILE):
        try:
            with open(ROLES_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                if isinstance(saved, dict):
                    roles.update(saved)
        except Exception:
            pass
    return roles


def save_roles(roles):
    try:
        with open(ROLES_FILE, "w", encoding="utf-8") as f:
            json.dump(roles, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


ACTIVE_ROLES = load_roles()
SEEN_MESSAGES = []
_CHAT_SEEDED = False
MUTED_PLAYERS = set()
FROZEN_PLAYERS = set()
GOD_PLAYERS = set()
CUSTOM_TITLES = {}

# ================== МИНИ-ИГРЫ И ГОЛОСОВАНИЕ ==================
# Доступны всем игрокам без роли. Крупные игры запускаются
# только по голосованию: !голос <игра>, затем !за от большинства.

GAME_INFO = {
    "картошка": "Горячая картошка",
    "рулетка": "Русская рулетка",
    "сапёр": "Сапёр",
    "фортуна": "Колесо фортуны",
    "метеорит": "Метеоритный дождь",
}

GAME_ALIASES = {
    "картошка": "картошка", "potato": "картошка", "hot": "картошка", "hotpotato": "картошка",
    "рулетка": "рулетка", "roulette": "рулетка",
    "сапёр": "сапёр", "сапер": "сапёр", "мины": "сапёр", "mines": "сапёр", "sapper": "сапёр",
    "фортуна": "фортуна", "колесо": "фортуна", "fortune": "фортуна", "wheel": "фортуна",
    "метеорит": "метеорит", "дождь": "метеорит", "meteor": "метеорит",
}

MINI_VOTE = {"phase": None, "game": None, "votes": set(), "against": set(), "needed": 0, "total": 0}
MINI_ACTIVE = {"name": None, "seq": 0}

# Мини-игры разрешены только в режиме "Смертельный бой" (Deathmatch).
# Поставьте False, чтобы вернуть старое поведение (работать везде).
DEATHMATCH_ONLY = True

DM_OFFLINE_MSG = "Мини-игры доступны только в смертельном бою (Deathmatch)."


def is_deathmatch():
    """True, если на переднем плане идёт матч Deathmatch."""
    try:
        act = bs.get_foreground_host_activity()
    except Exception:
        act = None
    if act is None:
        return False
    try:
        name = type(act).__name__.lower()
    except Exception:
        return False
    return "deathmatch" in name


def _dm_ok():
    return (not DEATHMATCH_ONLY) or is_deathmatch()


def mini_gate():
    """Гейт для команд запуска: вернёт False и напишет, если не Deathmatch."""
    if DEATHMATCH_ONLY and not is_deathmatch():
        notify(DM_OFFLINE_MSG, (1.0, 0.5, 0.2))
        return False
    return True


_WATCHDOG_STARTED = False


def _mini_watchdog():
    """Каждые 2 секунды глушит мини-игры и голосование вне Deathmatch."""
    try:
        if not _dm_ok():
            if MINI_ACTIVE["name"]:
                stop_games("Смертельный бой закончился — мини-игра остановлена.")
            if MINI_VOTE["phase"] in ("voting", "countdown"):
                stop_vote(None)
    except Exception:
        pass
    try:
        babase.apptimer(2.0, _mini_watchdog)
    except Exception:
        pass


def _ensure_watchdog():
    global _WATCHDOG_STARTED
    if _WATCHDOG_STARTED:
        return
    try:
        babase.apptimer(2.0, _mini_watchdog)
        _WATCHDOG_STARTED = True
    except Exception:
        _WATCHDOG_STARTED = False


def get_foreground():
    try:
        return bs.get_foreground_host_activity()
    except Exception:
        return None


def get_live_players():
    act = get_foreground()
    if not act:
        return None, []
    out = []
    with act.context:
        for p in act.players:
            try:
                actor = p.actor
                if actor is None:
                    continue
                node = getattr(actor, "node", None)
                if node is None:
                    continue
                if not node.exists():
                    continue
                hp = getattr(actor, "hitpoints", 100)
                if hp is not None and hp <= 0:
                    continue
                out.append(p)
            except Exception:
                continue
    return act, out


def safe_player_name(p):
    try:
        return p.getname(full=False)
    except Exception:
        return "игрок"


def explode_at_player(p):
    act = get_foreground()
    if not act or Bomb is None:
        return
    with act.context:
        try:
            node = getattr(p.actor, "node", None)
            if node is None or not node.exists():
                return
            pos = tuple(node.position)
            b = Bomb(position=pos, bomb_type="tnt").autoretain()
            b.explode()
        except Exception:
            pass


def _mini_start(name):
    MINI_ACTIVE["seq"] += 1
    MINI_ACTIVE["name"] = name
    return MINI_ACTIVE["seq"]


def _mini_running(name, seq):
    return MINI_ACTIVE["name"] == name and MINI_ACTIVE["seq"] == seq


def end_mini(reason):
    MINI_ACTIVE["name"] = None
    if reason:
        notify(reason, (0.4, 0.8, 1.0))


def stop_games(msg=None):
    if MINI_ACTIVE["name"]:
        gname = GAME_INFO.get(MINI_ACTIVE["name"], MINI_ACTIVE["name"])
        MINI_ACTIVE["seq"] += 1
        MINI_ACTIVE["name"] = None
        notify(msg or f"Мини-игра «{gname}» остановлена.", (1.0, 0.5, 0.2))
    elif msg:
        notify(msg)


def stop_vote(reason):
    if MINI_VOTE["phase"] in ("voting", "countdown"):
        MINI_VOTE.update(phase=None, game=None, votes=set(), against=set(), needed=0, total=0)
        if reason:
            notify(reason, (1.0, 0.5, 0.2))


def _recount_vote_pool():
    """Пересчитываем требуемое число голосов, если игроки вышли из матча."""
    try:
        act = get_foreground()
        if act:
            total = len(act.players)
            MINI_VOTE["total"] = total
            MINI_VOTE["needed"] = min(MINI_VOTE["needed"], total // 2 + 1)
    except Exception:
        pass


def start_vote(game_key, starter):
    _ensure_watchdog()
    if DEATHMATCH_ONLY and not is_deathmatch():
        notify(DM_OFFLINE_MSG, (1.0, 0.5, 0.2))
        return
    if MINI_VOTE["phase"] == "countdown":
        notify("Голосование уже завершено — игра вот-вот начнётся!")
        return
    if MINI_VOTE["phase"] is not None:
        cur = GAME_INFO.get(MINI_VOTE["game"], "?")
        notify(f"Голосование уже идёт: «{cur}». Голосуйте: !за или !вето", (1.0, 0.8, 0.2))
        return
    if MINI_ACTIVE["name"] is not None:
        cur = GAME_INFO.get(MINI_ACTIVE["name"], "?")
        notify(f"Сейчас уже идёт «{cur}». Остановить: !стопигра", (1.0, 0.8, 0.2))
        return
    act = get_foreground()
    if not act or not act.players:
        notify("Нет активного матча — голосовать не за кого.")
        return
    total = len(act.players)
    needed = total // 2 + 1
    MINI_VOTE.update(phase="voting", game=game_key, votes=set(), against=set(), needed=needed, total=total)
    gname = GAME_INFO[game_key]
    notify(f"Голосование: «{gname}». Нужно {needed} из {total} голосов (30 сек).")
    notify("Поддержать: !за | Проголосовать против: !вето")
    notify(f"Инициировал: {starter}")

    def _timeout():
        if MINI_VOTE["phase"] == "voting":
            stop_vote(f"Голосование за «{gname}» не собрало голосов.")
    babase.apptimer(30.0, _timeout)


def _vote_gate():
    if not _dm_ok():
        stop_vote(None)
        notify("Смертельный бой закончился — голосование отменено.", (1.0, 0.5, 0.2))
        return False
    if MINI_VOTE["phase"] == "countdown":
        notify("Голосование уже завершено — игра вот-вот начнётся!")
        return False
    if MINI_VOTE["phase"] != "voting":
        notify("Сейчас нет активного голосования. Начать: !голос <игра>")
        return False
    return True


def _check_against():
    if len(MINI_VOTE["against"]) >= MINI_VOTE["needed"]:
        gname = GAME_INFO.get(MINI_VOTE["game"], "?")
        stop_vote(f"Голосование за «{gname}» провалено: "
                  f"{len(MINI_VOTE['against'])} против при нужных {MINI_VOTE['needed']} «за».")


def cast_vote(sender_key):
    if not _vote_gate():
        return
    _recount_vote_pool()
    if sender_key in MINI_VOTE["votes"]:
        notify("Вы уже голосовали «за». Ждём остальных: !за")
        return
    MINI_VOTE["against"].discard(sender_key)
    MINI_VOTE["votes"].add(sender_key)
    got = len(MINI_VOTE["votes"])
    if got < MINI_VOTE["needed"]:
        notify(f"Голос учтён: {got}/{MINI_VOTE['needed']} за «{GAME_INFO.get(MINI_VOTE['game'], '')}».")
        return
    MINI_VOTE["phase"] = "countdown"
    gname = GAME_INFO.get(MINI_VOTE["game"], "")
    notify(f"Голосование пройдено ({got}/{MINI_VOTE['total']})! «{gname}» начинается...", (0.2, 1.0, 0.4))

    def _count(n):
        if MINI_VOTE["phase"] != "countdown":
            return
        if n > 0:
            notify(str(n), (1.0, 0.8, 0.1))
            babase.apptimer(1.0, lambda: _count(n - 1))
        else:
            launch_voted_game()
    babase.apptimer(1.0, lambda: _count(3))


def launch_voted_game():
    if MINI_VOTE["phase"] != "countdown":
        return
    if not _dm_ok():
        MINI_VOTE.update(phase=None, game=None, votes=set(), against=set(), needed=0, total=0)
        MINI_ACTIVE["name"] = None
        notify("Смертельный бой закончился — мини-игра отменена.", (1.0, 0.5, 0.2))
        return
    game_key = MINI_VOTE["game"]
    MINI_VOTE.update(phase=None, game=None, votes=set(), against=set(), needed=0, total=0)
    runner = GAME_RUNNERS.get(game_key)
    if runner:
        notify(f"Мини-игра «{GAME_INFO[game_key]}» — поехали!", (1.0, 0.6, 0.0))
        try:
            runner()
        except Exception:
            print(traceback.format_exc())
            MINI_ACTIVE["name"] = None
            notify("Не удалось запустить игру.", (1.0, 0.2, 0.2))


def cast_against(sender_key):
    if not _vote_gate():
        return
    _recount_vote_pool()
    if sender_key in MINI_VOTE["against"]:
        notify("Вы уже голосовали «против». Голосуйте: !вето")
        return
    MINI_VOTE["votes"].discard(sender_key)
    MINI_VOTE["against"].add(sender_key)
    n_aga = len(MINI_VOTE["against"])
    if n_aga >= MINI_VOTE["needed"]:
        _check_against()
        return
    got = len(MINI_VOTE["votes"])
    notify(f"Голос «против» учтён: {n_aga} против, {got}/{MINI_VOTE['needed']} за.")


# ---- Игры ----

def run_potato():
    seq = _mini_start("картошка")
    notify("Горячая картошка! Бомба уже у кого-то в руках...", (1.0, 0.4, 0.1))

    def round_tick(remaining):
        if not _mini_running("картошка", seq):
            return
        if not _dm_ok():
            end_mini("Смертельный бой закончился — картошка остановлена.")
            return
        _, alive = get_live_players()
        if not alive:
            end_mini("Картошка потухла: живых игроков не осталось.")
            return
        holder = random.choice(alive)
        hname = safe_player_name(holder)
        remaining -= 2.0
        if remaining <= 0.0:
            notify(f"У {hname} взорвалась картошка!", (1.0, 0.3, 0.3))
            explode_at_player(holder)
            babase.apptimer(2.5, lambda: _potato_next(seq))
            return
        notify(f"Картошка у {hname}! Передавайте скорее...", (1.0, 0.6, 0.1))
        babase.apptimer(2.0, lambda: round_tick(remaining))

    def _potato_next(my_seq):
        if not _mini_running("картошка", my_seq):
            return
        _, alive = get_live_players()
        if not alive:
            end_mini("Игра окончена: живых игроков не осталось.")
            return
        round_tick(random.uniform(3.0, 7.0))

    round_tick(random.uniform(3.0, 7.0))


def run_roulette():
    seq = _mini_start("рулетка")
    notify("Русская рулетка! Выбираем жертву...", (1.0, 0.4, 0.1))

    def count(n):
        if not _mini_running("рулетка", seq):
            return
        if not _dm_ok():
            end_mini("Смертельный бой закончился — рулетка остановлена.")
            return
        if n > 0:
            notify(str(n), (1.0, 0.8, 0.1))
            babase.apptimer(1.0, lambda: count(n - 1))
            return
        _, alive = get_live_players()
        if not alive:
            end_mini("Рулетка: живых игроков нет.")
            return
        victim = random.choice(alive)
        vname = safe_player_name(victim)
        notify(f"Выпало на {vname}! БУМ!", (1.0, 0.2, 0.2))
        explode_at_player(victim)
        end_mini(None)

    babase.apptimer(0.5, lambda: count(3))


def run_sapper():
    if not _dm_ok():
        MINI_ACTIVE["name"] = None
        notify("Смертельный бой закончился — сапёр отменён.", (1.0, 0.5, 0.2))
        return
    _mini_start("сапёр")
    act, alive = get_live_players()
    if not act:
        end_mini("Сапёр: нет активного матча.")
        return
    notify("Сапёр! По арене разбросаны ящики с минами — аккуратнее!", (1.0, 0.7, 0.2))
    with act.context:
        for p in alive:
            try:
                spawn_box_at(act, tuple(p.actor.node.position), "land_mines")
            except Exception:
                pass
        for _ in range(6):
            sx, sz, sy = _pm_safe_drop_pos(random.uniform(-5.0, 5.0),
                                           random.uniform(-3.5, 3.5), activity=act)
            spawn_box_at(act, (sx, 0.5, sz), "land_mines")
    end_mini(None)


def run_meteor():
    seq = _mini_start("метеорит")
    notify("Метеоритный дождь! Бегите!", (1.0, 0.5, 0.0))
    total_drops = 20

    def drop(i):
        if not _mini_running("метеорит", seq):
            return
        if not _dm_ok():
            end_mini("Смертельный бой закончился — метеоритный дождь остановлен.")
            return
        act = get_foreground()
        if act and Bomb is not None:
            with act.context:
                for _ in range(2):
                    try:
                        sx, sz, sy = _pm_safe_drop_pos(
                            random.uniform(-6.0, 6.0), random.uniform(-4.0, 4.0))
                        Bomb(position=(sx, sy, sz),
                             velocity=(0, -4, 0),
                             bomb_type=random.choice(["normal", "tnt", "ice", "sticky", "impact"])).autoretain()
                    except Exception:
                        pass
        if i + 1 < total_drops:
            babase.apptimer(0.5, lambda: drop(i + 1))
        else:
            end_mini("Метеоритный дождь закончился!")

    babase.apptimer(0.3, lambda: drop(0))


def _apply_fortune(p):
    act = get_foreground()
    if not act:
        return
    name = safe_player_name(p)
    kind = random.choice(["freeze", "fling", "giant", "small", "heal",
                          "curse", "gloves", "triple", "boom", "ice"])
    try:
        with act.context:
            actor = p.actor
            node = getattr(actor, "node", None)
            if node is None or not node.exists():
                return
            if kind == "freeze":
                actor.handlemessage(bs.FreezeMessage())
                notify(f"Фортуна: {name} заморожен!", (0.4, 0.8, 1.0))
            elif kind == "fling":
                pos = tuple(node.position)
                node.handlemessage("impulse", pos[0], pos[1], pos[2],
                                   0, 30, 0, 300, 300, 0, 0, 0, 1, 0)
                notify(f"Фортуна: {name} улетел в небо!", (0.4, 0.8, 1.0))
            elif kind == "giant":
                notify(f"Фортуна: {name} стал гигантом!", (0.4, 0.8, 1.0))
                for attr in ("scale", "head_model_scale", "torso_model_scale"):
                    try:
                        setattr(node, attr, 2.0)
                    except Exception:
                        pass
            elif kind == "small":
                notify(f"Фортуна: {name} стал карликом!", (0.4, 0.8, 1.0))
                for attr in ("scale", "head_model_scale", "torso_model_scale"):
                    try:
                        setattr(node, attr, 0.5)
                    except Exception:
                        pass
            elif kind == "heal":
                actor.hitpoints = actor.hitpoints_max
                notify(f"Фортуна: {name} полностью здоров!", (0.4, 1.0, 0.4))
            elif kind == "curse":
                spawn_box_at(act, tuple(node.position), "curse")
                notify(f"Фортуна: {name} получил проклятие!", (0.7, 0.3, 1.0))
            elif kind == "gloves":
                actor.equip_boxing_gloves()
                notify(f"Фортуна: {name} получил перчатки!", (1.0, 0.8, 0.2))
            elif kind == "triple":
                spawn_box_at(act, tuple(node.position), "triple_bombs")
                notify(f"Фортуна: {name} получил тройные бомбы!", (1.0, 0.8, 0.2))
            elif kind == "boom":
                notify(f"Фортуна: у {name} под ногами взрыв!", (1.0, 0.3, 0.3))
                b = Bomb(position=tuple(node.position), bomb_type="tnt").autoretain()
                b.explode()
            elif kind == "ice":
                spawn_box_at(act, tuple(node.position), "ice_bombs")
                notify(f"Фортуна: {name} получил ледяные бомбы!", (0.4, 0.8, 1.0))
    except Exception:
        pass


def run_fortuna():
    seq = _mini_start("фортуна")
    notify("Колесо фортуны запущено! Каждые 4 секунды — новая судьба.", (1.0, 0.6, 0.0))

    def tick():
        if not _mini_running("фортуна", seq):
            return
        if not _dm_ok():
            end_mini("Смертельный бой закончился — колесо фортуны остановлено.")
            return
        _, alive = get_live_players()
        if not alive:
            end_mini("Фортуна остановилась: игроков не осталось.")
            return
        _apply_fortune(random.choice(alive))
        babase.apptimer(4.0, tick)

    babase.apptimer(1.0, tick)


GAME_RUNNERS = {
    "картошка": run_potato,
    "рулетка": run_roulette,
    "сапёр": run_sapper,
    "фортуна": run_fortuna,
    "метеорит": run_meteor,
}



RECENT_PLUGIN_TEXTS = set()


def notify(text, color=(0.2, 1.0, 0.4)):
    try:
        RECENT_PLUGIN_TEXTS.add(text)
        if len(RECENT_PLUGIN_TEXTS) > 80:
            RECENT_PLUGIN_TEXTS.clear()
            RECENT_PLUGIN_TEXTS.add(text)
    except Exception:
        pass
    try:
        bs.chatmessage(text)
    except Exception:
        pass
    try:
        babase.screenmessage(text, color=color)
    except Exception:
        pass


def get_rainbow_color(t):
    r = 0.5 + 0.5 * math.sin(t * 4.0)
    g = 0.5 + 0.5 * math.sin(t * 4.0 + 2.094)
    b = 0.5 + 0.5 * math.sin(t * 4.0 + 4.188)
    return (r, g, b)


def get_player_keys(player):
    keys = []
    try:
        acc_id = player.get_v1_account_id() or ""
        if acc_id:
            keys.append(acc_id)
    except Exception:
        pass
    try:
        raw_name = player.getname(full=False)
        if raw_name:
            keys.append(raw_name)
    except Exception:
        pass
    try:
        full_name = player.getname(full=True)
        if full_name:
            keys.append(full_name)
    except Exception:
        pass
    return keys


def get_role_for_player(player):
    if not player:
        return None
    keys = get_player_keys(player)
    for key in keys:
        if key in ACTIVE_ROLES:
            return ACTIVE_ROLES[key]

    try:
        raw_low = player.getname(full=False).lower()
    except Exception:
        raw_low = ""
    for saved_key, r_val in ACTIVE_ROLES.items():
        if saved_key and not saved_key.startswith("pb-") and saved_key.lower() == raw_low:
            return r_val
    return None


def update_single_player_visuals(player, rainbow_color):
    if not player:
        return
    try:
        actor = player.actor
    except Exception:
        actor = None
    if not actor:
        return
    node = getattr(actor, "node", None)
    if not node:
        return

    keys = get_player_keys(player)
    try:
        raw_name = player.getname(full=False)
    except Exception:
        raw_name = "Игрок"

    if any(k in GOD_PLAYERS for k in keys):
        try:
            actor.hitpoints = actor.hitpoints_max
            if getattr(actor, "shield", None) is None:
                actor.equip_shields()
            else:
                actor.shield_hitpoints = actor.shield_hitpoints_max
        except Exception:
            pass

    if any(k in FROZEN_PLAYERS for k in keys):
        try:
            node.move_up_down = 0.0
            node.move_left_right = 0.0
            node.run = 0.0
            node.hold_position_pressed = True
        except Exception:
            pass

    role_key = get_role_for_player(player)
    custom_tag = None
    for k in keys:
        if k in CUSTOM_TITLES:
            custom_tag = CUSTOM_TITLES[k]
            break

    if (role_key and role_key in ROLE_CONFIG) or custom_tag:
        if custom_tag:
            title_text = custom_tag
            target_color = rainbow_color if role_key == "owner" else (
                ROLE_CONFIG[role_key]["color"] if role_key in ROLE_CONFIG else (0.4, 0.9, 1.0)
            )
        else:
            cfg = ROLE_CONFIG[role_key]
            title_text = cfg["title"]
            target_color = rainbow_color if role_key == "owner" else cfg["color"]

        target_name = f"{title_text}\n{raw_name}"
        try:
            if node.name != target_name:
                node.name = target_name
        except Exception:
            pass
        try:
            node.name_color = target_color
        except Exception:
            pass
        setattr(actor, "_has_custom_role", True)
    else:
        if getattr(actor, "_has_custom_role", False):
            try:
                node.name = raw_name
                node.name_color = player.color
            except Exception:
                pass
            setattr(actor, "_has_custom_role", False)


def realtime_screen_translation_tick():
    if not AUTO_TRANSLATE_ENABLED:
        return

    for node in list(ACTIVE_TEXT_NODES):
        try:
            try:
                alive = bool(node.exists())
            except Exception:
                alive = False
            if not alive:
                ACTIVE_TEXT_NODES.remove(node)
                continue
            cur_text = node.text
            if isinstance(cur_text, str) and LATIN_RE.search(cur_text):
                tr_text = translate_string(cur_text)
                if tr_text != cur_text:
                    node.text = tr_text
        except Exception:
            if node in ACTIVE_TEXT_NODES:
                ACTIVE_TEXT_NODES.remove(node)

    for item in list(ACTIVE_UI_TEXT_WIDGETS):
        w, orig_txt = item
        try:
            if not w or not w.exists():
                ACTIVE_UI_TEXT_WIDGETS.remove(item)
                continue
            cached_tr = TRANSLATION_CACHE.get(orig_txt) or TRANSLATION_CACHE.get(orig_txt.strip())
            if cached_tr and cached_tr != orig_txt:
                bui.textwidget(edit=w, text=cached_tr)
                ACTIVE_UI_TEXT_WIDGETS.remove(item)
        except Exception:
            if item in ACTIVE_UI_TEXT_WIDGETS:
                ACTIVE_UI_TEXT_WIDGETS.remove(item)

    for item in list(ACTIVE_UI_BUTTON_WIDGETS):
        w, orig_lbl = item
        try:
            if not w or not w.exists():
                ACTIVE_UI_BUTTON_WIDGETS.remove(item)
                continue
            cached_tr = TRANSLATION_CACHE.get(orig_lbl) or TRANSLATION_CACHE.get(orig_lbl.strip())
            if cached_tr and cached_tr != orig_lbl:
                bui.buttonwidget(edit=w, label=cached_tr)
                ACTIVE_UI_BUTTON_WIDGETS.remove(item)
        except Exception:
            if item in ACTIVE_UI_BUTTON_WIDGETS:
                ACTIVE_UI_BUTTON_WIDGETS.remove(item)

    for item in list(ACTIVE_UI_CHECKBOX_WIDGETS):
        w, orig_txt = item
        try:
            if not w or not w.exists():
                ACTIVE_UI_CHECKBOX_WIDGETS.remove(item)
                continue
            cached_tr = TRANSLATION_CACHE.get(orig_txt) or TRANSLATION_CACHE.get(orig_txt.strip())
            if cached_tr and cached_tr != orig_txt:
                bui.checkboxwidget(edit=w, text=cached_tr)
                ACTIVE_UI_CHECKBOX_WIDGETS.remove(item)
        except Exception:
            if item in ACTIVE_UI_CHECKBOX_WIDGETS:
                ACTIVE_UI_CHECKBOX_WIDGETS.remove(item)


def visual_update_tick():
    try:
        t = bs.apptime()
    except Exception:
        t = babase.apptime()
    rainbow_color = get_rainbow_color(t)

    try:
        activity = bs.get_foreground_host_activity()
    except Exception:
        activity = None
    enforce_bans(activity)

    if activity:
        try:
            players = list(activity.players)
        except Exception:
            players = []
        for player in players:
            try:
                update_single_player_visuals(player, rainbow_color)
            except Exception:
                pass

    realtime_screen_translation_tick()


def _am_not_found(q):
    notify("Игрок '" + str(q) + "' не найден в матче.", (1.0, 0.4, 0.4))


def find_players_by_query(query):
    q = query.lower().strip()
    try:
        activity = bs.get_foreground_host_activity()
    except Exception:
        activity = None
    if not activity or not q:
        return []

    all_p = list(activity.players)
    if q in ("all", "все", "всех", "*"):
        return all_p

    matched = []
    for p in all_p:
        p_name = p.getname(full=False).lower()
        try:
            p_id = (p.get_v1_account_id() or "").lower()
        except Exception:
            p_id = ""
        if q == p_id or q in p_name:
            matched.append(p)
    return matched


def find_target(query):
    q = query.lower().strip()
    try:
        roster = bs.get_game_roster()
    except Exception:
        roster = []

    for item in roster:
        cid = item.get("client_id")
        acc_id = item.get("account_id") or ""
        disp = item.get("display_string") or ""
        players = item.get("players") or []

        if q == acc_id.lower() or (disp and q in disp.lower()):
            key = acc_id if acc_id else disp
            return key, (disp or acc_id), cid

        for p in players:
            p_name = p.get("name") or ""
            if p_name and q in p_name.lower():
                key = acc_id if acc_id else p_name
                return key, p_name, cid

    try:
        activity = bs.get_foreground_host_activity()
    except Exception:
        activity = None
    if activity:
        for player in activity.players:
            p_name = player.getname(full=False)
            try:
                p_id = player.get_v1_account_id() or ""
            except Exception:
                p_id = ""
            if q == p_id.lower() or q in p_name.lower():
                return (p_id if p_id else p_name), p_name, None

    return query, query, None


def get_sender_info(sender_prefix):
    try:
        roster = bs.get_game_roster()
    except Exception:
        roster = []
    prefix_low = sender_prefix.lower().strip()

    for item in roster:
        cid = item.get("client_id")
        acc_id = item.get("account_id") or ""
        disp = item.get("display_string") or ""
        players = item.get("players") or []

        names = [disp.lower()] + [(p.get("name") or "").lower() for p in players]
        if prefix_low in names or any(prefix_low == n for n in names if n):
            role = ACTIVE_ROLES.get(acc_id)
            if not role:
                for p in players:
                    r = ACTIVE_ROLES.get(p.get("name") or "")
                    if r:
                        role = r
                        break
            if cid == -1:
                role = "owner"
            return role, cid, (acc_id or disp or sender_prefix)

    role = ACTIVE_ROLES.get(sender_prefix.strip())
    return role, None, sender_prefix


def get_role_level(role_name):
    if role_name in ROLE_CONFIG:
        return ROLE_CONFIG[role_name]["level"]
    return 0


def spawn_box_at(activity, pos, ptype):
    if PowerupBox is None or activity is None:
        return
    try:
        with activity.context:
            PowerupBox(position=(pos[0], pos[1] + 1.0, pos[2]), poweruptype=ptype).autoretain()
    except Exception:
        pass


ADMIN_COMMANDS = {
    "роль", "выдатьроль", "setrole", "role",
    "снятьроль", "удалитьроль", "delrole",
    "убить", "килл", "kill", "бог", "бессмертие", "god",
    "заморозить", "фриз", "freeze", "разморозить", "анфриз", "unfreeze",
    "пинок", "шлепок", "подбросить", "slap",
    "улет", "улёт", "космос", "fling",
    "взрыв", "подорвать", "бум", "boom",
    "слоумо", "замедление", "slow",
    "конец", "завершить", "пропустить", "end", "skip",
    "объявление", "сказать", "крик", "say",
    "очистить", "чат", "clear",
    "мут", "заткнуть", "mute", "размут", "unmute",
    "кик", "выгнать", "kick", "бан", "забанить", "ban",
    "сбросролей", "очиститьроли", "clearroles",
    "меню", "админменю", "adminmenu",
    "время", "таймер", "следующий", "next", "дальше",
    "перезапуск", "рестарт", "restart",
    "очистка", "убратьбомбы", "cleanup",
    "всебоги", "всефризы", "всехилы", "всеотп",
    "отчёт", "статус", "report",
    "активность", "онлайнстата",
    "ии", "комментатор", "боты", "bots",
    "банлист", "баны", "banlist",
    "разбан", "unban",
    "массроль", "massrole",
    "гроза", "storm",
    "сервер", "server",
}


# ===== [PM] РАСШИРЕННЫЕ АДМИН-ВОЗМОЖНОСТИ: бан-лист, таймер матча, гроза =====

PM_BANS_FILE = None
PM_BAN_CACHE = None
PM_END_TIMER = {"seq": 0, "remaining": None}
PM_STORM_STATE = {"seq": 0, "saved_tint": None}
PM_BAN_KICK_CD = {}


def _pm_bans_path():
    global PM_BANS_FILE
    if PM_BANS_FILE is None:
        PM_BANS_FILE = os.path.join(USER_DIR, "pm_bans.json")
    return PM_BANS_FILE


def _pm_bans_load():
    global PM_BAN_CACHE
    if PM_BAN_CACHE is not None:
        return PM_BAN_CACHE
    data = {}
    try:
        with open(_pm_bans_path(), "r", encoding="utf-8") as f:
            d = json.load(f)
            if isinstance(d, dict):
                data = d
    except Exception:
        pass
    PM_BAN_CACHE = data
    return PM_BAN_CACHE


def _pm_bans_save():
    try:
        with open(_pm_bans_path(), "w", encoding="utf-8") as f:
            json.dump(PM_BAN_CACHE, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


def _pm_ban_add(keys, name):
    data = _pm_bans_load()
    added = False
    for k in keys:
        if k and k not in data:
            data[k] = {"имя": name or str(k)}
            added = True
    if added:
        _pm_bans_save()


def _pm_ban_remove(query):
    data = _pm_bans_load()
    q = str(query).strip().lower()
    if not q:
        return []
    removed = []
    for k in list(data.keys()):
        ent = data[k]
        nm = ent.get("имя", "") if isinstance(ent, dict) else str(ent)
        if q == k.lower() or q in k.lower() or (nm and q in nm.lower()):
            removed.append(nm or k)
            del data[k]
    if removed:
        _pm_bans_save()
    return removed


def enforce_bans(activity=None):
    """Раз в секунду проверяет игроков: из сохранённого бан-листа выкидывает."""
    try:
        now = babase.time()
    except Exception:
        return
    if now - PM_BAN_KICK_CD.get("__last__", -999.0) < 1.0:
        return
    PM_BAN_KICK_CD["__last__"] = now
    bans = _pm_bans_load()
    if not bans:
        return
    try:
        roster = bs.get_game_roster()
    except Exception:
        return
    for item in roster:
        cid = item.get("client_id")
        if cid is None or cid == -1:
            continue
        acc_id = item.get("account_id") or ""
        names = [item.get("display_string") or ""]
        for p in item.get("players") or []:
            names.append(p.get("name") or "")
        banned_name = None
        for nm in names:
            if nm and nm in bans:
                banned_name = bans[nm].get("имя", nm) if isinstance(bans[nm], dict) else str(nm)
                break
        if not banned_name and acc_id and acc_id in bans:
            banned_name = bans[acc_id].get("имя", acc_id) if isinstance(bans[acc_id], dict) else str(acc_id)
        if not banned_name:
            continue
        key = acc_id or names[0] or str(cid)
        if now - PM_BAN_KICK_CD.get(key, -999.0) < 15.0:
            continue
        PM_BAN_KICK_CD[key] = now
        try:
            bs.disconnect_client(cid, ban_time=60)
            notify(f"{banned_name} в бан-листе — отключение от сервера.", (1.0, 0.3, 0.3))
        except Exception:
            pass


def _pm_force_end():
    """Принудительно завершает текущий матч — плейлист ставит следующую карту."""
    act = get_foreground()
    if act is None:
        notify("Нет активного матча.", (1.0, 0.5, 0.2))
        return False
    try:
        with act.context:
            act.end_game()
        return True
    except Exception:
        pass
    try:
        with act.context:
            _, alive = get_live_players()
            for p in alive:
                try:
                    p.actor.handlemessage(bs.DieMessage())
                except Exception:
                    pass
        return True
    except Exception:
        return False


def run_storm(duration=25.0):
    """Гроза: вспышки света и удары молний (взрывы) в случайных точках арены."""
    if PM_STORM_STATE["seq"]:
        try:
            act0 = get_foreground()
            if act0 is not None and PM_STORM_STATE["saved_tint"]:
                with act0.context:
                    act0.globalsnode.tint = PM_STORM_STATE["saved_tint"]
        except Exception:
            pass
        notify("Прошлая гроза прервана — начинается новая.", (1.0, 0.6, 0.2))
    seq = PM_STORM_STATE["seq"] + 1
    PM_STORM_STATE["seq"] = seq
    PM_STORM_STATE["saved_tint"] = None
    notify("ГРОЗА! Берегитесь ударов молний!", (0.6, 0.7, 1.0))
    ticks = max(1, int(duration))
    state = {"i": 0}

    def _tick():
        if PM_STORM_STATE["seq"] != seq:
            return
        act = get_foreground()
        if act is None:
            PM_STORM_STATE["seq"] = 0
            return
        i = state["i"]
        state["i"] = i + 1
        with act.context:
            try:
                g = act.globalsnode
                if PM_STORM_STATE["saved_tint"] is None:
                    PM_STORM_STATE["saved_tint"] = tuple(g.tint)
                if i % 2 == 0:
                    g.tint = (1.7, 1.7, 2.0)
                else:
                    g.tint = PM_STORM_STATE["saved_tint"]
            except Exception:
                pass
            if i % 3 == 2 and Bomb is not None:
                try:
                    x, z, y = _pm_safe_drop_pos(random.uniform(-6.0, 6.0), random.uniform(-4.0, 4.0))
                    Bomb(position=(x, y, z), bomb_type="tnt").autoretain().explode()
                    try:
                        bs.emitfx(position=(x, y, z), count=30, scale=1.5, emit_type="spark")
                    except Exception:
                        pass
                except Exception:
                    pass
        if i + 1 < ticks:
            babase.apptimer(1.0, _tick)
        else:
            PM_STORM_STATE["seq"] = 0
            try:
                g = act.globalsnode
                if PM_STORM_STATE["saved_tint"]:
                    g.tint = PM_STORM_STATE["saved_tint"]
            except Exception:
                pass
            notify("Гроза ушла за горизонт.", (0.4, 0.8, 1.0))

    _tick()


def execute_command(raw_cmd, sender_role, sender_id, sender_name=""):
    global AUTO_TRANSLATE_ENABLED
    parts = raw_cmd.strip().split(maxsplit=2)
    if not parts:
        return
    cmd = parts[0].lower().lstrip("/!?")
    arg1 = parts[1].strip() if len(parts) > 1 else ""
    arg2 = parts[2].strip() if len(parts) > 2 else ""
    full_arg = raw_cmd.strip()[len(parts[0]):].strip()

    lvl = get_role_level(sender_role)
    try:
        activity = bs.get_foreground_host_activity()
    except Exception:
        activity = None

    if cmd in ("перевод", "русификатор", "translate"):
        AUTO_TRANSLATE_ENABLED = not AUTO_TRANSLATE_ENABLED
        notify("Авто-перевод экрана: " + ("ВКЛ" if AUTO_TRANSLATE_ENABLED else "ВЫКЛ"))
        return

    if cmd in ("помощь", "команды", "справка", "help", "cmds"):
        notify("Разделы: !помощь1 (роли), !помощь2 (игроки), !помощь3 (бонусы), !помощь4 (админ), !помощь5 (игры), !помощь6 (стоп), !помощь7 (стата и голосования), !режимы (плейлист), !карты (зимние), !перевод | !правила")
        return

    if cmd in ("помощь1", "help1"):
        notify("Роли: !роль, !снятьроль, !роли, !тег, !сбростег, !мойид, !список")
        return

    if cmd in ("помощь2", "help2"):
        notify("Игроки: !убить, !лечить, !бог, !заморозить, !разморозить, !тп, !тпвсех, !гигант, !карлик, !обычный")
        return

    if cmd in ("помощь3", "help3"):
        notify("Бонусы: !щит, !перчатки, !лед, !липучки, !ударные, !тнт, !проклятие, !ящик, !дождь, !ядерка")
        return

    if cmd in ("помощь4", "help4"):
        notify("Админ ч.1: !меню, !кик, !бан, !мут, !размут, !пинок, !улет, !взрыв, !слоумо, !конец, !объявление, !очистить")
        notify("Админ ч.2: !время <сек>, !следующий, !перезапуск, !очистка, !всебоги, !всефризы, !всехилы, !всеотп, !гроза, !отчёт, !активность, !банлист, !разбан, !массроль <роль> <ники>, !ии,")
        return

    if cmd in ("помощь6", "help6"):
        notify("VIP+: !стопигра, !стопголос, !тп, !тпвсех, !гигант, !карлик, "
               "!обычный, !дождь, !ядерка")
        return

    if cmd in ("помощь7", "help7"):
        notify("Статистика и голосования: !стат <ник>, !топ, !я, "
               "!голоскик <ник>, !карту, !да / !нет")
        return

    if cmd in ("стат", "статистика", "stats"):
        _pm_cmd_stats(arg1 or arg2)
        return

    if cmd in ("топ", "top", "лидеры"):
        _pm_cmd_top()
        return

    if cmd in ("я", "me", "профиль"):
        _pm_cmd_me(sender_name, sender_role)
        return

    if cmd in ("голоскик", "votekick", "кикголос"):
        if not arg1:
            notify("Формат: !голоскик <ник>")
            return
        _pm_vote_start("kick", arg1)
        return

    if cmd in ("карту", "голоскарта", "nextmap"):
        _pm_vote_start("map", None)
        return

    if cmd in ("да", "yes"):
        _pm_vote_cast(sender_id or (sender_name or "").strip().lower(), True)
        return

    if cmd in ("нет", "no"):
        _pm_vote_cast(sender_id or (sender_name or "").strip().lower(), False)
        return

    if cmd in ("мойид", "айди", "ид", "myid", "id"):
        ru_role = ROLE_CONFIG[sender_role]["title"] if sender_role in ROLE_CONFIG else "Игрок"
        notify(f"Ваш ID/Ник: {sender_id} | Роль: {ru_role}")
        return

    if cmd in ("роли", "списокролей", "roles"):
        if not ACTIVE_ROLES:
            notify("Список ролей пуст.")
        else:
            items = []
            for k, v in list(ACTIVE_ROLES.items())[:8]:
                r_title = ROLE_CONFIG[v]["title"] if v in ROLE_CONFIG else v
                items.append(f"{k}: {r_title}")
            notify("Роли: " + ", ".join(items))
        return

    if cmd in ("список", "игроки", "онлайн", "list", "players"):
        if not activity:
            notify("Нет активного матча.")
            return
        names = [f"{i+1}.{p.getname(full=False)}" for i, p in enumerate(activity.players)]
        notify("Игроки на арене: " + (", ".join(names) if names else "никого"))
        return

    if cmd in ("лечить", "хил", "здоровье", "heal"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        targets = find_players_by_query(full_arg or sender_name)
        if not targets:
            _am_not_found(full_arg)
            return
        for p in targets:
            if p.actor and getattr(p.actor, "node", None):
                p.actor.hitpoints = p.actor.hitpoints_max
        notify(f"Здоровье восстановлено ({len(targets)})")
        return

    if cmd in ("щит", "броня", "shield"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        targets = find_players_by_query(arg1 or sender_name)
        if activity:
            with activity.context:
                for p in targets:
                    if p.actor:
                        try:
                            p.actor.equip_shields()
                        except Exception:
                            pass
        notify(f"Щит выдан ({len(targets)})")
        return

    if cmd in ("перчатки", "бокс", "gloves", "punch"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        targets = find_players_by_query(arg1 or sender_name)
        if activity:
            with activity.context:
                for p in targets:
                    if p.actor:
                        try:
                            p.actor.equip_boxing_gloves()
                        except Exception:
                            pass
        notify(f"Перчатки выданы ({len(targets)})")
        return

    if cmd in ("лед", "лёд", "липучки", "ударные", "тнт", "проклятие", "ice", "sticky", "impact", "tnt", "curse"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        map_types = {
            "ice": ("ice_bombs", "Ледяные бомбы"), "лед": ("ice_bombs", "Ледяные бомбы"), "лёд": ("ice_bombs", "Ледяные бомбы"),
            "sticky": ("sticky_bombs", "Липучки"), "липучки": ("sticky_bombs", "Липучки"),
            "impact": ("impact_bombs", "Ударные бомбы"), "ударные": ("impact_bombs", "Ударные бомбы"),
            "tnt": ("__bomb_tnt__", "ТНТ"), "тнт": ("__bomb_tnt__", "ТНТ"),
            "curse": ("curse", "Проклятие"), "проклятие": ("curse", "Проклятие"),
        }
        ptype, ru_name = map_types[cmd]
        targets = find_players_by_query(arg1 or sender_name)
        for p in targets:
            if p.actor and getattr(p.actor, "node", None):
                if ptype == "__bomb_tnt__":
                    # у PowerupBox нет типа "tnt" — вместо ящика спавним настоящую ТНТ-бомбу
                    if activity is not None and Bomb is not None:
                        try:
                            with activity.context:
                                Bomb(position=tuple(p.actor.node.position), bomb_type="tnt").autoretain()
                        except Exception:
                            pass
                else:
                    spawn_box_at(activity, p.actor.node.position, ptype)
        notify(f"Выдан бонус «{ru_name}» ({len(targets)})")
        return

    if cmd in ("ящик", "бонус", "сюрприз", "box"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        all_types = ["triple_bombs", "ice_bombs", "punch", "impact_bombs", "land_mines", "sticky_bombs", "shield", "health"]
        targets = find_players_by_query(arg1 or sender_name)
        for p in targets:
            if p.actor and getattr(p.actor, "node", None):
                spawn_box_at(activity, p.actor.node.position, random.choice(all_types))
        notify("Случайный ящик сброшен!")
        return

    if cmd in ("тег", "префикс", "титул", "tag"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        if not arg1:
            notify("Формат: !тег <Ваш_Текст>")
            return
        CUSTOM_TITLES[sender_id] = full_arg[:20]
        if sender_name:
            CUSTOM_TITLES[sender_name] = full_arg[:20]
        visual_update_tick()
        notify(f"Установлен тег над головой: {full_arg[:20]}")
        return

    if cmd in ("сбростег", "убратьтег", "cleartag"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        CUSTOM_TITLES.pop(sender_id, None)
        CUSTOM_TITLES.pop(sender_name, None)
        visual_update_tick()
        notify("Личный тег сброшен.")
        return

    # ===== МИНИ-ИГРЫ И ГОЛОСОВАНИЕ (доступно всем) =====
    if cmd in ("помощь5", "help5"):
        notify("Мини-игры (только в смертельном бою): !голос <игра> — голосование, "
               "!за — поддержать, !вето — против, !голос — статус, !игры — список, "
               "!кубик [N], !монетка. Стоп-команды: только VIP+ (!помощь6)")
        return

    if cmd in ("игры", "миниигры", "games"):
        notify("Игры: " + ", ".join(GAME_INFO.keys())
               + ". Запуск: !голос <игра>. Работают только в смертельном бою!")
        return

    if cmd in ("режимы", "плейлист", "modes"):
        lines_m = ["Новые режимы для плейлиста:"]
        for nm, desc in PLAYLIST_MODES_INFO:
            lines_m.append(f"{nm} — {desc}")
        lines_m.append("Добавляйте их в плейлист через настройки сервера.")
        for _t in lines_m:
            notify(_t)
        return

    if cmd in ("карты", "зима", "maps"):
        if arg1 in ('вкл', 'включить', 'on'):
            WINTER_STATE['enabled'] = True
            notify('Зимний слой включён — вступит в силу со следующей карты.',
                   (0.3, 0.9, 1.0))
            return
        if arg1 in ('выкл', 'выключить', 'off'):
            WINTER_STATE['enabled'] = False
            notify('Зимний слой выключен — вступит в силу со следующей карты.',
                   (0.3, 0.9, 1.0))
            return
        try:
            st = 'включён' if WINTER_STATE['enabled'] else 'выключен'
        except Exception:
            st = '?'
        notify(f'Зимний слой: {st}. Зимой выглядят стандартные карты плейлиста, '
               'выбирать их отдельно не нужно.', (0.3, 0.9, 1.0))
        try:
            notify('Зимние режимы: '
                   + ', '.join(n for n, d in WINTER_MODES_INFO) + '.',
                   (0.3, 0.9, 1.0))
        except Exception:
            pass
        return

    if cmd in ("кубик", "куб", "dice"):
        _ensure_watchdog()
        sides = 6
        if arg1:
            try:
                sides = max(2, min(100, int(arg1)))
            except ValueError:
                pass
        notify(f"Кубик d{sides}: выпало {random.randint(1, sides)}!")
        return

    if cmd in ("монетка", "монета", "coin", "орел"):
        _ensure_watchdog()
        if DEATHMATCH_ONLY and not is_deathmatch():
            notify("Монетка доступна только в смертельном бою (Deathmatch).", (1.0, 0.5, 0.2))
            return
        notify("Монетка: " + random.choice(["ОРЁЛ!", "РЕШКА!"]))
        return

    if cmd in ("голос", "голосование", "vote"):
        if not arg1:
            if MINI_VOTE["phase"] in ("voting", "countdown"):
                gname = GAME_INFO.get(MINI_VOTE["game"], "")
                if MINI_VOTE["phase"] == "countdown":
                    notify(f"Отсчёт идёт: «{gname}» стартует прямо сейчас!")
                else:
                    notify(f"Голосование: «{gname}». За: {len(MINI_VOTE['votes'])}, "
                           f"против: {len(MINI_VOTE['against'])}, нужно {MINI_VOTE['needed']} из "
                           f"{MINI_VOTE['total']}. Голосуйте: !за или !вето")
            else:
                notify("Формат: !голос <игра>. Игры: " + ", ".join(GAME_INFO.keys()))
            return
        v_key = GAME_ALIASES.get(arg1.lower())
        if not v_key:
            notify("Такой игры нет. Игры: " + ", ".join(GAME_INFO.keys()), (1.0, 0.5, 0.2))
            return
        start_vote(v_key, sender_name or "Игрок")
        return

    if cmd in ("за", "yes", "поддержать"):
        cast_vote(sender_id or (sender_name or "").strip().lower())
        return

    if cmd in ("вето", "против", "no", "against", "нет"):
        cast_against(sender_id or (sender_name or "").strip().lower())
        return

    if cmd in ("стопголос", "отменаголос", "cancelvote"):
        if lvl < 1:
            notify("Стоп-команды доступны только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        if MINI_VOTE["phase"] in ("voting", "countdown"):
            stop_vote("Голосование отменено.")
        else:
            notify("Активного голосования нет.")
        return

    if cmd in ("стопигра", "стопигры", "stopgames"):
        if lvl < 1:
            notify("Стоп-команды доступны только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        if MINI_ACTIVE["name"]:
            stop_games()
        else:
            notify("Сейчас ничего не запущено.")
        return

    # ===== VIP-команды =====
    if cmd in ("гигант", "большой", "big"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        targets = find_players_by_query(arg1 or sender_name)
        for p in targets:
            if p.actor and getattr(p.actor, "node", None):
                try:
                    p.actor.node.hockey = False
                    p.actor.node.head_model_scale = 2.0
                    p.actor.node.torso_model_scale = 2.0
                except Exception:
                    pass
        notify("Размер увеличен!")
        return

    if cmd in ("карлик", "маленький", "small"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        targets = find_players_by_query(arg1 or sender_name)
        for p in targets:
            if p.actor and getattr(p.actor, "node", None):
                try:
                    p.actor.node.head_model_scale = 0.5
                    p.actor.node.torso_model_scale = 0.5
                except Exception:
                    pass
        notify("Размер уменьшен!")
        return

    if cmd in ("обычный", "норма", "normal"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        targets = find_players_by_query(arg1 or sender_name)
        for p in targets:
            if p.actor and getattr(p.actor, "node", None):
                try:
                    p.actor.node.head_model_scale = 1.0
                    p.actor.node.torso_model_scale = 1.0
                except Exception:
                    pass
        notify("Обычный размер возвращен.")
        return

    if cmd in ("тп", "телепорт", "tp"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        if not arg1:
            notify("Формат: !тп <ник_к_кому>")
            return
        me_list = find_players_by_query(sender_name)
        to_list = find_players_by_query(full_arg)
        if activity and me_list and to_list and me_list[0].actor and to_list[0].actor:
            with activity.context:
                pos = to_list[0].actor.node.position
                me_list[0].actor.handlemessage(bs.StandMessage(position=(pos[0], pos[1] + 0.5, pos[2])))
            notify(f"Телепорт к игроку {to_list[0].getname(full=False)}")
        return

    if cmd in ("тпвсех", "всехкоме", "tpall"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        me_list = find_players_by_query(sender_name)
        if me_list and me_list[0].actor and activity:
            with activity.context:
                pos = me_list[0].actor.node.position
                for p in activity.players:
                    if p != me_list[0] and p.actor:
                        p.actor.handlemessage(bs.StandMessage(
                            position=(pos[0] + random.uniform(-1, 1), pos[1] + 0.5, pos[2] + random.uniform(-1, 1))
                        ))
            notify("Все игроки телепортированы к вам!")
        return

    if cmd in ("дождь", "бомбы", "rain"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        if not activity or Bomb is None:
            notify("Нет активного матча.")
            return
        btype = BOMB_ALIASES.get(arg1.lower(), "normal")
        with activity.context:
            for _ in range(15):
                rx = random.uniform(-6.0, 6.0)
                rz = random.uniform(-4.0, 4.0)
                px, pz, py = _pm_safe_drop_pos(rx, rz)
                Bomb(position=(px, py, pz), velocity=(0, -3, 0), bomb_type=btype).autoretain()
        notify("Бомбовый дождь запущен!")
        return

    if cmd in ("ядерка", "бомбардировка", "nuke"):
        if lvl < 1:
            notify("Доступно только с ролью VIP или выше.", (1.0, 0.3, 0.3))
            return
        if not activity or Bomb is None:
            notify("Нет активного матча.")
            return
        with activity.context:
            for x in (-4, 0, 4):
                for z in (-3, 0, 3):
                    b = Bomb(position=(x, 3.0, z), bomb_type="tnt").autoretain()
                    b.explode()
        notify("ЯДЕРНЫЙ УДАР ПО АРЕНЕ!", (1.0, 0.2, 0.2))
        return


    if cmd not in ADMIN_COMMANDS:
        notify(f"Неизвестная команда: {parts[0].strip()}. Справка: !помощь")
        return
    if lvl < 2:
        notify("Ошибка: нужны права Админа или Владельца.", (1.0, 0.3, 0.3))
        return

    if cmd in ("меню", "админменю", "adminmenu"):
        _am_open()
        return

    if cmd in ("роль", "выдатьроль", "setrole", "role"):
        role_parts = full_arg.split(None, 1)
        if len(role_parts) < 2:
            notify("Формат: !роль <владелец|админ|вип|снять> <ник>", (1.0, 0.8, 0.2))
            return
        role_arg = ROLE_ALIASES.get(role_parts[0].lower())
        if not role_arg:
            notify("Доступные роли: владелец, админ, вип, снять", (1.0, 0.8, 0.2))
            return
        if role_arg == "owner" and lvl < 3:
            notify("Только Владелец может назначать Владельца.", (1.0, 0.3, 0.3))
            return

        query = role_parts[1]
        targets = find_players_by_query(query)
        if not targets:
            # игрока нет на арене — сохраняем по имени/ID как раньше, но честно предупреждаем
            t_key, t_name, _t = find_target(query)
            if role_arg == "none":
                ACTIVE_ROLES.pop(t_key, None)
                ACTIVE_ROLES.pop(t_name, None)
            else:
                ACTIVE_ROLES[t_key] = role_arg
                if t_name and t_name != t_key:
                    ACTIVE_ROLES[t_name] = role_arg
            save_roles(ACTIVE_ROLES)
            visual_update_tick()
            if role_arg == "none":
                notify(f"Роль снята: {t_name}")
            else:
                notify(f"Роль сохранена: {t_name} (сейчас нет на арене — применится, когда зайдёт)")
            return
        # игрок найден на арене: сохраняем роль под всеми его реальными ключами
        # (ID аккаунта и имена), чтобы применение роли гарантированно их совпало
        for p in targets:
            for k in get_player_keys(p):
                if not k:
                    continue
                if role_arg == "none":
                    ACTIVE_ROLES.pop(k, None)
                else:
                    ACTIVE_ROLES[k] = role_arg
        save_roles(ACTIVE_ROLES)
        visual_update_tick()
        t_names = ", ".join(safe_player_name(p) for p in targets)
        if role_arg == "none":
            notify(f"Роль снята с игрока {t_names}")
        else:
            notify(f"Игроку {t_names} выдана роль {ROLE_CONFIG[role_arg]['title']}")
        return

    if cmd in ("снятьроль", "удалитьроль", "delrole"):
        if not arg1:
            notify("Формат: !снятьроль <ник>", (1.0, 0.8, 0.2))
            return
        targets = find_players_by_query(full_arg)
        if targets:
            removed = []
            for p in targets:
                for k in get_player_keys(p):
                    if k and k in ACTIVE_ROLES:
                        ACTIVE_ROLES.pop(k, None)
                removed.append(safe_player_name(p))
            save_roles(ACTIVE_ROLES)
            visual_update_tick()
            notify(f"Роль удалена: {', '.join(removed)}")
        else:
            t_key, t_name, _t = find_target(full_arg)
            ACTIVE_ROLES.pop(t_key, None)
            ACTIVE_ROLES.pop(t_name, None)
            save_roles(ACTIVE_ROLES)
            visual_update_tick()
            notify(f"Роль удалена: {t_name} (игрока нет на арене)")
        return

    if cmd in ("убить", "килл", "kill"):
        if not arg1:
            notify("Формат: !убить <ник или всех>")
            return
        targets = find_players_by_query(full_arg)
        if not targets:
            _am_not_found(full_arg)
            return
        if activity:
            with activity.context:
                for p in targets:
                    if p.actor:
                        p.actor.handlemessage(bs.DieMessage())
        notify(f"Убито игроков: {len(targets)}")
        return

    if cmd in ("бог", "бессмертие", "god"):
        targets = find_players_by_query(full_arg or sender_name)
        if not targets:
            _am_not_found(full_arg)
            return
        for p in targets:
            keys = get_player_keys(p)
            if any(k in GOD_PLAYERS for k in keys):
                for k in keys:
                    GOD_PLAYERS.discard(k)
                notify(f"Режим Бога ВЫКЛ: {p.getname(full=False)}")
            else:
                for k in keys:
                    GOD_PLAYERS.add(k)
                notify(f"Режим Бога ВКЛ: {p.getname(full=False)}")
        return

    if cmd in ("заморозить", "фриз", "freeze"):
        if not arg1:
            notify("Формат: !заморозить <ник или всех>")
            return
        targets = find_players_by_query(full_arg)
        if not targets:
            _am_not_found(full_arg)
            return
        if activity:
            with activity.context:
                for p in targets:
                    for k in get_player_keys(p):
                        FROZEN_PLAYERS.add(k)
                    if p.actor:
                        p.actor.handlemessage(bs.FreezeMessage())
        notify(f"Заморожено игроков: {len(targets)}")
        return

    if cmd in ("разморозить", "анфриз", "unfreeze"):
        targets = find_players_by_query(full_arg or "всех")
        for p in targets:
            for k in get_player_keys(p):
                FROZEN_PLAYERS.discard(k)
            if p.actor and getattr(p.actor, "node", None):
                try:
                    p.actor.node.hold_position_pressed = False
                except Exception:
                    pass
        notify(f"Разморожено игроков: {len(targets)}")
        return

    if cmd in ("пинок", "шлепок", "подбросить", "slap"):
        if not arg1:
            notify("Формат: !пинок <ник или всех>")
            return
        targets = find_players_by_query(full_arg)
        for p in targets:
            if p.actor and getattr(p.actor, "node", None):
                pos = p.actor.node.position
                p.actor.node.handlemessage("impulse", pos[0], pos[1], pos[2],
                                            0, 12, 0, 120, 120, 0, 0, 0, 1, 0)
        notify(f"Подброшено вверх: {len(targets)}")
        return

    if cmd in ("улет", "улёт", "космос", "fling"):
        if not arg1:
            notify("Формат: !улет <ник или всех>")
            return
        targets = find_players_by_query(full_arg)
        for p in targets:
            if p.actor and getattr(p.actor, "node", None):
                rx = random.uniform(-25, 25)
                rz = random.uniform(-25, 25)
                pos = p.actor.node.position
                p.actor.node.handlemessage("impulse", pos[0], pos[1], pos[2],
                                            rx, 30, rz, 300, 300, 0, 0, rx, 30, rz)
        notify(f"Запущено в полёт: {len(targets)}")
        return

    if cmd in ("взрыв", "подорвать", "бум", "boom"):
        if not arg1:
            notify("Формат: !взрыв <ник или всех>")
            return
        targets = find_players_by_query(full_arg)
        if activity and Bomb is not None:
            with activity.context:
                for p in targets:
                    if p.actor and getattr(p.actor, "node", None):
                        pos = p.actor.node.position
                        b = Bomb(position=pos, bomb_type="tnt").autoretain()
                        b.explode()
        notify(f"Взорвано игроков: {len(targets)}")
        return

    if cmd in ("слоумо", "замедление", "slow"):
        if not activity:
            return
        try:
            gnode = activity.globalsnode
            gnode.slow_motion = not gnode.slow_motion
            notify("Замедление времени: " + ("ВКЛ" if gnode.slow_motion else "ВЫКЛ"))
        except Exception:
            pass
        return

    if cmd in ("конец", "завершить", "пропустить", "end", "skip"):
        if activity:
            try:
                with activity.context:
                    activity.end_game()
                notify("Раунд принудительно завершен.")
            except Exception:
                pass
        return

    if cmd in ("объявление", "сказать", "крик", "say"):
        if not full_arg:
            notify("Формат: !объявление <текст>")
            return
        notify(f"[ОБЪЯВЛЕНИЕ]: {full_arg}", (1.0, 0.9, 0.1))
        return

    if cmd in ("очистить", "чат", "clear"):
        for _ in range(12):
            try:
                bs.chatmessage(" ")
            except Exception:
                pass
        notify("Чат очищен.")
        return

    if cmd in ("мут", "заткнуть", "mute"):
        if not arg1:
            notify("Формат: !мут <ник>")
            return
        _, t_name, _ = find_target(full_arg)
        MUTED_PLAYERS.add(t_name.lower())
        notify(f"Игрок {t_name} заглушен.")
        return

    if cmd in ("размут", "unmute"):
        if not arg1:
            notify("Формат: !размут <ник>")
            return
        _, t_name, _ = find_target(full_arg)
        MUTED_PLAYERS.discard(t_name.lower())
        notify(f"С игрока {t_name} снят мут.")
        return

    if cmd in ("кик", "выгнать", "kick"):
        if not arg1:
            notify("Формат: !кик <ник>")
            return
        _, t_name, cid = find_target(full_arg)
        if cid is not None and cid != -1:
            bs.disconnect_client(cid, ban_time=10)
            notify(f"Игрок {t_name} кикнут с сервера.")
        else:
            notify(f"Не удалось кикнуть {t_name}.")
        return

    if cmd in ("бан", "забанить", "ban"):
        if not arg1:
            notify("Формат: !бан <ник>")
            return
        t_key, t_name, cid = find_target(full_arg)
        if cid is not None and cid != -1:
            bs.disconnect_client(cid, ban_time=3600)
            try:
                _pm_ban_add([t_key, t_name], t_name)
            except Exception:
                pass
            notify(f"Игрок {t_name} забанен (1 час, сохраняется после перезапуска).")
        else:
            notify(f"Не удалось забанить {t_name}.")
        return

    if cmd in ("время", "таймер"):
        if not arg1:
            notify("Формат: !время <секунды> — матч завершится через это время. Отмена: !время отмена", (1.0, 0.8, 0.2))
            return
        if arg1.lower() in ("отмена", "cancel", "стоп", "нет"):
            PM_END_TIMER["seq"] += 1
            PM_END_TIMER["remaining"] = None
            notify("Таймер конца матча отменён.")
            return
        try:
            secs = int(arg1)
        except Exception:
            notify("Формат: !время <секунды>")
            return
        secs = max(5, min(secs, 3600))
        PM_END_TIMER["seq"] += 1
        my_seq = PM_END_TIMER["seq"]
        PM_END_TIMER["remaining"] = float(secs)
        notify(f"Матч завершится через {secs} сек. Отмена: !время отмена", (1.0, 0.8, 0.2))

        def _end_countdown(remaining, s=my_seq):
            if PM_END_TIMER["seq"] != s:
                return
            PM_END_TIMER["remaining"] = remaining
            if remaining <= 0:
                PM_END_TIMER["remaining"] = None
                notify("ВРЕМЯ ИСТЕКЛО — матч завершается!", (1.0, 0.3, 0.3))
                _pm_force_end()
                return
            if abs(remaining - round(remaining)) < 0.01 and int(remaining) in (30, 15, 10, 5, 3, 2, 1):
                notify(f"До конца матча: {int(remaining)} сек.", (1.0, 0.6, 0.1))
            babase.apptimer(1.0, lambda: _end_countdown(remaining - 1.0))
        babase.apptimer(1.0, lambda: _end_countdown(float(secs) - 1.0))
        return

    if cmd in ("следующий", "next", "дальше"):
        if _pm_force_end():
            notify("Матч завершён — плейлист ставит следующую карту.", (0.4, 0.9, 0.5))
        return

    if cmd in ("перезапуск", "рестарт", "restart"):
        try:
            sess = bs.get_session()
            sess.restart()
            notify("Матч перезапускается...", (0.4, 0.9, 0.5))
        except Exception:
            if _pm_force_end():
                notify("Матч завершён — начнётся следующая карта плейлиста.")
            else:
                notify("Не удалось перезапустить матч.")
        return

    if cmd in ("очистка", "убратьбомбы", "cleanup"):
        if not activity:
            notify("Нет активного матча.")
            return
        removed = 0
        try:
            with activity.context:
                for node in bs.getnodes():
                    try:
                        if not node.exists():
                            continue
                        if node.getnodetype() == "bomb":
                            node.delete()
                            removed += 1
                    except Exception:
                        continue
        except Exception:
            notify("Очистка недоступна на этой сборке.")
            return
        notify(f"С карты убрано бомб и мин: {removed}.", (0.4, 0.9, 0.5))
        return

    if cmd in ("всебоги", "всефризы", "всехилы", "всеотп"):
        _, alive = get_live_players()
        if not alive:
            notify("Нет живых игроков.")
            return
        cnt = 0
        if activity:
            with activity.context:
                for p in alive:
                    try:
                        actor = p.actor
                        if cmd == "всехилы":
                            actor.hitpoints = actor.hitpoints_max
                        elif cmd == "всебоги":
                            GOD_PLAYERS.update(get_player_keys(p))
                            actor.hitpoints = actor.hitpoints_max
                            if getattr(actor, "shield", None) is None:
                                actor.equip_shields()
                            else:
                                actor.shield_hitpoints = actor.shield_hitpoints_max
                        elif cmd == "всефризы":
                            FROZEN_PLAYERS.update(get_player_keys(p))
                            actor.handlemessage(bs.FreezeMessage())
                        else:
                            keys = get_player_keys(p)
                            GOD_PLAYERS.difference_update(keys)
                            FROZEN_PLAYERS.difference_update(keys)
                            actor.handlemessage(bs.UnfreezeMessage())
                        cnt += 1
                    except Exception:
                        continue
        msg = {
            "всехилы": "Все игроки вылечены.",
            "всебоги": "Все игроки теперь боги (снять: !всеотп).",
            "всефризы": "Все игроки заморожены (снять: !всеотп).",
            "всеотп": "Все разморожены и снова смертны.",
        }[cmd]
        notify(f"{msg} ({cnt}).", (0.4, 0.9, 0.5))
        return

    if cmd in ("гроза", "storm"):
        if not activity:
            notify("Нет активного матча.")
            return
        try:
            dur = int(arg1) if arg1 else 25
        except Exception:
            dur = 25
        run_storm(max(5, min(dur, 120)))
        return

    if cmd in ("ии", "ai", "комментатор"):
        if arg1:
            _pm_ai_command(arg1, arg2, lvl)
            return
        if lvl < 2:
            notify("Доступно только с ролью админа или выше.", (1.0, 0.3, 0.3))
            return
        _pm_ai_toggle()
        return

    if cmd in ("боты", "bots"):
        if lvl < 2:
            notify("Доступно только с ролью админа или выше.", (1.0, 0.3, 0.3))
            return
        _pm_bots_command(arg1)
        return
    if cmd in ("сервер", "server", "автосервер"):
        if lvl < 2:
            notify("Доступно только с ролью админа или выше.", (1.0, 0.3, 0.3))
            return
        _pm_server_command(arg1, arg2)
        return

    try:
        if _pm_ai_command(cmd, arg1, lvl):
            return
    except Exception:
        print("[plugin] ОШИБКА ИИ-КОМАНДЫ:")
        print(traceback.format_exc())
        notify("ИИ: ошибка команды — подробности в консоли.", (1.0, 0.5, 0.2))

    if cmd in ("отчёт", "статус", "report"):
        if not activity:
            notify("Нет активного матча.")
            return
        try:
            players = list(activity.players)
        except Exception:
            players = []
        total_n = len(players)
        alive = []
        for p in players:
            try:
                hp = p.actor.hitpoints
                if hp is not None and hp > 0:
                    alive.append(safe_player_name(p))
            except Exception:
                continue
        try:
            map_name = bs.get_map_name()
        except Exception:
            try:
                map_name = getattr(getattr(activity, "map", None), "name", "?")
            except Exception:
                map_name = "?"
        mini = GAME_INFO.get(MINI_ACTIVE["name"], MINI_ACTIVE["name"]) if MINI_ACTIVE["name"] else "нет"
        rem = PM_END_TIMER["remaining"]
        tpart = f"; таймер: {int(rem + 0.5)} сек" if rem is not None else ""
        alive_part = ", ".join(alive[:6]) if alive else "нет живых"
        if len(alive) > 6:
            alive_part += f" и ещё {len(alive) - 6}"
        notify(f"Карта: {map_name}; игроков: {total_n}; живых: {len(alive)}.", (0.4, 0.9, 0.5))
        notify(f"Живые: {alive_part}; мини-игра: {mini}{tpart}.")
        return

    if cmd in ("активность", "онлайнстата"):
        stats = _pm_stats_load()
        try:
            roster = bs.get_game_roster()
        except Exception:
            roster = []
        names = []
        for item in roster:
            for p in item.get("players") or []:
                nm = p.get("name")
                if nm and nm not in names:
                    names.append(nm)
        if not names:
            notify("Сейчас на сервере никого нет.")
            return
        parts = []
        for nm in names[:6]:
            ent = stats.get(nm) or {}
            parts.append(f"{nm}: {ent.get('k', 0)}/{ent.get('d', 0)}")
        notify("Онлайн (фраги/смерти): " + "; ".join(parts))
        return

    if cmd in ("банлист", "баны", "banlist"):
        bans = _pm_bans_load()
        if not bans:
            notify("Бан-лист пуст.")
            return
        items = []
        for k, v in list(bans.items())[:8]:
            items.append(v.get("имя", k) if isinstance(v, dict) else str(k))
        notify(f"Бан-лист ({len(bans)}): {', '.join(items)}")
        return

    if cmd in ("разбан", "unban"):
        if not arg1:
            notify("Формат: !разбан <ник>")
            return
        removed = _pm_ban_remove(full_arg)
        if removed:
            notify("Разбанены: " + ", ".join(removed) +
                   ". (Если кикнули недавно, движок может держать бан ещё немного — он спадёт сам.)", (0.4, 0.9, 0.5))
        else:
            notify("В бан-листе никого похожего не найдено.")
        return

    if cmd in ("массроль", "massrole"):
        rp = full_arg.split()
        if len(rp) < 2:
            notify("Формат: !массроль <владелец|админ|вип|снять> <ник1> <ник2> ...", (1.0, 0.8, 0.2))
            return
        role_arg = ROLE_ALIASES.get(rp[0].lower())
        if not role_arg:
            notify("Доступные роли: владелец, админ, вип, снять", (1.0, 0.8, 0.2))
            return
        if role_arg == "owner" and lvl < 3:
            notify("Только Владелец может назначать Владельца.", (1.0, 0.3, 0.3))
            return
        done = []
        for nm in rp[1:]:
            tgts = find_players_by_query(nm)
            if tgts:
                for p in tgts:
                    for k in get_player_keys(p):
                        if not k:
                            continue
                        if role_arg == "none":
                            ACTIVE_ROLES.pop(k, None)
                        else:
                            ACTIVE_ROLES[k] = role_arg
                done.append(", ".join(safe_player_name(p) for p in tgts))
            else:
                t_key, t_name, _t = find_target(nm)
                if role_arg == "none":
                    ACTIVE_ROLES.pop(t_key, None)
                    ACTIVE_ROLES.pop(t_name, None)
                else:
                    ACTIVE_ROLES[t_key] = role_arg
                    if t_name and t_name != t_key:
                        ACTIVE_ROLES[t_name] = role_arg
                done.append(t_name)
        save_roles(ACTIVE_ROLES)
        visual_update_tick()
        if role_arg == "none":
            notify("Роль снята: " + ", ".join(done))
        else:
            notify(f"Роль {ROLE_CONFIG[role_arg]['title']} выдана: " + ", ".join(done), (0.4, 0.9, 0.5))
        return

    if cmd in ("сбросролей", "очиститьроли", "clearroles"):
        if lvl < 3:
            notify("Только Владелец может очистить все роли.", (1.0, 0.3, 0.3))
            return
        ACTIVE_ROLES.clear()
        save_roles(ACTIVE_ROLES)
        visual_update_tick()
        notify("Все выданные роли полностью очищены!")
        return

    if cmd in ("правила", "rules"):
        if arg1 and lvl >= 2:
            new_rules = [p.strip() for p in full_arg.split(";") if p.strip()]
            if new_rules:
                RULES_TEXT[:] = new_rules
                _pm_rules_save()
                notify("Правила обновлены: " + str(len(new_rules)) + " п.", (0.4, 0.9, 0.5))
                return
        notify("Правила сервера:", (1.0, 0.8, 0.2))
        for _r in RULES_TEXT:
            notify(_r)
        return

    if cmd in ("мод", "плагин", "plugin", "mods"):
        if arg1 and lvl >= 2:
            # админ задаёт/меняет ссылку: !мод github.com/... или снимает: !мод сброс
            val = full_arg.strip()
            if val.lower() in ("сброс", "сбросить", "off", "нет"):
                PM_MOD_URL = ""
                _pm_mod_save()
                notify("Ссылка на мод удалена из приветствия.", (1.0, 0.5, 0.3))
            elif " " in val:
                notify("Формат: !мод <ссылка без пробелов> (или: !мод сброс)")
            else:
                globals()["PM_MOD_URL"] = val
                _pm_mod_save()
                notify("Ссылка на мод сохранена: " + val +
                       ". Теперь она видна новичкам: !мод", (0.4, 0.9, 0.5))
            return
        if PM_MOD_URL:
            notify("Установи плагин пати: 1) Plugin Manager из игры, "
                   "2) Custom Sources -> добавить: " + PM_MOD_URL +
                   " | 3) Install. Плагин пати: !мод", (0.4, 0.9, 1.0))
        else:
            notify("Ссылка на мод не задана. Админ может задать: "
                   "!мод <ссылка>", (1.0, 0.8, 0.2))
        return

    if cmd in ("пати", "party", "инфо"):
        party = _pm_party_name()
        cur, mx = _pm_party_size()
        if party:
            line = "Пати: «" + party + "»"
        else:
            line = "Пати: название не задано"
        if cur is not None:
            line += " | Игроков: " + str(cur)
            if mx:
                line += "/" + str(mx)
        notify(line, (0.4, 0.9, 1.0))
        return

    # неизвестные команды больше не молчат
    notify("Неизвестная команда: !" + cmd + ". Напиши !помощь — покажу список.",
           (1.0, 0.5, 0.4))


# ================== ОТКРЫТЫЙ СЕРВЕР: приветствие, правила, анти-флуд ==================
WELCOME_ENABLED = True
WELCOME_TEXT = ("Добро пожаловать в пати, {name}! "
                "Команды: !помощь | Правила: !правила")


def _pm_party_name():
    """Название пати из настроек игры (у хоста). Пустая строка, если не удалось."""
    try:
        nm = bs.get_public_party_name()
        if isinstance(nm, str):
            nm = nm.strip()
            return nm
    except Exception:
        pass
    return ""


def _pm_party_size():
    """(сколько игроков в пати, максимум) или (None, None)."""
    cur = mx = None
    try:
        cur = bs.get_public_party_size()
    except Exception:
        cur = None
    try:
        mx = bs.get_public_party_max_size()
    except Exception:
        mx = None
    return cur, mx


def _pm_welcome_text(name):
    party = _pm_party_name()
    base = WELCOME_TEXT.format(name=name)
    hint = _pm_mod_hint()
    if party:
        text = f"Добро пожаловать в пати «{party}», {name}! Команды: !помощь | Правила: !правила"
    else:
        text = base
    if hint:
        text += " | " + hint
    return text
RULES_TEXT = [
    "1. Не материмся и не оскорбляем других игроков.",
    "2. Не спамим сообщениями и командами.",
    "3. Читы и чит-клиенты — сразу бан.",
    "4. Слушаемся админов. Всем приятной игры!",
]
PM_RULES_FILE = os.path.join(USER_DIR, "pm_rules.json")
FLOOD_MAX_MSGS = 6      # сообщений подряд
FLOOD_WINDOW = 10.0     # за столько секунд
FLOOD_MUTE_SEC = 60     # авто-мут за флуд
PM_FLOOD_STATE = {}
PM_WELCOME_STATE = {"seen": set()}

# ссылка на установку мода (можно задать из игры: !мод <ссылка>)
PM_MOD_URL = ""  # например: github.com/имя/репозиторий
PM_MOD_FILE = os.path.join(USER_DIR, "pm_mod.json")


def _pm_mod_load():
    global PM_MOD_URL
    try:
        with open(PM_MOD_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                PM_MOD_URL = str(data.get("url") or "")
    except Exception:
        pass


def _pm_mod_save():
    try:
        with open(PM_MOD_FILE, "w", encoding="utf-8") as f:
            json.dump({"url": PM_MOD_URL}, f, ensure_ascii=False)
    except Exception:
        pass


def _pm_mod_hint():
    """Подсказка по установке мода (или пустая строка)."""
    url = (PM_MOD_URL or "").strip()
    if url:
        return ("Плагин пати: установи Plugin Manager, добавь источник " + url
                + " (как: !мод)")
    return "Плагины пати: набери !мод и попроси админа дать ссылку"


def _pm_rules_load():
    try:
        with open(PM_RULES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list) and data:
                RULES_TEXT[:] = [str(x) for x in data]
    except Exception:
        pass


def _pm_rules_save():
    try:
        with open(PM_RULES_FILE, "w", encoding="utf-8") as f:
            json.dump(RULES_TEXT, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


def _pm_roster_names():
    try:
        roster = bs.get_game_roster()
    except Exception:
        return set()
    out = set()
    for item in roster:
        ds = (item.get("display_string") or "").strip().lower()
        if ds:
            out.add(ds)
        for p in item.get("players") or []:
            nm = (p.get("name") or "").strip().lower()
            if nm:
                out.add(nm)
    return out


def _pm_flood_check(sender_part):
    """Мягкий анти-флуд: много сообщений подряд — авто-мут на минуту."""
    try:
        nm = sender_part.strip().lower()
        if not nm or nm not in _pm_roster_names():
            return  # это не игрок (свои тексты плагина не считаем)
        now = babase.time()
        lst = PM_FLOOD_STATE.setdefault(nm, [])
        lst[:] = [t for t in lst if now - t < FLOOD_WINDOW]
        lst.append(now)
        if len(lst) <= FLOOD_MAX_MSGS:
            return
        PM_FLOOD_STATE[nm] = []
        if nm in MUTED_PLAYERS:
            return
        MUTED_PLAYERS.add(nm)

        def _unmute(n=nm):
            MUTED_PLAYERS.discard(n)
        babase.apptimer(FLOOD_MUTE_SEC, _unmute)
        notify("Анти-флуд: " + sender_part.strip() + " замучен на "
               + str(FLOOD_MUTE_SEC) + " сек.", (1.0, 0.5, 0.2))
    except Exception:
        pass


def _os_welcome_tick():
    """Раз в 2 секунды сверяет состав пати и приветствует новичков."""
    try:
        roster = bs.get_game_roster()
    except Exception:
        roster = []
    cur = set()
    for item in roster:
        cid = item.get("client_id")
        if cid is None or cid == -1:
            continue  # хост-сервер сам себя не приветствует
        acc_id = item.get("account_id") or ""
        names = [item.get("display_string") or ""]
        for p in item.get("players") or []:
            nm = p.get("name") or ""
            if nm:
                names.append(nm)
        key = acc_id or (names[0] if names and names[0] else str(cid))
        if not key:
            continue
        cur.add(key)
        if key in PM_WELCOME_STATE["seen"]:
            continue
        PM_WELCOME_STATE["seen"].add(key)
        show = ""
        for n in reversed(names):
            if n:
                show = n
                break
        if WELCOME_ENABLED and show:
            notify(_pm_welcome_text(show), (0.4, 0.9, 1.0))
    PM_WELCOME_STATE["seen"] &= cur  # ушедших забываем: при новом входе поздороваемся снова


_pm_rules_load()
_pm_mod_load()

def process_raw_chat_line(line):
    clean = line.strip()
    if ": " in clean:
        sender_part, msg_part = clean.split(": ", 1)
        if sender_part.strip().lower() in MUTED_PLAYERS:
            try:
                bs.chatmessage(f"[Мут] Сообщение от {sender_part} скрыто.")
            except Exception:
                pass
            return
        _pm_flood_check(sender_part)

    if AI_SYNC_PREFIX in clean:
        # служебная метка ИИ: каждое устройство с модом обновляет свой флаг
        try:
            _tail = clean.split(AI_SYNC_PREFIX, 1)[1].strip()
            _key, _, _val = _tail.partition(" ")
            _val = _val.strip()
            if _key in PM_AI and _val in ("0", "1"):
                PM_AI[_key] = (_val == "1")
        except Exception:
            pass
        return

    for prefix in ("/", "!", "?"):
        marker = f": {prefix}"
        if marker in clean:
            # не путаем собственные сообщения плагина с командами игроков
            tail = clean.split(": ", 1)[1]
            if tail in RECENT_PLUGIN_TEXTS or clean in RECENT_PLUGIN_TEXTS:
                return
            sender_part, cmd_part = clean.split(marker, 1)
            full_cmd = prefix + cmd_part.strip()
            role, cid, sender_id = get_sender_info(sender_part)
            if role is None and cid is None:
                return  # отправителя нет в ростере — это текст плагина, не команда
            execute_command(full_cmd, role, sender_id, sender_part.strip())
            return
        if clean.startswith(prefix):
            execute_command(clean, "owner", "Host", "")
            return


def seed_chat_history():
    global SEEN_MESSAGES, _CHAT_SEEDED
    try:
        SEEN_MESSAGES = list(bs.get_chat_messages())
        _CHAT_SEEDED = True
    except Exception:
        pass


def poll_chat_messages():
    global SEEN_MESSAGES, _CHAT_SEEDED
    try:
        msgs = bs.get_chat_messages()
    except Exception:
        return

    if not _CHAT_SEEDED:
        # страховка, если снапшот при старте не удался: помечаем историю, но не теряем новые сообщения
        if msgs:
            SEEN_MESSAGES = list(msgs)
            _CHAT_SEEDED = True
        return

    if not msgs:
        SEEN_MESSAGES = []
        return

    if msgs == SEEN_MESSAGES:
        return

    overlap = 0
    max_ov = min(len(SEEN_MESSAGES), len(msgs))
    for k in range(max_ov, 0, -1):
        if SEEN_MESSAGES[-k:] == msgs[:k]:
            overlap = k
            break

    new_lines = msgs[overlap:]
    SEEN_MESSAGES = list(msgs)

    for line in new_lines:
        process_raw_chat_line(line)


def patch_all_visual_text():
    orig_textwidget = bui.textwidget
    def hooked_textwidget(*args, **kwargs):
        orig_txt = kwargs.get("text")
        if isinstance(orig_txt, str):
            tr_txt = translate_string(orig_txt)
            kwargs["text"] = tr_txt
            w = orig_textwidget(*args, **kwargs)
            if w and orig_txt not in TRANSLATION_CACHE and LATIN_RE.search(orig_txt):
                ACTIVE_UI_TEXT_WIDGETS.append((w, orig_txt))
            return w
        return orig_textwidget(*args, **kwargs)
    bui.textwidget = hooked_textwidget

    orig_buttonwidget = bui.buttonwidget
    def hooked_buttonwidget(*args, **kwargs):
        orig_lbl = kwargs.get("label")
        if isinstance(orig_lbl, str):
            tr_lbl = translate_string(orig_lbl)
            kwargs["label"] = tr_lbl
            w = orig_buttonwidget(*args, **kwargs)
            if w and orig_lbl not in TRANSLATION_CACHE and LATIN_RE.search(orig_lbl):
                ACTIVE_UI_BUTTON_WIDGETS.append((w, orig_lbl))
            return w
        return orig_buttonwidget(*args, **kwargs)
    bui.buttonwidget = hooked_buttonwidget

    orig_checkboxwidget = bui.checkboxwidget
    def hooked_checkboxwidget(*args, **kwargs):
        orig_txt = kwargs.get("text")
        if isinstance(orig_txt, str):
            tr_txt = translate_string(orig_txt)
            kwargs["text"] = tr_txt
            w = orig_checkboxwidget(*args, **kwargs)
            if w and orig_txt not in TRANSLATION_CACHE and LATIN_RE.search(orig_txt):
                ACTIVE_UI_CHECKBOX_WIDGETS.append((w, orig_txt))
            return w
        return orig_checkboxwidget(*args, **kwargs)
    bui.checkboxwidget = hooked_checkboxwidget

    if hasattr(bui, "popup"):
        orig_popup = bui.popup
        def hooked_popup(*args, **kwargs):
            if isinstance(kwargs.get("choices_display"), list):
                kwargs["choices_display"] = [
                    translate_string(item) if isinstance(item, str) else item
                    for item in kwargs["choices_display"]
                ]
            return orig_popup(*args, **kwargs)
        bui.popup = hooked_popup

    orig_newnode = bs.newnode
    def hooked_newnode(*args, **kwargs):
        ntype = args[0] if args else kwargs.get("type")
        if ntype == "text":
            attrs = kwargs.get("attrs")
            if isinstance(attrs, dict) and isinstance(attrs.get("text"), str):
                attrs = dict(attrs)
                attrs["text"] = translate_string(attrs["text"])
                kwargs["attrs"] = attrs
            elif len(args) > 2 and isinstance(args[2], dict) and isinstance(args[2].get("text"), str):
                args = list(args)
                new_attrs = dict(args[2])
                new_attrs["text"] = translate_string(new_attrs["text"])
                args[2] = new_attrs
        node = orig_newnode(*args, **kwargs)
        if ntype == "text" and node is not None:
            ACTIVE_TEXT_NODES.append(node)
        return node
    bs.newnode = hooked_newnode

    orig_babase_screenmsg = babase.screenmessage
    def hooked_babase_screenmsg(message, *args, **kwargs):
        if isinstance(message, str):
            message = translate_string(message)
        return orig_babase_screenmsg(message, *args, **kwargs)
    babase.screenmessage = hooked_babase_screenmsg

    orig_bui_screenmsg = bui.screenmessage
    def hooked_bui_screenmsg(message, *args, **kwargs):
        if isinstance(message, str):
            message = translate_string(message)
        return orig_bui_screenmsg(message, *args, **kwargs)
    bui.screenmessage = hooked_bui_screenmsg

    if hasattr(bs, "screenmessage"):
        orig_bs_screenmsg = bs.screenmessage
        def hooked_bs_screenmsg(message, *args, **kwargs):
            if isinstance(message, str):
                message = translate_string(message)
            return orig_bs_screenmsg(message, *args, **kwargs)
        bs.screenmessage = hooked_bs_screenmsg

    orig_chatmsg = bs.chatmessage
    def hooked_chatmsg(message, *args, **kwargs):
        if isinstance(message, str):
            if not any(m in message for m in (": !", ": /", ": ?")) and not message.strip().startswith(("!", "/", "?")):
                message = translate_string(message)
        try:
            return orig_chatmsg(message, *args, **kwargs)
        except RuntimeError:
            return None
    bs.chatmessage = hooked_chatmsg


# ============================================================
# ============================================================
# ====== НОВЫЕ РЕЖИМЫ ДЛЯ ПЛЕЙЛИСТА (API 9, v3) ==============
# ============================================================

try:
    from bascenev1lib.actor.bomb import Bomb as _PMBomb
except Exception:
    try:
        _PMBomb = bs.Bomb
    except Exception:
        _PMBomb = None

try:
    from bascenev1lib.actor.bomb import Blast as _PMBlast
except Exception:
    try:
        _PMBlast = bs.Blast
    except Exception:
        _PMBlast = None

try:
    from bascenev1lib.actor.powerupbox import PowerupBox as _PMBox
except Exception:
    _PMBox = None


def _pm_spawn_pts(activity):
    """Точки спавна карты для ботов.
    В 1.8 у карты есть spawn_points и ffa_spawn_points (те же точки,
    где спавнятся игроки). Фиктивная точка (0,0,0) отбрасывается,
    запасной вариант - позиция живого игрока (всегда над полом)."""
    out = []
    m = getattr(activity, 'map', None)
    if m is not None:
        for attr in ('spawn_points', 'ffa_spawn_points', 'spawn_positions'):
            pts = None
            try:
                pts = getattr(m, attr, None)
            except Exception:
                pts = None
            if pts:
                for p in pts:
                    try:
                        t = tuple(float(x) for x in p)
                        # (0,0,0) - фиктивная точка некоторых карт, над пустотой
                        if abs(t[0]) + abs(t[1]) + abs(t[2]) < 0.01:
                            continue
                        out.append(t)
                    except Exception:
                        continue
            if out:
                break
    if not out:
        try:
            for p in activity.players:
                nd = getattr(getattr(p, 'actor', None), 'node', None)
                if nd is not None and nd.exists():
                    out.append(tuple(float(x) for x in nd.position))
                    break
        except Exception:
            pass
    return out or [(0.0, 1.5, 0.0)]


def _pm_race_spawn_pt(activity):
    """В гонке бот встаёт на стартовый чекпоинт (регион с индексом 0) -
    там же, где спавнятся настоящие игроки на старте забега."""
    try:
        if type(activity).__name__ != 'RaceGame':
            return None
        regions = getattr(activity, '_regions', None)
        if not regions:
            return None
        first = None
        for r in regions:
            if getattr(r, 'index', None) == 0:
                first = r
                break
        if first is None:
            first = regions[0]
        rp = tuple(first.pos)
        return (rp[0], rp[1] + 0.8, rp[2])
    except Exception:
        return None


def _pm_alive(activity):
    out = []
    for p in activity.players:
        try:
            actor = p.actor
            if actor is None:
                continue
            check = getattr(actor, 'is_alive', None)
            if check is not None:
                if not check():
                    continue
            elif getattr(actor, '_dead', True):
                continue
            node = getattr(actor, 'node', None)
            if node is None or not node.exists():
                continue
            out.append(p)
        except Exception:
            pass
    return out


def _pm_alive_teams(activity):
    alive = set()
    for p in _pm_alive(activity):
        try:
            alive.add(p.team)
        except Exception:
            pass
    # живые боты образуют собственную «команду» в матче
    try:
        if PM_BOTS.get('count', 0) > 0:
            if any(_pm_bot_alive(b) for b in PM_BOTS.get('bots', [])):
                alive.add(_pm_bot_team())
    except Exception:
        pass
    return alive


def _pm_time_settings(default):
    return [bs.ChoiceSetting(
        'Лимит времени',
        choices=[('Нет', 0), ('1 минута', 60), ('2 минуты', 120),
                 ('5 минут', 300), ('10 минут', 600)],
        default=default)]


def _pm_kills_settings(kills_default, time_default=300):
    return ([bs.IntSetting('Убийств для победы', min_value=3, max_value=50,
                           default=kills_default)]
            + _pm_time_settings(time_default))


class _PMPlayer(bs.Player):
    pass


class _PMTeam(bs.Team):
    def __init__(self):
        self.score = 0


class _PMode(bs.TeamGameActivity[_PMPlayer, _PMTeam]):
    """Общая база всех новых режимов: лимит времени, спавн, финиш."""

    # классовые дефолты: спавн стартовых игроков происходит ДО on_begin,
    # поэтому атрибуты обязаны существовать уже на уровне класса
    _end_done = False
    _spawn_index = 0

    def _read(self, label, default):
        try:
            v = self.settings.get(label, default)
            return default if v is None else v
        except Exception:
            return default

    def _read_int(self, label, default, lo, hi):
        try:
            return max(lo, min(hi, int(self._read(label, default))))
        except Exception:
            return default

    def _node_ok(self, obj):
        try:
            return obj is not None and obj.node is not None and obj.node.exists()
        except Exception:
            return False

    def _spawn_pos(self, idx):
        try:
            pts = _pm_spawn_pts(self)
            p = pts[idx % len(pts)]
            return (p[0] + random.uniform(-1.0, 1.0),
                    p[1] + 0.5,
                    p[2] + random.uniform(-1.0, 1.0))
        except Exception:
            return (0.0, 1.5, 0.0)

    def on_begin(self):
        super().on_begin()
        self._end_done = False
        self._spawn_index = 0
        try:
            tl = int(self._read('Лимит времени', 300))
        except Exception:
            tl = 0
        try:
            if tl > 0:
                self.setup_standard_time_limit(tl)
        except Exception:
            pass
        try:
            self._mode_on_begin()
        except Exception:
            print('[plugin] ОШИБКА ОСОБЕННОСТЕЙ РЕЖИМА:')
            print(traceback.format_exc())
        # Автоспавн ботов в начале матча отключён: боты ставятся только
        # командой !боты N или кнопками в админ-меню.
        # предохранитель: глобальный таймер вне контекста матча; если через
        # 11 минут активность всё ещё жива и не завершена — закрываем её
        try:
            self._safety_used = False

            def _safety_end(act=self):
                if act._end_done or act._safety_used:
                    return
                fore = None
                try:
                    fore = get_foreground()
                except Exception:
                    pass
                if fore is not act:
                    return
                act._safety_used = True
                try:
                    notify('Матч завершён по предохранителю времени.',
                           (1.0, 0.6, 0.2))
                except Exception:
                    pass
                try:
                    with act.context:
                        act.end_game()
                except Exception:
                    print('[plugin] ОШИБКА ПРЕДОХРАНИТЕЛЯ:')
                    print(traceback.format_exc())

            babase.apptimer(660.0, _safety_end)
        except Exception:
            pass

    def _mode_on_begin(self):
        pass

    def on_player_join(self, player):
        # базовый механизм GameActivity сам спавнит каждого вошедшего,
        # включая стартовый набор — дублировать нельзя, иначе двойной спавн
        super().on_player_join(player)

    def spawn_player(self, player):
        self._spawn_index += 1
        try:
            return self.spawn_player_spaz(
                player, position=self._spawn_pos(self._spawn_index))
        except Exception:
            return None

    def _pm_human_near(self, pos, radius=8.0):
        """Есть ли живой человек рядом с точкой — защита очков от ложных зачётов."""
        try:
            for pl in getattr(self, 'players', []):
                sp = getattr(pl, 'actor', None)
                if sp is None:
                    continue
                if getattr(sp, 'dead', False) or getattr(sp, '_dead', False):
                    continue
                node = getattr(sp, 'node', None)
                if node is None or not node.exists():
                    continue
                p2 = tuple(node.position)
                if ((p2[0] - pos[0]) ** 2 + (p2[1] - pos[1]) ** 2 +
                        (p2[2] - pos[2]) ** 2) ** 0.5 < radius:
                    return True
        except Exception:
            pass
        return False

    def _pm_bot_death_credit(self, bot, killer):
        """Смерть бота: единый учёт (движок или наш след). Отметка ставится здесь."""
        try:
            if bot is None or getattr(bot, '_pm_bot_credited', False):
                return
            try:
                bot._pm_bot_credited = True
            except Exception:
                pass
        except Exception:
            return
        try:
            PM_BOTS['deaths'] = PM_BOTS.get('deaths', 0) + 1
            self._pm_bot_deaths = getattr(self, '_pm_bot_deaths', 0) + 1
        except Exception:
            pass
        try:
            _pm_sess_record(_pm_ai_name(killer) if killer is not None else None,
                            _pm_bot_name(bot))
        except Exception:
            pass
        try:
            kp = None
            kp_bot = False
            if killer is not None:
                if getattr(killer, '_pm_team', None) is not None:
                    kp = killer
                    kp_bot = True
                else:
                    try:
                        if hasattr(killer, 'team') and \
                                killer.team is not _pm_bot_team():
                            kp = killer
                    except Exception:
                        kp = None
            if kp is None:
                # запасной след: кто бил бота последним (наш хук попаданий)
                try:
                    att = getattr(bot, '_pm_last_hit_by', None)
                    if att is not None and babase.apptime() - att[1] < 5.0:
                        kp = att[0]
                except Exception:
                    kp = None
            try:
                print('[plugin] БОТ ПОГИБ:', _pm_bot_name(bot), '| убийца:',
                      _pm_ai_name(kp) if kp is not None else 'нет')
            except Exception:
                pass
            if kp is not None and kp_bot:
                # убийца — наш бот: фраг именно ему, его строка табло
                try:
                    nm = _pm_ai_name(kp)
                except Exception:
                    nm = None
                try:
                    _bnm = getattr(self, '_pm_bot_last_victim', None)
                    notify(f'{nm or "Бот"} добил {_bnm or "бота"}!', (0.9, 0.8, 0.2))
                except Exception:
                    pass
                if not getattr(self, '_end_done', True):
                    _pm_bot_credit_kill(kp, self)
                return
            if kp is not None:
                try:
                    nm = _pm_ai_name(kp)
                except Exception:
                    nm = None
                try:
                    _bnm = getattr(self, '_pm_bot_last_victim', None)
                    notify(f'{nm or "Игрок"} добил {_bnm or "бота"}!', (0.9, 0.8, 0.2))
                except Exception:
                    pass
                if isinstance(self, _KillsModeBase) and not self._end_done:
                    self._kills[kp] = self._kills.get(kp, 0) + 1
                    try:
                        self._scoreboard.set_team_value(kp.team,
                                                        self._team_kills(kp.team),
                                                        self._kills_to_win)
                    except Exception:
                        pass
                    try:
                        print('[plugin] ОЧКО ЗАЧТЕНО:', _pm_ai_name(kp),
                              '| счёт команды:', self._team_kills(kp.team))
                    except Exception:
                        pass
                    try:
                        self._kills_check()
                    except Exception:
                        pass
                return
            # убийцы-игрока нет: фраг боту только если рядом нет живого человека —
            # иначе очко за убийство пользователя уходило случайному боту
            try:
                p = getattr(getattr(bot, 'node', None), 'position', None)
                if p is not None and not self._pm_human_near(p):
                    _pm_bot_credit_nearest_bot(p)
            except Exception:
                pass
        except Exception:
            print('[plugin] ОШИБКА УЧЁТА СМЕРТИ БОТА:')
            print(traceback.format_exc())

    def _finish(self, scores):
        if getattr(self, '_end_done', True):
            return
        self._end_done = True
        try:
            _pm_stats_record_end(scores)
        except Exception:
            pass
        try:
            results = bs.GameResults()
            for team, score in scores.items():
                results.set_team_score(team, score)
            self.end(results=results, delay=1.0, force=True)
        except Exception:
            print('[plugin] ОШИБКА ЗАВЕРШЕНИЯ РЕЖИМА:')
            print(traceback.format_exc())
            try:
                self.end(force=True)
            except Exception:
                print('[plugin] повторная ошибка завершения:')
                print(traceback.format_exc())

    def on_time_over(self):
        self.end_game()

    def _setup_scoreboard(self, label):
        self._scoreboard = None
        try:
            from bascenev1lib.actor.scoreboard import TeamScoreBoard as TS
            self._scoreboard = TS(label=label)
        except Exception:
            try:
                from bascenev1lib.actor.scoreboard import Scoreboard as TS
                self._scoreboard = TS(label=label)
            except Exception:
                self._scoreboard = None
        if self._scoreboard is not None:
            try:
                for team in self.teams:
                    self._scoreboard.set_team_value(team, 0, 0)
            except Exception:
                pass

    def _max_kills_scores(self, kills):
        out = {}
        for team in self.teams:
            out[team] = sum(kills.get(p, 0) for p in team.players)
        return out

    def end_game(self):
        self._finish({})


class _KillsModeBase(_PMode):
    """База режимов с фрагами до победы и респауном."""

    def __init__(self, settings):
        super().__init__(settings)
        self._kills_to_win = self._read_int('Убийств для победы', 10, 3, 50)
        self._kills = {}
        self._pm_bot_kills = 0

    def _mode_on_begin(self):
        self._setup_scoreboard('Убийства')
        try:
            _pm_bot_scoreboard_setup(self, 'kills', self._kills_to_win)
        except Exception:
            pass
        bs.timer(1.0, self._kills_check, repeat=True)
        try:
            self._extra_on_begin()
        except Exception:
            print('[plugin] ОШИБКА ЗАПУСКА ОСОБЕННОСТЕЙ РЕЖИМА:')
            print(traceback.format_exc())

    def _extra_on_begin(self):
        pass

    def _kills_check(self):
        if self._end_done:
            return
        try:
            for team in self.teams:
                if self._team_kills(team) >= self._kills_to_win:
                    self._finish(self._max_kills_scores(self._kills))
                    return
        except Exception:
            print('[plugin] ОШИБКА ПРОВЕРКИ ПОБЕДЫ ПО ФРАГАМ:')
            print(traceback.format_exc())

    def handlemessage(self, msg):
        super().handlemessage(msg)
        if isinstance(msg, bs.PlayerDiedMessage):
            dead = None
            killer = None
            try:
                dead = msg.getplayer(self.playertype)
                killer = msg.getkillerplayer(self.playertype)
            except Exception:
                print('[plugin] ОШИБКА ОБРАБОТКИ СМЕРТИ:')
                print(traceback.format_exc())
            self._credit_kill(dead, killer)
            try:
                if dead is not None and not self._end_done:
                    self.respawn_player(dead, 3.0)
            except Exception:
                pass
        sbdm = _pm_spazbot_died_msg()
        if sbdm is not None and isinstance(msg, sbdm):
            try:
                self._pm_bot_death_credit(getattr(msg, 'spazbot', None),
                                          getattr(msg, 'killerplayer', None))
            except Exception:
                print('[plugin] ОШИБКА СМЕРТИ БОТА:')
                print(traceback.format_exc())

    def _credit_kill(self, dead, killer):
        if self._end_done or dead is None:
            return
        try:
            _pm_stats_record(_pm_get_player_name(killer) if killer is not None else None,
                             _pm_get_player_name(dead))
        except Exception:
            pass
        if killer is None:
            try:
                _pm_bot_maybe_kill_credit(dead)
            except Exception:
                pass
        if killer is None or killer is dead:
            return
        try:
            if killer.team is dead.team:
                return
        except Exception:
            pass
        self._kills[killer] = self._kills.get(killer, 0) + 1
        try:
            self._scoreboard.set_team_value(killer.team,
                                            self._team_kills(killer.team),
                                            self._kills_to_win)
        except Exception:
            pass
        try:
            _pm_ai_kill(killer, dead)
        except Exception:
            pass
        try:
            self._on_credit_kill(dead, killer)
        except Exception:
            pass

    def _team_kills(self, team):
        total = 0
        for p in team.players:
            try:
                total += self._kills.get(p, 0)
            except Exception:
                pass
        return total

    def _on_credit_kill(self, dead, killer):
        pass

    def end_game(self):
        self._finish(self._max_kills_scores(self._kills))


class _LastManBase(_PMode):
    """База режимов на выживание: без респауна, побеждает последняя команда."""

    def _mode_on_begin(self):
        self._deaths = {}
        self._setup_scoreboard('Смерти')
        try:
            _pm_bot_scoreboard_setup(self, 'deaths', None)
        except Exception:
            pass
        try:
            self._extra_on_begin()
        except Exception:
            print('[plugin] ОШИБКА ЗАПУСКА ОСОБЕННОСТЕЙ РЕЖИМА:')
            print(traceback.format_exc())
        bs.timer(10.0, self._begin_checks)

    def handlemessage(self, msg):
        super().handlemessage(msg)
        if isinstance(msg, bs.PlayerDiedMessage):
            dead = None
            try:
                dead = msg.getplayer(self.playertype)
                _pm_stats_record(None, _pm_get_player_name(dead))
            except Exception:
                pass
            try:
                team = dead.team
                self._deaths[team] = self._deaths.get(team, 0) + 1
                self._scoreboard.set_team_value(team, self._deaths[team])
            except Exception:
                pass
            # с респауном: погиб — вернётся в бой через 4 секунды
            try:
                self.respawn_player(dead, 4.0)
            except Exception:
                pass
            try:
                bs.timer(0.5, self._check_last)
            except Exception:
                pass
        sbdm = _pm_spazbot_died_msg()
        if sbdm is not None and isinstance(msg, sbdm):
            try:
                self._pm_bot_death_credit(getattr(msg, 'spazbot', None),
                                          getattr(msg, 'killerplayer', None))
            except Exception:
                print('[plugin] ОШИБКА СМЕРТИ БОТА:')
                print(traceback.format_exc())

    def _begin_checks(self):
        if self._end_done:
            return
        # повторяющийся таймер ставим ДО первой проверки: если проверка упадёт,
        # механизм завершения всё равно останется жить
        bs.timer(1.0, self._check_last, repeat=True)
        try:
            self._check_last()
        except Exception:
            print('[plugin] ОШИБКА ПРОВЕРКИ КОНЦА ИГРЫ:')
            print(traceback.format_exc())

    def _extra_on_begin(self):
        pass

    def _check_last(self):
        if self._end_done:
            return
        # с респауном мгновенных финалов нет: матч завершается по лимиту
        # времени, а побеждает команда с наименьшим числом смертей (end_game)
        try:
            if PM_BOTS.get('count', 0) > 0:
                _pm_bot_scoreboard_update(self, 'deaths', None)
        except Exception:
            pass

    def end_game(self):
        if self._end_done:
            return
        deaths = dict(getattr(self, '_deaths', {}))
        try:
            if PM_BOTS.get('count', 0) > 0:
                bt = _pm_bot_team()
                deaths[bt] = deaths.get(bt, 0) + getattr(self, '_pm_bot_deaths', 0)
        except Exception:
            pass
        if not self.teams:
            self._finish({})
            return
        rows = [(t, deaths.get(t, 0)) for t in self.teams]
        best = min(d for _, d in rows)
        winners = [t for t, d in rows if d == best]
        try:
            names = ' и '.join(t.name for t in winners)
            notify(f'{self.name}: побеждает команда {names} — меньше всех '
                   f'смертей!', (0.2, 1.0, 0.4))
        except Exception:
            pass
        self._finish({t: (1 if t in winners else 0) for t in self.teams})
    def end_game(self):
        alive = _pm_alive_teams(self)
        self._finish({t: (1 if t in alive else 0) for t in self.teams})


# ---------------- Гонка вооружений ----------------
# ba_meta export bascenev1.GameActivity
class GunGameMode(_KillsModeBase):
    name = 'Гонка вооружений'
    description = ('Каждое убийство улучшает ваши бомбы: обычные -> ледяные -> '
                   'липучки -> ударные -> динамит!')
    available_settings = _pm_kills_settings(8)

    # спаз умеет только эти 4 типа (сеттер bomb_type валидирует строго,
    # tnt/land_mine на спазе падают с ValueError)
    _tiers = ['normal', 'ice', 'sticky', 'impact']
    _tier_names = {'normal': 'обычные', 'ice': 'ледяные', 'sticky': 'липучки',
                   'impact': 'ударные'}

    def _extra_on_begin(self):
        notify('Гонка вооружений: убийства улучшают ваши бомбы!', (1.0, 0.8, 0.2))

    def spawn_player(self, player):
        spaz = super().spawn_player(player)
        try:
            lvl = min(self._kills.get(player, 0), len(self._tiers) - 1)
            spaz.bomb_type = self._tiers[lvl]
        except Exception:
            pass
        return spaz

    def _on_credit_kill(self, dead, killer):
        kills = self._kills[killer]
        if kills >= self._kills_to_win:
            try:
                notify(f'Гонка вооружений: {killer.getname(full=False)} победил!',
                       (0.2, 1.0, 0.4))
            except Exception:
                pass
            return
        tier = self._tiers[min(kills, len(self._tiers) - 1)]
        try:
            spaz = killer.actor
            if spaz is not None:
                spaz.bomb_type = tier
        except Exception:
            pass
        try:
            notify(f'{killer.getname(full=False)} — уровень {kills + 1} '
                   f'({self._tier_names.get(tier, tier)})!', (1.0, 0.8, 0.2))
        except Exception:
            pass


# ---------------- Вампиризм ----------------
# ba_meta export bascenev1.GameActivity
class VampirismMode(_KillsModeBase):
    name = 'Вампиризм'
    description = 'Каждое убийство возвращает вам здоровье!'
    available_settings = _pm_kills_settings(15)

    def _extra_on_begin(self):
        notify('Вампиризм: убийства возвращают вам здоровье!', (1.0, 0.3, 0.3))

    def _on_credit_kill(self, dead, killer):
        try:
            spaz = killer.actor
            if self._node_ok(spaz):
                mx = getattr(spaz, 'hitpoints_max', 1000.0)
                spaz.hitpoints = min(mx, spaz.hitpoints + 400.0)
        except Exception:
            pass


# ---------------- Дождь бонусов ----------------
# ba_meta export bascenev1.GameActivity
class BonusRainMode(_KillsModeBase):
    name = 'Дождь бонусов'
    description = 'Бонусы сыплются с неба! Собирайте и побеждайте по фрагам.'
    available_settings = (_pm_kills_settings(10)
                          + [bs.IntSetting('Интервал бонусов (сек)',
                                           min_value=2, max_value=60, default=5)])

    def __init__(self, settings):
        super().__init__(settings)
        self._box_interval = self._read_int('Интервал бонусов (сек)', 5, 2, 60)
        self._boxes = []

    def _extra_on_begin(self):
        bs.timer(self._box_interval, self._drop_box, repeat=True)
        self._drop_box()
        notify('Дождь бонусов: собирайте бонусы с неба!', (0.2, 0.8, 1.0))

    def _drop_box(self):
        if self._end_done or _PMBox is None:
            return
        self._boxes = [b for b in self._boxes if self._node_ok(b)]
        if len(self._boxes) >= 10:
            return
        try:
            pts = _pm_spawn_pts(self)
            base = pts[random.randrange(len(pts))]
            sx, sz, sy = _pm_safe_drop_pos(base[0] + random.uniform(-3.0, 3.0),
                                           base[2] + random.uniform(-3.0, 3.0))
            box = _PMBox(position=(sx, sy, sz))
            self._boxes.append(box)
        except Exception:
            pass


# ---------------- Джаггернаут ----------------
# ba_meta export bascenev1.GameActivity
class JuggernautMode(_PMode):
    name = 'Джаггернаут'
    description = ('Титульный игрок копит очки своей команде. '
                   'Убейте его — и титул ваш!')
    available_settings = ([bs.IntSetting('Очков для победы',
                                         min_value=10, max_value=1000, default=60)]
                          + _pm_time_settings(300))

    def __init__(self, settings):
        super().__init__(settings)
        self._target = self._read_int('Очков для победы', 60, 10, 1000)
        self._scores = {}
        self._jugg = None
        self._pick_scheduled = False

    def spawn_player(self, player):
        spaz = super().spawn_player(player)
        try:
            spaz.hitpoints_max = 1000.0
            spaz.hitpoints = 1000.0
        except Exception:
            pass
        return spaz

    def _extra_on_begin(self):
        notify('Джаггернаут: убейте титульного — и титул ваш!', (1.0, 0.6, 0.0))
        bs.timer(1.0, self._tick, repeat=True)
        bs.timer(1.5, self._pick_jugg)

    def _tick(self):
        if self._end_done:
            return
        j = self._jugg
        try:
            if j is None or not _pm_spaz_alive(getattr(j, 'actor', None)):
                self._jugg = None
                if not self._pick_scheduled:
                    self._pick_scheduled = True
                    bs.timer(2.0, self._pick_jugg)
                return
        except Exception:
            self._jugg = None
            return
        try:
            team = j.team
            score = self._scores.get(team, 0) + 1
            self._scores[team] = score
            if score >= self._target:
                notify(f'Джаггернаут: команда {team.name} победила!', (0.2, 1.0, 0.4))
                self._finish(self._scores)
                return
            if score % 15 == 0:
                notify(f'Джаггернаут: {team.name} — {score}/{self._target}',
                       (1.0, 0.8, 0.2))
        except Exception:
            pass

    def _pick_jugg(self):
        self._pick_scheduled = False
        if self._end_done or self._jugg is not None:
            return
        alive = _pm_alive(self)
        if not alive:
            if not self._pick_scheduled:
                self._pick_scheduled = True
                bs.timer(2.0, self._pick_jugg)
            return
        self._make_jugg(random.choice(alive))

    def _make_jugg(self, player):
        self._jugg = player
        try:
            spaz = player.actor
            if self._node_ok(spaz):
                try:
                    spaz.hitpoints_max = 1500.0
                except Exception:
                    pass
                spaz.hitpoints = 1500.0
                try:
                    spaz.equip_shields()
                except Exception:
                    pass
                try:
                    spaz.equip_boxing_gloves()
                except Exception:
                    pass
                node = getattr(spaz, 'node', None)
                if node is not None:
                    try:
                        node.color = (1.0, 0.25, 0.1)
                    except Exception:
                        pass
        except Exception:
            pass
        try:
            notify(f'Джаггернаут: {player.getname(full=False)} держит титул!',
                   (1.0, 0.5, 0.1))
        except Exception:
            pass

    def handlemessage(self, msg):
        super().handlemessage(msg)
        if isinstance(msg, bs.PlayerDiedMessage):
            dead = msg.getplayer(self.playertype)
            killer = msg.getkillerplayer(self.playertype)
            if dead is not None and dead is self._jugg:
                self._jugg = None
                new = None
                if killer is not None and killer is not dead:
                    try:
                        if _pm_spaz_alive(getattr(killer, 'actor', None)):
                            new = killer
                    except Exception:
                        pass
                if new is not None:
                    self._make_jugg(new)
                else:
                    bs.timer(2.0, self._pick_jugg)
            try:
                if dead and not self._end_done:
                    self.respawn_player(dead, 3.0)
            except Exception:
                pass

    def end_game(self):
        self._finish(self._scores)

# ---------------- Королевская битва ----------------
# ba_meta export bascenev1.GameActivity
class BattleRoyaleMode(_LastManBase):
    name = 'Королевская битва'
    description = 'Зона сужается. Вне зоны — урон. Побеждает последняя выжившая команда!'
    available_settings = ([bs.IntSetting('Интервал сужения (сек)',
                                         min_value=3, max_value=60, default=10),
                           bs.IntSetting('Урон вне зоны (в сек)',
                                         min_value=5, max_value=200, default=25)]
                          + _pm_time_settings(300))

    def __init__(self, settings):
        super().__init__(settings)
        self._interval = self._read_int('Интервал сужения (сек)', 10, 3, 60)
        self._dps = self._read_int('Урон вне зоны (в сек)', 25, 5, 200)
        self._radius = 14.0
        self._min_radius = 3.0
        self._cx = 0.0
        self._cy = 0.0
        self._cz = 0.0
        self._ring = None
        self._min_warned = False

    def _extra_on_begin(self):
        try:
            pts = _pm_spawn_pts(self)
            self._cx = sum(p[0] for p in pts) / len(pts)
            self._cy = sum(p[1] for p in pts) / len(pts)
            self._cz = sum(p[2] for p in pts) / len(pts)
        except Exception:
            pass
        try:
            self._ring = bs.newnode('locator', attrs={
                'shape': 'circleOutline', 'size': [self._radius * 2.0, 0.0, 0.0],
                'position': (self._cx, max(0.1, getattr(self, '_cy', 0.0)), self._cz),
                'color': (1.0, 0.2, 0.2), 'opacity': 0.6})
        except Exception:
            self._ring = None
        bs.timer(self._interval, self._shrink, repeat=True)
        bs.timer(0.5, self._zone_tick, repeat=True)
        print('[plugin] ЗОНА ЗАПУЩЕНА: центр ({:.1f}, {:.1f}), радиус {:.0f} м, урон {}/сек'.format(
            self._cx, self._cz, self._radius, self._dps))
        notify('Королевская битва! Зона сужается — держитесь внутри!', (1.0, 0.3, 0.2))

    def _shrink(self):
        if self._end_done:
            return
        self._radius = max(self._min_radius, self._radius - 2.0)
        try:
            if self._ring is not None:
                self._ring.size = [self._radius * 2.0, 0.0, 0.0]
        except Exception:
            pass
        if self._radius <= self._min_radius:
            if not self._min_warned:
                self._min_warned = True
                notify('Зона достигла минимума — выживайте!', (1.0, 0.3, 0.2))
        else:
            notify(f'Зона сузилась! Радиус: {int(self._radius)} м', (1.0, 0.4, 0.1))

    def _zone_tick(self):
        if self._end_done:
            return
        dmg = self._dps * 0.5
        targets = []
        for p in _pm_alive(self):
            targets.append(p)
        try:
            for b in PM_BOTS.get('bots', []):
                if _pm_bot_alive(b):
                    targets.append(b)
        except Exception:
            print('[plugin] ЗОНА: не удалось собрать ботов для урона:')
            print(traceback.format_exc())
        now = babase.apptime()
        diag = (now - getattr(self, '_zone_diag_t', -100000)) >= 5.0
        if diag:
            self._zone_diag_t = now
        for t in targets:
            try:
                spaz = getattr(t, 'actor', t)
                if spaz is None or not spaz.node.exists():
                    continue
                pos = spaz.node.position
                dist = math.hypot(pos[0] - self._cx, pos[2] - self._cz)
                if dist <= self._radius:
                    continue
                if diag:
                    name = '?'
                    try:
                        name = t.getname()
                    except Exception:
                        try:
                            name = getattr(spaz, 'name', None) or 'бот'
                        except Exception:
                            name = '?'
                    print('[plugin] ЗОНА: {} вне круга ({:.1f} м > {:.1f} м), урон {:.1f} за тик'.format(
                        name, dist, self._radius, dmg))
                try:
                    src_node = self._ring if (self._ring is not None and self._ring.exists()) else None
                    spaz.handlemessage(bs.HitMessage(src_position=(pos[0], pos[1], pos[2]),
                                                     velocity=(0.0, 0.0, 0.0),
                                                     magnitude=dmg,
                                                     velocity_magnitude=0.0,
                                                     radius=1.0,
                                                     source_node=src_node,
                                                     hit_type='explosion',
                                                     hit_subtype='regular'))
                except TypeError:
                    try:
                        spaz.handlemessage(bs.HitMessage((pos[0], pos[1], pos[2]),
                                                         (0.0, 0.0, 0.0),
                                                         dmg,
                                                         0.0,
                                                         (0.0, 0.0, 0.0),
                                                         'explosion',
                                                         'regular'))
                    except Exception:
                        print('[plugin] ЗОНА: HitMessage недоступен, прямой урон:')
                        print(traceback.format_exc())
                        spaz.hitpoints = max(0.0, spaz.hitpoints - dmg)
                        if spaz.hitpoints <= 0:
                            spaz.handlemessage(bs.DieMessage())
                except Exception:
                    print('[plugin] ЗОНА: ошибка HitMessage:')
                    print(traceback.format_exc())
                    spaz.hitpoints = max(0.0, spaz.hitpoints - dmg)
                    if spaz.hitpoints <= 0:
                        spaz.handlemessage(bs.DieMessage())
            except Exception:
                print('[plugin] ЗОНА: ошибка тика урона:')
                print(traceback.format_exc())


# ---------------- Минное поле ----------------
# ba_meta export bascenev1.GameActivity
class MinefieldMode(_LastManBase):
    name = 'Минное поле'
    description = 'Мины постоянно появляются по всей арене. Останьтесь целым!'
    available_settings = ([bs.IntSetting('Интервал мин (сек)',
                                         min_value=1, max_value=30, default=3),
                           bs.IntSetting('Максимум мин на карте',
                                         min_value=5, max_value=40, default=14)]
                          + _pm_time_settings(300))

    def __init__(self, settings):
        super().__init__(settings)
        self._interval = self._read_int('Интервал мин (сек)', 3, 1, 30)
        self._max_mines = self._read_int('Максимум мин на карте', 14, 5, 40)
        self._mines = []

    def _extra_on_begin(self):
        bs.timer(self._interval, self._drop_mine, repeat=True)
        self._drop_mine()
        notify('Минное поле! Следите под ноги!', (1.0, 0.7, 0.2))

    def _drop_mine(self):
        if self._end_done or _PMBomb is None:
            return
        self._mines = [m for m in self._mines if self._node_ok(m)]
        if len(self._mines) >= self._max_mines:
            return
        try:
            pts = _pm_spawn_pts(self)
            base = pts[random.randrange(len(pts))]
            sx, sz, sy = _pm_safe_drop_pos(base[0] + random.uniform(-4.0, 4.0),
                                           base[2] + random.uniform(-3.0, 3.0))
            mine = _PMBomb(position=(sx, sy, sz), bomb_type='land_mine')
            try:
                mine.autoretain()
            except Exception:
                pass
            try:
                bs.timer(1.5, mine.arm)
            except Exception:
                pass
            self._mines.append(mine)
        except Exception:
            pass


# ---------------- Один в обойме ----------------
# ba_meta export bascenev1.GameActivity
class OneBulletMode(_LastManBase):
    name = 'Один в обойме'
    description = 'Одна ударная бомба на жизнь. Каждое убийство возвращает патрон!'
    available_settings = ([bs.IntSetting('Бонус бомб за убийство',
                                         min_value=0, max_value=3, default=1)]
                          + _pm_time_settings(300))

    def __init__(self, settings):
        super().__init__(settings)
        self._reward = self._read_int('Бонус бомб за убийство', 1, 0, 3)

    def _extra_on_begin(self):
        notify('Один в обойме: одна ударная бомба на жизнь! '
               'Убивайте — получите ещё.', (0.4, 1.0, 0.6))

    _pm_bot_bomb_type = 'impact'

    def spawn_player(self, player):
        spaz = super().spawn_player(player)
        try:
            spaz.bomb_type = 'impact'
            spaz.bomb_count = 1
        except Exception:
            pass
        return spaz

    def handlemessage(self, msg):
        super().handlemessage(msg)
        if isinstance(msg, bs.PlayerDiedMessage):
            dead = msg.getplayer(self.playertype)
            killer = msg.getkillerplayer(self.playertype)
            if (killer is not None and killer is not dead
                    and not self._end_done):
                try:
                    if killer.team is not dead.team:
                        spaz = killer.actor
                        if self._node_ok(spaz):
                            try:
                                alive = bool(spaz.node.alive)
                            except Exception:
                                alive = True
                            if alive:
                                spaz.bomb_count += self._reward
                except Exception:
                    pass


# ---------------- Бомбовые дожди ----------------
class _BombRainBase(_LastManBase):
    _rain_type = 'normal'
    _announce = 'С неба сыплются бомбы! Уклоняйтесь!'

    def __init__(self, settings):
        super().__init__(settings)
        self._interval = self._read_int('Интервал бомб (сек)', 2, 1, 30)
        self._per_drop = self._read_int('Бомб за раз', 2, 1, 10)

    def _extra_on_begin(self):
        bs.timer(self._interval, self._rain, repeat=True)
        self._rain()
        notify(self._announce, (1.0, 0.5, 0.2))

    def _rain(self):
        if self._end_done or _PMBomb is None:
            return
        targets = _pm_alive(self)
        if not targets:
            return
        for _ in range(self._per_drop):
            try:
                t = targets[random.randrange(len(targets))]
                spaz = t.actor
                if not self._node_ok(spaz):
                    continue
                pos = spaz.node.position
                bomb = _PMBomb(position=(pos[0] + random.uniform(-2.0, 2.0),
                                         pos[1] + 8.0,
                                         pos[2] + random.uniform(-2.0, 2.0)),
                               velocity=(0.0, -4.0, 0.0),
                               bomb_type=self._rain_type)
                # TNT-проп не взрывается сам по себе — подрываем по таймеру
                try:
                    if self._rain_type == 'tnt':
                        bs.timer(1.2, bomb.explode)
                except Exception:
                    pass
            except Exception:
                pass


# ba_meta export bascenev1.GameActivity
class FireRainMode(_BombRainBase):
    name = 'Огненный дождь'
    description = 'С неба сыплются бомбы. Бегайте и уклоняйтесь!'
    _rain_type = 'normal'
    _announce = 'Огненный дождь! Бомбы падают с неба!'


# ba_meta export bascenev1.GameActivity
class IceStormMode(_BombRainBase):
    name = 'Ледяная буря'
    description = 'Ледяные бомбы с неба плюс волны холода, что замораживают.'
    _rain_type = 'ice'
    _announce = 'Ледяная буря! Ледяные бомбы падают с неба!'

    def __init__(self, settings):
        super().__init__(settings)
        self._freeze_timer = 0.0

    def _extra_on_begin(self):
        super()._extra_on_begin()
        bs.timer(7.0, self._freeze_wave, repeat=True)

    def _freeze_wave(self):
        if self._end_done:
            return
        alive = _pm_alive(self)
        if not alive:
            return
        victim = random.choice(alive)
        try:
            spaz = victim.actor
            if self._node_ok(spaz):
                spaz.handlemessage(bs.FreezeMessage())

                def _thaw():
                    try:
                        if self._node_ok(spaz):
                            spaz.handlemessage(bs.ThawMessage())
                    except Exception:
                        pass
                bs.timer(4.0, _thaw)
        except Exception:
            pass
        try:
            notify(f'Волна холода: {victim.getname(full=False)} заморожен!',
                   (0.4, 0.9, 1.0))
        except Exception:
            pass


# ba_meta export bascenev1.GameActivity
class TntApocalypseMode(_BombRainBase):
    name = 'Динамитный апокалипсис'
    description = 'Ящики динамита падают с неба и взрываются при падении!'
    _rain_type = 'tnt'
    _announce = 'Динамитный апокалипсис! Динамит падает с неба!'


# ---------------- Липучковый хаос ----------------
# ba_meta export bascenev1.GameActivity
class StickyChaosMode(_LastManBase):
    name = 'Липучковый хаос'
    description = 'Бесконечные липкие бомбы. Ничто не прилипает так, как хаос!'
    available_settings = _pm_time_settings(300)

    def _extra_on_begin(self):
        bs.timer(2.0, self._recharge, repeat=True)
        notify('Липучковый хаос: бесконечные липучки!', (0.9, 1.0, 0.2))

    _pm_bot_bomb_type = 'sticky'

    def spawn_player(self, player):
        spaz = super().spawn_player(player)
        try:
            spaz.bomb_type = 'sticky'
            spaz.bomb_count = 3
        except Exception:
            pass
        return spaz

    def _recharge(self):
        if self._end_done:
            return
        for p in _pm_alive(self):
            try:
                spaz = p.actor
                if self._node_ok(spaz):
                    spaz.bomb_type = 'sticky'
                    spaz.bomb_count = max(spaz.bomb_count, 3)
            except Exception:
                pass


# ---------------- Ударный шторм ----------------
# ba_meta export bascenev1.GameActivity
class ImpactStormMode(_LastManBase):
    name = 'Ударный шторм'
    description = 'Бесконечные ударные бомбы. Точность и скорость — всё!'
    available_settings = _pm_time_settings(300)

    def _extra_on_begin(self):
        bs.timer(2.0, self._recharge, repeat=True)
        notify('Ударный шторм: бесконечные ударные бомбы!', (1.0, 0.6, 0.1))

    _pm_bot_bomb_type = 'impact'

    def spawn_player(self, player):
        spaz = super().spawn_player(player)
        try:
            spaz.bomb_type = 'impact'
            spaz.bomb_count = 2
        except Exception:
            pass
        return spaz

    def _recharge(self):
        if self._end_done:
            return
        for p in _pm_alive(self):
            try:
                spaz = p.actor
                if self._node_ok(spaz):
                    spaz.bomb_type = 'impact'
                    spaz.bomb_count = max(spaz.bomb_count, 2)
            except Exception:
                pass


# ---------------- Кулаки ярости ----------------
# ba_meta export bascenev1.GameActivity
class FistsOfRageMode(_LastManBase):
    name = 'Кулаки ярости'
    description = 'Без бомб — только перчатки! Уроните противника одним ударом.'
    available_settings = _pm_time_settings(300)

    def _extra_on_begin(self):
        notify('Кулаки ярости: только перчатки, никаких бомб!', (1.0, 0.4, 0.4))

    def spawn_player(self, player):
        spaz = super().spawn_player(player)
        try:
            spaz.bomb_count = 0
        except Exception:
            pass
        try:
            spaz.equip_boxing_gloves()
        except Exception:
            pass
        try:
            spaz.hitpoints = 100.0
            spaz.hitpoints_max = 100.0
        except Exception:
            try:
                spaz.hitpoints = 100.0
            except Exception:
                pass
        return spaz


# ---------------- Тяжеловесы ----------------
# ba_meta export bascenev1.GameActivity
class HeavyweightsMode(_LastManBase):
    name = 'Тяжеловесы'
    description = ('Железные кулаки и стальные нервы: огромный запас '
                   'здоровья, щиты и перчатки!')
    available_settings = _pm_time_settings(300)

    def _extra_on_begin(self):
        bs.timer(4.0, self._refresh, repeat=True)
        notify('Тяжеловесы: стальные кулаки и щиты — выживите последними!',
               (0.7, 0.7, 1.0))

    def spawn_player(self, player):
        spaz = super().spawn_player(player)
        try:
            spaz.bomb_count = 0
        except Exception:
            pass
        try:
            spaz.equip_boxing_gloves()
        except Exception:
            pass
        try:
            spaz.equip_shields()
        except Exception:
            pass
        try:
            spaz.hitpoints = 1000.0
            spaz.hitpoints_max = 1000.0
        except Exception:
            try:
                spaz.hitpoints = 1000.0
            except Exception:
                pass
        return spaz

    def _refresh(self):
        if self._end_done:
            return
        for p in _pm_alive(self):
            try:
                spaz = p.actor
                if self._node_ok(spaz):
                    try:
                        if spaz.shield_hitpoints <= 0:
                            spaz.equip_shields()
                    except Exception:
                        pass
            except Exception:
                pass


# ---------------- Стоп-кадр ----------------
# ba_meta export bascenev1.GameActivity
class StopFrameMode(_LastManBase):
    name = 'Стоп-кадр'
    description = ('Каждые N секунд все замирают, кроме одного случайного '
                   'игрока! Побеждает последний выживший.')
    available_settings = ([bs.IntSetting('Интервал заморозки (сек)',
                                         min_value=5, max_value=60, default=12),
                           bs.IntSetting('Длительность заморозки (сек)',
                                         min_value=1, max_value=10, default=3)]
                          + _pm_time_settings(300))

    def __init__(self, settings):
        super().__init__(settings)
        self._interval = self._read_int('Интервал заморозки (сек)', 12, 5, 60)
        self._duration = self._read_int('Длительность заморозки (сек)', 3, 1, 10)

    def _extra_on_begin(self):
        bs.timer(self._interval, self._freeze_wave, repeat=True)
        notify('Стоп-кадр: время от времени все замирают, кроме одного!',
               (0.4, 0.9, 1.0))

    def _freeze_wave(self):
        if self._end_done:
            return
        alive = _pm_alive(self)
        if len(alive) < 2:
            return
        free_one = random.choice(alive)
        frozen = []
        for p in alive:
            try:
                if p is free_one:
                    continue
                spaz = p.actor
                if self._node_ok(spaz):
                    spaz.handlemessage(bs.FreezeMessage())
                    frozen.append(spaz)
            except Exception:
                pass
        try:
            notify(f'Стоп-кадр: {free_one.getname(full=False)} двигается, '
                   f'остальные заморожены!', (0.4, 0.9, 1.0))
        except Exception:
            pass
        bs.timer(self._duration, lambda: self._thaw(list(frozen)))

    def _thaw(self, frozen):
        for spaz in frozen:
            try:
                if self._node_ok(spaz):
                    spaz.handlemessage(bs.ThawMessage())
            except Exception:
                pass


# ---------------- Щитовой переполох ----------------
# ba_meta export bascenev1.GameActivity
class ShieldMayhemMode(_LastManBase):
    name = 'Щитовой переполох'
    description = 'У всех щиты, которые постоянно восстанавливаются. Прорвись!'
    available_settings = _pm_time_settings(300)

    def _extra_on_begin(self):
        bs.timer(4.0, self._refresh, repeat=True)
        notify('Щитовой переполох: щиты постоянно восстанавливаются!',
               (0.3, 0.6, 1.0))

    def spawn_player(self, player):
        spaz = super().spawn_player(player)
        try:
            spaz.equip_shields()
        except Exception:
            pass
        return spaz

    def _refresh(self):
        if self._end_done:
            return
        for p in _pm_alive(self):
            try:
                spaz = p.actor
                if self._node_ok(spaz):
                    try:
                        if spaz.shield_hitpoints <= 0:
                            spaz.equip_shields()
                    except Exception:
                        pass
            except Exception:
                pass


# ---------------- Спидбол ----------------
# ba_meta export bascenev1.GameActivity
class SpeedballMode(_LastManBase):
    name = 'Спидбол'
    description = 'Все бегают с ускорением и несут бесконечные бомбы!'
    available_settings = _pm_time_settings(300)

    def _extra_on_begin(self):
        bs.timer(2.0, self._refresh, repeat=True)
        notify('Спидбол: ускорение и бесконечные бомбы!', (1.0, 1.0, 0.2))

    def _refresh(self):
        if self._end_done:
            return
        for p in _pm_alive(self):
            try:
                spaz = p.actor
                if self._node_ok(spaz):
                    spaz.handlemessage(bs.PowerupMessage(poweruptype='triple_bombs'))
                    spaz.bomb_count = max(spaz.bomb_count, 3)
            except Exception:
                pass

# ---------------- Артиллерия ----------------
# ba_meta export bascenev1.GameActivity
class ArtilleryMode(_LastManBase):
    name = 'Артиллерия'
    description = 'По арене бьёт невидимая артиллерия. Бегите от разрывов!'
    available_settings = ([bs.IntSetting('Интервал залпов (сек)',
                                         min_value=1, max_value=30, default=4),
                           bs.IntSetting('Снарядов за залп',
                                         min_value=1, max_value=10, default=2)]
                          + _pm_time_settings(300))

    def __init__(self, settings):
        super().__init__(settings)
        self._interval = self._read_int('Интервал залпов (сек)', 4, 1, 30)
        self._per_salvo = self._read_int('Снарядов за залп', 2, 1, 10)

    def _extra_on_begin(self):
        bs.timer(self._interval, self._salvo, repeat=True)
        notify('Артиллерия: по арене бьёт невидимый огонь!', (1.0, 0.3, 0.2))

    def _salvo(self):
        if self._end_done:
            return
        pts = _pm_spawn_pts(self)
        if not pts:
            return
        for _ in range(self._per_salvo):
            try:
                base = pts[random.randrange(len(pts))]
                sx, sz, sy = _pm_safe_drop_pos(
                    base[0] + random.uniform(-5.0, 5.0),
                    base[2] + random.uniform(-4.0, 4.0))
                pos = (sx, max(0.2, sy - 6.0), sz)
                if _PMBlast is not None:
                    _PMBlast(position=pos, blast_type='normal')
                elif _PMBomb is not None:
                    _PMBomb(position=pos, bomb_type='normal')
            except Exception:
                pass


# ---------------- Царь горы ----------------
# ba_meta export bascenev1.GameActivity
class KingOfTheHillMode(_PMode):
    name = 'Царь горы'
    description = ('Держите вершину в центре карты! Команда удержания '
                   'копит очки. Первая набравшая норму — победила.')
    available_settings = ([bs.IntSetting('Очков для победы',
                                         min_value=10, max_value=500, default=30),
                           bs.IntSetting('Радиус горы (м)',
                                         min_value=2, max_value=10, default=4)]
                          + _pm_time_settings(300))

    def __init__(self, settings):
        super().__init__(settings)
        self._target = self._read_int('Очков для победы', 30, 10, 500)
        self._radius = self._read_int('Радиус горы (м)', 4, 2, 10)
        self._scores = {}
        self._cx = 0.0
        self._cy = 0.0
        self._cz = 0.0
        self._ring = None

    def _extra_on_begin(self):
        try:
            pts = _pm_spawn_pts(self)
            self._cx = sum(p[0] for p in pts) / len(pts)
            self._cy = min(p[1] for p in pts) if pts else 0.0
            self._cz = sum(p[2] for p in pts) / len(pts)
        except Exception:
            pass
        try:
            self._ring = bs.newnode('locator', attrs={
                'shape': 'circleOutline', 'size': [self._radius * 2.0, 0.0, 0.0],
                'position': (self._cx, max(0.1, getattr(self, '_cy', 0.0)), self._cz),
                'color': (1.0, 0.9, 0.2), 'opacity': 0.7})
        except Exception:
            self._ring = None
        bs.timer(1.0, self._tick, repeat=True)
        notify('Царь горы: держите жёлтый круг — очки капают вашей команде!',
               (1.0, 0.9, 0.2))

    def _tick(self):
        if self._end_done:
            return
        inside = {}
        for p in _pm_alive(self):
            try:
                pos = p.actor.node.position
                d = math.hypot(pos[0] - self._cx, pos[2] - self._cz)
                if d <= self._radius:
                    inside[p.team] = True
            except Exception:
                pass
        if len(inside) == 1:
            team = next(iter(inside))
            score = self._scores.get(team, 0) + 1
            self._scores[team] = score
            if score >= self._target:
                notify(f'Царь горы: команда {team.name} захватила вершину!',
                       (0.2, 1.0, 0.4))
                self._finish(self._scores)
                return
            if score % 10 == 0:
                notify(f'Царь горы: {team.name} — {score}/{self._target}',
                       (1.0, 0.9, 0.2))

    def end_game(self):
        self._finish(self._scores)


# ---------------- Армагеддон ----------------
# ba_meta export bascenev1.GameActivity
class ArmageddonMode(_LastManBase):
    name = 'Армагеддон'
    description = ('Всё сразу: динамит с неба, мины на земле и залпы '
                   'артиллерии. Выживите, если сможете!')
    available_settings = ([bs.IntSetting('Интервал катастроф (сек)',
                                         min_value=2, max_value=30, default=4)]
                          + _pm_time_settings(300))

    def __init__(self, settings):
        super().__init__(settings)
        self._interval = self._read_int('Интервал катастроф (сек)', 4, 2, 30)
        self._mines = []

    def _extra_on_begin(self):
        bs.timer(self._interval, self._chaos, repeat=True)
        self._chaos()
        notify('АРМАГЕДДОН! С неба динамит, под ногами мины, кругом взрывы!',
               (1.0, 0.2, 0.2))

    def _chaos(self):
        if self._end_done:
            return
        alive = _pm_alive(self)
        pts = _pm_spawn_pts(self)
        # 1) динамит над игроками
        for _ in range(2):
            try:
                if not alive:
                    break
                t = alive[random.randrange(len(alive))]
                pos = t.actor.node.position
                tnt = _PMBomb(position=(pos[0] + random.uniform(-2.0, 2.0),
                                        pos[1] + 8.0,
                                        pos[2] + random.uniform(-2.0, 2.0)),
                              velocity=(0.0, -4.0, 0.0), bomb_type='tnt')
                try:
                    bs.timer(1.2, tnt.explode)
                except Exception:
                    pass
            except Exception:
                pass
        # 2) мины на земле
        try:
            self._mines = [m for m in self._mines if self._node_ok(m)]
            if len(self._mines) < 12 and pts:
                base = pts[random.randrange(len(pts))]
                sx, sz, sy = _pm_safe_drop_pos(base[0] + random.uniform(-4.0, 4.0),
                                           base[2] + random.uniform(-3.0, 3.0))
                mine = _PMBomb(position=(sx, sy, sz), bomb_type='land_mine')
                try:
                    bs.timer(1.5, mine.arm)
                except Exception:
                    pass
                self._mines.append(mine)
        except Exception:
            pass
        # 3) артиллерийский залп
        for _ in range(2):
            try:
                if not pts:
                    break
                base = pts[random.randrange(len(pts))]
                sx, sz, sy = _pm_safe_drop_pos(
                    base[0] + random.uniform(-5.0, 5.0),
                    base[2] + random.uniform(-4.0, 4.0))
                pos = (sx, max(0.2, sy - 6.0), sz)
                if _PMBlast is not None:
                    _PMBlast(position=pos, blast_type='normal')
                elif _PMBomb is not None:
                    _PMBomb(position=pos, bomb_type='normal')
            except Exception:
                pass



# ---------------- Проклятый дождь ----------------
# ba_meta export bascenev1.GameActivity
class CurseStormMode(_KillsModeBase):
    name = 'Проклятый дождь'
    description = 'Ящики с проклятием сыплются с неба. Собирайте фраги, но не подставляйтесь!'
    available_settings = (_pm_kills_settings(10)
                          + [bs.IntSetting('Интервал проклятий (сек)',
                                           min_value=2, max_value=60, default=6)])

    def __init__(self, settings):
        super().__init__(settings)
        self._curse_interval = self._read_int('Интервал проклятий (сек)', 6, 2, 60)

    def _extra_on_begin(self):
        bs.timer(self._curse_interval, self._curse_wave, repeat=True)
        notify('Проклятый дождь: проклятие ищет своих жертв!', (0.7, 0.3, 1.0))

    def _curse_wave(self):
        if self._end_done or _PMBox is None:
            return
        targets = _pm_alive(self)
        if not targets:
            return
        for _ in range(2):
            try:
                t = targets[random.randrange(len(targets))]
                spaz = t.actor
                if not self._node_ok(spaz):
                    continue
                pos = spaz.node.position
                _PMBox(position=(pos[0] + random.uniform(-1.5, 1.5),
                                 pos[1] + 6.0,
                                 pos[2] + random.uniform(-1.5, 1.5)),
                       poweruptype='curse')
            except Exception:
                pass


# ---------------- Рандомные бомбы ----------------
# ba_meta export bascenev1.GameActivity
class RandomBombsMode(_KillsModeBase):
    name = 'Рандомные бомбы'
    description = ('Каждые несколько секунд у всех меняется тип бомб: '
                   'ледяные, липучки, ударные, динамит — кто что вытянет!')
    available_settings = (_pm_kills_settings(12)
                          + [bs.IntSetting('Интервал смены бомб (сек)',
                                           min_value=2, max_value=30, default=8)])

    # те же 4 легальных типа спаза
    _pool = ['normal', 'ice', 'sticky', 'impact']
    _type_names = {'normal': 'обычные', 'ice': 'ледяные', 'sticky': 'липучки',
                   'impact': 'ударные'}

    def __init__(self, settings):
        super().__init__(settings)
        self._swap_interval = self._read_int('Интервал смены бомб (сек)', 8, 2, 30)

    def _extra_on_begin(self):
        bs.timer(self._swap_interval, self._swap, repeat=True)
        notify('Рандомные бомбы: тип бомб у всех постоянно меняется!', (0.6, 1.0, 0.4))

    def _swap(self):
        if self._end_done:
            return
        new_type = random.choice(self._pool)
        for p in _pm_alive(self):
            try:
                spaz = p.actor
                if self._node_ok(spaz):
                    spaz.bomb_type = new_type
                    spaz.bomb_count = max(spaz.bomb_count, 3)
            except Exception:
                pass
        notify(f'У всех теперь бомбы: '
               f'{self._type_names.get(new_type, new_type)}!', (0.6, 1.0, 0.4))


# ============================================================
# ============ ЗИМНИЕ РЕЖИМЫ =================================
# ============================================================


def _pm_snow(owner=None):
    """Снегопад и холодное освещение: нода частиц + гарантированный фолбэк."""
    node = None
    try:
        gnode = bs.getactivity().globalsnode
        gnode.tint = (0.82, 0.88, 1.0)
        gnode.ambient_color = (0.72, 0.78, 0.95)
    except Exception:
        pass
    tex = None
    try:
        tex = bs.gettexture('white')
    except Exception:
        tex = None
    params = {'position': (0.0, 12.0, 0.0), 'size': 0.4, 'count': 300,
              'velocity': (0.0, -4.0, 0.0), 'gravity': (0.0, -0.8, 0.0),
              'color': (1.0, 1.0, 1.0, 1.0), 'opacity': 0.9, 'lifetime': 8.0,
              'rate': 40.0}
    if tex is not None:
        params['texture'] = tex
    try:
        node = bs.newnode('particles', attrs=params)
    except Exception:
        node = None

    def _flake_timer():
        try:
            box = getattr(bs.getactivity().globalsnode,
                          'area_of_interest_bounds', None)
            if box and len(box) >= 6:
                x0, z0, x1, z1 = box[0], box[2], box[3], box[5]
            else:
                x0, z0, x1, z1 = -10.0, -10.0, 10.0, 10.0
            pos = (random.uniform(x0, x1), 9.0, random.uniform(z0, z1))
            bs.emitfx(position=pos, velocity=(0.0, -2.5, 0.0), count=5,
                      scale=0.2, chunk_type='ice')
        except Exception:
            pass
    try:
        bs.timer(0.1, _flake_timer, repeat=True)
    except Exception:
        pass
    if owner is not None:
        try:
            owner._pm_snow_node = node
            owner._pm_snow_timer = _flake_timer
        except Exception:
            pass
    return node


# ---------------- Снежковый бой ----------------
# ba_meta export bascenev1.GameActivity
class SnowballFightMode(_KillsModeBase):
    name = 'Снежковый бой'
    description = ('У всех бесконечные ледяные бомбы! Кто соберёт больше '
                   'фрагов, тот и победил.')
    available_settings = _pm_kills_settings(15)

    def _extra_on_begin(self):
        self._pm_snow_node = _pm_snow(self)
        bs.timer(2.0, self._refill, repeat=True)
        notify('Снежковый бой! Ледяные бомбы у всех бесконечные!',
               (0.4, 0.8, 1.0))

    _pm_bot_bomb_type = 'ice'

    def spawn_player(self, player):
        spaz = super().spawn_player(player)
        try:
            spaz.bomb_type = 'ice'
        except Exception:
            pass
        return spaz

    def _refill(self):
        if self._end_done:
            return
        for p in _pm_alive(self):
            try:
                spaz = p.actor
                if self._node_ok(spaz):
                    spaz.bomb_type = 'ice'
                    spaz.bomb_count = max(spaz.bomb_count, 3)
            except Exception:
                pass
        try:
            for b in PM_BOTS.get('bots', []):
                if _pm_bot_alive(b):
                    b.bomb_type = 'ice'
                    b.bomb_count = max(getattr(b, 'bomb_count', 3), 3)
        except Exception:
            pass


# ---------------- Метель ----------------
# ba_meta export bascenev1.GameActivity
class BlizzardMode(_KillsModeBase):
    name = 'Метель'
    description = ('У всех ледяные бомбы, а метель каждые несколько секунд '
                   'замораживает случайного игрока!')
    available_settings = (_pm_kills_settings(15)
                          + [bs.IntSetting('Интервал метели (сек)',
                                           min_value=2, max_value=30,
                                           default=8)])

    def __init__(self, settings):
        super().__init__(settings)
        self._interval = self._read_int('Интервал метели (сек)', 8, 2, 30)

    def _extra_on_begin(self):
        self._pm_snow_node = _pm_snow(self)
        bs.timer(self._interval, self._blow, repeat=True)
        notify('Метель! Ледяные бомбы у всех, а холод налетает внезапно!',
               (0.4, 0.8, 1.0))

    def _blow(self):
        if self._end_done:
            return
        alive = _pm_alive(self)
        if not alive:
            return
        victim = random.choice(alive)
        try:
            spaz = victim.actor
            if self._node_ok(spaz):
                spaz.handlemessage(bs.FreezeMessage())

                def _thaw(s=spaz):
                    try:
                        if self._node_ok(s):
                            s.handlemessage(bs.ThawMessage())
                    except Exception:
                        pass
                bs.timer(3.0, _thaw)
                notify(f'Метель налетела на {victim.getname(full=False)}!',
                       (0.4, 0.8, 1.0))
        except Exception:
            pass


# ---------------- Ледяная королевская битва ----------------
# ba_meta export bascenev1.GameActivity
class FrostRoyaleMode(BattleRoyaleMode):
    name = 'Ледяная королевская битва'
    description = ('Зона сужается, а вне зоны — мороз: заморозка и урон. '
                   'Побеждает последняя выжившая команда!')
    available_settings = (BattleRoyaleMode.available_settings
                          + [bs.IntSetting('Интервал заморозки (сек)',
                                           min_value=1, max_value=20,
                                           default=2)])

    def __init__(self, settings):
        super().__init__(settings)
        self._freeze_every = self._read_int('Интервал заморозки (сек)',
                                            2, 1, 20)
        self._freeze_accum = 0.0

    def _extra_on_begin(self):
        super()._extra_on_begin()
        self._pm_snow_node = _pm_snow(self)
        notify('Ледяная королевская битва: вне зоны — мороз!',
               (0.4, 0.8, 1.0))

    def _zone_tick(self):
        if self._end_done:
            return
        self._freeze_accum += 0.5
        freeze_now = self._freeze_accum >= self._freeze_every
        if freeze_now:
            self._freeze_accum = 0.0
        dmg = self._dps * 0.5
        for p in _pm_alive(self):
            try:
                spaz = p.actor
                pos = spaz.node.position
                if math.hypot(pos[0] - self._cx,
                              pos[2] - self._cz) > self._radius:
                    spaz.hitpoints = max(0.0, spaz.hitpoints - dmg)
                    if freeze_now:
                        spaz.handlemessage(bs.FreezeMessage())
                    if spaz.hitpoints <= 0:
                        spaz.handlemessage(bs.DieMessage())
            except Exception:
                pass


def _pm_safe_drop_pos(x, z, margin=1.5, activity=None):
    """Зажимает точку сброса внутрь карты и поднимает объект НАД ЗЕМЛЁЙ.
    Высота считается от уровня земли ближайших точек спавна, а не от
    потолка обзора: на картах с платформами и ямами объекты больше не
    проваливаются под пол."""
    act = activity
    if act is None:
        try:
            act = bs.getactivity()
        except Exception:
            act = None
    if act is None:
        try:
            act = get_foreground()
        except Exception:
            act = None
    ground = None
    xs, zs = [], []
    try:
        pts = _pm_spawn_pts(act)
        if pts:
            xs = [p[0] for p in pts]
            zs = [p[2] for p in pts]
            ground = min(p[1] for p in pts)
    except Exception:
        pass
    try:
        box = act.globalsnode.area_of_interest_bounds
    except Exception:
        box = None
    if xs and zs:
        x = max(min(xs) - margin, min(x, max(xs) + margin))
        z = max(min(zs) - margin, min(z, max(zs) + margin))
    elif box and len(box) >= 6:
        x = max(box[0] + margin, min(x, box[3] - margin))
        z = max(box[2] + margin, min(z, box[5] - margin))
    if ground is not None:
        return x, z, ground + 4.0
    if box and len(box) >= 6:
        return x, z, min(8.0, max(2.0, box[4] - 1.0))
    return x, z, 8.0

# ---------------- Подарки Санты ----------------
# ba_meta export bascenev1.GameActivity
class SantaGiftsMode(_KillsModeBase):
    name = 'Подарки Санты'
    description = 'С неба сыплются подарки с бонусами! Подбирай и побеждай!'
    available_settings = (_pm_kills_settings(10)
                          + [bs.IntSetting('Интервал подарков (сек)',
                                           min_value=1, max_value=30,
                                           default=4)])

    def __init__(self, settings):
        super().__init__(settings)
        self._interval = self._read_int('Интервал подарков (сек)', 4, 1, 30)

    def _extra_on_begin(self):
        self._pm_snow_node = _pm_snow(self)
        bs.timer(self._interval, self._gift, repeat=True)
        notify('Подарки Санты падают с неба! Хватай быстрее!',
               (1.0, 0.3, 0.4))

    def _gift(self):
        if self._end_done or PowerupBox is None:
            return
        try:
            pts = _pm_spawn_pts(self)
            base = pts[random.randrange(len(pts))]
            ptype = random.choice(['triple_bombs', 'ice_bombs', 'impact_bombs',
                                   'sticky_bombs', 'land_mines', 'shield',
                                   'health', 'punch'])
            x = base[0] + random.uniform(-4.0, 4.0)
            z = base[2] + random.uniform(-3.0, 3.0)
            x, z, y = _pm_safe_drop_pos(x, z)
            PowerupBox(position=(x, y, z),
                       poweruptype=ptype).autoretain()
        except Exception:
            pass

# ---------------- Морозное минное поле ----------------
# ba_meta export bascenev1.GameActivity
class FrostMinefieldMode(MinefieldMode):
    name = 'Морозное минное поле'
    description = 'Мины плюс ледяной дождь — двойная зимняя угроза!'

    def _extra_on_begin(self):
        super()._extra_on_begin()
        self._pm_snow_node = _pm_snow(self)
        bs.timer(4.0, self._ice_rain, repeat=True)
        notify('Морозное минное поле: мины и ледяной дождь!', (0.4, 0.8, 1.0))

    def _ice_rain(self):
        if self._end_done or _PMBomb is None:
            return
        try:
            pts = _pm_spawn_pts(self)
            base = pts[random.randrange(len(pts))]
            sx, sz, sy = _pm_safe_drop_pos(base[0] + random.uniform(-4.0, 4.0),
                                           base[2] + random.uniform(-3.0, 3.0))
            _PMBomb(position=(sx, sy, sz), velocity=(0, -3, 0),
                    bomb_type='ice').autoretain()
        except Exception:
            pass


# ---------------- Снежный апокалипсис ----------------
# ba_meta export bascenev1.GameActivity
class SnowApocalypseMode(_LastManBase):
    name = 'Снежный апокалипсис'
    description = ('Арена завалена снегом: ледяные и обычные бомбы сыплются '
                   'без остановки. Побеждает последний выживший!')
    available_settings = _pm_time_settings(300)

    def _extra_on_begin(self):
        self._pm_snow_node = _pm_snow(self)
        bs.timer(1.5, self._snow_bombs, repeat=True)
        notify('Снежный апокалипсис! Держитесь подальше от падающих бомб!',
               (0.4, 0.8, 1.0))

    def _snow_bombs(self):
        if self._end_done or _PMBomb is None:
            return
        pts = _pm_spawn_pts(self)
        for _ in range(2):
            try:
                base = pts[random.randrange(len(pts))]
                sx, sz, sy = _pm_safe_drop_pos(
                    base[0] + random.uniform(-5.0, 5.0),
                    base[2] + random.uniform(-4.0, 4.0))
                _PMBomb(position=(sx, sy, sz), velocity=(0, -3, 0),
                        bomb_type=random.choice(['ice', 'ice', 'normal'])
                        ).autoretain()
            except Exception:
                pass


# ============================================================
# ============ ЗИМНИЙ СЛОЙ ПОВЕРХ СТАНДАРТНЫХ КАРТ =============
# Карты НЕ регистрируются заново и НЕ меняют имя: плагин добавляет
# стандартным картам зимнее оформление (снегопад + холодный свет).
# Управление: команда !зима (вкл/выкл), по умолчанию зима включена.

from bascenev1lib.maps import (
    Rampage, BigG, Bridgit, Courtyard, CragCastle, DoomShroom,
    FootballStadium, HockeyStadium, LakeFrigid, MonkeyFace, Roundabout,
    StepRightUp, ThePad, TipTop, TowerD, ZigZag, HappyThoughts)

WINTER_STATE = {'enabled': True}


def _pm_winterize(cls):
    """Оборачивает __init__ карты зимним слоем, не меняя её имя."""
    if getattr(cls, '_pm_winterized', False):
        return
    cls._pm_winterized = True
    orig_init = cls.__init__

    def _winter_init(self, *args, **kwargs):
        orig_init(self, *args, **kwargs)
        try:
            if WINTER_STATE['enabled']:
                self._pm_snow_node = _pm_snow(self)
        except Exception:
            pass

    cls.__init__ = _winter_init


_WINTER_APPLIED = []
for _wcls, _wname in ((Rampage, 'Rampage'), (BigG, 'Big G'),
                      (Bridgit, 'Bridgit'), (Courtyard, 'Courtyard'),
                      (CragCastle, 'Crag Castle'),
                      (DoomShroom, 'Doom Shroom'),
                      (FootballStadium, 'Football Stadium'),
                      (HockeyStadium, 'Hockey Stadium'),
                      (LakeFrigid, 'Lake Frigid'),
                      (MonkeyFace, 'Monkey Face'),
                      (Roundabout, 'Roundabout'),
                      (StepRightUp, 'Step Right Up'),
                      (ThePad, 'The Pad'), (TipTop, 'Tip Top'),
                      (TowerD, 'Tower D'), (ZigZag, 'Zig Zag'),
                      (HappyThoughts, 'Happy Thoughts')):
    try:
        _pm_winterize(_wcls)
        _WINTER_APPLIED.append(_wname)
    except Exception:
        pass

try:
    print(f'[winter] зимний слой наложен на {len(_WINTER_APPLIED)}/17 карт: '
          + ', '.join(_WINTER_APPLIED))
except Exception:
    pass





WINTER_MODES_INFO = [
    ('Снежковый бой', 'бесконечные ледяные бомбы'),
    ('Метель', 'ледяные бомбы и внезапные заморозки'),
    ('Ледяная королевская битва', 'сужающаяся зона и мороз вне её'),
    ('Подарки Санты', 'бонусы падают с неба как подарки'),
    ('Морозное минное поле', 'мины и ледяной дождь'),
    ('Снежный апокалипсис', 'лавина ледяных бомб, выжившие побеждают'),
]

WINTER_MAPS_INFO = [
    ('Rampage', 'Разлом'), ('Big G', 'Большой G'), ('Bridgit', 'Мостик'),
    ('Courtyard', 'Двор'), ('Crag Castle', 'Скальный замок'),
    ('Doom Shroom', 'Гриб'), ('Football Stadium', 'Футбольный стадион'),
    ('Hockey Stadium', 'Хоккейный стадион'), ('Lake Frigid', 'Стылое озеро'),
    ('Monkey Face', 'Обезьянья морда'), ('Roundabout', 'Развязка'),
    ('Step Right Up', 'Ступени'), ('The Pad', 'Пад'), ('Tip Top', 'Пик'),
    ('Tower D', 'Башня D'), ('Zig Zag', 'Зигзаг'),
    ('Happy Thoughts', 'Счастливые мысли')]



# ---------------- Справочник режимов ----------------
PLAYLIST_MODES_INFO = [
    ('Гонка вооружений', 'убийства улучшают бомбы'),
    ('Вампиризм', 'убийства возвращают здоровье'),
    ('Дождь бонусов', 'бонусы падают с неба'),
    ('Джаггернаут', 'титульный игрок копит очки команде'),
    ('Королевская битва', 'сужающаяся зона, последний выживший'),
    ('Минное поле', 'мины появляются по всей арене'),
    ('Один в обойме', 'одна ударная бомба на жизнь'),
    ('Огненный дождь', 'бомбы сыплются с неба'),
    ('Ледяная буря', 'ледяные бомбы и волны холода'),
    ('Динамитный апокалипсис', 'динамит падает с неба'),
    ('Липучковый хаос', 'бесконечные липучки'),
    ('Ударный шторм', 'бесконечные ударные бомбы'),
    ('Кулаки ярости', 'только перчатки, один удар — труп'),
    ('Тяжеловесы', 'много здоровья, щиты и перчатки'),
    ('Стоп-кадр', 'все замирают, кроме одного'),
    ('Щитовой переполох', 'постоянно восстанавливающиеся щиты'),
    ('Спидбол', 'ускорение и бесконечные бомбы'),
    ('Артиллерия', 'невидимые залпы по арене'),
    ('Царь горы', 'удержание жёлтого круга'),
    ('Армагеддон', 'динамит, мины и залпы разом'),
    ('Проклятый дождь', 'ящики проклятия падают с неба'),
    ('Рандомные бомбы', 'тип бомб у всех меняется каждые N секунд'),
]

PLAYLIST_MODES_INFO += WINTER_MODES_INFO

# ============ [PM] СТАТИСТИКА ИГРОКОВ И ГОЛОСОВАНИЯ КИК/КАРТЫ ============

PM_STATS_FILE = None


def _pm_stats_path():
    global PM_STATS_FILE
    if PM_STATS_FILE is None:
        PM_STATS_FILE = os.path.join(USER_DIR, 'pm_stats.json')
    return PM_STATS_FILE


def _pm_stats_load():
    try:
        with open(_pm_stats_path(), 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def _pm_stats_save(data):
    try:
        with open(_pm_stats_path(), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


def _pm_stats_bump(name, key, amount=1):
    if not name:
        return
    try:
        name = str(name)
        data = _pm_stats_load()
        ent = data.setdefault(name, {})
        if 'first' not in ent:
            try:
                import time
                ent['first'] = time.time()
            except Exception:
                pass
        ent[key] = ent.get(key, 0) + amount
        _pm_stats_save(data)
    except Exception:
        pass


def _pm_stats_setmax(name, key, val):
    if not name:
        return
    try:
        name = str(name)
        val = int(val)
        data = _pm_stats_load()
        ent = data.setdefault(name, {})
        if val > ent.get(key, 0):
            ent[key] = val
            _pm_stats_save(data)
    except Exception:
        pass


def _pm_stats_record(killer_name, victim_name):
    try:
        _pm_stats_bump(victim_name, 'd')
        if killer_name and killer_name != victim_name:
            _pm_stats_bump(killer_name, 'k')
    except Exception:
        pass


def _pm_get_player_name(p):
    try:
        return p.getname(full=False)
    except Exception:
        pass
    try:
        return p.getname()
    except Exception:
        pass
    return getattr(getattr(p, 'character', None), 'name', None)


def _pm_stats_record_end(scores):
    """Финиш матча: всем игрокам +игра, лидерам по очкам +победа."""
    try:
        data = _pm_stats_load()
        name_team = {}
        try:
            act = bs.getactivity()
            players = list(getattr(act, 'players', []) or [])
        except Exception:
            players = []
        for p in players:
            nm = _pm_get_player_name(p)
            if not nm:
                continue
            nm = str(nm)
            try:
                name_team[nm] = getattr(p, 'team', None)
            except Exception:
                name_team[nm] = None
        top = max(scores.values()) if scores else None
        for nm in name_team:
            ent = data.setdefault(nm, {})
            ent['games'] = ent.get('games', 0) + 1
        if top is not None:
            for nm, team in name_team.items():
                try:
                    if team is not None and scores.get(team) == top:
                        data.setdefault(nm, {})['wins'] = \
                            data.setdefault(nm, {}).get('wins', 0) + 1
                except Exception:
                    pass
        _pm_stats_save(data)
    except Exception:
        pass


def _pm_stats_line(name, ent):
    k = ent.get('k', 0)
    d = ent.get('d', 0)
    w = ent.get('wins', 0)
    g = ent.get('games', 0)
    kd = ('%.2f' % (k / d)) if d else str(k)
    return (f'{name}: фраги {k}, смерти {d}, K/D {kd}, '
            f'побед {w}, игр {g}')


def _pm_cmd_stats(query):
    data = _pm_stats_load()
    if not query:
        notify('Формат: !стат <ник>')
        return
    low = str(query).lower()
    best = None
    best_len = -1
    for name in data:
        nl = name.lower()
        if nl == low:
            best = name
            break
        if low in nl and len(nl) > best_len:
            best, best_len = name, len(nl)
    if best is None:
        notify(f'Статистика «{query}» не найдена. Учёт ведётся с момента установки плагина.', (1.0, 0.6, 0.2))
        return
    notify(_pm_stats_line(best, data[best]))


def _pm_cmd_me(sender_name, sender_role):
    if not sender_name:
        notify('Не смог определить, кто ты. Напиши !стат <ник>.', (1.0, 0.6, 0.2))
        return
    data = _pm_stats_load()
    low = str(sender_name).lower()
    best = None
    best_len = -1
    for name in data:
        nl = name.lower()
        if nl == low:
            best = name
            break
        if low in nl and len(nl) > best_len:
            best, best_len = name, len(nl)
    if best is None:
        notify('Статистики за всё время ещё нет — сыграй матч, и я всё запомню!',
               (1.0, 0.6, 0.2))
        return
    ent = data[best]
    k = ent.get('k', 0)
    d = ent.get('d', 0)
    g = ent.get('games', 0)
    w = ent.get('wins', 0)
    kd = ('%.2f' % (k / d)) if d else str(k)
    place = 1
    for n, e2 in data.items():
        if n != best and e2.get('k', 0) > k:
            place += 1
    since = ''
    first = ent.get('first')
    if first:
        try:
            import time
            days = int((time.time() - float(first)) // 86400)
            if days <= 0:
                since = 'в игре с сегодняшнего дня'
            else:
                since = 'в игре уже ' + str(days) + ' дн.'
        except Exception:
            pass
    rl = str(sender_role) if sender_role else 'без роли'
    notify('=== ПРОФИЛЬ: ' + best + ' | роль: ' + rl + ' ===', (0.5, 0.9, 1.0))
    notify('Фраги ' + str(k) + ' | смерти ' + str(d) + ' | K/D ' + str(kd) +
           ' | побед ' + str(w) + ' | игр ' + str(g) +
           ' | рекорд серии ' + str(ent.get('beststreak', 0)) +
           ' | №' + str(place) + ' в топе' +
           ((' | ' + since) if since else ''), (0.5, 0.9, 1.0))


def _pm_cmd_top():
    data = _pm_stats_load()
    top = sorted(data.items(),
                 key=lambda kv: (-kv[1].get('k', 0), -kv[1].get('games', 0)))[:5]
    if not top:
        notify('Статистика пока пустая — сыграйте матч!')
        return
    notify('ТОП-5 фрагов: ' + '; '.join(
        f'{i + 1}. {n} ({e.get("k", 0)})' for i, (n, e) in enumerate(top)))

# ===== [PM] ИИ-КОММЕНТАТОР =====
PM_AI = {"enabled": False, "sovetnik": False, "analitik": False,
         "quiz_on": False, "pred_on": False, "referee": False,
         "boss_on": False, "quest_on": False, "chaos_on": False,
         "oracle_on": False,
         "streaks": {}, "tip_i": 0, "act_id": None,
         "tips_i": 0, "sovetnik_t": 0.0, "quiz_t": 0.0,
         "boss_t": 0.0, "quest_t": 0.0, "chaos_t": 0.0,
         "score": {}, "hooked": False}
PM_AI["overlay"] = True  # True: ИИ-тексты идут как объявления на экране (без имени); False: как раньше, в чат
AI_SYNC_PREFIX = "!ии#sync"


def ai_notify(text, color=(0.6, 1.0, 0.7)):
    """Объявление ИИ без имени отправителя: надпись на экране вместо чата."""
    try:
        RECENT_PLUGIN_TEXTS.add(text)
        if len(RECENT_PLUGIN_TEXTS) > 80:
            RECENT_PLUGIN_TEXTS.clear()
            RECENT_PLUGIN_TEXTS.add(text)
    except Exception:
        pass
    if PM_AI.get("overlay", True):
        try:
            babase.screenmessage(text, color=color)
        except Exception:
            pass
        return
    try:
        bs.chatmessage(text)
    except Exception:
        pass
    try:
        babase.screenmessage(text, color=color)
    except Exception:
        pass


def _pm_ai_sync_flag(key):
    """Рассылает состояние ИИ-фичи всем устройствам, где стоит этот мод."""
    try:
        bs.chatmessage(AI_SYNC_PREFIX + " " + str(key) + (" 1" if PM_AI.get(key) else " 0"))
    except Exception:
        pass

PM_SESSION = {"kills": {}, "deaths": {}, "first_dead": None,
              "best": {}, "names": {}}

PM_QUIZ = {"q": None, "answer": None, "deadline": 0.0, "n": 0}
PM_PRED = {"pick": None, "admitted": False}
PM_ORACLE = {"pick": None}
PM_BOSS = {"bot": None, "spaz": None, "set": None, "killer": None,
           "down": False}
PM_QUEST = {"active": False, "kind": None, "target": 0, "have": 0,
            "deadline": 0.0, "done": False, "leader": None}
PM_BOTS = {"count": 0, "bots": [], "level": "норм", "set": None,
           "beat": False, "score": {}, "names": {}, "deaths": 0,
           "team": None, "throw": None}

_PM_BOTS_CFG = None


def _pm_bots_cfg_path():
    global _PM_BOTS_CFG
    if _PM_BOTS_CFG is None:
        _PM_BOTS_CFG = os.path.join(USER_DIR, "pm_bots.json")
    return _PM_BOTS_CFG


def _pm_bots_save():
    try:
        with open(_pm_bots_cfg_path(), "w", encoding="utf-8") as f:
            json.dump({"count": PM_BOTS["count"], "level": PM_BOTS["level"]}, f)
    except Exception:
        print("[plugin] НЕ УДАЛОСЬ СОХРАНИТЬ НАСТРОЙКИ БОТОВ:")
        print(traceback.format_exc())


def _pm_bots_load():
    # Автоспавн ботов в начале игры отключён: боты появляются только
    # по команде !боты N или кнопками в админ-меню.
    PM_BOTS["count"] = 0


def _pm_in_match(act):
    """True, если активность — игровой матч (есть карта). В лобби map нет."""
    try:
        return getattr(act, 'map', None) is not None
    except Exception:
        return False


def _pm_bots_autospawn():
    if PM_BOTS["count"] <= 0:
        return
    act = get_foreground()
    if act is None or not _pm_in_match(act):
        return
    alive = [b for b in PM_BOTS["bots"] if _pm_bot_alive(b)]
    PM_BOTS["bots"] = alive
    need = PM_BOTS["count"] - len(alive)
    if need > 0:
        if _pm_bots_spawn(need):
            notify(f"Добавлено ботов: {need}. Всего: {PM_BOTS['count']}.", (0.4, 0.9, 1.0))


_pm_bots_load()

# ===== БОТЫ КАК ИГРОКИ: имена, счёт, виртуальная команда =====
_PM_BOT_RU_NAMES = {'BomberSpazBot': 'Бомбер', 'BrawlerSpazBot': 'Драчун',
                    'ChargerSpazBot': 'Таран', 'ExplodeySpazBot': 'Штурмовик',
                    'StickyBomberSpazBot': 'Липучка', 'ProspectorSpazBot': 'Сапёр',
                    'TriggerSpazBot': 'Стрелок'}
_PM_BOT_TEAM_SEQ = [90001]


class _PMBotTeam:
    """Виртуальная команда ОДНОГО бота: 1 бот = 1 строка табло."""

    def __init__(self, name='ИИ-боты'):
        self.id = _PM_BOT_TEAM_SEQ[0]
        _PM_BOT_TEAM_SEQ[0] += 1
        self.name = name or 'ИИ-боты'
        self.color = (0.7, 0.4, 1.0)
        self.customdata = {}


def _pm_bot_team():
    tm = PM_BOTS.get('team')
    if tm is None:
        tm = _PMBotTeam()
        PM_BOTS['team'] = tm
    return tm


def _pm_bot_name(bot):
    """Стабильное русское имя бота внутри сессии."""
    try:
        names = PM_BOTS.setdefault('names', {})
        key = id(bot)
        if key in names:
            return names[key]
        base = _PM_BOT_RU_NAMES.get(type(bot).__name__, 'Бот')
        nm = '{}-{}'.format(base, len(names) + 1)
        names[key] = nm
        return nm
    except Exception:
        return 'Бот'


def _pm_sb_set(act, team, score, max_score, countdown=False, flash=False):
    """Обновление строки бота на табло.

    Обходит две ловушки ванильного Scoreboard:
    1) создание строки требует контекста активности (иначе ContextError);
    2) set_team_value падает с AssertionError на повторном вызове.
    Если строка уже есть — обновляем её напрямую.
    """
    try:
        sb = getattr(act, '_scoreboard', None)
        if sb is None:
            return
        entries = getattr(sb, '_entries', None)
        ent = entries.get(team.id) if isinstance(entries, dict) else None
        if ent is not None:
            try:
                ent.set_value(score=score, max_score=max_score,
                              countdown=countdown, flash=flash,
                              show_value=True)
            except Exception:
                pass
            return
        # свежая строка: убираем устаревшую метку прежнего табло
        try:
            store = getattr(type(sb), '_ENTRYSTORENAME', None)
            if store is not None:
                team.customdata.pop(store, None)
        except Exception:
            pass
        try:
            with act.context:
                sb.set_team_value(team, score, max_score,
                                  countdown=countdown)
        except Exception:
            pass
    except Exception:
        pass


def _pm_scoreboard_kind(act):
    """Вид табло для режима: фраги, смерти или время удержания."""
    gnm = type(act).__name__
    if gnm in ('ChosenOneGame', 'KeepAwayGame'):
        mx = getattr(act, '_chosen_one_time', None) \
            or getattr(act, '_hold_time', None)
        return 'timeheld', mx
    if (getattr(act, '_kills_to_win', None)
            or getattr(act, '_score_to_win', None)
            or gnm in _VANILLA_KILL_GAMES):
        return 'kills', getattr(act, '_kills_to_win', None) \
            or getattr(act, '_score_to_win', None)
    return 'deaths', None


def _pm_timeheld_left(act, nm):
    """Остаток времени до победы для строки бота (timeheld)."""
    mx = int(getattr(act, '_chosen_one_time', 0)
             or getattr(act, '_hold_time', 0) or 0)
    if type(act).__name__ == 'ChosenOneGame':
        if PM_BOTS.get('chosen') == nm:
            return int(PM_BOTS.get('chosen_left', mx))
        return mx  # не избранные боты стоят на полном остатке
    held = float(PM_BOTS.get('held', {}).get(nm, 0.0))
    return max(0, int(round(mx - held)))


def _pm_bot_scoreboard_setup(act, kind, max_score):
    """Регистрируем строки ботов в таблице очков: 1 бот = 1 строка."""
    try:
        if PM_BOTS.get('count', 0) <= 0:
            return
        sb = getattr(act, '_scoreboard', None)
        if sb is None:
            return
        if kind == 'timeheld':
            for b in list(PM_BOTS.get('bots', [])):
                try:
                    nm = _pm_bot_name(b)
                    t = getattr(b, '_pm_team', None)
                    if t is not None:
                        rem = int(getattr(act, '_chosen_one_time', 0)
                                  or getattr(act, '_hold_time', 0) or 0)
                        _pm_sb_set(act, t, rem, max_score, countdown=True)
                except Exception:
                    pass
        elif kind == 'kills':
            teams = PM_BOTS.setdefault('teams', {})
            score = PM_BOTS.get('score', {})
            for b in list(PM_BOTS.get('bots', [])):
                try:
                    nm = _pm_bot_name(b)
                    t = getattr(b, '_pm_team', None)
                    if t is not None:
                        teams[nm] = t
                        _pm_sb_set(act, t, score.get(nm, 0), max_score)
                except Exception:
                    pass
        else:
            _pm_sb_set(act, _pm_bot_team(), PM_BOTS.get('deaths', 0),
                       max_score)
    except Exception:
        pass


def _pm_bot_scoreboard_update(act, kind, max_score):
    try:
        sb = getattr(act, '_scoreboard', None)
        if sb is None:
            return
        if kind == 'timeheld':
            for b in list(PM_BOTS.get('bots', [])):
                try:
                    nm = _pm_bot_name(b)
                    t = getattr(b, '_pm_team', None)
                    if t is not None:
                        _pm_sb_set(act, t, _pm_timeheld_left(act, nm),
                                   max_score, countdown=True)
                except Exception:
                    pass
        elif kind == 'kills':
            teams = PM_BOTS.setdefault('teams', {})
            score = PM_BOTS.get('score', {})
            for nm, val in list(score.items()):
                t = teams.get(nm)
                if t is not None:
                    _pm_sb_set(act, t, val, max_score)
            for b in list(PM_BOTS.get('bots', [])):
                try:
                    nm = _pm_bot_name(b)
                    t = getattr(b, '_pm_team', None)
                    if t is not None and nm not in teams:
                        teams[nm] = t
                        _pm_sb_set(act, t, score.get(nm, 0), max_score)
                except Exception:
                    pass
        else:
            _pm_sb_set(act, _pm_bot_team(), PM_BOTS.get('deaths', 0),
                       max_score)
    except Exception:
        print('[plugin] ОШИБКА ОБНОВЛЕНИЯ ТАБЛИЦЫ БОТОВ:')
        print(traceback.format_exc())


def _pm_bot_credit_kill(bot, act=None):
    """Фраг конкретному боту: своя строка табло + проверка победы ботов."""
    try:
        name = _pm_bot_name(bot)
        sc = PM_BOTS.setdefault('score', {})
        sc[name] = sc.get(name, 0) + 1
        try:
            print('[plugin] ОЧКО ЗАЧТЕНО боту: {} | счёт бота: {}'.format(
                name, sc[name]))
        except Exception:
            pass
        if act is None:
            act = get_foreground()
        if act is not None:
            try:
                team = PM_BOTS.get('teams', {}).get(name) \
                    or getattr(bot, '_pm_team', None)
                kind, mx = _pm_scoreboard_kind(act)
                if team is not None:
                    _pm_sb_set(act, team, sc[name], mx,
                               countdown=(kind == 'timeheld'))
            except Exception:
                pass
        if isinstance(act, _KillsModeBase) and not getattr(act, '_end_done', True):
            act._pm_bot_kills = getattr(act, '_pm_bot_kills', 0) + 1
            try:
                if act._pm_bot_kills >= act._kills_to_win:
                    notify('ИИ-боты победили!', (0.8, 0.4, 1.0))
                    act._finish({})
            except Exception:
                pass
        elif act is not None and type(act).__name__ in _VANILLA_KILL_GAMES \
                and not getattr(act, '_gameover', False):
            stw = getattr(act, '_score_to_win', None)
            if stw and sc[name] >= stw:
                notify('ИИ-боты победили!', (0.8, 0.4, 1.0))
                try:
                    endg = getattr(act, 'end_game', None)
                    if endg is not None:
                        bs.timer(0.5, endg)
                except Exception:
                    pass
        return name
    except Exception:
        return None


class _PMBotKiller:
    """Обёртка бота-убийцы для следа попаданий (бот — не игрок)."""
    __slots__ = ('_pm_bot_owner',)

    def __init__(self, bot):
        self._pm_bot_owner = bot


def _pm_bot_from_hit(msg):
    """Опознать бота по узлу источника попадания (взрыв/удар бота)."""
    try:
        nd = getattr(msg, 'source_node', None)
        if nd is None:
            return None
        try:
            nd_id = nd.id
        except Exception:
            return None
        for b in PM_BOTS.get('bots', []):
            for nd2 in (getattr(b, 'node', None),):
                if nd2 is None:
                    continue
                try:
                    if nd2.id == nd_id:
                        return _PMBotKiller(b)
                except Exception:
                    continue
        try:
            ow = PM_BOTS.get('bombowners', {}).get(nd_id)
            if ow is not None:
                return _PMBotKiller(ow)
        except Exception:
            pass
        return None
    except Exception:
        return None


def _pm_bot_maybe_kill_credit(dead):
    """Если рядом с погибшим человеком был наш бот — фраг ему (все режимы)."""
    try:
        if PM_BOTS.get('count', 0) <= 0:
            try:
                print('[plugin] ФРАГ БОТУ: счётчик ботов пуст (count=0)')
            except Exception:
                pass
            return None
        sp = getattr(dead, 'actor', None)
        try:
            if getattr(sp, '_pm_bot_frag_done', False):
                return None
        except Exception:
            pass
        pos = getattr(getattr(sp, 'node', None), 'position', None)
        if pos is None:
            try:
                print('[plugin] ФРАГ БОТУ: позиция погибшего недоступна')
            except Exception:
                pass
            return None
        # 1) точный след: бот ударил или подорвал человека
        try:
            att = getattr(sp, '_pm_last_hit_by', None)
            if att is not None and babase.apptime() - att[1] < 6.0:
                bot = getattr(att[0], '_pm_bot_owner', None) \
                    if att[0] is not None else None
                if bot is not None and _pm_bot_alive(bot):
                    try:
                        sp._pm_bot_frag_done = True
                    except Exception:
                        pass
                    name = _pm_bot_credit_kill(bot)
                    try:
                        print('[plugin] канал: точный след удара')
                    except Exception:
                        pass
                    return name
        except Exception:
            print('[plugin] ОШИБКА СЛЕДА БОТА-УБИЙЦЫ:')
            print(traceback.format_exc())
        # 2) свежий бросок бомбы ботом (лёд бьёт издалека)
        thr = PM_BOTS.get('throw')
        if thr is not None:
            try:
                tb, tt = thr
                if _pm_bot_alive(tb) and (babase.apptime() - tt) < 4.0:
                    try:
                        sp._pm_bot_frag_done = True
                    except Exception:
                        pass
                    name = _pm_bot_credit_kill(tb)
                    try:
                        print('[plugin] канал: свежий бросок бота')
                    except Exception:
                        pass
                    return name
            except Exception:
                print('[plugin] ОШИБКА УЧЁТА БРОСКА БОТА:')
                print(traceback.format_exc())
        # 3) ближайший живой бот (радиус расширен до 12 м)
        best, best_d = None, 12.0
        for b in PM_BOTS.get('bots', []):
            if not _pm_bot_alive(b):
                continue
            bp = getattr(getattr(b, 'node', None), 'position', None)
            if bp is None:
                continue
            d = ((bp[0] - pos[0]) ** 2 + (bp[1] - pos[1]) ** 2 +
                 (bp[2] - pos[2]) ** 2) ** 0.5
            if d < best_d:
                best, best_d = b, d
        if best is None:
            try:
                print('[plugin] ФРАГ БОТУ: ботов рядом нет (радиус 12 м)')
            except Exception:
                pass
            return None
        try:
            sp._pm_bot_frag_done = True
        except Exception:
            pass
        name = _pm_bot_credit_kill(best)
        try:
            print('[plugin] канал: ближайший бот, {:.1f} м'.format(best_d))
        except Exception:
            pass
        return name
    except Exception:
        print('[plugin] ОШИБКА УЧЁТА ФРАГА БОТУ:')
        print(traceback.format_exc())
        return None


def _pm_spazbot_died_msg():
    """Ленивый резолв класса SpazBotDiedMessage (у SpazBot свой модуль)."""
    global _PM_SBD_MSG
    try:
        if _PM_SBD_MSG is None:
            from bascenev1lib.actor.spazbot import SpazBotDiedMessage as _m
            _PM_SBD_MSG = _m
    except Exception:
        _PM_SBD_MSG = False
    return _PM_SBD_MSG or None


def _pm_bot_credit_nearest_bot(pos, radius=6.0):
    """Бот убил бота и убийцу не видно — фраг ближайшему живому боту."""
    try:
        if PM_BOTS.get('count', 0) <= 0:
            return
        best, bd = None, radius
        for b in PM_BOTS.get('bots', []):
            if not _pm_bot_alive(b):
                continue
            bp = getattr(getattr(b, 'node', None), 'position', None)
            if bp is None:
                continue
            d = ((bp[0] - pos[0]) ** 2 + (bp[1] - pos[1]) ** 2 +
                 (bp[2] - pos[2]) ** 2) ** 0.5
            if d < bd:
                best, bd = b, d
        if best is not None:
            _pm_bot_credit_kill(best)
    except Exception:
        pass


def _pm_bot_prune_and_credit():
    """Погибшие боты: запись смерти, фраг убийце-человеку, конец матча."""
    try:
        if PM_BOTS.get('count', 0) <= 0:
            return
        bots = PM_BOTS.get('bots', [])
        dead_bots = [b for b in bots if not _pm_bot_alive(b)]
        if not dead_bots:
            return
        PM_BOTS['bots'] = [b for b in bots if _pm_bot_alive(b)]
        act = get_foreground()
        for b in dead_bots:
            if getattr(b, '_pm_bot_removed', False):
                continue
            if getattr(b, '_pm_bot_credited', False):
                continue
            if act is not None:
                try:
                    act._pm_bot_deaths = getattr(act, '_pm_bot_deaths', 0) + 1
                except Exception:
                    pass
            nm = _pm_bot_name(b)
            kname = None
            kpl = None
            att = getattr(b, '_pm_last_hit_by', None)
            try:
                lp = getattr(b, 'last_player_attacked_by', None)
                lat = getattr(b, 'last_attacked_time', None)
                if lp is not None and lat is not None and \
                        babase.apptime() - lat < 4.0:
                    kpl = lp
            except Exception:
                kpl = None
            if kpl is None:
                try:
                    if att is not None and babase.apptime() - att[1] < 5.0:
                        kpl = att[0]
                except Exception:
                    kpl = None
            try:
                if kpl is not None:
                    kname = _pm_ai_name(kpl)
            except Exception:
                kname = None
            PM_BOTS['deaths'] = PM_BOTS.get('deaths', 0) + 1
            _pm_sess_record(kname, nm)
            # убийца-человек получает фраг как за игрока
            if kpl is not None and act is not None:
                try:
                    if isinstance(act, _KillsModeBase) and not act._end_done:
                        with act.context:
                            act._kills[kpl] = act._kills.get(kpl, 0) + 1
                            try:
                                act._scoreboard.set_team_value(
                                    kpl.team, act._team_kills(kpl.team),
                                    act._kills_to_win)
                            except Exception:
                                pass
                except Exception:
                    pass
        if isinstance(act, _LastManBase) and not getattr(act, '_end_done', True):
            try:
                with act.context:
                    _pm_bot_scoreboard_update(act, 'deaths', None)
                    bs.timer(0.5, act._check_last)
            except Exception:
                pass
    except Exception:
        print('[plugin] ОШИБКА УЧЁТА СМЕРТЕЙ БОТОВ:')
        print(traceback.format_exc())


_PM_AI_KILL_LINES = [
    '{k} отправляет {v} в ангар!',
    '{v} выдержал удар... нет, не выдержал. Работа {k}!',
    '{k} разрывает {v} на детали!',
    'Аккуратно! {k} снял {v} одним движением.',
    '{k} — тишина в чате. {v} уже всё понял.',
]
_PM_AI_STREAK_LINES = [
    '{name} в огне — уже {n} фрагов подряд!',
    '{name} не тормозит: {n} фрагов за серию!',
    'Сигнал тревоги: {name} набрал {n} фрагов подряд!',
]
_PM_AI_TIPS = [
    'Совет дня: ударная бомба взрывается после отскока — кидай под ноги, но не под свои.',
    'Совет дня: подбирай бонусы до того, как их подберут за тебя. Из пушки.',
    'Совет дня: прыжок + удар в воздухе сбивает захват.',
    'Совет дня: ледяная бомба замораживает спаз — окно на добивание.',
    'Совет дня: липучка на спазе — это полсекунды паники для жертвы.',
]
_PM_AI_SOV_NEW = [
    '{n}: сейчас лучше играть от краёв — наберёшь счёт по фрагам спокойнее.',
    '{n}: не беги на бонус на глазах у противника — это классическая ловушка.',
]
_PM_AI_SOV_MID = [
    '{n}: баланс фрагов ровный — попробуй играть вторым номером за спиной союзника.',
    '{n}: держи пару бомб про запас и не выбрасывай обе в одну цель.',
]
_PM_AI_SOV_TOP = [
    '{n}: у тебя лучшая статистика — тебя будут искать. Меняй позицию после каждого фрага.',
    '{n}: топишь — значит, тебя боятся. Дави темп, пока они плана не собрали.',
]
_PM_AI_JUDGE_LINES = [
    'Судья: фол! {n} уходит сам — засчитано как самоубийство.',
    'Судья: {n} решил, что с клавиатуры лучше. Фол!',
    'Судья: {n} покинул карту по собственной инициативе. Фол!',
]
_PM_AI_JUDGE_LINES2 = [
    'Судья: фол за огонь по своим! {n} и {k} — минус очко командному духу.',
]
_PM_QUEST_TASKS = [
    ("фраги", 'КВЕСТ ИИ: кто первым сделает {n} фрага(ов) за {t} сек — приз!'),
    ("серия", 'КВЕСТ ИИ: кто первым соберёт серию из {n} фрагов подряд за {t} сек — приз!'),
]
_PM_CHAOS_EVENTS = ['tnt', 'ice', 'powerup']


def _pm_ai_set_feat(key, on_label, off_label):
    PM_AI[key] = not PM_AI[key]
    _pm_ai_sync_flag(key)
    notify(on_label + ': ' + ('включён' if PM_AI[key] else 'выключен'),
           (0.5, 0.9, 1.0) if PM_AI[key] else (1.0, 0.6, 0.2))


def _pm_ai_status():
    def _s(v):
        return 'вкл' if v else 'выкл'
    ov = 'на экране (без имени)' if PM_AI.get('overlay', True) else 'в чате'
    notify('ИИ: комментатор ' + _s(PM_AI.get('enabled')) +
           '; советник ' + _s(PM_AI.get('sovetnik')) +
           '; аналитик ' + _s(PM_AI.get('analitik')) +
           '; викторина ' + _s(PM_AI.get('quiz_on')) +
           '; прогноз ' + _s(PM_AI.get('pred_on')), (0.5, 0.9, 1.0))
    notify('ИИ: судья ' + _s(PM_AI.get('referee')) +
           '; босс ' + _s(PM_AI.get('boss_on')) +
           '; квесты ' + _s(PM_AI.get('quest_on')) +
           '; хаос ' + _s(PM_AI.get('chaos_on')) +
           '; оракул ' + _s(PM_AI.get('oracle_on')) +
           '; вывод: ' + ov, (0.5, 0.9, 1.0))


def _pm_ai_toggle(arg1=None):
    _pm_ai_set_feat('enabled', 'ИИ-комментатор', '')


def _pm_ai_name(pl, fb='игрок'):
    try:
        nm = pl.getname(full=False)
        if nm:
            return nm
    except Exception:
        pass
    return fb



def _pm_spaz_alive(sp):
    if sp is None:
        return False
    f = getattr(sp, 'is_alive', None)
    if f is not None:
        try:
            return bool(f())
        except Exception:
            return False
    try:
        return float(getattr(sp, 'hitpoints', 0)) > 0
    except Exception:
        return False


def _pm_alive_humans(act):
    out = []
    try:
        for p in act.players:
            try:
                if _pm_spaz_alive(getattr(p, 'actor', None)):
                    out.append(p)
            except Exception:
                continue
    except Exception:
        print('[plugin] ОШИБКА ПОДСЧЁТА ЖИВЫХ:')
        print(traceback.format_exc())
    return out


def _pm_reward_player(pl):
    try:
        sp = getattr(pl, 'actor', None)
        if sp is not None:
            sp.handlemessage(bs.PowerupMessage(poweruptype='health'))
            sp.handlemessage(bs.PowerupMessage(poweruptype='shield'))
            return True
    except Exception:
        print('[plugin] ОШИБКА НАГРАДЫ ИИ:')
        print(traceback.format_exc())
    return False


def _pm_epoch_switch(aid):
    if aid == PM_AI.get('act_id'):
        return
    PM_AI['act_id'] = aid
    if aid is None:
        return
    prev = PM_AI.pop('_prev_sess', None)
    if prev is None:
        prev = dict(PM_SESSION)
    try:
        if prev.get('kills') or prev.get('deaths'):
            if PM_AI.get('analitik'):
                _pm_analitik_report(prev)
            if PM_AI.get('pred_on'):
                _pm_pred_admit(prev)
            if PM_AI.get('oracle_on'):
                _pm_oracle_admit(prev)
    except Exception:
        print('[plugin] ОШИБКА ОТЧЁТА МАТЧА:')
        print(traceback.format_exc())
    PM_SESSION.update(kills={}, deaths={}, first_dead=None, best={})
    PM_AI['streaks'] = {}
    PM_AI['duel_announced'] = False
    # счёт ботов обнуляется вместе со счётом людей, команда — новая
    PM_BOTS['team'] = None
    PM_BOTS['score'] = {}
    PM_BOTS['deaths'] = 0
    try:
        act = get_foreground()
        if act is not None:
            if PM_AI.get('pred_on'):
                _pm_pred_start(act)
            if PM_AI.get('oracle_on'):
                _pm_oracle_start(act)
    except Exception:
        pass


def _pm_session():
    act = get_foreground()
    aid = id(act) if act is not None else None
    try:
        _pm_epoch_switch(aid)
    except Exception:
        pass
    return PM_SESSION


def _pm_sess_record(kn, vn):
    s = PM_SESSION
    if kn:
        s["kills"][kn] = s["kills"].get(kn, 0) + 1
        PM_AI["streaks"][kn] = PM_AI["streaks"].get(kn, 0) + 1
        st = PM_AI["streaks"][kn]
        if st > s["best"].get(kn, 0):
            s["best"][kn] = st
            try:
                _pm_stats_setmax(kn, 'beststreak', st)
            except Exception:
                pass
    if vn:
        s["deaths"][vn] = s["deaths"].get(vn, 0) + 1
        PM_AI["streaks"][vn] = 0
    if s["first_dead"] is None and vn:
        s["first_dead"] = vn


def _pm_ai_commentate(killer, dead):
    kn = _pm_ai_name(killer)
    vn = _pm_ai_name(dead)
    _pm_sess_record(kn, vn)
    st = PM_AI["streaks"].get(kn, 0)
    if st >= 3 and st % 3 == 0:
        ai_notify(random.choice(_PM_AI_STREAK_LINES).format(name=kn, n=st),
               (1.0, 0.7, 0.2))
    elif random.random() < 0.55:
        ai_notify(random.choice(_PM_AI_KILL_LINES).format(k=kn, v=vn),
               (0.9, 0.9, 0.7))
    # квест «фраги» и «серия»
    _pm_quest_progress(kn, st)


def _pm_referee_maybe(dead, killer=None):
    if not PM_AI["referee"] or dead is None:
        return
    vn = _pm_ai_name(dead)
    if killer is not None and killer is not dead:
        try:
            if killer.team is not dead.team:
                return
        except Exception:
            pass
        if random.random() < 0.5:
            ai_notify(random.choice(_PM_AI_JUDGE_LINES2).format(n=vn, k=_pm_ai_name(killer)),
                   (1.0, 0.85, 0.2))
        return
    if random.random() < 0.45:
        ai_notify(random.choice(_PM_AI_JUDGE_LINES).format(n=vn),
               (1.0, 0.85, 0.2))


def _pm_ai_kill(killer, dead, spaz=None):
    if spaz is None:
        try:
            spaz = getattr(dead, 'actor', None)
        except Exception:
            spaz = None
    if spaz is not None:
        try:
            spaz._pm_ai_commented = True
        except Exception:
            pass
    if killer is None or killer is dead:
        _pm_sess_record(None, _pm_ai_name(dead))
        _pm_referee_maybe(dead, None)
        return
    try:
        if killer.team is dead.team:
            _pm_sess_record(_pm_ai_name(killer), _pm_ai_name(dead))
            _pm_referee_maybe(dead, killer)
            return
    except Exception:
        pass
    _pm_sess_record(_pm_ai_name(killer), _pm_ai_name(dead))
    if PM_AI["enabled"]:
        _pm_ai_commentate(killer, dead)


def _pm_ai_duel_check():
    act = get_foreground()
    if act is None:
        return
    try:
        alive = [p for p in act.players
                 if _pm_spaz_alive(getattr(p, 'actor', None))]
    except Exception:
        return
    if len(alive) == 2 and len(act.players) > 2:
        if not PM_AI.get("duel_announced"):
            PM_AI["duel_announced"] = True
            a = _pm_ai_name(alive[0])
            b = _pm_ai_name(alive[1])
            ai_notify('ИИ: финальная дуэль — {} против {}! Победитель забирает всё!'.format(a, b),
                   (1.0, 0.8, 0.2))
    else:
        PM_AI["duel_announced"] = False


# ===== ИИ-СОВЕТНИК =====
def _pm_sovetnik_for(name):
    s = PM_SESSION
    k = s["kills"].get(name, 0)
    d = s["deaths"].get(name, 0)
    kd = k / max(1, d)
    if kd < 0.5:
        pool = _PM_AI_SOV_NEW
    elif kd <= 1.5:
        pool = _PM_AI_SOV_MID
    else:
        pool = _PM_AI_SOV_TOP
    ai_notify('Советник: ' + random.choice(pool).format(n=name), (0.6, 1.0, 0.7))


def _pm_sovetnik_direct(nick):
    low = nick.strip().lower()
    act = get_foreground()
    for p in (act.players if act is not None else []):
        nm = _pm_ai_name(p)
        if low and low in nm.lower():
            _pm_sovetnik_for(nm)
            return
    notify('Советник: игрок "{}" не найден в матче.'.format(nick), (1.0, 0.6, 0.2))


# ===== ИИ-АНАЛИТИК =====
def _pm_analitik_report(sess, prefix='', force_chat=False):
    kills = sess.get("kills") or {}
    if not kills:
        return
    order = sorted(kills.items(), key=lambda kv: -kv[1])
    mvp = order[0][0]
    top3 = ', '.join('{}: {}'.format(n, k) for n, k in order[:3])
    lines = ['{}MVP матча — {}!'.format(prefix, mvp),
             '{}Топ фрагов: {}'.format(prefix, top3)]
    deaths = sess.get("deaths") or {}
    if deaths:
        feed = max(deaths.items(), key=lambda kv: kv[1])[0]
        lines.append('{}Кормилец матча: {} ({} смертей) — не сдавайся!'.format(prefix, feed, deaths[feed]))
    best = sess.get("best") or {}
    if best:
        streak_n = max(best.items(), key=lambda kv: kv[1])
        if streak_n[1] >= 3:
            lines.append('{}Лучшая серия: {} — {} подряд!'.format(prefix, streak_n[0], streak_n[1]))
    for ln in lines:
        if force_chat:
            notify(ln, (1.0, 0.8, 0.3))
        else:
            ai_notify(ln, (1.0, 0.8, 0.3))


# ===== ИИ-ВИКТОРИНА =====
PM_QUIZ_QUESTIONS = [
    ("Какой зверь символ года по восточному календарю идёт после дракона?", ['а. Змея', 'б. Кролик', 'в. Тигр'], 'а'),
    ("Сколько игроков в команде по умолчанию в BombSquad?", ['а. 1', 'б. 2', 'в. 4'], 'б'),
    ("Что делает льдинка (ледяная бомба) с противником?", ['а. Замораживает', 'б. Взрывает', 'в. Поджигает'], 'а'),
    ("Как называется удар кулаком с бонусом?", ['а. Панч', 'б. Панч-буст', 'в. Нокдаун'], 'а'),
    ("Столица Франции?", ['а. Берлин', 'б. Париж', 'в. Рим'], 'б'),
    ("Сколько планет в Солнечной системе?", ['а. 7', 'б. 8', 'в. 9'], 'б'),
    ("Какой цвет даёт смешение синего и жёлтого?", ['а. Зелёный', 'б. Фиолетовый', 'в. Красный'], 'а'),
    ("Самый быстрый бегун в мире — это...", ['а. Гепард', 'б. Лев', 'в. Антилопа'], 'а'),
    ("Как называется сон в обед?", ['а. Сиеста', 'б. Сайонара', 'в. Санди'], 'а'),
    ("Какой прибор измеряет температуру?", ['а. Барометр', 'б. Термометр', 'в. Альтиметр'], 'б'),
    ("Сколько будет 7 умножить на 8?", ['а. 54', 'б. 56', 'в. 63'], 'б'),
    ("Что выше по высоте: гора или холм?", ['а. Холм', 'б. Гора', 'в. Одинаково'], 'б'),
    ("Сколько цветов в радуге (по классике)?", ['а. 5', 'б. 6', 'в. 7'], 'в'),
    ("Кто в игре BombSquad носит баллон со спиной?", ['а. Никто', 'б. Спаз с бонусом бомб', 'в. Судья'], 'б'),
    ("Какая планета красная?", ['а. Марс', 'б. Венера', 'в. Юпитер'], 'а'),
]


def _pm_quiz_start():
    q, opts, ans = random.choice(PM_QUIZ_QUESTIONS)
    PM_QUIZ["q"] = q
    PM_QUIZ["answer"] = ans
    PM_QUIZ["opts"] = opts
    PM_QUIZ["deadline"] = babase.apptime() + 80.0
    notify('ВИКТОРИНА: ' + q, (0.7, 1.0, 0.6))
    notify(' | '.join(opts) + ' — отвечай: !ответ а/б/в', (0.7, 1.0, 0.6))


def _pm_quiz_answer(arg1):
    if PM_QUIZ["q"] is None:
        notify('Сейчас нет активного вопроса. Ждём викторину!', (1.0, 0.6, 0.2))
        return
    low = (arg1 or '').strip().lower()[:1]
    if not low:
        notify('Формат: !ответ а / б / в', (1.0, 0.6, 0.2))
        return
    if low == PM_QUIZ["answer"]:
        act = get_foreground()
        humans = _pm_alive_humans(act) if act is not None else []
        who = None
        if act is not None:
            # награда получает тот, кто вызвал команду — приближённо: первый живой
            who = humans[0] if humans else None
        nm = _pm_ai_name(who, 'Игрок') if who is not None else 'Игрок'
        if who is not None:
            _pm_reward_player(who)
            PM_AI["score"][nm] = PM_AI["score"].get(nm, 0) + 1
        notify('ВЕРНО! Ответ "{}" — приз получает {} (очко в счёт).'.format(PM_QUIZ["answer"], nm),
               (0.3, 1.0, 0.4))
        PM_QUIZ["q"] = None
        PM_QUIZ["deadline"] = 0.0
        PM_QUIZ["n"] += 1
    else:
        notify('Не то. Отвечай: !ответ а / б / в', (1.0, 0.6, 0.2))


def _pm_quiz_check():
    if PM_QUIZ["q"] is None:
        return
    if babase.apptime() >= PM_QUIZ["deadline"]:
        notify('Время вышло! Правильный ответ: {} — {}'.format(PM_QUIZ["answer"], PM_QUIZ["opts"][ord(PM_QUIZ["answer"]) - ord('а')]),
               (1.0, 0.7, 0.2))
        PM_QUIZ["q"] = None
        PM_QUIZ["deadline"] = 0.0


def _pm_quiz_scores():
    if not PM_AI["score"]:
        notify('Счёт пока пустой. Играй в викторину — очки копятся!')
        return
    parts = ['{}: {}'.format(n, k) for n, k in sorted(PM_AI["score"].items(), key=lambda kv: -kv[1])[:8]]
    notify('СЧЁТ ВИКТОРИНЫ: ' + ', '.join(parts), (0.7, 1.0, 0.6))


# ===== ИИ-ПРЕДСКАЗАТЕЛЬ =====
def _pm_pred_start(act):
    hum = list(act.players)
    if not hum:
        return
    best = None
    best_kd = -1.0
    for p in hum:
        nm = _pm_ai_name(p)
        k = PM_SESSION["kills"].get(nm, 0)
        d = PM_SESSION["deaths"].get(nm, 0)
        kd = k / max(1, d)
        if kd > best_kd:
            best_kd = kd
            best = p
    if best is not None:
        PM_PRED["pick"] = _pm_ai_name(best)
        PM_PRED["admitted"] = False
        ai_notify('ПРОГНОЗ ИИ: по статистике мой фаворит на победу — {} (K/D {}).'.format(
            PM_PRED["pick"], round(best_kd, 2)), (1.0, 0.75, 0.4))


def _pm_pred_admit(sess):
    pick = PM_PRED.get("pick")
    PM_PRED["pick"] = None
    if not pick:
        return
    kills = sess.get("kills") or {}
    if kills:
        win = max(kills.items(), key=lambda kv: kv[1])[0]
        if win == pick:
            ai_notify('ПРОГНОЗ ИИ: сбылся! {} взял матч, как я и говорил.'.format(pick), (0.4, 1.0, 0.5))
        else:
            ai_notify('ПРОГНОЗ ИИ: не сбылся — лучший был {}, а я ставил на {}. Бывает.'.format(win, pick),
                   (1.0, 0.6, 0.2))


# ===== ИИ-ОРАКУЛ =====
def _pm_oracle_start(act):
    hum = _pm_alive_humans(act)
    if not hum:
        return
    pick = random.choice(hum)
    PM_ORACLE["pick"] = _pm_ai_name(pick)
    ai_notify('ОРАКУЛ: я предсказываю — первым покинет этот матч {}...'.format(PM_ORACLE["pick"]),
           (0.8, 0.6, 1.0))


def _pm_oracle_admit(sess):
    pick = PM_ORACLE.get("pick")
    PM_ORACLE["pick"] = None
    if not pick:
        return
    fd = sess.get("first_dead")
    if fd is None:
        return
    if fd == pick:
        ai_notify('ОРАКУЛ: как я и предсказывал — первым умер {}. Магия.'.format(fd), (0.8, 0.6, 1.0))
    else:
        ai_notify('ОРАКУЛ: я ставил на {}, а первым умер {}. Пересчитаю формулы.'.format(pick, fd),
               (0.8, 0.6, 1.0))


# ===== ИИ-БОСС =====
def _pm_boss_spawn():
    act = get_foreground()
    if act is None or _PMSpazBotSet is None:
        return False
    classes = _pm_bot_classes()
    if not classes:
        return False
    try:
        if PM_BOSS["set"] is None or PM_BOSS.get("act") is not id(act):
            PM_BOSS["set"] = _PMSpazBotSet()
            PM_BOSS["act"] = id(act)
        with act.context:
            pts = _pm_spawn_pts(act)
            base = pts[random.randrange(len(pts))] if pts else (0.0, 1.5, 0.0)
            sx = base[0] + random.uniform(-1.5, 1.5)
            sz = base[2] + random.uniform(-1.5, 1.5)
            sy = max(0.5, base[1] + 0.5)
            bot = PM_BOSS["set"].spawn_bot(classes[0], position=(sx, sy, sz))
            sp = bot
            if sp is not None:
                try:
                    sp.hitpoints_max = 1500
                    sp.hitpoints = 1500
                except Exception:
                    pass
                try:
                    sp.handlemessage(bs.PowerupMessage(poweruptype='shield'))
                except Exception:
                    pass
                try:
                    sp._pm_is_boss = True
                except Exception:
                    pass
            PM_BOSS["bot"] = bot
            PM_BOSS["spaz"] = sp
            PM_BOSS["down"] = False
            PM_BOSS["done"] = False
            PM_BOSS["killer"] = None
        notify('ИИ-БОСС ВЫШЕЛ НА КАРТУ! Много брони, много здоровья — кто добьёт, тот получает приз!',
               (1.0, 0.3, 0.2))
        return True
    except Exception:
        print('[plugin] ОШИБКА СПАВНА БОССА:')
        print(traceback.format_exc())
        return False


def _pm_boss_down():
    if PM_BOSS.get("done"):
        return
    PM_BOSS["done"] = True
    sp = PM_BOSS.get("spaz")
    PM_BOSS["spaz"] = None
    PM_BOSS["bot"] = None
    k = PM_BOSS.get("killer")
    if k is None:
        bot = PM_BOSS.get("bot")
        att = getattr(bot, 'last_player_attacked_by', None)
        if att is not None:
            try:
                if bs.time() - getattr(bot, 'last_attacked_time', 0.0) < 5.0:
                    k = att
            except Exception:
                k = att
    who = None
    if k is not None:
        who = k
    else:
        act = get_foreground()
        hum = _pm_alive_humans(act) if act is not None else []
        if hum:
            who = random.choice(hum)
    nm = _pm_ai_name(who, 'Игрок') if who is not None else 'Игрок'
    notify('БОСС ПОВЕРЖЕН! Приз уходит: {} — броня, лечение и очко!'.format(nm), (1.0, 0.9, 0.2))
    if who is not None:
        _pm_reward_player(who)
        PM_AI["score"][nm] = PM_AI["score"].get(nm, 0) + 1
    PM_BOSS["killer"] = None


# ===== ИИ-КВЕСТЫ =====
def _pm_quest_start():
    kind, text = random.choice(_PM_QUEST_TASKS)
    n = random.choice([2, 3])
    t = random.choice([45, 60])
    PM_QUEST.update(active=True, kind=kind, target=n, have=0,
                    deadline=babase.apptime() + t, done=False, leader=None)
    notify(text.format(n=n, t=t), (0.9, 0.9, 0.3))


def _pm_quest_progress(kn, streak):
    if not PM_AI["quest_on"] or not PM_QUEST["active"] or PM_QUEST["done"]:
        return
    if babase.apptime() > PM_QUEST["deadline"]:
        return
    if PM_QUEST["kind"] == 'фраги':
        PM_QUEST["have"] += 1
    elif PM_QUEST["kind"] == 'серия':
        PM_QUEST["have"] = max(PM_QUEST["have"], streak)
    else:
        return
    if PM_QUEST["have"] >= PM_QUEST["target"]:
        PM_QUEST["done"] = True
        PM_QUEST["active"] = False
        act = get_foreground()
        who = None
        if act is not None:
            low = kn.lower()
            for p in act.players:
                if _pm_ai_name(p).lower() == low:
                    who = p
                    break
        if who is None:
            hum = _pm_alive_humans(act) if act is not None else []
            who = random.choice(hum) if hum else None
        nm = _pm_ai_name(who, kn) if who is not None else kn
        notify('КВЕСТ ВЫПОЛНЕН! Приз уходит: {} — броня, лечение и очко!'.format(nm), (0.3, 1.0, 0.5))
        if who is not None:
            _pm_reward_player(who)
            PM_AI["score"][nm] = PM_AI["score"].get(nm, 0) + 1


def _pm_quest_check():
    if PM_AI["quest_on"] and PM_QUEST["active"] and not PM_QUEST["done"]:
        if babase.apptime() > PM_QUEST["deadline"]:
            PM_QUEST["active"] = False
            notify('КВЕСТ провален — время вышло. ИИ готовит новое задание.', (1.0, 0.6, 0.2))


# ===== ИИ-ХАОС =====
def _pm_chaos_event():
    act = get_foreground()
    if act is None:
        return
    ev = random.choice(_PM_CHAOS_EVENTS)
    try:
        with act.context:
            if ev == 'tnt':
                from bascenev1lib.actor.bomb import Bomb as _PMBomb
                for _ in range(10):
                    try:
                        pts = _pm_spawn_pts(act)
                        base = pts[random.randrange(len(pts))] if pts else (0.0, 1.0, 0.0)
                        pos = _pm_safe_drop_pos(base[0] + random.uniform(-3, 3),
                                                base[2] + random.uniform(-3, 3), 1.5, act)
                        b = _PMBomb(position=pos, bomb_type='normal')
                        try:
                            bs.timer(random.uniform(1.0, 2.2), b.explode)
                        except Exception:
                            pass
                    except Exception:
                        continue
                notify('ИИ-ХАОС: дождь бомб! Беги, глупцы!', (1.0, 0.4, 0.2))
            elif ev == 'ice':
                from bascenev1lib.actor.bomb import Bomb as _PMBomb
                for _ in range(8):
                    try:
                        pts = _pm_spawn_pts(act)
                        base = pts[random.randrange(len(pts))] if pts else (0.0, 1.0, 0.0)
                        pos = _pm_safe_drop_pos(base[0] + random.uniform(-3, 3),
                                                base[2] + random.uniform(-3, 3), 1.5, act)
                        _PMBomb(position=pos, bomb_type='ice')
                    except Exception:
                        continue
                notify('ИИ-ХАОС: ледяная буря от ИИ! Лёд идёт!', (0.5, 0.9, 1.0))
            else:
                from bascenev1lib.actor.powerupbox import PowerupBox as _PMPow
                for _ in range(5):
                    try:
                        pts = _pm_spawn_pts(act)
                        base = pts[random.randrange(len(pts))] if pts else (0.0, 1.0, 0.0)
                        pos = _pm_safe_drop_pos(base[0] + random.uniform(-3, 3),
                                                base[2] + random.uniform(-3, 3), 1.5, act)
                        _PMPow(position=pos, poweruptype=random.choice(
                            ['triple_bombs', 'ice_bombs', 'impact_bombs',
                             'shield', 'health', 'punch']))
                    except Exception:
                        continue
                notify('ИИ-ХАОС: дождь бонусов! Схвати, пока горячо!', (0.4, 1.0, 0.4))
    except Exception:
        print('[plugin] ОШИБКА СОБЫТИЯ ХАОСА:')
        print(traceback.format_exc())


# ===== ИИ-БОТЫ (переписано) =====
# Набор ИИ-ботов: спавн в обход различий api (позиция в api 9 — обязательный
# аргумент pos, а не position=), собственный тик ИИ, очистка мёртвых.
class _PMSpazBotSet:
    def __init__(self):
        self._bots = []

    def _alive(self, b):
        try:
            return bool(b.is_alive())
        except Exception:
            nd = getattr(b, 'node', None)
            return nd is not None and bool(nd.exists())

    def spawn_bot(self, cls, position=None):
        # Единый бот: cls игнорируется — все боты одного типа (PMPlayBot)
        # Спазбот создаётся без аргумента позиции (конструктор его не принимает),
        # поэтому после создания сразу ставим на точку StandMessage.
        bot = _pm_playbot_cls()()
        # В 1.8.11 SpazBot наследуется от Spaz — тело лежит прямо в bot.node,
        # атрибута bot.spaz не существует (раньше отсюда боты оставались в (0,1,0)).
        try:
            nd = getattr(bot, 'node', None)
            if nd is not None and nd.exists():
                if position is not None:
                    placed = False
                    try:
                        bot.handlemessage(
                            bs.StandMessage(tuple(position),
                                            random.uniform(0.0, 360.0)))
                        placed = True
                    except Exception:
                        pass
                    if not placed:
                        try:
                            nd.position = tuple(position)
                        except Exception:
                            pass
                bot._pm_home = tuple(nd.position)
                bot._pm_spawn_t = babase.apptime()
        except Exception:
            pass
        self.add_bot(bot)
        return bot

    def add_bot(self, bot):
        if bot is not None:
            self._bots.append(bot)

    def update(self):
        act = get_foreground()
        if act is None:
            return
        bots = [b for b in self._bots if self._alive(b)]
        self._bots = bots
        if not bots:
            return
        pts = []
        for p in act.players:
            try:
                a = p.actor
                nd = getattr(a, 'node', None)
                if nd is None or not nd.exists() or not a.is_alive():
                    continue
                pts.append((bs.Vec3(*nd.position), bs.Vec3(*nd.velocity)))
            except Exception:
                continue
        for b in bots:
            try:
                b.set_player_points(pts)
            except Exception:
                pass
            try:
                b.update_ai()
            except Exception:
                pass

    def get_living_bots(self):
        return [b for b in self._bots if self._alive(b)]



# ===== ЕДИНЫЙ ИГРОВОЙ БОТ: без классификаций, играет по правилам =====
_PM_PLAYBOT_CLS = None


def _pm_playbot_cls():
    """Единый бот: обычные бомбы, без щитов/перчаток, одинаков у всех."""
    global _PM_PLAYBOT_CLS
    if _PM_PLAYBOT_CLS is not None:
        return _PM_PLAYBOT_CLS
    from bascenev1lib.actor.spazbot import SpazBot as _parent

    class PMPlayBot(_parent):
        character = 'Spaz'
        bomb_type = 'normal'
        bomb_count = 3
        bomb_scale = 1.0
        bomb_radius_2 = 1.0
        punch_damage = 300
        run = 1.0
        shield = False
        start_punched = False
        default_badass = False

        def _pm_race_gate(self):
            """Гонка: до сигнала 'GO!' бот стоит на старте."""
            act = get_foreground()
            if act is None or type(act).__name__ != 'RaceGame':
                return False
            if getattr(self, '_pm_race_go', False):
                return False
            started = getattr(act, '_race_started', None)
            if started is True:
                self._pm_race_go = True
                return False
            t0 = getattr(self, '_pm_spawn_t', None)
            if t0 is None:
                t0 = babase.apptime()
                try:
                    self._pm_spawn_t = t0
                except Exception:
                    pass
            limit = 8.0 if started is None else 12.0
            if t0 is not None and (babase.apptime() - t0) > limit:
                self._pm_race_go = True
                try:
                    print('[plugin] ГОНКА: старт по страховке (GO не дождались, '
                          'started={})'.format(started))
                except Exception:
                    pass
                return False
            try:
                nd = self.node
                if nd is None or not nd.exists():
                    return False
                nd.move_up_down = 0.0
                nd.move_left_right = 0.0
                nd.run = 0.0
                nd.hold_position_pressed = True
            except Exception:
                pass
            return True

        def _pm_fly_over_void(self):
            """Карты с бездной: не даём боту падать - парим и перелетаем ямы."""
            act = get_foreground()
            if act is None:
                return
            try:
                mapname = type(getattr(act, 'map', None)).__name__.lower()
            except Exception:
                return
            gap = False
            for g in ('happythoughts', 'doomshroom', 'towerd'):
                if g in mapname:
                    gap = True
                    break
            if not gap:
                return
            try:
                nd = self.node
                if nd is None or not nd.exists():
                    return
                now = babase.apptime()
                if now - getattr(self, '_pm_fly_t', 0.0) < 0.3:
                    return
                vel = tuple(nd.velocity)
                # падаем - даём толчок вверх (машущий полёт над ямой)
                if vel[1] < -1.0:
                    self._pm_fly_t = now
                    nd.velocity = (vel[0], 5.0, vel[2])
            except Exception:
                pass

        def _pm_race_logic(self):
            """Гонка: после 'GO!' бот бежит круги по чекпоинтам трассы."""
            act = get_foreground()
            if act is None or type(act).__name__ != 'RaceGame':
                return False
            if not getattr(self, '_pm_race_go', False):
                return False
            try:
                nd = self.node
                if nd is None or not nd.exists():
                    return False
                pos = tuple(nd.position)
            except Exception:
                return False
            regions = getattr(act, '_regions', None)
            if not regions:
                now = babase.apptime()
                if now - getattr(self, '_pm_race_err_t', 0.0) > 6.0:
                    self._pm_race_err_t = now
                    print('[plugin] ГОНКА: чекпоинты не найдены - бот в свободном ИИ')
                return False
            # антипадение: сорвался в пропасть - вернём на трассу
            try:
                safe = getattr(self, '_pm_race_safe', None)
                vy = 0.0
                try:
                    vel = getattr(nd, 'velocity', None)
                    if vel is not None:
                        vy = float(vel[1])
                except Exception:
                    vy = 0.0
                if safe is not None and pos[1] < (safe[1] - 4.0):
                    try:
                        nd.position = tuple(safe)
                        nd.velocity = (0.0, 0.0, 0.0)
                    except Exception:
                        pass
                    try:
                        print('[plugin] ГОНКА: бот {} упал в пропасть - вернул на трассу'.format(
                            _pm_bot_name(self)))
                    except Exception:
                        pass
                    return True
                if vy > -2.0:
                    self._pm_race_safe = tuple(pos)
            except Exception:
                pass
            idx = getattr(self, '_pm_race_idx', None)
            if idx is None:
                best, bd = 0, 1e18
                for r in regions:
                    try:
                        rp = tuple(r.pos)[:3]
                    except Exception:
                        continue
                    d = (pos[0] - rp[0]) ** 2 + (pos[1] - rp[1]) ** 2 \
                        + (pos[2] - rp[2]) ** 2
                    if d < bd:
                        bd, best = d, getattr(r, 'index', 0)
                self._pm_race_idx = best
                idx = best
            try:
                nxt = regions[(idx + 1) % len(regions)]
                rp = tuple(nxt.pos)
            except Exception:
                return False
            d2 = (rp[0] - pos[0]) ** 2 + (rp[2] - pos[2]) ** 2
            reach = 1.6 + 0.6 * (abs(rp[3]) + abs(rp[5])) / 2.0
            if d2 <= reach * reach:
                self._pm_race_idx = (idx + 1) % len(regions)
                if self._pm_race_idx == 0:
                    lap = getattr(self, '_pm_race_lap', 0) + 1
                    self._pm_race_lap = lap
                    laps = getattr(act, '_laps', 3)
                    try:
                        notify('Бот {} прошёл круг {}/{}.'.format(
                            _pm_bot_name(self), lap, laps), (0.4, 0.9, 1.0))
                    except Exception:
                        pass
                    if lap >= laps:
                        try:
                            notify('ИИ-боты победили!', (0.8, 0.4, 1.0))
                            endg = getattr(act, 'end_game', None)
                            if endg is not None:
                                bs.timer(0.5, endg)
                        except Exception:
                            pass
            d = math.sqrt(d2)
            if d > 0.01:
                dx = (rp[0] - pos[0]) / d
                dz = (rp[2] - pos[2]) / d
                try:
                    dx, dz, jmp = _pm_race_avoid(self, dx, dz)
                    if jmp:
                        self.on_jump_press()
                        bs.timer(0.15, self.on_jump_release)
                except Exception:
                    pass
                try:
                    if d > 3.0:
                        self.on_run(1.0)
                    else:
                        self.on_run(0.0)
                except Exception:
                    pass
                self.on_move_left_right(dx)
                self.on_move_up_down(-dz)
            return True

        def update_ai(self):
            # гейт старта гонки: до 'GO!' стоим на месте
            try:
                if self._pm_race_gate():
                    return
            except Exception:
                pass
            # полёт над бездной: не роняем бота в ямы
            try:
                self._pm_fly_over_void()
            except Exception:
                pass
            # гонка: бот бежит круги по чекпоинтам трассы
            try:
                if self._pm_race_logic():
                    return
            except Exception:
                pass
            # флаговая логика: несём флаг - идём к базе; иначе - выбираем флаг-цель
            try:
                if self._pm_flag_logic():
                    return
            except Exception:
                _pm_flag_err_log()
            try:
                _parent.update_ai(self)
            except Exception:
                pass

        def _pm_flag_logic(self):
            act = get_foreground()
            if act is None or not _pm_in_match(act):
                return False
            if type(act).__name__ == 'RaceGame':
                return False
            flags = _pm_ctf_flags(act)
            try:
                nd = self.node
                if nd is None or not nd.exists():
                    return False
                pos = tuple(nd.position)
            except Exception:
                return False
            hold = getattr(nd, 'hold_node', None)
            holding_flag = False
            try:
                holding_flag = (hold is not None and hold.exists()
                                and hold.getnodetype() == 'flag')
            except Exception:
                holding_flag = False
            if holding_flag:
                # несем флаг по-настоящему (узел флага в hold_node):
                # бежим к своей базе, у базы роняем флаг
                base = _pm_bot_base(self, act)
                if base is None:
                    return False
                d = math.sqrt((base[0] - pos[0]) ** 2
                              + (base[2] - pos[2]) ** 2)
                if d < 1.8:
                    try:
                        self.on_pickup_press()
                        self.on_pickup_release()
                    except Exception:
                        pass
                    try:
                        notify('Бот ' + _pm_bot_name(self)
                               + ' принёс флаг на свою базу!',
                               (0.4, 0.9, 1.0))
                    except Exception:
                        pass
                    return True
                if d > 0.01:
                    dx = (base[0] - pos[0]) / d
                    dz = (base[2] - pos[2]) / d
                    try:
                        if d > 3.0:
                            self.on_run(1.0)
                        else:
                            self.on_run(0.0)
                    except Exception:
                        pass
                    self.on_move_left_right(dx)
                    self.on_move_up_down(-dz)
                return True
            if holding_flag and type(act).__name__ == 'KeepAwayGame':
                # держим флаг в Удержании — убегаем от всех
                return _pm_flee_from_all(self, act) or True
            if type(act).__name__ == 'ChosenOneGame':
                return _pm_chosen_logic(self, act)
            if (type(act).__name__ == 'KeepAwayGame'
                    and getattr(act, '_scoring_team', None) is not None):
                # флаг у настоящих игроков — догоняем носильщика (бой)
                self.target_flag = None
                return False
            if type(act).__name__ == 'KeepAwayGame':
                fl = getattr(act, '_flag', None)
                if fl is not None:
                    self.target_flag = fl
                    return False
            # не несём флаг - ванильная логика бежит к self.target_flag
            # и поднимает его (подбор на расстоянии < 1.25)
            _pm_flag_log('count', len(flags))
            my_team = getattr(self, 'team', None)
            base = _pm_bot_base(self, act)
            if base is None:
                base = getattr(self, '_pm_home', None)
            cand = []
            for f in flags:
                fnd = getattr(f, 'node', None)
                if fnd is None:
                    continue
                try:
                    if not fnd.exists() or fnd.getnodetype() != 'flag':
                        continue
                except Exception:
                    continue
                fteam = getattr(f, 'team', None)
                if (my_team is not None and fteam is not None
                        and fteam is my_team):
                    continue  # свой флаг по команде
                fp = tuple(fnd.position)
                if base is not None:
                    # расстояние флага от нашей базы:
                    # ближний к базе - скорее свой, дальние - чужие
                    dd = math.sqrt((fp[0] - base[0]) ** 2
                                   + (fp[2] - base[2]) ** 2)
                else:
                    dd = math.sqrt((fp[0] - pos[0]) ** 2
                                   + (fp[2] - pos[2]) ** 2)
                cand.append((dd, f, fp))
            best = None
            if cand:
                cand.sort(key=lambda c: c[0])
                if len(cand) == 1:
                    # единственный флаг (однофлаговые режимы) - идём к нему
                    best = cand[0][1]
                else:
                    own = cand[0]  # ближний к базе - свой
                    rest = cand[1:]
                    # свободные чужие флаги: ближний к боту
                    free = [c for c in rest
                            if int(getattr(c[1], 'held_count', 0) or 0) == 0]
                    if free:
                        free.sort(key=lambda c: (c[2][0] - pos[0]) ** 2
                                  + (c[2][2] - pos[2]) ** 2)
                        best = free[0][1]
                    # все чужие флаги в руках - остаёмся target_flag=None:
                    # ванильный бой сам находит носильщика среди игроков
            if best is not self.target_flag:
                _pm_flag_log('goal', len(flags))
            self.target_flag = best
            if best is not None and getattr(self, '_pm_home', None) is None:
                self._pm_home = pos
            return False

    _PM_PLAYBOT_CLS = PMPlayBot
    return PMPlayBot


def _pm_bot_target_points(bot):
    """Цели бота: живые игроки И другие боты — дерутся со всеми."""
    pts = []
    act = get_foreground()
    if act is None:
        return pts
    try:
        for p in act.players:
            try:
                a = p.actor
                nd = getattr(a, 'node', None)
                if nd is None or not nd.exists() or not a.is_alive():
                    continue
                pts.append((bs.Vec3(*nd.position), bs.Vec3(*nd.velocity)))
            except Exception:
                continue
        for b in PM_BOTS.get('bots', []):
            if b is bot or not _pm_bot_alive(b):
                continue
            try:
                nd2 = getattr(b, 'node', None)
                if nd2 is None or not nd2.exists():
                    continue
                pts.append((bs.Vec3(*nd2.position), bs.Vec3(*nd2.velocity)))
            except Exception:
                continue
    except Exception:
        pass
    return pts


class _PmFlagRef:
    """Обёртка над узлом флага, у которого нет делегата (страховка)."""

    def __init__(self, nd):
        self.node = nd


def _pm_ctf_flags(act):
    """Флаги активного матча: надёжный скан узлов 'flag' по всей сцене."""
    out = []
    delegates = []
    # путь 1: официальные флаги команд (CTF: team.flag)
    try:
        for team in getattr(act, 'teams', []):
            f = getattr(team, 'flag', None)
            if f is None:
                continue
            nd = getattr(f, 'node', None)
            if nd is not None and nd.exists():
                out.append(f)
                delegates.append(f)
    except Exception:
        pass
    # путь 2: скан ВСЕХ узлов типа 'flag' в сцене (любые режимы)
    try:
        for nd in bs.getnodes():
            try:
                if nd.getnodetype() != 'flag':
                    continue
            except Exception:
                continue
            f = None
            try:
                f = nd.getdelegate(object)
            except Exception:
                f = None
            if f is not None:
                if any(f is d for d in delegates):
                    continue  # уже взяли из team.flag
                out.append(f)
                delegates.append(f)
            else:
                out.append(_PmFlagRef(nd))
    except Exception:
        pass
    return out


_PM_FLAG_LOG = {'t': 0.0, 'count': None, 'mode': None}


def _pm_flag_log(kind, nflags):
    """Диагностика флагов в лог: не чаще раза в 4-6 секунд."""
    try:
        now = babase.apptime()
        act = get_foreground()
        mode = type(act).__name__ if act is not None else '?'
        if kind == 'count' and _PM_FLAG_LOG['count'] == nflags \
                and _PM_FLAG_LOG['mode'] == mode \
                and now - _PM_FLAG_LOG['t'] < 6.0:
            return
        if kind == 'goal' and now - _PM_FLAG_LOG['t'] < 4.0:
            return
        same_mode = (_PM_FLAG_LOG.get('mode') == mode)
        _PM_FLAG_LOG['t'] = now
        _PM_FLAG_LOG['count'] = nflags
        _PM_FLAG_LOG['mode'] = mode
        if kind == 'goal':
            print('[plugin] Боты видят флагов: ' + str(nflags)
                  + ' — бегут за флагом (режим: ' + mode + ')')
        else:
            if nflags > 0 or not same_mode:
                print('[plugin] Флагов на карте: ' + str(nflags)
                      + ' (режим: ' + mode + ')')
    except Exception:
        pass


_PM_FLAG_ERR_T = {'t': 0.0}


def _pm_flag_err_log():
    """Ошибки флаговой логики: печатаем раз в 10 секунд, не глотаем молча."""
    try:
        now = babase.apptime()
        if now - _PM_FLAG_ERR_T['t'] < 10.0:
            return
        _PM_FLAG_ERR_T['t'] = now
        print('[plugin] ОШИБКА ФЛАГОВОЙ ЛОГИКИ (раз в 10 сек):')
        print(traceback.format_exc())
    except Exception:
        pass


def _pm_bot_base(bot, act):
    """Точка базы бота: своя команда, иначе база ближе к точке спавна."""
    home = getattr(bot, '_pm_home', None)
    try:
        t = getattr(bot, 'team', None)
        if t is not None:
            bp = getattr(t, 'base_pos', None)
            if bp:
                return tuple(bp)
    except Exception:
        pass
    best = None
    bd = 1e18
    try:
        for team in act.teams:
            bp = getattr(team, 'base_pos', None)
            if not bp:
                continue
            bp = tuple(bp)
            dd = 0.0
            if home is not None:
                dd = (bp[0] - home[0]) ** 2 + (bp[2] - home[2]) ** 2
            if dd < bd:
                bd = dd
                best = bp
    except Exception:
        pass
    return best


_PM_BOT_CLASS_NAMES = ['BomberSpazBot', 'BrawlerSpazBot', 'ChargerSpazBot',
                       'ExplodeySpazBot', 'StickyBomberSpazBot',
                       'ProspectorSpazBot', 'TriggerSpazBot']
_PM_BOT_CLASSES = None
_PM_SPZ_BOT_MOD = None


def _pm_bot_classes():
    global _PM_BOT_CLASSES, _PM_SPZ_BOT_MOD
    if _PM_BOT_CLASSES is not None:
        return _PM_BOT_CLASSES
    try:
        import bascenev1lib.actor.spazbot as mod
        _PM_SPZ_BOT_MOD = mod
        out = []
        for nm in _PM_BOT_CLASS_NAMES:
            cls = getattr(mod, nm, None)
            if isinstance(cls, type) and issubclass(cls, mod.SpazBot):
                out.append(cls)
        if not out:
            out = [getattr(mod, n) for n in dir(mod)
                   if isinstance(getattr(mod, n), type)
                   and issubclass(getattr(mod, n), mod.SpazBot)
                   and n != 'SpazBot']
        _PM_BOT_CLASSES = out
    except Exception:
        print('[plugin] ОШИБКА КЛАССОВ БОТОВ:')
        print(traceback.format_exc())
        _PM_BOT_CLASSES = []
    return _PM_BOT_CLASSES


_PM_BOT_LEVEL_LIMITS = {'легко': 2, 'норм': 4, 'сложно': 6, 'хаос': 99}


def _pm_bot_pick():
    classes = _pm_bot_classes()
    if not classes:
        return None
    lvl = _PM_BOT_LEVEL_LIMITS.get(PM_BOTS.get("level", "норм"), 4)
    pool = classes[:lvl] if lvl < len(classes) else classes
    if PM_BOTS.get("level") == 'хаос' and len(classes) >= 4:
        pool = classes[3:]
    return random.choice(pool)


def _pm_bot_alive(bot):
    if bot is None:
        return False
    sp = getattr(bot, 'spaz', None)
    if sp is not None:
        f = getattr(sp, 'is_alive', None)
        if f is not None:
            try:
                return bool(f())
            except Exception:
                return False
        nd = getattr(sp, 'node', None)
        return nd is not None and bool(nd.exists())
    try:
        nd = getattr(bot, 'node', None)
        return nd is not None and bool(nd.exists())
    except Exception:
        return False


def _pm_bot_heartbeat():
    if PM_BOTS["count"] <= 0 and PM_BOSS.get("spaz") is None:
        PM_BOTS["beat"] = False
        return
    act = get_foreground()
    if act is not None:
        try:
            with act.context:
                st = PM_BOTS.get("set")
                if st is not None:
                    st.update()
                stb = PM_BOSS.get("set")
                if stb is not None:
                    stb.update()
        except Exception:
            pass
    # учёт погибших ботов: смерть, фраг убийце, обновление таблицы и матча
    if PM_BOTS.get("count", 0) > 0:
        try:
            _pm_bot_prune_and_credit()
        except Exception:
            pass
        try:
            _pm_bot_sync_scoreboard()
        except Exception:
            pass
    try:
        babase.apptimer(0.2, _pm_bot_heartbeat)
    except Exception:
        pass
    if PM_BOSS.get("bot") is not None and not PM_BOSS.get("done"):
        if PM_BOSS.get("down") or not _pm_bot_alive(PM_BOSS["bot"]):
            try:
                _pm_boss_down()
            except Exception:
                pass


def _pm_race_avoid(bot, dx, dz):
    """Объезд мин и бомб в гонке: отворот вбок и прыжок через опасность."""
    jmp = False
    try:
        nd = bot.node
        pos = tuple(nd.position)
        norm = math.sqrt(dx * dx + dz * dz) or 1.0
        vx, vz = dx / norm, dz / norm
        best = None
        bestd = 2.6
        for n in bs.getnodes():
            try:
                if n.getnodetype() != 'bomb':
                    continue
                bt = getattr(n, 'bomb_type', 'normal')
                if bt not in ('normal', 'ice', 'sticky', 'impact', 'landMine', 'tnt'):
                    continue
                p = tuple(n.position)
                ox, oz = p[0] - pos[0], p[2] - pos[2]
                d = math.sqrt(ox * ox + oz * oz)
                if d < 0.3:
                    continue
                dot = (ox * vx + oz * vz) / d
                if dot < 0.6:
                    continue
                if d < bestd:
                    bestd = d
                    best = (ox, oz)
            except Exception:
                continue
        if best is None:
            return dx, dz, False
        ox, oz = best
        dl = math.sqrt(ox * ox + oz * oz) or 1.0
        ox, oz = ox / dl, oz / dl
        px, pz = -oz, ox
        turn = 1.6 if dl < 2.0 else 0.7
        nx, nz = vx + px * turn, vz + pz * turn
        nn = math.sqrt(nx * nx + nz * nz) or 1.0
        if dl < 1.2:
            jmp = True
        return nx / nn, nz / nn, jmp
    except Exception:
        return dx, dz, False


def _pm_bots_spawn(count):
    act = get_foreground()
    if act is None:
        return False
    if not _pm_in_match(act):
        return False
    added = 0
    with act.context:
        if PM_BOTS.get("set") is None or PM_BOTS.get("act") is not id(act):
            PM_BOTS["set"] = _PMSpazBotSet()
            PM_BOTS["act"] = id(act)
            PM_BOTS["score"] = {}
            PM_BOTS["teams"] = {}
            PM_BOTS["held"] = {}
            PM_BOTS["chosen"] = None
        bot_set = PM_BOTS["set"]
        for _ in range(count):
            try:
                rc = _pm_race_spawn_pt(act)
                if rc is not None:
                    # гонка: бот стартует на чекпоинте 0, как настоящие игроки
                    base = rc
                    sx = base[0] + random.uniform(-1.2, 1.2)
                    sz = base[2] + random.uniform(-1.2, 1.2)
                    sy = max(0.5, base[1] + 0.3)
                    bot = bot_set.spawn_bot(None, position=(sx, sy, sz))
                    if bot is None:
                        break
                    PM_BOTS['bots'].append(bot)
                    added += 1
                    try:
                        bnm = _pm_bot_name(bot)
                        tm = PM_BOTS.setdefault('teams', {})
                        bteam = tm.get(bnm)
                        if bteam is None:
                            bteam = _PMBotTeam(bnm)
                            tm[bnm] = bteam
                        bot._pm_team = bteam
                        PM_BOTS.setdefault('score', {}).setdefault(bnm, 0)
                    except Exception:
                        pass
                    continue
                pts = _pm_spawn_pts(act)
                base = pts[random.randrange(len(pts))] if pts else (0.0, 1.0, 0.0)
                sx = base[0] + random.uniform(-0.8, 0.8)
                sz = base[2] + random.uniform(-0.8, 0.8)
                sy = max(0.5, base[1] + 0.5)
                bot = bot_set.spawn_bot(None, position=(sx, sy, sz))
                if bot is None:
                    break
                PM_BOTS["bots"].append(bot)
                added += 1
                try:
                    bnm = _pm_bot_name(bot)
                    tm = PM_BOTS.setdefault('teams', {})
                    bteam = tm.get(bnm)
                    if bteam is None:
                        bteam = _PMBotTeam(bnm)
                        tm[bnm] = bteam
                    bot._pm_team = bteam
                    PM_BOTS.setdefault('score', {}).setdefault(bnm, 0)
                except Exception:
                    pass
            except Exception:
                print('[plugin] ОШИБКА СПАВНА БОТА:')
                print(traceback.format_exc())
                break
    if added:
        try:
            if hasattr(act, '_scoreboard') and getattr(act, '_scoreboard') is not None:
                kind, mx = _pm_scoreboard_kind(act)
                _pm_bot_scoreboard_setup(act, kind, mx)
        except Exception:
            pass
        if not PM_BOTS.get("beat"):
            PM_BOTS["beat"] = True
            try:
                babase.apptimer(0.5, _pm_bot_heartbeat)
            except Exception:
                pass
        alive_now = sum(1 for b in PM_BOTS['bots'] if _pm_bot_alive(b))
        notify('Боты в игре: добавлено {}, всего в матче {}. '
               'Все боты одинаковые, играют по правилам.'.format(added, alive_now),
               (0.4, 0.9, 1.0))
        return True
    notify('Ботов поставить не удалось — нужен активный матч.', (1.0, 0.5, 0.2))
    return False


def _pm_bots_stop():
    PM_BOTS["count"] = 0
    try:
        _pm_bots_save()
    except Exception:
        pass
    act = get_foreground()
    removed = 0
    if act is not None:
        with act.context:
            for b in list(PM_BOTS["bots"]):
                try:
                    b._pm_bot_removed = True
                except Exception:
                    pass
                try:
                    b.handlemessage(bs.DieMessage())
                    removed += 1
                except Exception:
                    try:
                        b.remove()
                        removed += 1
                    except Exception:
                        pass
    else:
        removed = len(PM_BOTS["bots"])
    PM_BOTS["bots"] = []
    PM_BOTS["set"] = None
    if removed:
        notify('Боты убраны: {} шт.'.format(removed), (1.0, 0.6, 0.2))
    else:
        notify('Боты убраны.')


def _pm_bots_command(arg1):
    if arg1 in ('выкл', 'off', 'убрать', 'стоп'):
        _pm_bots_stop()
        return
    if arg1 in _PM_BOT_LEVEL_LIMITS:
        notify('Классификации ботов убраны — все боты одинаковые. '
               'Ставь ботов числом: !боты 5', (0.4, 0.9, 1.0))
        return
    if not arg1:
        alive = [b for b in PM_BOTS["bots"] if _pm_bot_alive(b)]
        PM_BOTS["bots"] = alive
        notify('Ботов в матче: {}'.format(len(alive)))
        return
    try:
        n = int(arg1)
    except Exception:
        notify('Ставь ботов числом: !боты 5 | убрать: !боты выкл', (1.0, 0.6, 0.2))
        return
    n = max(1, min(n, 10))
    alive = [b for b in PM_BOTS["bots"] if _pm_bot_alive(b)]
    PM_BOTS["bots"] = alive
    if len(alive) > n:
        act = get_foreground()
        if act is not None:
            with act.context:
                for b in alive[n:]:
                    try:
                        b._pm_bot_removed = True
                    except Exception:
                        pass
                    try:
                        b.handlemessage(bs.DieMessage())
                    except Exception:
                        try:
                            b.remove()
                        except Exception:
                            pass
        PM_BOTS["bots"] = alive[:n]
        PM_BOTS["count"] = n
        try:
            _pm_bots_save()
        except Exception:
            pass
        notify('Ботов оставлено: {}'.format(n), (1.0, 0.6, 0.2))
        return
    PM_BOTS["count"] = n
    try:
        _pm_bots_save()
    except Exception:
        pass
    if len(alive) < n:
        _pm_bots_spawn(n - len(alive))
    else:
        notify('Ботов в матче: {}'.format(n))


# ===== ГЛОБАЛЬНЫЙ ХУК СМЕРТЕЙ =====
def _pm_ai_death(spaz, msg):
    act = get_foreground()
    pt = getattr(act, 'playertype', None) if act is not None else None
    dead = None
    killer = None
    if pt is not None:
        try:
            dead = msg.getplayer(pt)
        except Exception:
            dead = None
        try:
            killer = msg.getkillerplayer(pt)
        except Exception:
            killer = None
    if dead is None:
        # запасной путь: общий тип игрока (в api9 у игры может не быть playertype)
        try:
            dead = msg.getplayer(bs.Player)
        except Exception:
            dead = None
    if killer is None:
        try:
            killer = msg.getkillerplayer(bs.Player)
        except Exception:
            killer = None
    if getattr(spaz, '_pm_is_boss', False):
        PM_BOSS["killer"] = killer
        PM_BOSS["down"] = True
        return
    if dead is None:
        try:
            if _pm_in_match(act) and getattr(spaz, '_pm_team', None) is None:
                print('[plugin] СЛЕД СМЕРТИ: погибший не опознан '
                      '(режим: {})'.format(type(act).__name__))
        except Exception:
            pass
        return
    if getattr(spaz, '_pm_ai_commented', False):
        return
    try:
        spaz._pm_ai_commented = True
    except Exception:
        pass
    if killer is None or killer is dead:
        bot_name = _pm_bot_maybe_kill_credit(dead)
        _pm_sess_record(bot_name, _pm_ai_name(dead))
        _pm_referee_maybe(dead, None)
        return
    try:
        if killer.team is dead.team:
            _pm_sess_record(_pm_ai_name(killer), _pm_ai_name(dead))
            _pm_referee_maybe(dead, killer)
            return
    except Exception:
        pass
    _pm_sess_record(_pm_ai_name(killer), _pm_ai_name(dead))
    if PM_AI["enabled"]:
        _pm_ai_commentate(killer, dead)


def _pm_spaz_is_bot(spaz):
    """Спаз принадлежит боту плагина?"""
    try:
        if getattr(spaz, 'bot_player', None) is not None:
            return True
        nd = getattr(spaz, 'node', None)
        if nd is None:
            return False
        try:
            nid = nd.id
        except Exception:
            return False
        for b in PM_BOTS.get('bots', []):
            bn = getattr(b, 'node', None)
            if bn is not None and getattr(bn, 'id', None) == nid:
                return True
    except Exception:
        return False
    return False


def _pm_human_died_credit(spaz):
    """Смерть человека по живому каналу DieMessage: фраг боту, если убил бот.
    PlayerDiedMessage движок доставляет активности, а не спазу, поэтому
    прежний хук не срабатывал никогда."""
    try:
        if _pm_spaz_is_bot(spaz):
            return
        pl = getattr(spaz, 'player', None)
        if pl is None:
            return
        att = getattr(spaz, '_pm_last_hit_by', None)
        holder = att[0] if (att is not None and len(att) > 1) else None
        act = get_foreground()
        if act is None or not _pm_in_match(act):
            try:
                print('[plugin] СМЕРТЬ: не в матче - зачёт не идёт')
            except Exception:
                pass
            return
        if not isinstance(holder, _PMBotKiller):
            # убил настоящий игрок - фраг даст движок, не мешаем
            try:
                print('[plugin] СМЕРТЬ: убил настоящий игрок - зачёт движка')
            except Exception:
                pass
            return
        try:
            print('[plugin] СМЕРТЬ: след бота найден - зачитываю фраг')
        except Exception:
            pass
        _pm_bot_maybe_kill_credit(pl)
    except Exception:
        print(traceback.format_exc())


def _pm_ai_install_hook():
    if PM_AI.get("hooked"):
        return
    try:
        from bascenev1lib.actor.spaz import Spaz as _PMSpaz
        orig = _PMSpaz.handlemessage
        if getattr(_PMSpaz, '_pm_hooked', False):
            PM_AI["hooked"] = True
            return
        def _hooked(self, msg):
            orig(self, msg)
            try:
                if isinstance(msg, bs.PlayerDiedMessage):
                    _pm_ai_death(self, msg)
            except Exception:
                print(traceback.format_exc())
            # живой канал смерти человека: DieMessage приходит на спаз всегда
            try:
                if isinstance(msg, bs.DieMessage):
                    _pm_human_died_credit(self)
            except Exception:
                print(traceback.format_exc())
            # запоминаем последнего атакующего — работает во ВСЕХ режимах,
            # включая мини-игры из BombSquad Community
            try:
                if isinstance(msg, bs.HitMessage):
                    sp = None
                    try:
                        sp = msg.get_source_player(bs.Player)
                    except Exception:
                        sp = None
                    if sp is not None:
                        self._pm_last_hit_by = (sp, babase.apptime())
                    else:
                        # атакующий — не игрок (бот): пробуем опознать бота
                        kb = _pm_bot_from_hit(msg)
                        if kb is not None:
                            self._pm_last_hit_by = (kb, babase.apptime())
            except Exception:
                pass
        _PMSpaz.handlemessage = _hooked
        _PMSpaz._pm_hooked = True
        PM_AI["hooked"] = True
    except Exception:
        print('[plugin] Хук смертей ИИ не установлен:')
        print(traceback.format_exc())


def _pm_ai_start():
    _pm_ai_install_hook()
    try:
        babase.apptimer(5.0, _pm_ai_tick)
    except Exception:
        pass
    ai_notify('ИИ-помощник активен.',
           (0.5, 0.9, 1.0))


# ===== ГЛАВНЫЙ ТИК ИИ =====
def _pm_ai_tick():
    t = babase.apptime()
    try:
        _pm_ai_duel_check()
    except Exception:
        pass
    PM_AI["tips_i"] += 1
    if PM_AI["enabled"] and PM_AI["tips_i"] % 24 == 0:
        try:
            ai_notify(_PM_AI_TIPS[(PM_AI["tips_i"] // 24 - 1) % len(_PM_AI_TIPS)], (0.7, 0.9, 1.0))
        except Exception:
            pass
    act = get_foreground()
    aid = id(act) if act is not None else None
    try:
        _pm_epoch_switch(aid)
    except Exception:
        print('[plugin] ОШИБКА СМЕНЫ СЕССИИ ИИ:')
        print(traceback.format_exc())
    # добор ботов
    try:
        if PM_BOTS["count"] > 0:
            alive = [b for b in PM_BOTS["bots"] if _pm_bot_alive(b)]
            PM_BOTS["bots"] = alive
            if len(alive) < PM_BOTS["count"] and len(alive) < 10:
                _pm_bots_spawn(PM_BOTS["count"] - len(alive))
    except Exception:
        pass
    # советник
    try:
        if PM_AI["sovetnik"] and act is not None:
            if t >= PM_AI["sovetnik_t"]:
                PM_AI["sovetnik_t"] = t + 90.0
                hum = _pm_alive_humans(act)
                if hum:
                    p = random.choice(hum)
                    _pm_sovetnik_for(_pm_ai_name(p))
    except Exception:
        pass
    # викторина
    try:
        if PM_AI["quiz_on"]:
            _pm_quiz_check()
            if PM_QUIZ["q"] is None and t >= PM_AI["quiz_t"]:
                PM_AI["quiz_t"] = t + 180.0
                _pm_quiz_start()
    except Exception:
        pass
    # босс
    try:
        if PM_AI["boss_on"] and act is not None:
            sp = PM_BOSS.get("spaz")
            if sp is not None:
                try:
                    if getattr(sp, 'dead', False) or not sp.node.exists():
                        PM_BOSS["down"] = True
                except Exception:
                    PM_BOSS["down"] = True
            if PM_BOSS.get("down") and PM_BOSS.get("bot") is not None:
                _pm_boss_down()
            if PM_BOSS.get("spaz") is None and t >= PM_AI["boss_t"]:
                PM_AI["boss_t"] = t + 300.0
                if _pm_boss_spawn():
                    pass
    except Exception:
        pass
    # квесты
    try:
        _pm_quest_check()
        if PM_AI["quest_on"] and act is not None:
            if not PM_QUEST["active"] and not PM_QUEST["done"] and t >= PM_AI["quest_t"]:
                PM_AI["quest_t"] = t + 180.0
                _pm_quest_start()
    except Exception:
        pass
    # хаос
    try:
        if PM_AI["chaos_on"] and act is not None and t >= PM_AI["chaos_t"]:
            PM_AI["chaos_t"] = t + 150.0
            _pm_chaos_event()
    except Exception:
        pass
    try:
        babase.apptimer(5.0, _pm_ai_tick)
    except Exception:
        pass


# ===== ДИСПЕТЧЕР ИИ-КОМАНД =====
def _pm_ai_command(cmd, arg1, lvl=0):
    if cmd in ('оверлей', 'overlay', 'экран'):
        PM_AI["overlay"] = not PM_AI.get("overlay", True)
        _pm_ai_sync_flag("overlay")
        notify('ИИ-объявления теперь: ' + ('на экране (без имени)' if PM_AI["overlay"] else 'в чате'),
               (0.5, 0.9, 1.0))
        return True
    if cmd in ('советник', 'sovetnik'):
        if arg1:
            _pm_sovetnik_direct(arg1)
        elif lvl < 2:
            notify('Доступно только с ролью админа или выше.', (1.0, 0.3, 0.3))
        else:
            _pm_ai_set_feat('sovetnik', 'ИИ-советник', '')
        return True
    if cmd in ('аналитик', 'analitik'):
        if lvl < 2:
            notify('Доступно только с ролью админа или выше.', (1.0, 0.3, 0.3))
            return True
        _pm_ai_set_feat('analitik', 'ИИ-аналитик', '')
        return True
    if cmd in ('итоги', 'итог'):
        s = PM_SESSION
        if s["kills"] or s["deaths"]:
            _pm_analitik_report(s, prefix='ИТОГИ СЕЙЧАС: ', force_chat=True)
        else:
            notify('Итогов пока нет — фрагов в матче ещё не было.')
        return True
    if cmd in ('викторина', 'quiz'):
        if lvl < 2:
            notify('Доступно только с ролью админа или выше.', (1.0, 0.3, 0.3))
            return True
        _pm_ai_set_feat('quiz_on', 'ИИ-викторина', '')
        if PM_AI["quiz_on"]:
            PM_AI["quiz_t"] = 0.0
        return True
    if cmd in ('ответ', 'answer'):
        _pm_quiz_answer(arg1)
        return True
    if cmd in ('счёт', 'score'):
        _pm_quiz_scores()
        return True
    if cmd in ('прогноз', 'pred'):
        if lvl < 2:
            notify('Доступно только с ролью админа или выше.', (1.0, 0.3, 0.3))
            return True
        _pm_ai_set_feat('pred_on', 'ИИ-прогноз', '')
        if PM_AI["pred_on"]:
            act = get_foreground()
            if act is not None:
                _pm_pred_start(act)
        return True
    if cmd in ('судья', 'referee'):
        if lvl < 2:
            notify('Доступно только с ролью админа или выше.', (1.0, 0.3, 0.3))
            return True
        _pm_ai_set_feat('referee', 'ИИ-судья', '')
        return True
    if cmd in ('босс', 'boss'):
        if lvl < 2:
            notify('Доступно только с ролью админа или выше.', (1.0, 0.3, 0.3))
            return True
        _pm_ai_set_feat('boss_on', 'ИИ-босс', '')
        PM_AI["boss_t"] = 0.0
        return True
    if cmd in ('квесты', 'quest'):
        if lvl < 2:
            notify('Доступно только с ролью админа или выше.', (1.0, 0.3, 0.3))
            return True
        _pm_ai_set_feat('quest_on', 'ИИ-квесты', '')
        PM_AI["quest_t"] = 0.0
        return True
    if cmd in ('хаос', 'chaos'):
        if lvl < 2:
            notify('Доступно только с ролью админа или выше.', (1.0, 0.3, 0.3))
            return True
        _pm_ai_set_feat('chaos_on', 'ИИ-хаос', '')
        PM_AI["chaos_t"] = 0.0
        return True
    if cmd in ('оракул', 'oracle'):
        if lvl < 2:
            notify('Доступно только с ролью админа или выше.', (1.0, 0.3, 0.3))
            return True
        _pm_ai_set_feat('oracle_on', 'ИИ-оракул', '')
        if PM_AI["oracle_on"]:
            act = get_foreground()
            if act is not None:
                _pm_oracle_start(act)
        return True
    if cmd in ('статус', 'status'):
        _pm_ai_status()
        return True
    if cmd in ('сложность', 'difficulty'):
        notify('Классификации ботов убраны — все боты одинаковые. '
               'Ставь ботов числом: !боты 5', (0.4, 0.9, 1.0))
        return True
    return False


PM_VOTE = {'phase': None, 'kind': None, 'target': None, 'votes': set(),
           'against': set(), 'needed': 0, 'total': 0, 'started': 0.0}


def _pm_vote_online():
    try:
        act = get_foreground()
    except Exception:
        act = None
    if act is None:
        return 0
    try:
        return len(act.players)
    except Exception:
        return 0


def _pm_vote_stop(reason=None):
    if PM_VOTE['phase'] is None:
        return
    PM_VOTE.update(phase=None, kind=None, target=None, votes=set(),
                   against=set(), needed=0, total=0, started=0.0)
    if reason:
        notify(reason, (1.0, 0.6, 0.2))


def _pm_vote_expire_check():
    if PM_VOTE['phase'] == 'voting':
        try:
            import time
            if time.time() - PM_VOTE['started'] > 60.0:
                _pm_vote_stop('Время голосования вышло — недостаточно голосов.')
        except Exception:
            pass


def _pm_vote_start(kind, target):
    if PM_VOTE['phase'] is not None:
        notify('Голосование уже идёт. Голосуйте: !да или !нет', (1.0, 0.8, 0.2))
        return
    total = _pm_vote_online()
    if total < 2:
        notify('Для голосования нужно минимум 2 игрока в матче.')
        return
    needed = total // 2 + 1
    PM_VOTE.update(phase='voting', kind=kind, target=target, votes=set(),
                   against=set(), needed=needed, total=total)
    try:
        import time
        PM_VOTE['started'] = time.time()
    except Exception:
        PM_VOTE['started'] = 0.0
    if kind == 'kick':
        notify(f'Голосование за кик: «{target}». Нужно {needed} из {total} '
               f'голосов (60 сек). Голосуйте: !да', (1.0, 0.8, 0.2))
    else:
        notify(f'Голосование за смену карты. Нужно {needed} из {total} '
               f'голосов (60 сек). Голосуйте: !да', (1.0, 0.8, 0.2))


def _pm_vote_cast(sender_key, yes):
    if PM_VOTE['phase'] != 'voting':
        if MINI_VOTE.get('phase') == 'voting' and yes:
            try:
                cast_vote(sender_key)
                return
            except Exception:
                pass
        notify('Сейчас нет активного голосования. Начать: !голоскик <ник> или !карту')
        return
    try:
        import time
        if time.time() - PM_VOTE['started'] > 60.0:
            _pm_vote_stop('Время голосования вышло.')
            return
    except Exception:
        pass
    if yes:
        if sender_key in PM_VOTE['votes']:
            notify('Вы уже голосовали «за».')
            return
        PM_VOTE['votes'].add(sender_key)
    else:
        if sender_key in PM_VOTE['against']:
            notify('Вы уже голосовали «против».')
            return
        PM_VOTE['against'].add(sender_key)
    n_yes = len(PM_VOTE['votes'])
    n_no = len(PM_VOTE['against'])
    if n_no >= PM_VOTE['needed']:
        _pm_vote_stop(f'Голосование провалено: {n_no} «против».')
        return
    if n_yes >= PM_VOTE['needed']:
        kind = PM_VOTE['kind']
        target = PM_VOTE['target']
        _pm_vote_stop(None)
        if kind == 'kick':
            _pm_vote_do_kick(target)
        else:
            _pm_vote_do_map()


def _pm_vote_do_kick(target):
    low = str(target).lower()
    try:
        roster = bs.get_game_roster()
    except Exception:
        roster = []
    for entry in roster:
        try:
            cid = entry.get('client_id')
            if cid is None or cid < 0 or entry.get('spec', False):
                continue
            cand = [str(entry.get('display_string', ''))]
            for pl in entry.get('players', []):
                nm = pl.get('name') if isinstance(pl, dict) else None
                if nm:
                    cand.append(str(nm))
            for nm in cand:
                if nm and low in nm.lower():
                    try:
                        bs.disconnect_client(cid)
                        notify(f'Голосование пройдено — {nm} отключён от сервера.',
                               (0.2, 1.0, 0.4))
                    except Exception:
                        print('[plugin] ошибка кика:')
                        print(traceback.format_exc())
                    return
        except Exception:
            continue
    notify(f'Игрок «{target}» не найден среди подключённых.', (1.0, 0.5, 0.2))


def _pm_vote_do_map():
    try:
        act = get_foreground()
    except Exception:
        act = None
    if act is None:
        notify('Нет активного матча для смены карты.')
        return
    try:
        with act.context:
            act.end(results=None, delay=0.0, force=True)
        notify('Голосование пройдено - карта меняется...', (0.2, 1.0, 0.4))
        return
    except Exception:
        pass
    try:
        with act.context:
            act.end(force=True)
        notify('Голосование пройдено - карта меняется...', (0.2, 1.0, 0.4))
    except Exception:
        print('[plugin] не удалось сменить карту:')
        print(traceback.format_exc())


_AM = {"win": None, "input": None, "nick": None, "tab": "players"}


def _am_close():
    try:
        if _AM["win"] is not None:
            bui.containerwidget(edit=_AM["win"], transition="out_right")
    except Exception:
        pass
    _AM["win"] = None
    _AM["input"] = None


def _am_act(cmdline):
    """Кнопка меню выполняет ту же команду, что вводит хост в чате."""
    try:
        execute_command(cmdline, "owner", "Host", "")
    except Exception:
        print("[plugin] ОШИБКА ДЕЙСТВИЯ МЕНЮ:")
        print(traceback.format_exc())


def _am_say():
    try:
        text = (bui.textwidget(query=_AM["input"]) or "").strip()
        if text:
            _am_act("объявление " + text)
            bui.textwidget(edit=_AM["input"], text="")
    except Exception:
        print("[plugin] ОШИБКА ДЕЙСТВИЯ МЕНЮ:")
        print(traceback.format_exc())


def _am_build():
    """Окно админ-меню с вкладками ИГРОКИ / МАТЧ / СЕРВЕР."""
    try:
        if not (hasattr(bui, "containerwidget") and hasattr(bui, "buttonwidget")
                and hasattr(bui, "textwidget")):
            notify("Меню недоступно: в этой сборке нет UI-модуля.")
            return
        _am_close()
        W, H = 760.0, 580.0
        win = bui.containerwidget(transition="in_right", size=(W, H),
                                  on_cancel_call=_am_close)
        _AM["win"] = win
        bui.textwidget(parent=win, position=(W * 0.5, H - 28), size=(0, 0),
                       text="МЕНЮ АДМИНА", h_align="center", v_align="center",
                       scale=1.4, color=(1.0, 0.9, 0.4))
        bui.textwidget(parent=win, position=(W * 0.5, H - 52), size=(0, 0),
                       text="неизвестные команды теперь отвечают • !помощь — все команды",
                       h_align="center", v_align="center",
                       scale=0.62, color=(0.75, 0.75, 0.8))
        bui.buttonwidget(parent=win, position=(W - 64, H - 56), size=(48, 42),
                         label="X", on_activate_call=_am_close,
                         color=(0.75, 0.25, 0.25), textcolor=(1.0, 1.0, 1.0))

        # Вкладки
        tabs = (("ИГРОКИ", "players"), ("МАТЧ", "match"), ("СЕРВЕР", "server"))
        x = 26.0
        for label, key in tabs:
            active = (_AM.get("tab") == key)
            bui.buttonwidget(parent=win, position=(x, H - 92), size=(150, 36),
                             label=label, scale=0.75,
                             on_activate_call=babase.Call(_am_tab, key),
                             color=(0.18, 0.6, 0.18) if active
                             else (0.22, 0.22, 0.26),
                             textcolor=(1.0, 1.0, 1.0))
            if active:
                bui.textwidget(parent=win, position=(x, H - 132),
                               size=(150, 5),
                               text="", h_align="left", v_align="center",
                               color=(0.4, 0.9, 0.4))
            x += 158.0

        tab = _AM.get("tab", "players")
        if tab == "players":
            _am_page_players(win, W, H)
        elif tab == "match":
            _am_page_match(win, W, H)
        else:
            _am_page_server(win, W, H)

        # Объявление (внизу, на всех вкладках)
        _AM["input"] = bui.textwidget(parent=win, position=(26, 44),
                                      size=(500, 38), editable=True,
                                      max_chars=90, scale=0.9,
                                      h_align="left", v_align="center",
                                      color=(1.0, 1.0, 1.0),
                                      description="Текст объявления")
        bui.buttonwidget(parent=win, position=(540, 42), size=(110, 42),
                         label="Сказать", scale=0.8,
                         on_activate_call=babase.Call(_am_say),
                         color=(0.2, 0.55, 0.2), textcolor=(1.0, 1.0, 1.0))
    except Exception:
        print("[plugin] ОШИБКА ОТКРЫТИЯ МЕНЮ АДМИНА:")
        print(traceback.format_exc())
        _AM["win"] = None
        try:
            notify("Меню не открылось — смотрите лог консоли.", (1.0, 0.4, 0.2))
        except Exception:
            pass


def _am_tab(key):
    """Переключение вкладки — просто перерисовываем окно."""
    _AM["tab"] = key
    try:
        bui.pushcall(_am_build)
    except Exception:
        print("[plugin] ОШИБКА ДЕЙСТВИЯ МЕНЮ:")
        print(traceback.format_exc())


def _am_page_players(win, W, H):
    """Вкладка ИГРОКИ: действия по каждому игроку."""
    bui.textwidget(parent=win, position=(26, H - 122), size=(460, 20),
                   text="ИГРОКИ В МАТЧЕ — кнопки применяются сразу",
                   h_align="left", v_align="center",
                   scale=0.72, color=(0.6, 0.85, 1.0))
    try:
        roster = []
        for e in babase.get_roster():
            cid = e.get("client_id", None)
            if cid is None or cid < 0:
                continue
            # наблюдатели (spectate) не нужны в меню
            if e.get("spec_id", None) == cid:
                continue
            name = e.get("display_string") or ""
            real = ""
            if e.get("players"):
                real = str(e["players"][0].get("name", "")) or ""
            if not name:
                name = real or ("Игрок " + str(cid))
            # для команды — настоящее имя в матче, для показа — укороченное
            roster.append({"client_id": cid, "name": str(name),
                           "real": real or str(name)})
    except Exception:
        roster = []
    btns = (("Убить", "убить", None), ("Хил", "лечить", None),
            ("Фриз", "заморозить", None), ("Отп", "разморозить", None),
            ("Бог", "бог", (0.2, 0.5, 0.8)), ("Мут", "мут", (0.8, 0.5, 0.1)),
            ("Кик", "кик", (0.7, 0.2, 0.2)), ("Бан", "бан", (0.6, 0.1, 0.1)))
    y = H - 148
    shown = 0
    for e in roster:
        if y < 120:
            bui.textwidget(parent=win, position=(26, y + 20), size=(430, 20),
                           text="... и ещё " + str(len(roster) - shown)
                                + " игроков — остальные через !кик",
                           h_align="left", v_align="center", scale=0.7,
                           color=(0.7, 0.7, 0.7))
            break
        real = e["real"]
        bui.textwidget(parent=win, position=(26, y + 19), size=(200, 22),
                       text=e["name"][:18], h_align="left", v_align="center",
                       scale=0.72, color=(1.0, 1.0, 0.95))
        x = 232.0
        for label, cmd, col in btns:
            kw = {}
            if col:
                kw["color"] = col
            bui.buttonwidget(parent=win, position=(x, y), size=(62, 34),
                             label=label, scale=0.6,
                             on_activate_call=babase.WeakCall(
                                 _am_act, cmd + " " + real), **kw)
            x += 66
        y -= 50
        shown += 1
    if not roster:
        bui.textwidget(parent=win, position=(26, y + 30), size=(400, 20),
                       text="Нет игроков", h_align="left", v_align="center",
                       scale=0.8, color=(0.7, 0.7, 0.7))


def _am_page_match(win, W, H):
    """Вкладка МАТЧ: управление раундом, погодой и массовые действия."""
    bui.textwidget(parent=win, position=(26, H - 122), size=(460, 20),
                   text="МАТЧ — раунд, погода, таймер, боты",
                   h_align="left", v_align="center",
                   scale=0.72, color=(0.6, 0.85, 1.0))
    items = (("Слоумо", "слоумо", (0.3, 0.4, 0.7)),
             ("Конец раунда", "конец", (0.5, 0.3, 0.5)),
             ("Стоп-игра", "стопигра", (0.5, 0.3, 0.2)),
             ("Стоп-голос", "стопголос", (0.4, 0.4, 0.4)),
             ("Очистить чат", "очистить", (0.3, 0.5, 0.3)),
             ("След. карта", "следующий", (0.3, 0.45, 0.6)),
             ("Перезапуск", "перезапуск", (0.35, 0.35, 0.55)),
             ("Очистка бомб", "очистка", (0.45, 0.4, 0.25)),
             ("Гроза", "гроза", (0.45, 0.45, 0.55)),
             ("Таймер 60 с", "время 60", (0.2, 0.5, 0.45)),
             ("Таймер 3 мин", "время 180", (0.2, 0.5, 0.45)),
             ("Таймер выкл", "время отмена", (0.4, 0.3, 0.3)),
             ("ИИ вкл/выкл", "ии", (0.5, 0.35, 0.6)),
             ("+1 бот", "боты 1", (0.55, 0.35, 0.2)),
             ("+3 бота", "боты 3", (0.55, 0.35, 0.2)),
             ("Боты выкл", "боты выкл", (0.45, 0.3, 0.3)),
             ("Советник", "советник", (0.4, 0.6, 0.5)),
             ("Аналитик", "аналитик", (0.4, 0.6, 0.5)),
             ("Викторина", "викторина", (0.4, 0.6, 0.5)),
             ("Прогноз", "прогноз", (0.4, 0.6, 0.5)),
             ("Судья", "судья", (0.4, 0.6, 0.5)),
             ("ИИ-босс", "босс", (0.4, 0.6, 0.5)),
             ("Квесты", "квесты", (0.4, 0.6, 0.5)),
             ("Хаос", "хаос", (0.4, 0.6, 0.5)),
             ("Оракул", "оракул", (0.4, 0.6, 0.5)),
             ("Итоги", "итоги", (0.4, 0.6, 0.5)),
             ("Сложность", "сложность", (0.55, 0.35, 0.2)),
             ("Счёт", "счёт", (0.4, 0.6, 0.5)))
    x0, bw, step = 26.0, 146.0, 158.0
    x, y = x0, H - 152
    for idx, (label, cmd, col) in enumerate(items):
        if idx == 12:
            y -= 46
            bui.textwidget(parent=win, position=(26, y + 44),
                           size=(460, 18),
                           text="— ИИ: помощники, викторина, босс —",
                           h_align="left", v_align="center",
                           scale=0.62, color=(0.55, 0.55, 0.62))
        bui.buttonwidget(parent=win, position=(x, y), size=(bw, 36),
                         label=label, scale=0.7,
                         on_activate_call=babase.Call(_am_act, cmd),
                         color=col)
        x += step
        if x >= x0 + 4 * step:
            x = x0
            y -= 44
    bui.textwidget(parent=win, position=(26, y - 12), size=(300, 20),
                   text="НА ВСЕХ СРАЗУ", h_align="left", v_align="center",
                   scale=0.75, color=(0.6, 0.85, 1.0))
    all_btns = (("Все хил", "всехилы"), ("Все бог", "всебоги"),
                ("Все фриз", "всефризы"), ("Все отп", "всеотп"))
    x = 26.0
    y -= 46
    for label, cmd in all_btns:
        bui.buttonwidget(parent=win, position=(x, y), size=(110, 36),
                         label=label, scale=0.7,
                         on_activate_call=babase.Call(_am_act, cmd),
                         color=(0.25, 0.45, 0.25))
        x += 118.0


def _am_nick_act(cmd):
    """Действие по нику из поля ввода на вкладке СЕРВЕР."""
    try:
        nick = (bui.textwidget(query=_AM.get("nick")) or "").strip()
        if not nick:
            notify("Впишите ник (можно часть имени) в поле под кнопками.")
            return
        _am_act(cmd + " " + nick)
    except Exception:
        print("[plugin] ОШИБКА ДЕЙСТВИЯ МЕНЮ:")
        print(traceback.format_exc())


def _am_page_server(win, W, H):
    """Вкладка СЕРВЕР: сводки, роли и действия по нику из поля."""
    bui.textwidget(parent=win, position=(26, H - 118), size=(300, 20),
                   text="СЕРВЕР", h_align="left", v_align="center",
                   scale=0.8, color=(0.6, 0.85, 1.0))
    info = (("Отчёт", "отчёт"), ("Активность", "активность"),
            ("Банлист", "банлист"), ("Топ игроков", "топ"),
            ("Список игроков", "список"), ("Список ролей", "роли"))
    x, y = 26.0, H - 150
    for k, (label, cmd) in enumerate(info):
        bui.buttonwidget(parent=win, position=(x, y), size=(150, 36),
                         label=label, scale=0.7,
                         on_activate_call=babase.Call(_am_act, cmd),
                         color=(0.3, 0.4, 0.55))
        if k % 3 == 2:
            x = 26.0
            y -= 44
        else:
            x += 158.0

    # Действие по нику из поля
    bui.textwidget(parent=win, position=(26, y - 12), size=(300, 20),
                   text="ДЕЙСТВИЕ ПО НИКУ", h_align="left", v_align="center",
                   scale=0.75, color=(0.6, 0.85, 1.0))
    y -= 50
    _AM["nick"] = bui.textwidget(parent=win, position=(26, y),
                                 size=(280, 38), editable=True,
                                 max_chars=20, scale=0.9,
                                 h_align="left", v_align="center",
                                 color=(1.0, 1.0, 1.0),
                                 description="Ник (можно часть)")
    acts = (("Кик", "кик"), ("Бан", "бан"), ("Разбан", "разбан"),
            ("Мут", "мут"), ("Админ", "роль админ"), ("Взрыв", "взрыв"))
    x = 316.0
    for label, cmd in acts:
        bui.buttonwidget(parent=win, position=(x, y), size=(66, 38),
                         label=label, scale=0.65,
                         on_activate_call=babase.Call(_am_nick_act, cmd),
                         color=(0.4, 0.35, 0.5))
        x += 70.0
    bui.textwidget(parent=win, position=(26, y - 26), size=(600, 20),
                   text="Кик/Бан/Мут/Админ/Взрыв — по нику выше; Разбан снимает бан из бан-листа",
                   h_align="left", v_align="center", scale=0.6,
                   color=(0.65, 0.65, 0.65))


def _am_open():
    try:
        bui.pushcall(_am_build)
    except Exception:
        print("[plugin] ОШИБКА ОТКРЫТИЯ МЕНЮ АДМИНА:")
        print(traceback.format_exc())
        notify("Меню не открылось — смотрите лог консоли.", (1.0, 0.4, 0.2))


# ba_meta export babase.Plugin
class AllInOneRolesAndRuPlugin(babase.Plugin):
    def __init__(self):
        super().__init__()
        self._started = False
        self._start_plugin()

    def on_app_running(self):
        self._start_plugin()

    def _start_plugin(self):
        if self._started:
            return
        self._started = True

        try:
            patch_all_visual_text()

            self._visual_timer = babase.AppTimer(0.03, visual_update_tick, repeat=True)
            self._chat_timer = babase.AppTimer(0.12, poll_chat_messages, repeat=True)
            self._cache_timer = babase.AppTimer(10.0, save_trans_cache, repeat=True)
            self._vote_timer = babase.AppTimer(5.0, _pm_vote_expire_check, repeat=True)
            self._welcome_timer = babase.AppTimer(2.0, _os_welcome_tick, repeat=True)
            seed_chat_history()
            babase.apptimer(2.0, _pm_ai_start)
            babase.apptimer(2.0, lambda: notify("Турбо-плагин (Роли + Мгновенный перевод) активен!"))
        except Exception as exc:
            err_msg = f"Ошибка плагина: {exc}"
            print(traceback.format_exc())
            babase.apptimer(2.0, lambda: babase.screenmessage(err_msg, color=(1.0, 0.2, 0.2)))


def _pm_bot_sync_scoreboard():
    """Строки ботов в таблице всегда показывают реальный счёт."""
    try:
        act = get_foreground()
        if act is None:
            return
        kind, mx = _pm_scoreboard_kind(act)
        if isinstance(act, _KillsModeBase) and not getattr(act, '_end_done', True):
            _pm_bot_scoreboard_update(act, 'kills',
                                      getattr(act, '_kills_to_win', None))
        elif isinstance(act, _LastManBase):
            _pm_bot_scoreboard_update(act, 'deaths', None)
        else:
            _pm_bot_scoreboard_update(act, kind, mx)
        _pm_timeheld_tick(act)
    except Exception:
        pass


def _pm_timeheld_tick(act):
    """Тик режимов с удержанием: Избранный (бот) и очки в Удержании."""
    try:
        gnm = type(act).__name__
        if gnm == 'ChosenOneGame':
            _pm_chosen_tick(act)
        elif gnm == 'KeepAwayGame':
            _pm_keepaway_tick(act)
    except Exception:
        pass


def _pm_chosen_tick(act):
    """Счёт времени держания для бота-избранного."""
    try:
        name = PM_BOTS.get('chosen')
        if not name:
            return
        bot = None
        for b in PM_BOTS.get('bots', []):
            if _pm_bot_name(b) == name and _pm_bot_alive(b):
                bot = b
                break
        if bot is None:
            # избранный бот погиб — снимаем статус и возвращаем флаг
            _pm_chosen_clear(act)
            return
        tmo = int(getattr(act, '_chosen_one_time', 30) or 30)
        now = babase.apptime()
        if PM_BOTS.get('chosen_t') is None:
            PM_BOTS['chosen_t'] = now
        if now - PM_BOTS['chosen_t'] >= 1.0:
            PM_BOTS['chosen_t'] = now
            PM_BOTS['chosen_left'] = max(
                0, int(PM_BOTS.get('chosen_left', tmo)) - 1)
            left = PM_BOTS['chosen_left']
            t = getattr(bot, '_pm_team', None)
            if t is not None:
                _pm_sb_set(act, t, left, tmo, countdown=True)
            try:
                bot.set_score_text(str(left), color=(1.0, 0.9, 0.4),
                                   flash=False)
            except Exception:
                pass
            if left <= 0:
                notify('ИИ-боты победили!', (0.8, 0.4, 1.0))
                PM_BOTS['chosen'] = None
                endg = getattr(act, 'end_game', None)
                if endg is not None:
                    with act.context:
                        try:
                            bs.timer(0.5, endg)
                        except Exception:
                            endg()
    except Exception:
        pass


def _pm_chosen_clear(act):
    """Снятие статуса избранного с бота и возврат флага на карту."""
    try:
        PM_BOTS['chosen'] = None
        PM_BOTS['chosen_left'] = None
        PM_BOTS['chosen_t'] = None
        lt = PM_BOTS.get('chosen_light')
        if lt is not None:
            try:
                nd = getattr(lt, 'node', None)
                if nd is not None:
                    nd.delete()
            except Exception:
                pass
            PM_BOTS['chosen_light'] = None
        try:
            if getattr(act, '_flag', None) is None:
                from bascenev1lib.actor.flag import Flag
                pos = getattr(act, '_flag_spawn_pos', None)
                if pos is not None:
                    with act.context:
                        Flag.project_stand(pos)
                        act._flag = Flag(color=(1, 0.9, 0.2),
                                         position=pos, touchable=False)
        except Exception:
            pass
        try:
            notify('Избранный пал! Флаг снова на карте.', (0.4, 0.9, 1.0))
        except Exception:
            pass
    except Exception:
        pass


def _pm_keepaway_tick(act):
    """Копим секунды держания флага ботом в Удержании; победа по лимиту."""
    try:
        mx = int(getattr(act, '_hold_time', 30) or 30)
        held = PM_BOTS.setdefault('held', {})
        for b in PM_BOTS.get('bots', []):
            if not _pm_bot_alive(b):
                continue
            nm = _pm_bot_name(b)
            try:
                nd = getattr(b, 'node', None)
                hold = getattr(nd, 'hold_node', None)
                if (hold is not None and hold.exists()
                        and hold.getnodetype() == 'flag'):
                    held[nm] = float(held.get(nm, 0.0)) + 0.2
                    t = getattr(b, '_pm_team', None)
                    if t is not None:
                        _pm_sb_set(act, t,
                                   max(0, int(round(mx - held[nm]))),
                                   mx, countdown=True)
                    if held[nm] >= mx:
                        notify('ИИ-боты победили!', (0.8, 0.4, 1.0))
                        held[nm] = mx
                        endg = getattr(act, 'end_game', None)
                        if endg is not None:
                            with act.context:
                                try:
                                    bs.timer(0.5, endg)
                                except Exception:
                                    endg()
            except Exception:
                pass
    except Exception:
        pass


def _pm_flee_from_all(bot, act):
    """Бот убегает от ближайшего живого противника (с флагом/избранный)."""
    try:
        nd = bot.node
        if nd is None or not nd.exists():
            return False
        pos = tuple(nd.position)
        best = None
        bestd = 1e18
        try:
            for p in act.players:
                a = getattr(p, 'actor', None)
                pnd = getattr(a, 'node', None)
                if pnd is None or not pnd.exists() or not a.is_alive():
                    continue
                pp = tuple(pnd.position)
                d = (pp[0] - pos[0]) ** 2 + (pp[2] - pos[2]) ** 2
                if d < bestd:
                    bestd = d
                    best = pp
        except Exception:
            pass
        for o in PM_BOTS.get('bots', []):
            if o is bot:
                continue
            try:
                ond = getattr(o, 'node', None)
                if ond is None or not ond.exists():
                    continue
                op = tuple(ond.position)
                d = (op[0] - pos[0]) ** 2 + (op[2] - pos[2]) ** 2
                if d < bestd:
                    bestd = d
                    best = op
            except Exception:
                pass
        if best is None:
            return False
        dd = max(math.sqrt(bestd), 0.001)
        dx = (pos[0] - best[0]) / dd
        dz = (pos[2] - best[2]) / dd
        try:
            bot.on_run(1.0)
        except Exception:
            pass
        bot.on_move_left_right(dx)
        bot.on_move_up_down(-dz)
        return True
    except Exception:
        return False


def _pm_chosen_logic(bot, act):
    """Логика бота в 'Избранном': взять флаг, стать избранным, убегать."""
    try:
        if PM_BOTS.get('chosen') == _pm_bot_name(bot):
            return _pm_flee_from_all(bot, act) or True
        if getattr(act, '_chosen_one_player', None) is not None:
            # избран настоящий игрок — бот дерётся по обычной логике
            bot.target_flag = None
            return False
        fl = getattr(act, '_flag', None)
        fnd = getattr(fl, 'node', None) if fl is not None else None
        if fnd is None or not fnd.exists():
            bot.target_flag = None
            return False
        try:
            pos = tuple(bot.node.position)
        except Exception:
            return False
        fp = tuple(fnd.position)
        d = math.sqrt((fp[0] - pos[0]) ** 2 + (fp[2] - pos[2]) ** 2)
        if d < 1.0:
            _pm_chosen_make_bot(bot, act)
            return True
        bot.target_flag = fl
        return False
    except Exception:
        return False


def _pm_chosen_make_bot(bot, act):
    """Бот становится избранным: аура, перчатки/щит, флаг убирается."""
    try:
        name = _pm_bot_name(bot)
        PM_BOTS['chosen'] = name
        left = int(getattr(act, '_chosen_one_time', 30) or 30)
        PM_BOTS['chosen_left'] = left
        PM_BOTS['chosen_t'] = babase.apptime()
        try:
            fnd = getattr(getattr(act, '_flag', None), 'node', None)
            if fnd is not None and fnd.exists():
                fnd.delete()
            act._flag = None
        except Exception:
            pass
        with act.context:
            try:
                if getattr(act, '_chosen_one_gets_gloves', True):
                    bot.handlemessage(bs.PowerupMessage('punch'))
                if getattr(act, '_chosen_one_gets_shield', False):
                    bot.handlemessage(bs.PowerupMessage('shield'))
                light = bs.newnode('light', attrs={
                    'intensity': 0.6, 'height_attenuated': False,
                    'volume_intensity_scale': 0.1, 'radius': 0.13,
                    'color': (1.0, 0.9, 0.4)})
                try:
                    bs.animate(light, 'intensity',
                               {0: 1.0, 0.2: 0.4, 0.4: 1.0}, loop=True)
                    bot.node.connectattr('position', light, 'position')
                except Exception:
                    pass
                PM_BOTS['chosen_light'] = light
            except Exception:
                pass
        try:
            notify('Бот ' + name + ' стал избранным! Убейте его!',
                   (1.0, 0.9, 0.4))
        except Exception:
            pass
        print('[plugin] ИЗБРАННЫЙ: {} | до победы: {} с'.format(name, left))
    except Exception:
        print('[plugin] ОШИБКА ИЗБРАННОГО БОТА:')
        print(traceback.format_exc())


def _pm_bot_find_killer(sp):
    """Убийца бота: движковый след (4 сек) или наш след удара (5 сек)."""
    killer = None
    try:
        lp = getattr(sp, 'last_player_attacked_by', None)
        lat = getattr(sp, 'last_attacked_time', None)
        if lp is not None and lat is not None and \
                (babase.apptime() - float(lat)) < 4.0:
            killer = lp
    except Exception:
        killer = None
    if killer is None:
        try:
            att = getattr(sp, '_pm_last_hit_by', None)
            if att is not None and babase.apptime() - att[1] < 5.0:
                killer = att[0]
        except Exception:
            killer = None
    return killer


_VANILLA_KILL_GAMES = ('DeathMatchGame', 'FreeForAllGame')


def _pm_vanilla_bot_killer_credit(act, bot_killer):
    """Бот убил игрока в ванильной игре: фраг этому боту, своя строка табло."""
    try:
        if act is None or bot_killer is None:
            return False
        bteam = getattr(bot_killer, '_pm_team', None)
        if bteam is None:
            return False
        # дедуп не нужен: вызов один на каждую смерть жертвы,
        # а общий флаг _pm_bot_credited здесь блокировал бы будущие фраги бота
        name = _pm_bot_name(bot_killer)
        sc = PM_BOTS.setdefault('score', {})
        sc[name] = sc.get(name, 0) + 1
        stw = getattr(act, '_score_to_win', None)
        sb = getattr(act, '_scoreboard', None)
        with act.context:
            try:
                _pm_sb_set(act, bteam, sc[name], stw)
            except Exception:
                pass
            try:
                if stw is not None:
                    bot_killer.set_score_text(
                        str(sc[name]) + '/' + str(stw),
                        color=getattr(bteam, 'color', (0.7, 0.4, 1.0)),
                        flash=True)
            except Exception:
                pass
            try:
                if stw is not None and sc[name] >= stw:
                    notify('ИИ-боты победили!', (0.8, 0.4, 1.0))
                    endg = getattr(act, 'end_game', None)
                    if endg is not None:
                        bs.timer(0.5, endg)
            except Exception:
                pass
        try:
            print('[plugin] ОЧКО ЗАЧТЕНО боту: {} | счёт бота: {}'.format(
                name, sc[name]))
        except Exception:
            pass
        return True
    except Exception:
        print('[plugin] ОШИБКА ЗАЧЁТА ФРАГА БОТУ:')
        print(traceback.format_exc())
        return False


def _pm_generic_team_credit(act, team):
    """Универсальный зачёт фрага команде в кастомных режимах (SnowballFight
    и другие TeamGameActivity): team.score или gameData['score'], табло
    _scoreboard/_scoreBoard, обновление _update_scoreboard/_updateScoreBoard."""
    try:
        if act is None or team is None:
            return False
        with act.context:
            try:
                score = getattr(team, 'score', None)
                if score is not None:
                    team.score = score + 1
                else:
                    gd = getattr(team, 'gameData', None)
                    if gd is None:
                        return False
                    score = gd.get('score', 0)
                    gd['score'] = score + 1
                score = score + 1
                sb = getattr(act, '_scoreboard', None)
                if sb is None:
                    sb = getattr(act, '_scoreBoard', None)
                if sb is not None:
                    mx = getattr(act, '_score_to_win', None)
                    if mx is None:
                        mx = getattr(act, '_scoreToWin', None)
                    if mx is None:
                        mx = 999
                    try:
                        sb.set_team_value(team, score, mx)
                    except Exception:
                        try:
                            sb.setTeamValue(team, score, mx)
                        except Exception:
                            pass
                upd = getattr(act, '_update_scoreboard', None)
                if upd is None:
                    upd = getattr(act, '_updateScoreBoard', None)
                if upd is not None:
                    upd()
            except Exception:
                print('[plugin] GENERIC-ЗАЧЁТ: ошибка обновления счёта')
                print(traceback.format_exc())
                return False
        win = getattr(act, '_score_to_win', None)
        if win is None:
            win = getattr(act, '_scoreToWin', None)
        if isinstance(win, int) and win > 0 and score >= win:
            try:
                notify('ИИ-боты победили!', (0.8, 0.4, 1.0))
            except Exception:
                pass
            try:
                endg = getattr(act, 'end_game', None)
                if endg is not None:
                    bs.timer(0.5, endg)
            except Exception:
                pass
        return True
    except Exception:
        print('[plugin] GENERIC-ЗАЧЁТ: сбой')
        print(traceback.format_exc())
        return False


def _pm_vanilla_bot_death_credit(act, bot, killer):
    """Зачёт фрага за бота в ванильных играх (плейлист по умолчанию).

    Работает как движковый зачёт в DeathMatch: +1 счёту команды убийцы,
    обновление табло и проверка победы. Только для игр, где счёт = фраги,
    и только если убийца — человек (боты очков не зарабатывают).
    """
    try:
        if bot is None or getattr(bot, '_pm_bot_credited', False):
            return False
        if act is None or killer is None:
            return False
        try:
            bot._pm_bot_credited = True
        except Exception:
            pass
        # убийца может прийти спазом игрока - конвертируем в игрока
        if not isinstance(killer, bs.Player):
            plk = getattr(killer, 'player', None)
            if isinstance(plk, bs.Player):
                killer = plk
        # очки за фраги даём только там, где счёт означает фраги
        if type(act).__name__ not in _VANILLA_KILL_GAMES:
            # универсальный путь для кастомных режимов (SnowballFight и др.)
            if isinstance(killer, bs.Player):
                tm = getattr(killer, 'team', None)
                if tm is not None and _pm_generic_team_credit(act, tm):
                    return True
            try:
                print('[plugin] ЗАЧЁТ ОТКАЗ ({}): след не дал очка (тип убийцы: {})'.format(
                    type(act).__name__, type(killer).__name__))
            except Exception:
                pass
            return False
        if not isinstance(killer, bs.Player):
            return _pm_vanilla_bot_killer_credit(act, killer)
        team = getattr(killer, 'team', None)
        if team is None:
            try:
                print('[plugin] ЗАЧЁТ ОТКАЗ: у убийцы нет команды (тип: {})'.format(
                    type(killer).__name__))
            except Exception:
                pass
            return False
        try:
            bot._pm_bot_credited = True
        except Exception:
            pass
        stw = getattr(act, '_score_to_win', None)
        sb = getattr(act, '_scoreboard', None)
        with act.context:
            team.score = getattr(team, 'score', 0) + 1
            try:
                if sb is not None and stw is not None:
                    sb.set_team_value(team, team.score, stw)
            except Exception:
                pass
            try:
                upd = getattr(act, '_update_scoreboard', None)
                if upd is not None:
                    upd()
            except Exception:
                pass
            try:
                spa = getattr(killer, 'actor', None)
                if spa is not None and stw is not None:
                    spa.set_score_text(
                        str(team.score) + '/' + str(stw),
                        color=getattr(team, 'color', (1.0, 1.0, 1.0)),
                        flash=True)
            except Exception:
                pass
            try:
                if stw is not None and any(
                        getattr(t, 'score', 0) >= stw for t in act.teams):
                    endg = getattr(act, 'end_game', None)
                    if endg is not None:
                        bs.timer(0.5, endg)
            except Exception:
                pass
        try:
            print('[plugin] ОЧКО ЗАЧТЕНО:', _pm_ai_name(killer),
                  '| счёт:', team.score)
        except Exception:
            pass
        return True
    except Exception:
        print('[plugin] ОШИБКА ЗАЧЁТА В МАТЧЕ:')
        print(traceback.format_exc())
        return False


def _pm_unified_bot_death(sp):
    """Смерть бота на DieMessage: зачёт только когда убийца известен НАМ.

    Главное правило: здесь НЕ ставим отметку «зачтено» и НЕ зачитываем очко,
    если убийцу найти не удалось — иначе мы перехватываем учёт раньше
    движкового SpazBotDiedMessage (у него убийца точнее) и очко теряется.
    Если след есть — зачитываем сразу. Если следа нет — движок дошлёт своё
    сообщение, а наша отложенная проверка сработает только если он не дошёл.
    """
    try:
        if getattr(sp, '_pm_bot_credited', False):
            return
        killer = _pm_bot_find_killer(sp)
        if killer is not None:
            act = get_foreground()
            if act is not None and hasattr(act, '_pm_bot_death_credit'):
                with act.context:
                    act._pm_bot_death_credit(sp, killer)
            else:
                if not _pm_vanilla_bot_death_credit(act, sp, killer):
                    try:
                        print('[plugin] БОТ ПОГИБ:', _pm_bot_name(sp), '| убийца:',
                              _pm_ai_name(killer), '| (режим: счёт фрагов не ведётся)')
                    except Exception:
                        pass
            return
        # Убийцы у нас нет: возможно, его знает движок. Не мешаем ему.
        def _late():
            try:
                if getattr(sp, '_pm_bot_credited', False):
                    return
                act = get_foreground()
                if act is not None and hasattr(act, '_pm_bot_death_credit'):
                    with act.context:
                        act._pm_bot_death_credit(sp, _pm_bot_find_killer(sp))
            except Exception:
                pass
        try:
            bs.timer(0.6, _late)
        except Exception:
            pass
    except Exception:
        pass


def _pm_install_bot_hook():
    """Прямой хук на класс бота: смерть бота ловится всегда, во всех режимах."""
    try:
        from bascenev1lib.actor.spazbot import SpazBot as _SBB
        if getattr(_SBB, '_pm_bot_hooked', False):
            return
        orig = _SBB.handlemessage

        # Смерти ботов ловятся через DieMessage в _bh ниже: движок доставляет
        # DieMessage на спаза бота всегда (это единственный надёжный канал).
        def _bh(self, msg):
            if isinstance(msg, bs.DieMessage) and not hasattr(self, 'held_count'):
                # бот не догенерировался (ошибка конструктора) — глотаем DieMessage,
                # чтобы __del__ движка не падал на held_count/last_player_held_by
                try:
                    self._pm_broken_bot = True
                except Exception:
                    pass
                return
            try:
                orig(self, msg)
            finally:
                try:
                    if isinstance(msg, bs.HitMessage):
                        try:
                            sp = msg.get_source_player(bs.Player)
                            if sp is not None:
                                self._pm_last_hit_by = (sp, babase.apptime())
                        except Exception:
                            pass
                    if isinstance(msg, bs.DieMessage):
                        _pm_unified_bot_death(self)
                except Exception:
                    pass

        _SBB.handlemessage = _bh
        _SBB._pm_bot_hooked = True
        # хук на бросок бомбы: запоминаем последнего бросившего бота
        try:
            if not getattr(_SBB, '_pm_drop_hooked', False):
                orig_drop = _SBB.drop_bomb

                def _dh(self, *a, **k):
                    bomb = orig_drop(self, *a, **k)
                    try:
                        PM_BOTS['throw'] = (self, babase.apptime())
                    except Exception:
                        pass
                    try:
                        bn = getattr(bomb, 'node', None)
                        if bn is not None:
                            m = PM_BOTS.setdefault('bombowners', {})
                            m[bn.id] = self
                            if len(m) > 40:
                                m.pop(next(iter(m)))
                    except Exception:
                        pass
                    return bomb

                _SBB.drop_bomb = _dh
                _SBB._pm_drop_hooked = True
        except Exception:
            print('[plugin] ХУК БРОСКА БОТОВ НЕ УСТАНОВЛЕН:')
            print(traceback.format_exc())
    except Exception:
        print('[plugin] БОТ-ХУК НЕ УСТАНОВЛЕН:')
        print(traceback.format_exc())



# ===== [PM] АВТОСЕРВЕР: сервер держит матч без постоянного хостинга =====

PM_SERVER_STATE = {"on": False, "bots": 3, "mode": "ffa",
                   "last_t": None, "first_at": None, "mode_printed": None}
PM_SERVER_CFG_FILE = None


def _pm_server_cfg_path():
    global PM_SERVER_CFG_FILE
    if PM_SERVER_CFG_FILE is None:
        PM_SERVER_CFG_FILE = os.path.join(USER_DIR, "pm_server.json")
    return PM_SERVER_CFG_FILE


def _pm_server_load():
    try:
        with open(_pm_server_cfg_path(), "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            PM_SERVER_STATE["on"] = bool(d.get("on", False))
            PM_SERVER_STATE["bots"] = max(1, min(int(d.get("bots", 3)), 10))
            PM_SERVER_STATE["mode"] = d.get("mode", "ffa") if d.get("mode") in ("ffa", "teams") else "ffa"
    except Exception:
        pass


def _pm_server_save():
    try:
        with open(_pm_server_cfg_path(), "w", encoding="utf-8") as f:
            json.dump({"on": PM_SERVER_STATE["on"], "bots": PM_SERVER_STATE["bots"],
                       "mode": PM_SERVER_STATE["mode"]}, f, ensure_ascii=False)
    except Exception:
        pass


def _pm_server_launch():
    """Запускает новую сессию по режиму из PM_SERVER_STATE."""
    try:
        from bascenev1lib.session import FreeForAllSession, TeamBaseSession
        try:
            from bascenev1lib.game.deathmatch import DeathMatchGame
        except Exception:
            from bascenev1lib.game.main import DeathMatchGame
        if PM_SERVER_STATE["mode"] == "teams":
            sess_cls = TeamBaseSession
        else:
            sess_cls = FreeForAllSession
        cfg = {"settings": {"score_to_end": 20, "time_limit": 300},
               "games": [DeathMatchGame], "players": []}
        bs.new_host_session(sess_cls(cfg))
        PM_SERVER_STATE["last_t"] = babase.apptime()
        print("[plugin] АВТОСЕРВЕР: сессия запущена (режим:", PM_SERVER_STATE["mode"], ")")
        return True
    except Exception:
        print("[plugin] АВТОСЕРВЕР: не смог запустить сессию")
        print(traceback.format_exc())
        return False


def _pm_server_tick():
    try:
        if not PM_SERVER_STATE["on"]:
            return
        now = babase.apptime()
        # первый тик: запоминаем время старта автосервера
        if PM_SERVER_STATE["first_at"] is None:
            PM_SERVER_STATE["first_at"] = now
        if PM_SERVER_STATE["last_t"] is None:
            PM_SERVER_STATE["last_t"] = now
        act = get_foreground()
        in_match = (act is not None and _pm_in_match(act))
        if in_match:
            # держим нужное число ботов в матче
            try:
                if PM_BOTS["count"] != PM_SERVER_STATE["bots"]:
                    PM_BOTS["count"] = PM_SERVER_STATE["bots"]
                if len([b for b in PM_BOTS["bots"] if _pm_bot_alive(b)]) < PM_SERVER_STATE["bots"]:
                    _pm_bots_autospawn()
            except Exception:
                pass
            PM_SERVER_STATE["last_t"] = now
            return
        # матч не идёт: раз в ~60 с мягкий призыв в чат
        if now - PM_SERVER_STATE["last_t"] > 30.0:
            gap = now - PM_SERVER_STATE["last_t"]
            if not hasattr(PM_SERVER_STATE, "_inv_t") or now - PM_SERVER_STATE.get("_inv_t", 0) > 60.0:
                PM_SERVER_STATE["_inv_t"] = now
                notify("Комната открыта! Приглашайте друзей - матч начнётся сам.")
            # перезапуск сессии
            if gap > 30.0:
                print("[plugin] АВТОСЕРВЕР: перезапуск сессии (нет матча ~%.0f с)" % gap)
                _pm_server_launch()
    except Exception:
        print("[plugin] АВТОСЕРВЕР: ошибка тика")
        print(traceback.format_exc())


def _pm_server_install_loop():
    def _loop():
        _pm_server_tick()
        babase.push_call(10.0, _loop)
    try:
        babase.push_call(10.0, _loop)
    except Exception:
        print("[plugin] АВТОСЕРВЕР: не смог запустить тик")
        print(traceback.format_exc())


def _pm_server_command(arg1, arg2):
    if arg1 in ("вкл", "on", "включить", "старт"):
        PM_SERVER_STATE["on"] = True
        PM_SERVER_STATE["first_at"] = None
        PM_SERVER_STATE["last_t"] = None
        _pm_server_save()
        notify(f"Автосервер ВКЛЮЧЁН: ботов {PM_SERVER_STATE['bots']}, "
               f"режим {'командный' if PM_SERVER_STATE['mode'] == 'teams' else 'каждый сам за себя'}.",
               (0.4, 0.9, 0.5))
        # первый запуск - мягко пробуем сразу
        babase.push_call(1.0, lambda: (_pm_server_tick(), None))
        return
    if arg1 in ("выкл", "off", "выключить", "стоп"):
        PM_SERVER_STATE["on"] = False
        _pm_server_save()
        notify("Автосервер ВЫКЛЮЧЕН.", (1.0, 0.5, 0.3))
        return
    if arg1 in ("боты", "bots"):
        try:
            n = int(arg2)
        except Exception:
            notify("Формат: !сервер боты <1-10>")
            return
        PM_SERVER_STATE["bots"] = max(1, min(n, 10))
        _pm_server_save()
        notify(f"Автосервер будет держать ботов: {PM_SERVER_STATE['bots']}.", (0.4, 0.9, 0.5))
        return
    if arg1 in ("режим", "mode"):
        m = (arg2 or "").strip().lower()
        if m in ("ffa", "сам", "каждый"):
            PM_SERVER_STATE["mode"] = "ffa"
        elif m in ("teams", "команды", "командный", "тим"):
            PM_SERVER_STATE["mode"] = "teams"
        else:
            notify("Формат: !сервер режим ffa | команды")
            return
        _pm_server_save()
        notify(f"Режим будущих матчей: {'командный' if PM_SERVER_STATE['mode'] == 'teams' else 'каждый сам за себя'}.",
               (0.4, 0.9, 0.5))
        return
    if arg1 in ("старт", "запуск"):
        PM_SERVER_STATE["last_t"] = 0.0
        PM_SERVER_STATE["first_at"] = None
        if _pm_server_launch():
            notify("Запускаю новый матч...", (0.4, 0.9, 0.5))
        return
    notify(f"Автосервер: {'ВКЛ' if PM_SERVER_STATE['on'] else 'ВЫКЛ'} | "
           f"ботов: {PM_SERVER_STATE['bots']} | режим: "
           f"{'командный' if PM_SERVER_STATE['mode'] == 'teams' else 'каждый сам за себя'} | "
           "подкоманды: вкл, выкл, боты N, режим ffa|команды, старт",
           (0.4, 0.9, 0.5))


_pm_server_load()
_pm_server_install_loop()
if PM_SERVER_STATE["on"]:
    print("[plugin] АВТОСЕРВЕР: режим восстановлен (ботов:", PM_SERVER_STATE["bots"], ")")


_pm_install_bot_hook()

# ==== МАРКЕР СБОРКИ (виден в логе при запуске) ====
print('[plugin] СБОРКА 2026-12-28 #13: автосервер без хоста + все фиксы #12')
