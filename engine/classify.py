"""리뷰의 감정, 주제, 불만 여부를 글만 보고 분류한다.

라벨이 붙은 리뷰로 학습하되, 각 리뷰는 그 리뷰의 문구를 한 번도 보지 못한 모델이 분류한다(fold 분리).
나중에 LLM 분류로 바꾸려면 predict()만 같은 형식으로 교체하면 된다.
"""
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union
from sklearn.preprocessing import FunctionTransformer

# 쇼핑몰 리뷰에서 흔히 쓰는 주제별 낱말. 처음 보는 문장에서도 주제를 짚게 돕는다.
WORDS = {
    "배송": "배송|택배|도착|출고|기사님|송장|발송|경비실|문 앞|빨리 [왔와받]|금방 왔|걸[렸려림]|기다[렸려]",
    "품질": "품질|퀄리티|마감|불량|망가|고장|하자|튼튼|소재|재질|원단|내구|보풀|세탁|빨[았아]|소음|발열|뜨거|연결|인식|끊[겨기겼]|냄새|촉촉|트러블|바람|충전|포트|성능|꼼꼼하게 만",
    "가격": "가격|가성비|비싸|비싼|비싸게|싸게|저렴|할인|쿠폰|돈|값|배송비",
    "디자인": "디자인|색|예[뻐쁘쁜]|모양|촌스|실물|사진빨|분위기|생김새|투박|로고|심플|어울",
    "사이즈": "사이즈|치수|크기|작[아게은네음]|커서|길이|허리|허벅지|무거|가벼|불편|편[해하합]|설명서|조작|쓰기|헤맸|껴",
    "서비스": "상담|문의|교환|환불|반품|응대|답변|답이|챗봇|전화|친절",
    "포장": "포장|박스|상자|뽁뽁이|완충|비닐|테이프|내용물",
    "불만": "아쉬|별로|실망|최악|비추|후회|안 [돼되맞와해]|안되|못 |없어요|엉망|답답|이나 걸|느려|느린|근데|다만|그런데|하지만|긴 해|좀 ",
    "칭찬": "좋|최고|만족|감사|정성|예[뻐쁘쁜]|편해|편하|친절하|빨라|빨리 와|꼼꼼|마음에|추천합|잘 ",
}


def word_counts(text):
    s = pd.Series(list(text))
    return csr_matrix(np.column_stack([np.minimum(s.str.count(p), 2) * 0.6 for p in WORDS.values()]))


TARGETS = {"sentiment_label": "sentiment", "topic_label": "topic", "has_complaint": "complaint"}


def predict(reviews, labels):
    d = reviews.merge(labels, on="review_id")
    for col in TARGETS.values():
        d[col] = None
    text = d["review_text"].str.replace(r"[~!.ㅋㅎㅠㅜ^]+", " ", regex=True)
    for fold in sorted(d["eval_fold"].unique()):
        test = d["eval_fold"] == fold
        for y, col in TARGETS.items():
            model = make_pipeline(make_union(TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 4), min_df=2, sublinear_tf=True),
                                             FunctionTransformer(word_counts)),
                                  LogisticRegression(C=4, max_iter=600, class_weight=None if y == "has_complaint" else "balanced"))
            model.fit(text[~test], d.loc[~test, y].astype(str))
            if y == "has_complaint":  # 불만이 없는 글을 불만으로 세지 않도록 확실할 때만 인정한다
                d.loc[test, col] = np.where(model.predict_proba(text[test])[:, 1] > .65, "True", "False")
            else:
                d.loc[test, col] = model.predict(text[test])
    d["complaint"] = d["complaint"] == "True"
    return d.drop(columns=list(labels.columns.drop("review_id")))
