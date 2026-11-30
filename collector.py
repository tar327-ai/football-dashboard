import os
import json
import datetime
import time
import unicodedata
import requests

FD_API_KEY = os.getenv("FOOTBALL_DATA_API_KEY")
APISPORTS_KEY = os.getenv("APIFOOTBALL_KEY")

FD_HEADERS = {"X-Auth-Token": FD_API_KEY} if FD_API_KEY else {}
APISPORTS_HEADERS = {"x-apisports-key": APISPORTS_KEY} if APISPORTS_KEY else {}

FD_BASE_URL = "https://api.football-data.org/v4"
APISPORTS_BASE_URL = "https://v3.football.api-sports.io"

FD_LEAGUE_CODES = ["PL", "PD", "FL1"]

PLAYERS_CONFIG = [
    # 햆
    {
        "participant": "햆",
        "name": "부카요 사카",
        "search_names": ["Bukayo Saka", "Saka"],
        "team_name": "아스널",
        "fd_team_id": 57,
        "league_name": "EPL",
        "as_league_id": 39,
        "as_player_id": 1460,
        "as_team_id": 42,
    },
    {
        "participant": "햆",
        "name": "주드 벨링엄",
        "search_names": ["Jude Bellingham", "Bellingham"],
        "team_name": "레알 마드리드",
        "fd_team_id": 86,
        "league_name": "LaLiga",
        "as_league_id": 140,
        "as_player_id": 138810,
        "as_team_id": 541,
    },
    {
        "participant": "햆",
        "name": "하콘 아르드나르 하랄손",
        "search_names": ["Hakon Arnar Haraldsson", "Haraldsson", "Hakon"],
        "team_name": "릴",
        "fd_team_id": 521,
        "league_name": "Ligue 1",
        "as_league_id": 61,
        "as_player_id": 129712,
        "as_team_id": 79,
    },

    # 갮
    {
        "participant": "갮",
        "name": "브루노 페르난데스",
        "search_names": ["Bruno Fernandes", "Fernandes"],
        "team_name": "맨체스터 유나이티드",
        "fd_team_id": 66,
        "league_name": "EPL",
        "as_league_id": 39,
        "as_player_id": 1485,
        "as_team_id": 33,
    },
    {
        "participant": "갮",
        "name": "라민 야말",
        "search_names": ["Lamine Yamal", "Yamal"],
        "team_name": "바르셀로나",
        "fd_team_id": 81,
        "league_name": "LaLiga",
        "as_league_id": 140,
        "as_player_id": 382848,
        "as_team_id": 529,
    },
    {
        "participant": "갮",
        "name": "메이슨 그린우드",
        "search_names": ["Mason Greenwood", "Greenwood"],
        "team_name": "마르세유",
        "fd_team_id": 516,
        "league_name": "Ligue 1",
        "as_league_id": 61,
        "as_player_id": 152982,
        "as_team_id": 81,
    },

    # 돖
    {
        "participant": "돖",
        "name": "라얀 셰르키",
        "search_names": ["Rayan Cherki", "Cherki"],
        "team_name": "맨체스터 시티",
        "fd_team_id": 65,
        "league_name": "EPL",
        "as_league_id": 39,
        "as_player_id": 158079,
        "as_team_id": 50,
    },
    {
        "participant": "돖",
        "name": "알렉스 바에나",
        "search_names": ["Alex Baena", "Baena"],
        "team_name": "아틀레티코 마드리드",
        "fd_team_id": 78,
        "league_name": "LaLiga",
        "as_league_id": 140,
        "as_player_id": 128911,
        "as_team_id": 530,
    },
    {
        "participant": "돖",
        "name": "우스만 뎀벨레",
        "search_names": ["Ousmane Dembele", "Dembele"],
        "team_name": "PSG",
        "fd_team_id": 524,
        "league_name": "Ligue 1",
        "as_league_id": 61,
        "as_player_id": 2164,
        "as_team_id": 85,
    },
]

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


def get_current_season():
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    return now.year if now.month >= 7 else now.year - 1


def load_existing_players():
    if os.path.exists("data.json"):
        try:
            with open("data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                return {p["name"]: p for p in data.get("players", [])}
        except Exception:
            return {}
    return {}


def fetch_fd_standings(league_code):
    url = f"{FD_BASE_URL}/competitions/{league_code}/standings"
    team_pts = {}
    try:
        res = requests.get(url, headers=FD_HEADERS, timeout=15)
        if res.status_code == 200:
            data = res.json()
            standings = data.get("standings", [])[0].get("table", [])
            for row in standings:
                team_pts[row["team"]["id"]] = row["points"]
        else:
            print(f"[FD Standings {league_code}] HTTP {res.status_code}")
    except Exception as e:
        print(f"[FD Standings {league_code}] 오류:", e)
    return team_pts


def fetch_fd_upcoming_matches(league_code):
    url = f"{FD_BASE_URL}/competitions/{league_code}/matches"
    params = {"status": "SCHEDULED,TIMED"}
    matches_by_team = {}
    kst = datetime.timezone(datetime.timedelta(hours=9))
    try:
        res = requests.get(url, headers=FD_HEADERS, params=params, timeout=15)
        if res.status_code == 200:
            data = res.json()
            matches = sorted(data.get("matches", []), key=lambda x: x.get("utcDate", ""))
            for m in matches:
                utc_date = m.get("utcDate")
                if utc_date:
                    dt = datetime.datetime.fromisoformat(utc_date.replace("Z", "+00:00"))
                    match_time_str = dt.astimezone(kst).strftime("%m/%d %H:%M KST")
                else:
                    match_time_str = "일정 미정"

                home_id = m["homeTeam"]["id"]
                away_id = m["awayTeam"]["id"]
                home_name = clean_team_name(m["homeTeam"]["name"])
                away_name = clean_team_name(m["awayTeam"]["name"])

                match_info = {
                    "matchDate": match_time_str,
                    "homeTeam": home_name,
                    "awayTeam": away_name,
                    "matchSummary": f"{home_name} vs {away_name}",
                }

                if home_id not in matches_by_team:
                    matches_by_team[home_id] = match_info
                if away_id not in matches_by_team:
                    matches_by_team[away_id] = match_info
        else:
            print(f"[FD Matches {league_code}] HTTP {res.status_code}")
    except Exception as e:
        print(f"[FD Matches {league_code}] 오류:", e)
    return matches_by_team


def extract_league_assists_from_entry(entry, league_id):
    stats_list = entry.get("statistics", [])
    total = 0
    found = False
    for st in stats_list:
        if st.get("league", {}).get("id") == league_id:
            ast = st.get("goals", {}).get("assists")
            total += ast if ast is not None else 0
            found = True
    return found, total


def fetch_assists_by_player_id(player_id, league_id, season):
    url = f"{APISPORTS_BASE_URL}/players"
    params = {"id": player_id, "league": league_id, "season": season}
    try:
        res = requests.get(url, headers=APISPORTS_HEADERS, params=params, timeout=15)
        if res.status_code == 200:
            data = res.json()
            resp = data.get("response", [])
            if resp:
                return extract_league_assists_from_entry(resp[0], league_id)
    except Exception as e:
        print(f"[AS Player ID {player_id}] 오류:", e)
    return False, 0


def fetch_assists_by_team_name(team_id, league_id, season, search_names):
    norm_targets = [normalize_text(n) for n in search_names if n]
    page = 1
    while page <= 3:
        url = f"{APISPORTS_BASE_URL}/players"
        params = {"team": team_id, "league": league_id, "season": season, "page": page}
        try:
            res = requests.get(url, headers=APISPORTS_HEADERS, params=params, timeout=15)
            if res.status_code != 200:
                break
            data = res.json()
            resp = data.get("response", [])
            if not resp:
                break

            for entry in resp:
                p_info = entry.get("player", {})
                candidates = [
                    normalize_text(p_info.get("name", "")),
                    normalize_text(p_info.get("firstname", "")),
                    normalize_text(p_info.get("lastname", "")),
                    normalize_text(f"{p_info.get('firstname', '')} {p_info.get('lastname', '')}"),
                ]
                matched = any(
                    t and any(t == c or t in c for c in candidates if c)
                    for t in norm_targets
                )
                if matched:
                    found, total = extract_league_assists_from_entry(entry, league_id)
                    if found:
                        return True, total

            paging = data.get("paging", {})
            if paging.get("current", page) >= paging.get("total", page):
                break
            page += 1
            time.sleep(0.3)
        except Exception as e:
            print(f"[AS Team Squad {team_id} p.{page}] 오류:", e)
            break
    return False, 0


def main():
    if not FD_API_KEY:
        raise RuntimeError("FOOTBALL_DATA_API_KEY 환경변수가 설정되지 않았습니다.")
    if not APISPORTS_KEY:
        raise RuntimeError("APIFOOTBALL_KEY 환경변수가 설정되지 않았습니다.")

    kst = datetime.timezone(datetime.timedelta(hours=9))
    now = datetime.datetime.now(kst)
    season = get_current_season()
    data_date = now.strftime("%Y-%m-%d")
    last_updated = now.strftime("%Y-%m-%d %H:%M KST")

    existing_map = load_existing_players()

    fd_standings = {}
    fd_matches = {}
    for code in FD_LEAGUE_CODES:
        fd_standings.update(fetch_fd_standings(code))
        time.sleep(0.5)
        fd_matches.update(fetch_fd_upcoming_matches(code))
        time.sleep(0.5)

    result_players = []
    for p in PLAYERS_CONFIG:
        prev_player = existing_map.get(p["name"], {})

        if p["fd_team_id"] in fd_standings:
            pts = fd_standings[p["fd_team_id"]]
        else:
            pts = prev_player.get("pts", 0)

        ok, ast_val = fetch_assists_by_player_id(p["as_player_id"], p["as_league_id"], season)
        if not ok:
            time.sleep(0.3)
            ok, ast_val = fetch_assists_by_team_name(
                p["as_team_id"], p["as_league_id"], season, p.get("search_names", [])
            )

        prev_ast = prev_player.get("assists", 0)
        final_ast = max(ast_val, prev_ast) if ok else prev_ast
        time.sleep(0.3)

        next_match = fd_matches.get(p["fd_team_id"])
        if not next_match:
            next_match = prev_player.get("nextMatch") or {
                "matchDate": "일정 없음",
                "homeTeam": "-",
                "awayTeam": "-",
                "matchSummary": "예정된 리그 경기 없음",
            }

        result_players.append({
            "participant": p["participant"],
            "name": p["name"],
            "team": p["team_name"],
            "league": p["league_name"],
            "pts": pts,
            "assists": final_ast,
            "nextMatch": next_match,
        })

    output_data = {
        "metadata": {
            "dataDate": data_date,
            "lastUpdated": last_updated,
        },
        "players": result_players,
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print(f"data.json 하이브리드 업데이트 완료 ({season} 시즌 기준)")


if __name__ == "__main__":
    main()
