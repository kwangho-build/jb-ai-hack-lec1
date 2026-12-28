"""원본 CSV를 읽어 lab01/index.html 안의 데이터 영역을 채운다.

실행: python3 lab01/build.py
원본 CSV는 읽기만 하며, 값은 바꾸지 않고 화면에 쓰는 컬럼만 옮긴다.
"""
import csv
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "01b_visitor_survey_SIMULATED.csv"
PAGE = HERE / "index.html"
COLUMNS = [
    "survey_id", "visit_date", "city_county", "age_group", "visitor_origin_group",
    "travel_purpose", "companion_type", "party_size", "transport_mode", "trip_days",
    "total_spend_won", "satisfaction_5", "revisit_intention", "main_inconvenience",
]

with SOURCE.open(encoding="utf-8-sig", newline="") as f:
    rows = [[row[c] for c in COLUMNS] for row in csv.DictReader(f)]

# 화면에서는 쉼표와 줄바꿈으로만 나누므로, 이를 깨뜨릴 값이 있으면 중단한다.
for row in rows:
    if any(re.search(r'[,"<\r\n]', value) for value in row):
        raise SystemExit(f"포함할 수 없는 문자가 있습니다: {row}")

data = "\n".join(",".join(row) for row in [COLUMNS, *rows])
page = PAGE.read_text(encoding="utf-8")
page, count = re.subn(
    r'(<script type="text/csv" id="survey-data">).*?(</script>)',
    lambda m: f"{m[1]}\n{data}\n{m[2]}", page, flags=re.S)
if count != 1:
    raise SystemExit("index.html에서 데이터 영역을 찾지 못했습니다.")
PAGE.write_text(page, encoding="utf-8")
print(f"{len(rows):,}건, {len(COLUMNS)}개 컬럼을 포함했습니다.")
