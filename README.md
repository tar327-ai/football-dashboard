# 2026/27 해외축구 승점 + 어시스트

선수 점수는 지정 리그의 팀 승점과 해당 리그 개인 도움의 합이다. 참가자별 세 선수 점수를 합산한다. 동점은 공동 순위로 표시한다.

## 2026-12-28 기록 대조

|참가자|EPL|LaLiga|Ligue 1|합계|
|---|---|---|---|---|
|돖|셰르키 34+2|바에나 38+4|뎀벨레 35+3|116|
|햆|사카 38+0|벨링엄 43+6|하랄손 22+0|109|
|갮|페르난데스 14+5|야말 51+11|마르세유 26+그린우드 0|107|

[라리가 도움 순위](https://www.laliga.com/leaderboard/todos-los-lideres?stat=total_assists_ranking&stat_competition=laliga-easports) · [브루노 기록](https://www.statmuse.com/fc/ask/assists-bruno-fernandes) · [셰르키 기록](https://www.statmuse.com/fc/ask/rayan-cherki-stats-in-premier-league-this-season)

[LFP 2026년 12월 17일 결정](https://www.lfp.fr/article/decision-de-la-commission-de-controle-des-clubs-professionnels-du-17-12-2026)에 따라 마르세유는 승점 1점이 삭감됐다. 승·무로 계산한 승점과 API 값이 같을 때만 1점을 차감한다.

## 갱신

기존 Daily Sports Data Update를 사용한다. 한국 시간 06시와 10시 예약이며 실제 실행 시각은 달라질 수 있다. Actions에서 수동 실행할 수도 있다. 웹 새로고침은 저장된 데이터를 다시 읽는다.

- FOOTBALL_DATA_API_KEY로 리그당 순위, 득점·도움, 일정을 각각 조회한다. 선수 기록이 누락되면 APIFOOTBALL_KEY가 있을 때만 소속팀 명단에서 생년월일과 이름을 대조한다.
- 누락이나 오류 시 해당 선수의 이전 점수를 유지한다. pending은 미확인 인원, attempt는 시도 시각, lastUpdated는 전체 점수가 확인된 마지막 시각이다. 일정은 별도 처리한다.
- 최초 대조한 도움과 다른 값은 해당 팀의 다음 경기 전까지 보류한다. 경기 수가 증가하면 제공처 기록을 사용한다. 이후에는 하향 정정도 허용한다.
- 이적 여부는 수동 관리한다. 타 리그 이적 확정 시 collector.py의 ROSTER에 기존 팀 ID를 유지하고 TRANSFERS에 기존 팀 이름과 이적 전까지 기록한 해당 시즌 리그 도움 수를 등록한다. 팀 승점과 일정은 계속 갱신한다. 그린우드는 시즌 시작 전에 이적해 0도움이다. 조회 실패만으로 이적을 추정하지 않는다. 다음 시즌을 시작할 때는 명단과 기준 기록을 다시 설정한다.
- 배포 페이지는 저장소 원본과 페이지의 data.json 중 더 최근 자료를 사용한다.

검증 명령은 python -m unittest 및 node test_dashboard.cjs 이다. 테스트에는 API 키가 필요 없다.
