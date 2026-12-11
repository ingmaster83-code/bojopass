"""wooabojopass 가 받아 둔 공공데이터(보조금24·복지로·온통청년)를 집계해 data/stats.json 생성"""
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

BASE = Path(__file__).parent.parent
SRC = BASE.parent / "wooahouse" / "wooabojopass" / "data"


def L(name):
    return json.loads((SRC / f"{name}.json").read_text(encoding="utf-8"))


SIDO = ["서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종", "경기", "강원", "충청북", "충청남", "전북", "전라남", "경상북", "경상남", "제주"]
SIDO_LABEL = {"충청북": "충북", "충청남": "충남", "전라남": "전남", "경상북": "경북", "경상남": "경남"}
TARGETS = [("청년", r"청년"), ("어르신(노인·65세)", r"노인|어르신|65세"), ("임산부·출산", r"임산부|임신|출산"),
           ("영유아·아동", r"영유아|아동|어린이"), ("학생", r"학생|초등|중학|고등|대학"), ("장애인", r"장애"),
           ("한부모·조손", r"한부모|조손"), ("저소득·차상위", r"저소득|차상위|수급|중위소득"),
           ("농어업인", r"농업|어업|농어|임업|귀농"), ("소상공인·중소기업", r"소상공|중소기업|자영업"),
           ("국가유공자", r"유공|보훈|참전"), ("다자녀", r"다자녀|셋째|세 ?자녀")]


def kinds(s):
    return [k.strip() for k in (s or "").split("||") if k.strip()]


def level(dept):
    if re.match("|".join(SIDO) + "|전남광주|전라", dept):
        return "지방자치단체"
    if re.search(r"(부|처|청|위원회)$", dept):
        return "중앙행정기관"
    return "공공기관·기타"


def main():
    c = L("central")
    n = len(c)
    kind = Counter(k for x in c for k in kinds(x["support_type"]))
    cats = Counter(x["categories"] or "기타" for x in c)
    cash = Counter(x["categories"] or "기타" for x in c if "현금" in kinds(x["support_type"]))

    def method(x):
        a = x["apply_type"] or ""
        if "신청불필요" in a:
            return "신청 불필요"
        if "온라인" in a:
            return "온라인 가능"
        if "방문" in a:
            return "방문 필요"
        return "기타(직접 확인)"

    meth = Counter(method(x) for x in c)
    meth_cat = {k: Counter(method(x) for x in c if (x["categories"] or "기타") == k) for k, _ in cats.most_common()}
    tg = []
    for name, pat in TARGETS:
        rows = [x for x in c if re.search(pat, (x["name"] or "") + " " + (x["target_summary"] or ""))]
        tg.append([name, len(rows), sum(1 for x in rows if "현금" in kinds(x["support_type"])),
                   sum(1 for x in rows if method(x) == "온라인 가능")])
    lv = Counter(level(x["dept"] or "") for x in c)
    central_dept = Counter(x["dept"] for x in c if level(x["dept"] or "") == "중앙행정기관")
    sido = Counter()
    sido_cash = Counter()
    for x in c:
        d = x["dept"] or ""
        for s in SIDO:
            if d.startswith(s):
                k = "전남광주" if s == "광주" else SIDO_LABEL.get(s, s)
                sido[k] += 1
                sido_cash[k] += "현금" in kinds(x["support_type"])
                break
        else:
            if d.startswith("전남광주"):
                sido["전남광주"] += 1
                sido_cash["전남광주"] += "현금" in kinds(x["support_type"])
            elif d.startswith("전라북"):
                sido["전북"] += 1
                sido_cash["전북"] += "현금" in kinds(x["support_type"])

    y = L("youth")
    ytype = Counter((x["support_type"] or "기타").replace("･", "·") for x in y)
    y_open = Counter()
    today = date.today().strftime("%Y%m%d")
    for x in y:
        e = re.sub(r"\D", "", x["apply_end"] or "")
        y_open["기간 표기 없음(상시·별도 공고)" if not e else ("접수 마감" if e < today else "접수 가능 기간")] += 1

    local = L("local")
    life = Counter()
    for x in local:
        for k in [v.strip() for v in (x["life_cycle"] or "").split(",") if v.strip()] or ["생애주기 구분 없음"]:
            life[k] += 1

    stats = {"asof": str(date.today()), "central_n": n, "youth_n": len(y), "local_n": len(local),
             "kind": kind.most_common(10), "cats": cats.most_common(), "cash_by_cat": dict(cash),
             "method": meth.most_common(), "method_cat": {k: dict(v) for k, v in meth_cat.items()},
             "targets": tg, "level": lv.most_common(), "central_dept": central_dept.most_common(20),
             "sido": sido.most_common(), "sido_cash": dict(sido_cash),
             "youth_type": ytype.most_common(), "youth_open": y_open.most_common(), "life": life.most_common()}
    (BASE / "data").mkdir(exist_ok=True)
    (BASE / "data" / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False)[:1800])


if __name__ == "__main__":
    main()
