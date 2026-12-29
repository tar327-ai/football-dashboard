"""2026/27 regular league only. Run from the repository root."""
import json
import os
import unicodedata
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

KST = timezone(timedelta(hours=9))
DATA = Path("data.json")
SEASON = 2026
LEAGUES = {"EPL": "PL", "LaLiga": "PD", "Ligue 1": "FL1"}
# Team ID, unique name component in squad, date of birth
ROSTER = {
    "부카요 사카": (57, "saka", "2001-09-05"),
    "주드 벨링엄": (86, "bellingham", "2003-06-29"),
    "하콘 아르드나르 하랄손": (521, "haraldsson", "2003-04-10"),
    "브루노 페르난데스": (66, "fernandes", "1994-09-08"),
    "라민 야말": (81, "yamal", "2007-07-13"),
    "라얀 셰르키": (65, "cherki", "2003-08-17"),
    "알렉스 바에나": (78, "baena", "2001-07-20"),
    "우스만 뎀벨레": (524, "dembele", "1997-05-15"),
    "메이슨 그린우드": (516, None, None),
}
# Original team and verified assists in the selected league before departure.
TRANSFERS = {"메이슨 그린우드": ("마르세유", 0)}

TEAM_NAME_KOR = {
    "Real Madrid CF": "레알 마드리드",
    "Club Atlético de Madrid": "아틀레티코 마드리드",
    "FC Barcelona": "바르셀로나",
    "Rayo Vallecano de Madrid": "라요 바예카노",
    "Real Sociedad de Fútbol": "레알 소시에다드",
    "Valencia CF": "발렌시아",
    "Sevilla FC": "세비야",
    "Villarreal CF": "비야레알",
    "Real Betis Balompié": "베티스",
    "Athletic Club": "아틀레틱 빌바오",
    "Girona FC": "지로나",
    "RCD Mallorca": "마요르카",
    "RC Celta de Vigo": "셀타 비고",
    "CA Osasuna": "오사수나",
    "Getafe CF": "헤타페",
    "RCD Espanyol de Barcelona": "에스파뇰",
    "Real Valladolid CF": "바야돌리드",
    "UD Las Palmas": "라스팔마스",
    "CD Leganés": "레가네스",
    "D. Alavés": "알라베스",
    "Arsenal FC": "아스널",
    "Manchester City FC": "맨체스터 시티",
    "Manchester United FC": "맨체스터 유나이티드",
    "Chelsea FC": "첼시",
    "Liverpool FC": "리버풀",
    "Tottenham Hotspur FC": "토트넘",
    "Everton FC": "에버튼",
    "Aston Villa FC": "애스턴 빌라",
    "Newcastle United FC": "뉴캐슬",
    "Brighton & Hove Albion FC": "브라이튼",
    "West Ham United FC": "웨스트햄",
    "Paris Saint-Germain FC": "PSG",
    "Olympique de Marseille": "마르세유",
    "Lille OSC": "릴",
    "AS Monaco FC": "모나코",
    "Olympique Lyonnais": "리옹",
    "OGC Nice": "니스",
    "RC Lens": "랑스",
}


def normalize_text(text):
    if not text:
        return ""
    decomposed = unicodedata.normalize("NFD", text)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return stripped.lower().strip()


def clean_team_name(raw_name):
    if raw_name in TEAM_NAME_KOR:
        return TEAM_NAME_KOR[raw_name]
    return raw_name.replace(" FC", "").replace(" CF", "").replace(" de Fútbol", "").strip()


TEAM_NAME_KOR.update({"Fulham FC": "풀럼", "RC Strasbourg Alsace": "스트라스부르",
                      "Sunderland AFC": "선덜랜드", "Racing Club de Lens": "랑스", "Stade Brestois 29": "브레스트"})


def fetch(code, endpoint):
    url = f"https://api.football-data.org/v4/competitions/{code}/{endpoint}"
    req = Request(url, headers={"X-Auth-Token": os.environ["FOOTBALL_DATA_API_KEY"]})
    with urlopen(req, timeout=20) as response:
        data = json.load(response)
    if data["competition"]["code"] != code:
        raise ValueError("wrong competition")
    if not endpoint.startswith("matches") and not data["season"]["startDate"].startswith(f"{SEASON}-"):
        raise ValueError("wrong season")
    return data


def number(value):
    if type(value) is not int or value < 0:
        raise ValueError("missing or invalid count")
    return value


def league_points(team, row):
    pts = number(row["points"])
    if team == 516 and SEASON == 2026:
        # LFP, 17 Dec 2026. Some feeds still report the pre-penalty total.
        wins, draws, losses = (number(row[k]) for k in ("won", "draw", "lost"))
        if wins + draws + losses != row["playedGames"] or row["playedGames"] < 14:
            raise ValueError("inconsistent Marseille standings")
        gross = 3 * wins + draws
        if pts == gross:
            return number(gross - 1)
        if pts != gross - 1:
            raise ValueError("review Marseille penalty")
    return pts


def only(rows):
    item, = rows
    return item


def assist(rows, team, token, birth):
    def matches(row):
        person = row["player"]
        name = normalize_text(person.get("name")).replace("-", " ").split()
        return (row["team"]["id"] == team and token in name
                and person.get("dateOfBirth") in (None, birth))
    return number(only(r for r in rows if matches(r))["assists"])


def fixture(matches, team, now):
    upcoming = []
    for m in matches:
        home, away = m["homeTeam"], m["awayTeam"]
        if team not in (home["id"], away["id"]) or m["status"] not in ("TIMED", "SCHEDULED"):
            continue
        if not m["season"]["startDate"].startswith(f"{SEASON}-"):
            continue
        dt = datetime.fromisoformat(m["utcDate"].replace("Z", "+00:00")).astimezone(KST)
        if dt > now:
            upcoming.append((dt, clean_team_name(home["name"]), clean_team_name(away["name"])))
    if upcoming:
        dt, h, a = min(upcoming)
        return dict(kickoff=dt.isoformat(), matchDate=dt.strftime("%m/%d %H:%M KST"),
                    homeTeam=h, awayTeam=a, matchSummary=f"{h} vs {a}")


AS_TEAMS = {57: 42, 86: 541, 521: 79, 66: 33, 81: 529, 65: 50, 78: 530, 524: 85}
AS_LEAGUES = {"PL": 39, "PD": 140, "FL1": 61}


def backup(code, team, token, birth):
    """Look up a missing scorer by squad, name and birthday, never by a guessed ID."""
    import time
    league, club = AS_LEAGUES[code], AS_TEAMS[team]
    for page in range(1, 4):
        time.sleep(6.3)
        url = (f"https://v3.football.api-sports.io/players?team={club}"
               f"&league={league}&season={SEASON}&page={page}")
        req = Request(url, headers={"x-apisports-key": os.environ["APIFOOTBALL_KEY"]})
        with urlopen(req, timeout=15) as response:
            feed = json.load(response)
        if feed.get("errors"):
            raise ValueError("API-Football unavailable")
        for item in feed["response"]:
            player = item["player"]
            names = " ".join(player.get(k) or "" for k in ("name", "firstname", "lastname"))
            if player["birth"]["date"] != birth or token not in normalize_text(names).split():
                continue
            stats = only(r for r in item["statistics"] if r["league"]["id"] == league
                         and r["league"]["season"] == SEASON and r["team"]["id"] == club)
            return number(stats["goals"]["assists"])
        if page >= feed["paging"]["total"]:
            break
    raise ValueError("no confirmed assist count")


def refresh(data, now, get=fetch, fallback=None):
    players = data["players"]
    if (data["metadata"]["season"] != SEASON or len(players) != 9
            or {p["name"] for p in players} != set(ROSTER)):
        raise ValueError("unexpected season or roster")
    errors = []
    successes = 0
    reused = 0
    stamp = now.strftime("%Y-%m-%d %H:%M KST")
    for league, code in LEAGUES.items():
        def read(path, key):
            try:
                return get(code, path)[key]
            except Exception as exc:
                errors.append(f"{code} {key}: {exc}")
                return []
        standings = read("standings", "standings")
        scorers = read("scorers?limit=500", "scorers")
        matches = read("matches?status=SCHEDULED,TIMED", "matches")
        for p in players:
            if p["league"] != league:
                continue
            name = p["name"]
            if name in TRANSFERS:
                club, earned = TRANSFERS[name]
                p.update(team=club, assists=number(earned), assistsAtTransfer=earned)
            team, token, birth = ROSTER[name]
            try:
                p["nextMatch"] = fixture(matches, team, now)
            except Exception as exc:
                errors.append(f"{name} schedule: {exc}")
                p["nextMatch"] = None
            try:
                table = only(s for s in standings if s["type"] == "TOTAL")["table"]
                row = only(r for r in table if r["team"]["id"] == team)
                played, pts = number(row["playedGames"]), league_points(team, row)
                if played < p["played"]:
                    raise ValueError("older standings")
                if name in TRANSFERS:
                    ast, source = p["assistsAtTransfer"], "transfer-record"
                else:
                    source = "football-data.org"
                    try:
                        ast = assist(scorers, team, token, birth)
                    except (ValueError, KeyError, TypeError):
                        # Only reuse an independently verified record for the same
                        # club, league, games and points. Never infer zero from absence.
                        proof = p.get("assistReview", {})
                        if (scorers and proof.get("season") == SEASON
                                and proof.get("team") == team and proof.get("league") == code
                                and proof.get("played") == played == p["played"]
                                and proof.get("pts") == pts == p["pts"]
                                and proof.get("assists") == number(p["assists"])
                                and proof.get("checked")):
                            p.update(status="reviewed", checked=proof["checked"], source=proof["source"])
                            successes += 1
                            reused += 1
                            continue
                        if not fallback:
                            raise
                        ast = fallback(code, team, token, birth)
                        source = "API-Football"
                # Preserve manually checked league figures until another game is played.
                if p.get("reviewed", False) and played == p["played"] and ast != p["assists"]:
                    raise ValueError("conflict with reviewed assists")
                if played > p["played"]:
                    p.pop("reviewed", None)
                p.update(played=played, pts=pts, assists=ast, status="ok", checked=stamp, source=source)
                successes += 1
            except Exception as exc:
                errors.append(f"{name}: {exc}")
                p["status"] = "stale"
    meta = data["metadata"]
    meta.update(attempt=stamp, pending=len(players)-successes, warnings=len(errors))
    if successes == len(players) and not reused:
        meta.update(dataDate=stamp[:10], lastUpdated=stamp, manual=False)
    return errors


if __name__ == "__main__":
    if not os.getenv("FOOTBALL_DATA_API_KEY"):
        raise SystemExit("Missing FOOTBALL_DATA_API_KEY")
    data = json.loads(DATA.read_text(encoding="utf-8"))
    fallback = backup if os.getenv("APIFOOTBALL_KEY") else None
    for error in refresh(data, datetime.now(KST), fallback=fallback):
        print("::warning::" + error)
    temp = DATA.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(DATA)
