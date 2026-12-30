"""고객과 상품."""
import numpy as np
import pandas as pd

from . import config as c
from .scenarios import TARGET_PRODUCTS

# 카테고리별 (이름, 리뷰에서 부르는 짧은 이름, 가격)
CATALOG = {
    "패션의류": """오버핏 코튼 셔츠|셔츠|39000;베이직 라운드 티셔츠|티셔츠|19000;와이드 데님 팬츠|바지|49000;울 블렌드 가디건|가디건|59000
린넨 원피스|원피스|62000;조거 트레이닝 팬츠|바지|35000;후드 집업|집업|54000;슬림 스트레이트 슬랙스|슬랙스|45000
케이블 니트|니트|52000;플리츠 롱스커트|스커트|43000;코튼 양말 5족 세트|양말|12000;퀄팅 경량 조끼|조끼|48000
스트라이프 긴팔티|티셔츠|27000;크롭 블루종|자켓|79000;데일리 맨투맨|맨투맨|36000;카고 반바지|반바지|34000
브이넥 블라우스|블라우스|38000;기모 레깅스|레깅스|24000;체크 플란넬 셔츠|셔츠|42000;코듀로이 팬츠|바지|46000""",
    "홈리빙": """호텔식 수건 6장 세트|수건|29000;극세사 러그|러그|54000;원목 사이드 테이블|테이블|69000;무광 도자기 머그|머그컵|14000
차렵이불 퀸|이불|78000;메모리폼 베개|베개|39000;조립식 5단 선반|선반|58000;규조토 발매트|발매트|17000
암막 커튼 2장|커튼|49000;스테인리스 식기 건조대|건조대|42000;밀폐 유리용기 세트|유리용기|33000;접이식 빨래 건조대|건조대|45000
논슬립 옷걸이 30개|옷걸이|16000;아로마 디퓨저|디퓨저|23000;우드 트레이|트레이|19000;패브릭 수납함|수납함|21000
LED 스탠드 조명|조명|47000;대나무 도마|도마|22000;실리콘 조리도구 세트|조리도구|27000;벽걸이 거울|거울|64000""",
    "뷰티": """수분 진정 크림|크림|28000;약산성 클렌징폼|클렌징폼|15000;히알루론 앰플|앰플|32000;무기자차 선크림|선크림|22000
촉촉 립밤|립밤|9000;비건 마스카라|마스카라|18000;단백질 헤어팩|헤어팩|21000;시카 토너|토너|19000
콜라겐 마스크팩 10매|마스크팩|17000;쿠션 파운데이션|쿠션|34000;네일 케어 세트|네일세트|24000;바디 로션 500ml|바디로션|18000
두피 스케일링 샴푸|샴푸|23000;아이 크림|아이크림|36000;클렌징 오일|클렌징오일|25000;핸드크림 3종|핸드크림|16000
틴트 립글로우|틴트|14000;미스트 세럼|미스트|20000;각질 패드 70매|패드|23000;섀도우 팔레트|섀도우|29000""",
    "여름가전": """접이식 탁상 선풍기|선풍기|32000;BLDC 스탠드 선풍기|선풍기|119000;미니 제습기|제습기|89000;휴대용 손선풍기|손선풍기|19000
넥밴드 선풍기|넥밴드|29000;타워형 선풍기|선풍기|99000;벽걸이 선풍기|선풍기|69000;저소음 서큘레이터|서큘레이터|79000
차량용 선풍기|선풍기|24000;소형 냉풍기|냉풍기|129000;전기 모기채|모기채|15000;UV 해충 퇴치기|퇴치기|36000
미니 빙수기|빙수기|39000;휴대용 제빙기|제빙기|149000;보냉 텀블러|텀블러|27000;쿨링 방석|방석|35000
냉감 패드 싱글|냉감패드|45000;아이스 쿨러백|쿨러백|33000;USB 서큘레이터|서큘레이터|26000;대용량 제습기 16L|제습기|239000""",
    "디지털액세서리": """맥세이프 투명 케이스|케이스|19000;USB-C 고속 케이블 2m|케이블|12000;알루미늄 노트북 거치대|거치대|35000;무선 마우스|마우스|29000
저소음 키보드|키보드|59000;차량용 휴대폰 거치대|거치대|22000;보조배터리 10000mAh|보조배터리|32000;블루투스 스피커|스피커|49000
강화유리 필름 3매|필름|11000;노트북 파우치|파우치|24000;7in1 USB 허브|허브|43000;스마트워치 스트랩|스트랩|15000
웹캠 FHD|웹캠|46000;무선 이어폰 케이스|케이스|13000;3in1 무선 충전 스탠드|충전기|45000;데스크 매트|데스크매트|21000
태블릿 거치대|거치대|27000;멀티탭 정리함|정리함|18000;65W 고속 충전기|충전기|38000;마이크로SD 128GB|메모리카드|23000""",
}
# 상품 순서를 시나리오 대상 번호에 맞춘 결과:
#   P0085 저소음 키보드, P0027 조립식 5단 선반, P0008 슬림 스트레이트 슬랙스,
#   P0015 데일리 맨투맨, P0068 저소음 서큘레이터, P0091 7in1 USB 허브
BRANDS = {"패션의류": ["모노핏", "소소룸", "데이웨어랩"], "홈리빙": ["온기공방", "담온", "하우스노트"],
          "뷰티": ["물빛연구소", "글로우잎", "살결"], "여름가전": ["바람결", "쿨메이트랩", "에어담"],
          "디지털액세서리": ["링크온", "테크모아", "선정리"]}
COST = {"패션의류": .42, "홈리빙": .52, "뷰티": .34, "여름가전": .62, "디지털액세서리": .48}


def pid(i):
    return f"P{i + 1:04d}"


def make_products(rng):
    """(공개용 products, 내부용 속성)을 돌려준다."""
    rows, hidden = [], []
    for cat in c.CATEGORIES:
        items = [x.split("|") for x in CATALOG[cat].replace("\n", ";").split(";")]
        weights = rng.lognormal(0, 0.7, len(items))
        ids = [pid(len(rows) + k) for k in range(len(items))]
        is_target = np.array([p in TARGET_PRODUCTS for p in ids])
        weights[is_target] = 0
        rest = 1 - c.TARGET_SHARE_IN_CATEGORY * is_target.sum()
        weights = weights / weights.sum() * rest
        weights[is_target] = c.TARGET_SHARE_IN_CATEGORY
        for k, (name, short, price) in enumerate(items):
            price = int(price)
            # 비인기 상품 일부는 기간 중에 출시된다.
            late = not is_target[k] and weights[k] < 0.03 and rng.random() < 0.35
            launch = pd.Timestamp(c.START) + pd.Timedelta(days=int(rng.integers(60, 560) if late else -rng.integers(30, 900)))
            # 일부 상품은 기간 중에 가격을 올렸다. 대상 상품은 가격 요인이 섞이지 않게 제외한다.
            raised = not is_target[k] and rng.random() < 0.2
            rows.append((ids[k], name, cat, str(rng.choice(BRANDS[cat])), price,
                         int(round(price * COST[cat] * rng.uniform(.88, 1.12), -2)), launch, "판매중"))
            hidden.append((short, weights[k], int(rng.integers(150, 600)) if raised else -1,
                           int(round(price * rng.uniform(.88, .95), -2)) if raised else price))
    products = pd.DataFrame(rows, columns=["product_id", "product_name", "category", "brand", "price", "cost",
                                           "launch_date", "status"])
    hidden = pd.DataFrame(hidden, columns=["short", "weight", "raise_day", "old_price"])
    quiet = hidden["weight"].nsmallest(4).index
    products.loc[quiet, "status"] = "판매중지"
    return products, hidden


def make_customers(rng, on=True):
    n = c.N_CUSTOMERS
    start = pd.Timestamp(c.START)
    before = rng.random(n) < 0.35
    offset = np.where(before, -rng.integers(1, 720, n), (rng.random(n) ** 0.95 * (c.DAYS - 1)).astype(int))
    offset = np.sort(offset)  # 가입 순서대로 ID를 부여한다
    names = list(c.CHANNELS)
    mix = np.array([v[0] * v[1] for v in c.CHANNELS.values()])
    customers = pd.DataFrame({
        "customer_id": [f"C{i + 1:05d}" for i in range(n)],
        "gender": rng.choice(["여성", "남성", "미응답"], n, p=[.61, .34, .05]),
        "age_group": rng.choice(["10대", "20대", "30대", "40대", "50대 이상"], n, p=[.05, .28, .33, .22, .12]),
        "signup_date": start + pd.to_timedelta(offset, unit="D"),
        "region": rng.choice(list(c.REGIONS), n, p=np.array(list(c.REGIONS.values())) / sum(c.REGIONS.values())),
        "acquisition_channel": rng.choice(names, n, p=mix / mix.sum()),
    })
    # 내부 속성: 구매 성향, 이탈 시점, 구매 폭
    sigma = 0.95 if on else 0.5
    life = rng.exponential(330, n) + 5
    churns = rng.random(n) < 0.2
    hidden = pd.DataFrame({
        "signup_day": offset,
        "leave_day": np.where(churns, np.maximum(offset, 0) + life, 10_000),
        "propensity": rng.lognormal(0, sigma, n),
        "basket": rng.gamma(4, 1 / 4, n),
    })
    return customers, hidden
