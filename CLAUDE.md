# PULSE

쇼핑몰의 판매, 배송, 반품, 리뷰 기록에서 문제를 찾고, 근거가 있을 때만 원인을 말하는 커머스 진단 서비스. 모든 데이터는 가상이다. 자세한 설명은 README.md에 있다.

## 가장 중요한 원칙: No guess. Just evidence.

- 진단 결과(`output/insights.json`)에 없는 내용을 답이나 화면에 지어내지 않는다.
- `cause_level`이 `unknown`이면 원인을 추측하지 않는다. 모른다고 말하고, `checks`에서 무엇을 확인했는지 보여 준다.
- `linked`는 같은 시기에 함께 변한 기록이 있다는 뜻이다. "원인으로 증명됐다"고 쓰지 않는다.

## 지켜야 할 경계

- `data/ground_truth/`는 채점용 정답이다. `evaluate.py`와 `validate_data.py`만 읽는다. 예외는 `review_labels.csv`로, `evaluate.py`가 읽어 `engine/classify.py`의 학습에 넘긴다.
- 진단과 질문 답변 코드는 `data/raw/`와 `output/`만 입력으로 쓴다.
- 채점 점수를 올리려고 정답이나 특정 상품 ID를 진단 코드에 넣지 않는다.
- `data/`와 `output/`의 파일은 직접 고치지 않는다. 만드는 코드를 고치고 다시 실행한다.
- 시드 2001~2010은 최종 시험용이다. 기준값을 조정할 때는 다른 시드를 쓴다.
- API 키는 `.env`에서만 읽는다. 코드, 로그, 커밋에 남기지 않는다.

## 명령

Windows PowerShell에서 `.venv`를 켠 상태로 실행한다.

```powershell
python generate_data.py          # 데이터 생성
python validate_data.py          # 데이터 검증
python evaluate.py               # 진단과 채점, output/ 갱신
python evaluate.py --seeds 10    # 새 쇼핑몰 20곳으로 시험. 몇 분 걸린다
python build_page.py             # output/index.html 생성
python build_page.py --demo      # docs/index.html 생성 (GitHub Pages 데모)
python serve.py                  # 질문창이 있는 화면, http://127.0.0.1:8000
python ask.py "질문"             # 터미널에서 질문
python -m unittest discover -s tests   # 테스트
python evaluate_answers.py       # 질문 답변 채점. --llm을 붙이면 API 비용이 나간다
```

## 고친 뒤 확인

- `datagen/`: `generate_data.py`, `validate_data.py` 실행. "모든 검증 통과"가 나와야 한다.
- `engine/`: `evaluate.py` 실행. 기준은 찾은 상황 15/15, 오탐 0이다. 나빠지면 숨기지 말고 알린다.
- `web/`: `build_page.py`와 `build_page.py --demo` 실행 후 화면 확인. `docs/index.html`에는 서버 주소나 키가 들어가면 안 된다. `output/index.html`이 아니라 `web/template.html`을 고친다.
- `ask.py`, `understand.py`, `serve.py`: 테스트 실행. 화면과 터미널의 답은 `ask.respond` 하나에서 나온다.

## 코드 방식

- Python과 pandas 중심으로 단순하게 쓴다. 새 라이브러리나 프레임워크는 먼저 이유를 말하고 확인받는다.
- 주석, 화면 문구, 사용자에게 하는 답은 쉬운 한국어로 쓴다.
- 파일을 읽고 쓸 때 `encoding="utf-8"`을 지정한다.

## 알려진 문제

- 별점 높은 리뷰 속 불만 비율(S11)을 실제보다 높게 계산한다.
- 리뷰가 정해진 문구의 조합이라 분류 점수가 실제보다 높게 나온다.

## 다음 할 일

1. (완료) `ask.py`: 터미널에서 질문을 받아 관련 진단을 찾고, 진단 ID와 함께 답한다. LLM은 질문 이해에만 쓰고 답은 코드가 쓴다. API 키가 없으면 LLM 없이 근거만 보여 준다.
2. (완료) 답변 채점: 모르는 원인을 모른다고 하는지, 없는 숫자를 만들지 않는지, 관련 진단이 없는 질문에 없다고 하는지 시험한다.
3. (완료) 화면에 질문창 추가: API 키가 브라우저에 노출되지 않도록 서버를 거친다.
