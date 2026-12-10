# 日本の旧暦・節月（日本時間）。国立天文台の暦と同じ考え方で計算する。
#  - 旧暦の月初 = 朔（新月）を含む日本時間の日
#  - 月番号   = その月に含まれる中気（雨水=1月 … 大寒=12月）。中気を含まない月は閏月（直前の月と同じ番号）
#  - 節月     = 節入り（立春=1月 … 小寒=12月）の日本時間の日付で切り替える
import bisect, astronomy as A
from datetime import date, timedelta, timezone
JST = timezone(timedelta(hours=9))
def _jd(t): return t.Utc().replace(tzinfo=timezone.utc).astimezone(JST).date()
def _terms(y0, y1, lons):
    out = []
    for y in range(y0 - 1, y1 + 3):
        t0 = A.Time.Make(y, 1, 1, 0, 0, 0)
        for L in lons:
            d = _jd(A.SearchSunLongitude(L, t0, 366))
            if d.year == y: out.append((d, L))
    return sorted(out)
def build(y0, y1):
    chu = _terms(y0, y1, range(0, 360, 30))
    setsu = _terms(y0, y1, [(315 + 30 * k) % 360 for k in range(12)])
    t = A.Time.Make(y0 - 1, 10, 1, 0, 0, 0); starts = []
    while True:
        t = A.SearchMoonPhase(0, t, 40); d = _jd(t)
        if d.year > y1 + 2: break
        starts.append(d); t = t.AddDays(20)
    # 冬至を含む月を11月とし、次の冬至の月までを順に数える。中気を含まない月が閏月（直前の月と同じ番号）。
    has = [[L for d, L in chu if starts[i] <= d < starts[i + 1]] for i in range(len(starts) - 1)]
    wint = [i for i, ls in enumerate(has) if 270 in ls]
    import sxtwl
    nums = [None] * len(starts)
    for k in range(len(wint) - 1):
        i, j = wint[k], wint[k + 1]
        nolead = [m for m in range(i + 1, j) if not has[m]]
        ok = (j - i == 12 and not nolead) or (j - i == 13 and len(nolead) == 1)
        n = 11
        for m in range(i, j):
            if m > i:
                if ok and not has[m]: pass                       # 閏月：番号は据え置き
                elif ok: n = n % 12 + 1
                else:                                            # 2033年問題など：規則で決まらない区間は中国式（sxtwl）で代用
                    q = starts[m] + timedelta(days=5); n = sxtwl.fromSolar(q.year, q.month, q.day).getLunarMonth()
                    nums[m] = n; continue
            nums[m] = n
    nums = [x if x is not None else 0 for x in nums]
    sd = [d for d, _ in setsu]; sn = [((L - 315) % 360) // 30 + 1 for _, L in setsu]
    def lunar(d):
        i = bisect.bisect_right(starts, d) - 1
        return nums[i], (d - starts[i]).days + 1
    def setsu_month(d): return sn[bisect.bisect_right(sd, d) - 1]
    return lunar, setsu_month
