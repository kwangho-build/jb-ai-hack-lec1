"""네 개의 원본 CSV를 읽어 lab03/index.html 안의 데이터 영역을 채운다.

실행: python3 lab03/build.py
원본 CSV는 읽기만 하며, 값은 바꾸지 않고 화면에 쓰는 컬럼만 옮긴다.
운영 외 시간의 공란도 공란 그대로 옮긴다.
"""
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / "index.html"
SOURCES = {
    "facilities": ("03a_parking_facilities_PUBLIC.csv", [
        "parking_id", "parking_name", "road_address", "lot_address",
        "weekday_open", "weekday_close", "saturday_open", "saturday_close",
        "holiday_open", "holiday_close", "base_minutes", "base_fee_won",
        "extra_minutes", "extra_fee_won", "latitude", "longitude",
        "resident_priority_flag", "fee_calculation_status"]),
    "destinations": ("03b_destinations_PUBLIC.csv", [
        "destination_id", "destination_name", "latitude", "longitude"]),
    "features": ("03d_parking_features_SIMULATED.csv", [
        "parking_id", "general_spaces_sim", "accessible_spaces_sim", "ev_charging_spaces_sim"]),
    "snapshots": ("03e_parking_snapshots_SIMULATED.csv", [
        "scenario_date", "time", "parking_id", "operation_status_sim",
        "available_general_sim", "available_accessible_sim", "available_ev_sim"]),
}

data = {}
for name, (filename, columns) in SOURCES.items():
    with (HERE.parent / filename).open(encoding="utf-8-sig", newline="") as f:
        data[name] = [{c: row[c] for c in columns} for row in csv.DictReader(f)]


def unique(rows, *columns):
    keys = [tuple(row[c] for c in columns) for row in rows]
    if len(set(keys)) != len(keys):
        raise SystemExit(f"중복된 키가 있습니다: {columns}")
    return set(keys)


# 연결이 어긋나면 잘못된 추천이 나오므로 생성을 중단한다.
lots = unique(data["facilities"], "parking_id")
unique(data["destinations"], "destination_id")
if unique(data["features"], "parking_id") != lots:
    raise SystemExit("주차장 기준정보와 주차면 유형의 parking_id가 다릅니다.")
slots = unique(data["snapshots"], "scenario_date", "time", "parking_id")
dates = {s[0] for s in slots}
times = {s[1] for s in slots}
if slots != {(d, t, p) for d in dates for t in times for (p,) in lots}:
    raise SystemExit("모의 현황에 빠진 날짜·시간·주차장 조합이 있습니다.")

page = PAGE.read_text(encoding="utf-8")
for name, rows in data.items():
    columns = SOURCES[name][1]
    lines = ",\n".join(
        json.dumps(list(row.values()), ensure_ascii=False, separators=(",", ":"))
        for row in [dict(zip(columns, columns)), *rows]).replace("<", "\\u003c")
    page, count = re.subn(
        rf'(<script type="application/json" id="{name}">).*?(</script>)',
        lambda m: f"{m[1]}\n[{lines}]\n{m[2]}", page, flags=re.S)
    if count != 1:
        raise SystemExit(f"index.html에서 {name} 데이터 영역을 찾지 못했습니다.")
    print(f"{name}: {len(rows):,}건, {len(columns)}개 컬럼")
PAGE.write_text(page, encoding="utf-8")
