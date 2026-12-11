"""data/stats.json → 지원금 데이터 리포트"""
from charts import table, bars


def pc(a, b):
    return round(a / b * 100, 1) if b else 0


NOTES = {
"support-types": """
<h2>지원 형태에 따라 달라지는 것</h2>
<table><thead><tr><th>형태</th><th>받는 방식</th><th>주의할 점</th></tr></thead><tbody>
<tr><td>현금</td><td>계좌 입금</td><td>지급 시기와 소득 반영 여부</td></tr>
<tr><td>현물</td><td>물품·식품 전달</td><td>수령 장소와 기간</td></tr>
<tr><td>이용권(바우처)</td><td>카드·포인트 충전</td><td>사용처 제한과 소멸 기한</td></tr>
<tr><td>감면</td><td>요금·세금에서 차감</td><td>자동 적용이 아니면 직접 신청</td></tr>
<tr><td>서비스</td><td>돌봄·상담·의료 제공</td><td>대기 기간과 본인 부담금</td></tr>
</tbody></table>
<p>이용권은 기한 안에 쓰지 않으면 사라지는 경우가 있습니다. 받은 직후 사용 기한과 사용처를 확인해 두세요.</p>""",
"by-target": """
<h2>여러 대상에 해당한다면</h2>
<p>한 가구가 동시에 여러 대상에 속하는 일은 흔합니다. 예를 들어 어르신을 모시는 한부모 가정, 장애가 있는 청년 구직자는 각각의 목록을 모두 살펴야 합니다. 다만 비슷한 목적의 현금 지원은 함께 받을 수 없거나 한쪽이 줄어들 수 있으니 <a href="/blog/duplicate-benefits.html">중복 수급 확인법</a>을 먼저 읽어 보세요.</p>""",
"how-to-apply": """
<h2>'신청 불필요'의 의미</h2>
<p>자격이 확인되면 자동으로 적용되거나, 이미 받고 있는 다른 제도에 연계되는 서비스입니다. 그래도 계좌 등록이나 정보 갱신이 필요한 경우가 있으므로, 해당될 것 같은데 적용되지 않는다면 담당 기관에 확인하세요. 농림·어업 분야처럼 지역 기관이 직접 접수하는 사업은 접수 기간이 짧게 정해지는 경우가 많습니다.</p>""",
"by-region": """
<h2>우리 동네 사업 찾는 순서</h2>
<ol><li>시·군·구청 홈페이지의 고시·공고와 복지 메뉴</li><li>읍·면·동 행정복지센터 상담</li><li>보조금24에서 거주지를 설정해 조회</li></ol>
<p>같은 시·도 안에서도 시·군·구의 재정과 정책에 따라 지원 종류가 다릅니다. 시·도 합계는 참고만 하세요.</p>""",
"who-provides": """
<h2>운영 주체에 따라 달라지는 것</h2>
<p><strong>중앙부처 사업</strong>은 전국 어디서나 기준이 같은 대신 예산 소진이나 연도별 개편의 영향을 받습니다. <strong>지방자치단체 사업</strong>은 거주 기간 같은 조건이 붙고 지역마다 내용이 다릅니다. <strong>공공기관 사업</strong>은 해당 기관의 고객이나 특정 업종을 대상으로 하는 경우가 많습니다. 어느 쪽이든 신청 창구와 문의처를 먼저 확인하면 헛걸음을 줄일 수 있습니다.</p>""",
"youth-and-life-stage": """
<h2>청년정책을 고를 때</h2>
<p>일자리 분야는 건수가 많지만 지역 기업 연계형이나 모집 인원이 정해진 사업이 섞여 있습니다. 주거·자산형성 분야는 건수는 적어도 지원 기간이 길어 체감이 큽니다. 나이 기준은 사업마다 만 19~34세, 39세 등으로 다르고 병역 기간을 더해 주는 경우도 있으니 공고의 연령 조항을 꼭 확인하세요.</p>""",
}


def build(s):
    out = _build(s)
    for r in out:
        r["html"] += NOTES.get(r["slug"], "")
    return out


def _build(s):
    n = s["central_n"]
    basis = f"보조금24 등록 서비스 {n:,}건 · {s['asof']} 집계"
    out = []

    kind = s["kind"]
    cats = s["cats"]
    cash = s["cash_by_cat"]
    ratio = sorted(((k, pc(cash.get(k, 0), v)) for k, v in cats), key=lambda x: -x[1])
    out.append(dict(slug="support-types", title="정부 지원은 정말 '돈'으로 줄까 — 지원 형태 분석",
        short="현금·현물·이용권·감면의 비중과 분야별 현금 지원 비율",
        description="보조금24에 등록된 지원 서비스를 현금, 현물, 이용권, 감면 등 지원 형태와 분야별로 분석했습니다.", basis=basis,
        html="".join([
            f"<p>보조금24 서비스 {n:,}건 가운데 지원 형태에 '현금'이 표시된 것은 <strong>{kind[0][1]:,}건({pc(kind[0][1], n)}%)</strong>입니다. "
            "나머지는 현물, 이용권, 요금 감면, 의료·교육 서비스처럼 돈이 아닌 방식입니다. 한 서비스가 여러 형태를 함께 가지기도 합니다.</p>",
            "<h2>지원 형태별 건수</h2>", bars([(k, v) for k, v in kind], "건", fmt="{:,.0f}"),
            "<h2>분야별 전체 건수</h2>", table(["분야", "서비스 수", "현금 지원", "현금 비율"],
                [[k, f"{v:,}", f"{cash.get(k, 0):,}", f"{pc(cash.get(k, 0), v)}%"] for k, v in cats]),
            f"<p>현금 지원 비율이 가장 높은 분야는 <strong>{ratio[0][0]}({ratio[0][1]}%)</strong>, 가장 낮은 분야는 <strong>{ratio[-1][0]}({ratio[-1][1]}%)</strong>입니다.</p>",
            "<h2>현금이 아니어도 챙길 것</h2><p>요금 감면과 이용권은 통장에 돈이 들어오지 않아 지나치기 쉽지만 매달 반복되는 혜택이라 1년으로 계산하면 적지 않습니다. "
            "<a href=\"/blog/utility-bill-discounts.html\">공공요금 감면</a>, <a href=\"/blog/voucher-usage-tips.html\">바우처 사용 요령</a>을 함께 확인하세요.</p>",
        ])))

    tg = sorted(s["targets"], key=lambda x: -x[1])
    out.append(dict(slug="by-target", title="나는 몇 건이나 해당될까 — 대상별 지원 서비스 수",
        short="청년·어르신·임산부·아동·장애인 등 대상별 서비스와 현금 지원 수",
        description="지원 대상 설명에 나오는 표현을 기준으로 대상별 지원 서비스 수와 현금 지원, 온라인 신청 가능 건수를 집계했습니다.", basis=basis,
        html="".join([
            f"<p>대상 설명에 가장 많이 등장하는 것은 <strong>{tg[0][0]}({tg[0][1]:,}건)</strong>이고, 그다음은 {tg[1][0]}({tg[1][1]:,}건)입니다.</p>",
            bars([(r[0], r[1]) for r in tg], "건", fmt="{:,.0f}"),
            table(["대상", "관련 서비스", "현금 지원", "온라인 신청 가능"], [[r[0], f"{r[1]:,}", f"{r[2]:,}", f"{r[3]:,}"] for r in tg]),
            "<h2>숫자를 읽을 때</h2><p>서비스 이름과 대상 설명에 해당 단어가 있는지로 분류했습니다. 한 서비스가 여러 대상에 함께 잡히고, 지역 제한이 있는 사업이 대부분이라 "
            "<strong>한 사람이 이만큼 모두 받을 수 있다는 뜻은 아닙니다.</strong> 거주 지역과 소득 조건으로 좁혀야 합니다. 소득 조건은 "
            "<a href=\"/tools/median-income.html\">중위소득 계산기</a>로 먼저 확인하세요.</p>",
        ])))

    meth = s["method"]
    mc = s["method_cat"]
    keys = ["방문 필요", "온라인 가능", "신청 불필요", "기타(직접 확인)"]
    vis = sorted(((k, pc(v.get("방문 필요", 0), sum(v.values()))) for k, v in mc.items()), key=lambda x: -x[1])
    m = dict(meth)
    out.append(dict(slug="how-to-apply", title="온라인으로 신청할 수 있는 지원은 얼마나 될까",
        short="방문·온라인·신청 불필요 비율을 분야별로 비교",
        description="지원 서비스의 신청 방법을 방문 필요, 온라인 가능, 신청 불필요로 나눠 분야별로 비교했습니다.", basis=basis,
        html="".join([
            f"<p>온라인 신청이 가능한 서비스는 <strong>{pc(m['온라인 가능'], n)}%</strong>, 방문해야 하는 서비스는 <strong>{pc(m['방문 필요'], n)}%</strong>입니다. "
            f"따로 신청하지 않아도 되는 서비스도 {m['신청 불필요']:,}건 있습니다.</p>",
            "<h2>전체 비율</h2>", bars([(k, pc(v, n)) for k, v in meth], "%", maxv=100),
            "<h2>분야별 신청 방법</h2>",
            table(["분야"] + keys, [[k] + [f"{pc(mc[k].get(x, 0), sum(mc[k].values()))}%" for x in keys] for k, _ in cats if k in mc]),
            f"<p>방문 비율이 가장 높은 분야는 <strong>{vis[0][0]}({vis[0][1]}%)</strong>, 가장 낮은 분야는 <strong>{vis[-1][0]}({vis[-1][1]}%)</strong>입니다.</p>",
            "<h2>방문 신청을 한 번에 끝내려면</h2><p>가기 전에 담당 기관에 전화해 필요한 서류와 접수 가능 기간을 확인하세요. 같은 창구에서 함께 신청할 수 있는 서비스가 있는지 묻는 것도 도움이 됩니다. "
            "<a href=\"/blog/document-preparation-guide.html\">서류 준비 안내</a>, <a href=\"/blog/online-vs-visit-application.html\">온라인·방문 신청 비교</a>를 참고하세요.</p>",
        ])))

    sido = s["sido"]
    sc = s["sido_cash"]
    out.append(dict(slug="by-region", title="우리 지역은 지원사업이 몇 개일까",
        short="시·도와 소속 시·군·구가 보조금24에 등록한 서비스 수",
        description="광역 시·도와 소속 시·군·구가 등록한 지원 서비스 수와 현금 지원 비율을 지역별로 정리했습니다.", basis=basis,
        html="".join([
            f"<p>시·도(소속 시·군·구 포함)별 등록 건수는 가장 많은 곳은 <strong>{sido[0][0]}({sido[0][1]:,}건)</strong>입니다.</p>",
            bars([(k, v) for k, v in sido], "건", fmt="{:,.0f}"),
            table(["지역", "등록 서비스", "현금 지원", "현금 비율"], [[k, f"{v:,}", f"{sc.get(k, 0):,}", f"{pc(sc.get(k, 0), v)}%"] for k, v in sido]),
            "<h2>건수가 많다고 더 많이 받는 것은 아닙니다</h2><p>시·군·구 수가 많은 지역은 비슷한 사업이 지역마다 따로 등록돼 건수가 늘어납니다. 실제로 중요한 것은 "
            "<strong>내가 사는 시·군·구의 사업</strong>입니다. 이사를 앞두고 있다면 전입 후에 새로 해당되는 지원이 있는지 확인하세요. "
            "<a href=\"/blog/local-government-subsidies.html\">지자체 지원금 찾는 법</a>을 함께 보세요.</p>",
        ])))

    lv, cd = s["level"], s["central_dept"]
    out.append(dict(slug="who-provides", title="지원금은 어디서 주는가 — 중앙부처와 지자체",
        short="운영 주체별 서비스 수와 중앙부처 상위 20곳",
        description="지원 서비스를 지방자치단체, 중앙행정기관, 공공기관으로 나누고 서비스가 많은 중앙부처를 정리했습니다.", basis=basis,
        html="".join([
            f"<p>등록 서비스의 <strong>{pc(dict(lv)['지방자치단체'], n)}%</strong>는 지방자치단체가 운영합니다. 중앙정부 사이트만 확인하면 대부분을 놓치게 됩니다.</p>",
            "<h2>운영 주체별</h2>", bars([(k, v) for k, v in lv], "건", fmt="{:,.0f}"),
            "<h2>중앙행정기관 상위 20곳</h2>", table(["기관", "서비스 수"], [[k, f"{v:,}"] for k, v in cd]),
            "<h2>문의는 어디에</h2><p>중앙부처 사업이라도 접수 창구는 읍·면·동 행정복지센터인 경우가 많습니다. <a href=\"/blog/local-welfare-centers-guide.html\">행정복지센터 이용 안내</a>와 "
            "<a href=\"/blog/welfare-consultation-guide.html\">복지 상담 받는 법</a>을 확인하세요.</p>",
        ])))

    yt, yo, life = s["youth_type"], s["youth_open"], s["life"]
    out.append(dict(slug="youth-and-life-stage", title="청년정책 분야와 생애주기별 지역 복지",
        short="청년정책의 분야별 비중, 접수 기간 상태, 생애주기별 지역 복지서비스",
        description="온통청년의 청년정책을 분야별로, 복지로의 지역 복지서비스를 생애주기별로 집계했습니다.",
        basis=f"청년정책 {s['youth_n']:,}건 · 지역 복지서비스 {s['local_n']:,}건 · {s['asof']} 집계",
        html="".join([
            f"<p>청년정책 {s['youth_n']:,}건 가운데 가장 많은 분야는 <strong>{yt[0][0]}({yt[0][1]:,}건)</strong>입니다.</p>",
            "<h2>청년정책 분야</h2>", bars([(k, v) for k, v in yt[:10]], "건", fmt="{:,.0f}"),
            "<h2>접수 기간 상태</h2>", table(["상태", "건수", "비율"], [[k, f"{v:,}", f"{pc(v, s['youth_n'])}%"] for k, v in yo]),
            "<p>청년정책은 해마다 접수 기간이 새로 정해지는 경우가 많습니다. 마감된 사업은 다음 해 공고 시기를 적어 두는 것이 좋습니다. "
            "<a href=\"/blog/notification-and-calendar-habits.html\">놓치지 않는 일정 관리</a>를 참고하세요.</p>",
            "<h2>지역 복지서비스의 생애주기</h2>", table(["생애주기", "서비스 수"], [[k, f"{v:,}"] for k, v in life[:10]]),
        ])))
    return out
