# PULSE

> **No guess. Just evidence.**

쇼핑몰의 문제를 찾고, 근거가 있을 때만 원인을 말하는 커머스 진단 서비스

**데모:** (GitHub Pages를 켠 뒤 주소를 넣는 자리)

모든 고객, 상품, 주문, 리뷰는 **가상 데이터**입니다. 쇼핑몰 "모퉁이상점"도 가상입니다.

![24개월 주문 흐름 위에 문제 번호가 있고, 아래에 가장 급한 문제가 펼쳐진 화면](docs/images/today.png)

![번호를 누를 때마다 아래 설명과 그래프가 바뀌는 모습](docs/images/pulse.gif)

## 왜 만들었나

AI 분석은 "매출이 줄었습니다" 뒤에 그럴듯한 원인을 지어내기 쉽습니다. PULSE는 함께 변한 기록이 없으면 "**아직 모름**"이라고 답합니다. 함께 변한 기록이 있어도 그것만으로 원인을 가릴 수 없으면 역시 "아직 모름"입니다.

## 화면으로 보기

| ✓ 원인 찾음: 선반 배송 불만 | ? 아직 모름: 키보드 판매 감소 |
|:---:|:---:|
| <img src="docs/images/found.png" alt="선반 배송 불만 상세. 주문부터 출고까지가 0.9일에서 3.5일로 늘었다"> | <img src="docs/images/unknown.png" alt="키보드 판매 감소 상세. 확인한 기록에 뚜렷한 변화가 없다"> |
| 출고가 0.9일에서 3.5일로 늘었고 택배 이동 시간은 그대로였습니다. | 가격, 배송, 반품, 리뷰 어디에도 뚜렷한 변화가 없어 모른다고 답합니다. |

"원인 찾음"은 같은 시기에 함께 변한 기록이 있다는 뜻이며, 인과관계를 증명한 것은 아닙니다.

| 질문에 답하기 (데모 화면) | 휴대폰 |
|:---:|:---:|
| <img src="docs/images/ask.png" width="560" alt="키보드 판매가 왜 줄었는지 묻자 모른다고 답하고 근거를 보여 준다"> | <img src="docs/images/mobile.png" width="220" alt="휴대폰 너비의 첫 화면"> |

## 어떻게 동작하나

```mermaid
flowchart LR
    A["데이터<br/>판매·배송·반품·리뷰 CSV<br/>(일부러 오류를 섞음)"] --> B["정리<br/>중복·날짜·수량 오류 처리"]
    B --> C["리뷰 분류<br/>TF-IDF + 로지스틱 회귀"]
    C --> D["진단<br/>문제 탐지, 함께 변한 기록 확인"]
    D --> E[("insights.json")]
    E --> F["화면"]
    E --> G["질문 답변"]
    Q(["질문"]) --> L["LLM<br/>질문의 뜻만 고름"]
    L --> G
```

- **LLM은 질문을 이해하는 데만 씁니다.** 진단 유형, 상품, 주제, 시기를 고를 뿐입니다.
- **사실, 숫자, 원인 판정, 답 문장은 코드가 만듭니다.** LLM에는 질문과 고를 수 있는 목록만 보내고, 진단 내용과 숫자는 보내지 않습니다.
- 진단과 리뷰 분류에는 LLM을 쓰지 않습니다.

## 얼마나 맞나

**진단 시험** (가상 쇼핑몰에 상황을 심고 찾는지 확인)

| 대상 | 찾은 상황 | 잘못 알린 문제 |
|---|---:|---:|
| 이 저장소의 데이터 | 15/15 | 0건 |
| 새로 만든 쇼핑몰 10곳 (상황을 심음) | 148/150 | 4건 (1건은 문제없는 대조 상품) |
| 새로 만든 쇼핑몰 10곳 (상황 없음) | 해당 없음 | 3건 |

**질문 시험** (처음 보는 질문을 3번씩 물어 2번 이상 맞으면 통과. 진단을 맞게 골랐는지만 채점)

| 시험 | 모델 | 통과 | 합격 기준 | 데이터에 없는 질문에 엉뚱한 답 | 판정 |
|---|---|---:|---:|---:|---|
| 1차 | `claude-haiku-5-5` | 11/15 | 12 | 6번 (그런 질문 5개) | 불합격 |
| 2차 | `claude-sonnet-5-6` | 18/20 | 16 | 0번 (그런 질문 8개) | 합격 |

기록: [`output/score.json`](output/score.json), [`output/robustness.json`](output/robustness.json), [`tests/exam_history.json`](tests/exam_history.json). 자세한 내용: [질문 답변과 시험](docs/questions.md), [데이터와 진단 시험](docs/data.md)

## 가장 많이 배운 것

**고칠 때 본 질문의 점수는 믿을 수 없었습니다.**

1. 보면서 고친 질문 15개는 15/15였습니다.
2. 처음 보는 질문 15개에서는 11/15로 떨어져 불합격했습니다.
3. 원인은 맞는 진단이 없을 때 **비슷한 진단으로 대신 답하는 구조**였습니다. 유형, 상품, 주제, 시기가 모두 맞을 때만 답하도록 고쳤습니다.
4. 새 질문 20개로 다시 시험해 18/20, 데이터에 없는 질문에 엉뚱한 답 0번이었습니다. 그 사이에 애매하면 되묻기를 더하고 기본 모델도 바꿨으므로, 점수 차이가 구조를 고친 효과만은 아닙니다.

**LLM이 쓰던 요약은 뺐습니다.** 진단 결과에 "뚜렷한 변화 없음"이라고 되어 있는 반품률과 판매가를 LLM이 "각각 바뀌었습니다"라고 썼습니다. 지금은 같은 자리의 문장을 코드가 만듭니다.

## 한계

- **가상 데이터로만 시험했습니다.**
- **시험 문제(심은 상황)와 진단 규칙을 같은 쪽에서 만들었습니다.** 실제 쇼핑몰에서는 성능이 이보다 낮을 것입니다.
- 리뷰가 정해진 문구의 조합이라 분류 점수는 실제보다 높게 나옵니다. 감정 분류 0.88(별점만 보면 0.77), 주제 분류 0.74입니다(F1, 1이 만점).
- 별점 높은 리뷰 속 불만의 비율을 실제보다 높게 계산합니다. 새로 만든 10곳 모두에서 그랬습니다.
- 질문에는 진단 15건 안에서만 답합니다. 재고, 예측처럼 진단에 없는 값은 답하지 않습니다.
- 질문 시험 뒤에 요약 문장을 조금 바꿨고, 이 변경은 다시 시험하지 않았습니다.

## 실행 방법

Windows 11, Python 3.14에서 확인했습니다. 저장소를 내려받은 폴더에서 실행합니다.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1          # macOS·Linux: source .venv/bin/activate
pip install -r requirements.txt
python serve.py                     # http://127.0.0.1:8000  (끝내려면 Ctrl+C)
```

진단 결과와 화면이 저장소에 들어 있어 바로 열립니다. PowerShell이 `Activate.ps1` 실행을 막으면, 켜지 않고 `.venv\Scripts\python`을 `python` 자리에 넣어 실행합니다 (`.venv\Scripts\python -m pip install -r requirements.txt`).

**API 키 (선택).** `.env.example`을 `.env`로 복사해 `ANTHROPIC_API_KEY`를 넣으면 LLM이 질문을 이해합니다. 질문마다 API 비용이 나갑니다. 키가 없으면 낱말로 찾으며 정확도가 많이 낮습니다.

**처음부터 다시 만들기**

```powershell
python generate_data.py             # 데이터 생성
python validate_data.py             # 데이터 검증
python evaluate.py                  # 진단과 채점
python evaluate.py --seeds 10       # 새 쇼핑몰 20곳으로 시험 (6~17분 걸렸음)
python build_page.py                # output/index.html
python build_page.py --demo         # docs/index.html (GitHub Pages 데모)
python -m unittest discover -s tests
```

**데모.** `docs/index.html`은 설치 없이 보는 화면입니다. 예시 질문 3개의 답을 저장해 두었고 다른 질문에는 답하지 않습니다. 저장한 답은 API 키 없이 낱말 방식으로 골라 만들었으며, 문장과 근거는 평소와 같은 코드가 씁니다.

## 폴더 구조

| 위치 | 역할 |
|---|---|
| `datagen/` | 가상 데이터 생성 |
| `engine/` | 정리, 리뷰 분류, 진단 |
| `ask.py`, `understand.py` | 질문 답변, 질문 이해(LLM)와 날짜 계산 |
| `serve.py` | 내 컴퓨터에서만 열리는 서버 |
| `web/`, `build_page.py` | 화면 |
| `evaluate.py`, `evaluate_answers.py` | 진단 채점, 질문 채점 |
| `data/`, `output/` | 데이터(`raw`, `clean`, 정답 `ground_truth`), 결과 |
| `tests/` | 테스트와 시험 질문 |
| `docs/` | 문서, 사진, 데모 |

## 사용 기술

Python, pandas, NumPy, SciPy, scikit-learn, Anthropic API(질문 이해), HTML·CSS·JavaScript(프레임워크 없음), 글꼴 Pretendard

## 만든 방식

코드와 문서를 만드는 데 **Claude와 Claude Code**를 사용했습니다.

**내가 맡은 역할:** (직접 작성)

## 라이선스

(아직 정하지 않았습니다)
