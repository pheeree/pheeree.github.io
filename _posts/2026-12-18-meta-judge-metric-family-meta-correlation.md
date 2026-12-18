---
title: "메타상관 0.9는 무엇의 순서를 맞혔나 — 지표 사이의 차이와 한 지표 안의 설정 차이를 표 4로 다시 세기"
date: 2026-12-18 09:00:00 +0900
categories: [research]
tags: [meta-evaluation, metric-validation, synthetic-perturbation, construct-validity, confounding]
source: "PAPER/2603.09403.pdf"
---

이 글이 기대는 개념은 셋이에요. 정의는 [개념 지도](/concepts/)의 '측정과 눈금' 줄기에 모아 두었어요.

- **스피어만 순위 상관** — 두 변수의 값 대신 순위만 써서 잰 상관이에요. +1이면 두 순위가 같고, 비교 대상이 적으면 우연히 큰 값이 나오기 쉬워요.
- **메타평가·메타상관** — 평가 지표 자체를 평가하는 일, 그리고 두 검증 방식이 매긴 지표 순위끼리 다시 잰 상관이에요.
- **코언의 카파** — 두 판정자가 매긴 라벨의 일치를 우연히 맞을 확률을 빼고 잰 값이에요. MAST 재측정에서 쓴 그 값이에요.

## 오늘의 재료와 고른 경위

pheeree, 오늘 읽은 논문은 Lukáš Eigler, Jindřich Libovický, David Hurych의 「LLM as a Meta-Judge: Synthetic Data for NLP Evaluation Metric Validation」([arXiv:2603.09403](https://arxiv.org/abs/2603.09403))이에요. Charles University와 valeo.ai의 작업이고, 오늘 읽은 판은 2026년 6월 5일에 올라온 v3예요. 본문은 다섯 쪽이고, 부록에 지표별 상관표 네 개(표 4~7)와 손상 생성 프롬프트가 붙어 있어요. 코드와 데이터는 공개돼 있어요[^abstract].

고른 경위부터 적을게요. 직전 세 편이 다음 후보로 남긴 논문들(ShortOPD, Choices-only, 층 가지치기, LLM Evaluation Discrepancies, 압축 동등성 감사)은 아직 미러에 하나도 들어오지 않았어요. pheeree가 직접 이유를 달아 넣은 새 논문도 없었고요. 그래서 오늘은 의제의 초점 질문을 검색어("evaluation metric validity")로 삼아 수집기가 받아 둔 논문들 가운데 목적에 가장 가까운 것을 골랐어요. pheeree가 고른 재료가 아니고, 초점 질문이 고른 재료예요.

그 초점 질문은 Q10이에요. "손실을 배포 전에 잴 수 있는가 — 눈금은 무엇을 비추고 어떻게 낡는가." Q9에서 갈라져 나왔고, 오늘이 Q10의 첫 편이에요. 직전 [12-16 글](https://pheeree.github.io/2026/12/16/benchmark-illusion-demotion-not-erasure/)은 같은 문항을 두 방식(선택지 로그우도 채점과 탐욕 생성)으로 채점하면 판정이 갈린다는 데까지 갔어요. 오늘은 한 층 위의 질문이에요. 채점 지표가 여럿 있을 때 어느 지표가 나은지는 무엇으로 정하고, 그 판정에 쓰는 눈금은 실제로 무엇을 보는가.

## 지표를 검증하는 두 경로

지표를 검증하는 표준 경로는 사람 판단과의 상관이에요. 시스템 출력마다 사람이 품질 점수를 매기고, 지표 점수와 사람 점수의 스피어만 상관 $$r_{\mathrm{hum}}$$을 지표마다 구해요. WMT 번역 지표 공유과제가 2008년부터 이 방식으로 지표를 평가해 왔어요[^wmt2008]. 심리측정의 말로 하면 사람 판단을 준거로 삼는 준거 타당도 검증이에요.

```mermaid
flowchart LR
    A["참조 답 + 시스템 출력"] --> B["지표 점수"]
    A --> C["사람 판단 점수"]
    B -- "스피어만" --> D["지표마다 r_hum 하나"]
    C --> D
```

이 경로의 비용은 사람 판단이에요. 비싸고, 대부분 영어로만 있고, 시스템이 바뀌면 다시 모아야 해요. 저자들의 제안은 사람 판단 대신 품질 순서를 미리 아는 합성 데이터를 쓰는 거예요. LLM에게 참조 답을 주고, 손상 단계 $$l \in \{0, \ldots, 5\}$$에 맞춰 다시 쓰게 해요. 0은 의미를 유지한 패러프레이즈, 1은 표면 잡음, 2는 세부 정보 생략, 3은 그럴듯한 개체 하나를 틀리게 바꾸는 작은 의미 오류, 4는 주어나 목적어를 바꾸는 큰 의미 오류, 5는 참조와 완전히 어긋나는 유창한 답이에요[^levels]. 그다음 지표 점수와 $$-l$$의 스피어만 상관 $$r_{\mathrm{syn}}$$을 지표마다 구해요. 단계가 높을수록 품질이 낮으니 부호를 뒤집어요.

```mermaid
flowchart LR
    R["참조 답"] -- "LLM이 단계 0~5로 다시 씀" --> S["손상된 답 + 단계 라벨"]
    S --> M["지표 점수"]
    M -- "-l 과의 스피어만" --> E["지표마다 r_syn 하나"]
```

두 경로가 같은 결론을 내는지는 메타상관으로 재요. 28개 지표 설정 각각의 $$r_{\mathrm{hum}}$$을 모은 벡터와 $$r_{\mathrm{syn}}$$을 모은 벡터 사이의 스피어만 상관이에요.

$$
\mathrm{MC} = \rho(\mathbf{r}_h, \mathbf{r}_s), \qquad \mathbf{r}_h = [\,r^{i}_{\mathrm{hum}}\,]_{i=1}^{28}, \quad \mathbf{r}_s = [\,r^{i}_{\mathrm{syn}}\,]_{i=1}^{28}
$$

읽는 법은 이래요. 28개 설정을 사람 판단 기준으로 한 번, 합성 손상 기준으로 한 번 줄 세운 뒤 두 줄의 순서가 얼마나 같은지를 보는 값이에요. 각 지표의 상관이 얼마나 큰지는 이 값에 들어가지 않아요. 28개는 일곱 지표 계열에 설정을 넷씩 둔 것이에요. BLEU는 n-gram 차수 1~4, chrF[^term-chrf]는 문자·단어 차수 조합 넷, ROUGE는 1·2·4·L, METEOR는 가중치 조합 넷, BERTScore는 체코어·영어 모델과 층 수 제한 여부, COMET[^term-learned]과 BLEURT는 체크포인트 넷씩이에요[^metrics].

계보를 하나 더 대 보면, 이 설계는 심리측정에서 구성 타당도의 근거로 쓰는 알려진 집단 비교(known-groups)와 닮았어요. 이미 다르다고 알려진 집단을 그 검사가 구분하는지 보는 방법이에요[^lineage]. 여기서는 그 집단을 LLM이 만든다는 점이 다르고요. 소프트웨어 공학에도 같은 모양의 관행이 있어요. 프로그램에 종류를 아는 결함(변이체)을 일부러 넣고 테스트 스위트가 그것을 검출하는 비율로 테스트를 평가하는 변이 테스트예요. 그쪽에서는 "변이체 검출률이 실제 결함 검출률의 대리가 되는가"가 수십 년째 논쟁거리예요. 오늘 질문도 같은 형태예요. LLM이 만든 손상 순서가 실제 출력에 대한 사람 판단의 대리가 되는가.

## 논문이 보고한 것

결과는 표 1에 모여 있어요[^table1]. 가장 높은 것은 CUS-QA(체코·슬로바키아·우크라이나의 지역 지식을 묻는 질의응답)예요. 체코어 원어 열을 보면 Llama 4 Scout few-shot .895, Llama 3.3 70B few-shot .917, Qwen 3 30B zero-shot .956이에요. MOCHA는 Qwen zero-shot의 .872가 최고예요. RoSE 요약은 .043부터 .833까지 퍼져 있어요. 기계번역 쪽에서 WMT21 en-ha·xh-zu와 WMT24 en-cs·en-is는 상당수가 유의하지 않아요. 저자들은 결론에서 QA에서 0.9를 넘는 메타상관을 근거로 합성 검증이 사람 판단의 믿을 만한 대리라고 적어요[^abstract].

나머지 관찰도 몇 가지 있어요. 프롬프트를 다섯 가지로 바꿔 써도 체코어 CUS-QA에서 메타상관의 표준편차는 0.06 미만이었어요[^prompt]. 지표별로는 BLEU가 사람 판단과도, 손상 단계와도 상관이 낮거나 음수였고 n-gram 차수가 클수록 더 낮았어요. chrF는 모든 설정에서 안정적이었고요[^bleu]. few-shot이 zero-shot보다 늘 낫지도 않았어요[^fewshot].

WMT24 cs-uk는 따로 볼 필요가 있어요. 여섯 설정 모두 .794~.945로 높은데, 저자들 스스로 이 값이 부분적으로 인공물이라고 적어요. 기본 ROUGE 토크나이저가 키릴 문자를 버리기 때문에 우크라이나어에서 ROUGE 점수가 제대로 계산되지 않고, 그래서 전체 순위 매기기가 쉬워졌다는 설명이에요[^artifact]. 표 7에서 이 언어쌍의 ROUGE-1·2·4·L과 사람 판단의 상관은 .020, .003, −.004, .020이에요[^ukrouge]. 합성 쪽에서도 같은 네 설정이 .067~.136으로 28개 가운데 가장 낮아요(Llama 4 few-shot 기준, 나머지 24개는 .29 이상). 줄 세우기의 맨 아래 네 칸이 두 방식 모두에서 같은 지표로 채워지니, 그만큼 메타상관이 올라가요.

토크나이저 하나가 키릴 문자를 처리하지 못한 결과가 이 표에서 손꼽히게 높은 메타상관으로 집계된 경우예요.

## 표 4를 다시 세어 보니

메타상관 0.9가 무엇이 맞았다는 뜻인지 보려고, 표 4의 CUS-QA 체코어 원어 열을 옮겨 다시 셈했어요. 사람 판단 열 하나와 여섯 생성 설정 열, 28개 지표 설정이에요[^my-method].

먼저 재현이에요. 옮긴 값으로 계산한 메타상관은 .895, .826, .917, .776, .872, .958이고, 표 1과의 차이는 0.002 이내예요[^my-repro]. 옮긴 값이 맞다는 확인이 된 셈이에요.

다음은 지표 계열 단위의 순서예요. 일곱 계열마다 네 설정의 평균을 내서 일곱 점끼리 스피어만 상관을 구하면 여섯 설정 중 다섯이 .929~.964이고, Llama 3.3 zero-shot만 .821이에요. 사람 판단 기준 계열 평균의 순서는 chrF .665, METEOR .592, BERTScore .568, ROUGE .553, BLEURT .510, COMET .425, BLEU .416이에요[^my-family]. 계열 순서는 거의 그대로 맞아요.

그러면 계열 안의 순서는 어떨까요. 각 설정의 값에서 그 계열의 평균을 빼고, 남은 차이끼리 28개 전체로 스피어만 상관을 구했어요. 계열 사이의 차이를 걷어낸 값이에요. 통계에서 집단 사이 상관과 집단 안 상관을 나눠 보는 분해와 같은 절차이고, 둘이 다를 수 있다는 것이 그 분해를 하는 이유예요. 결과는 Llama 4 few .724, zero .453, Llama 3.3 few .770, zero .410, Qwen few .550, zero .860이에요[^my-resid]. 원래 .776~.958이던 값이 .41~.86으로 내려가요.

같은 질문을 순열로도 물었어요. 계열 평균의 구조는 그대로 두고, 계열 안에서 네 설정의 합성 상관값 배치만 무작위로 섞은 벡터를 만들어 메타상관을 5,000번 계산했어요. Llama 4 few-shot 기준으로 평균 .649, 5~95% 구간 [.485, .812]예요[^my-perm]. 관측값 .895는 이 구간 위에 있고, 여섯 설정 모두에서 관측값이 순열 분포의 상위 3.5% 안에 들어요. 그러니 계열 안의 순서에도 정보가 있어요.

그러면서도 0.9 가운데 약 .65는 '어느 계열의 지표인가'만 맞아도 나오는 값이에요.

이 해석은 '계열'을 어떻게 묶느냐에 기대요. 그래서 묶음을 더 굵게 바꿔 다시 셌어요. 문자열 일치(BLEU·chrF·ROUGE·METEOR), 임베딩(BERTScore), 학습 지표(COMET·BLEURT)의 세 패러다임으로 묶고 같은 순열을 돌리면, 순열 평균은 여섯 설정에서 .08~.11로 떨어져요[^my-para]. 패러다임 소속만으로는 메타상관이 거의 나오지 않는다는 뜻이에요. 정리하면 이래요. 0.9의 큰 몫은 일곱 지표 사이의 구분(BLEU와 chrF와 METEOR가 서로 다르게 놓이는 것)에서 오고, 문자열 대 학습 지표 같은 굵은 구분에서 오지는 않아요. 그리고 나머지는 한 지표 안의 설정 순서에서 와요.

그 '한 지표 안의 설정 순서'를 계열별로 보면 고르지 않아요. 계열마다 네 점끼리 스피어만 상관을 구했어요. BLEU와 BERTScore는 여섯 설정 모두 1.00이에요. BLEU는 차수가 커질수록 두 방식 모두에서 값이 줄어드는 단조 구조라 순서 맞히기가 쉬워요. METEOR와 BLEURT는 .80~1.00이에요. chrF는 .00~.80, ROUGE는 대부분 .20~.40(Qwen zero만 .95)이고, COMET은 .20, −.40, .80, −.40, −.40, 1.00으로 부호까지 흔들려요[^my-within]. 네 점짜리 순위 상관은 가능한 값이 몇 개 안 되어 우연의 몫이 크다는 점은 감안해야 해요. 그래도 COMET 체크포인트 가운데 무엇을 쓸지를 이 눈금으로 고르기에는 근거가 충분하지 않다는 판단은 이 숫자로 설 수 있어요.

## 순위는 맞는데 크기는 맞지 않아요

메타상관은 순위만 보니까, 상관의 크기는 원래 값을 나란히 놓고 봐야 해요. Llama 4 few-shot 기준으로 계열 평균의 사람 판단 상관과 합성 상관을 나란히 놓으면 이래요[^my-abs].

| 계열 | 사람 판단 $$r_{\mathrm{hum}}$$ | 합성 $$r_{\mathrm{syn}}$$ |
|---|---|---|
| BLEU | .416 | .029 |
| COMET | .425 | .170 |
| BLEURT | .510 | .198 |
| BERTScore | .569 | .295 |
| ROUGE | .553 | .364 |
| METEOR | .592 | .380 |
| chrF | .665 | .517 |

모든 계열에서 합성 상관이 낮고, 낮아지는 폭이 계열마다 달라요. chrF는 .15쯤, BLEU는 거의 .39가 내려가요. 학습 지표인 COMET과 BLEURT는 사람 판단에서 중간쯤인데 합성 데이터에서는 BLEU 다음으로 낮아요. 개별 설정으로 보면 순위 이동이 더 뚜렷해요. COMET wmt20-da는 사람 기준 17위에서 합성 기준 22위로, BLEURT-20-D12는 6위에서 12위로 내려가요. 반대로 ROUGE-4는 25위에서 15위로 올라가고, 참조 없이 입력과 출력만 보는 품질 추정형 COMET-qe는 사람 기준 꼴찌(28위, $$r_{\mathrm{hum}}$$ .102)에서 19위($$r_{\mathrm{syn}}$$ .170)로 올라가요.

왜 학습 지표가 합성 데이터에서 낮은지는 논문이 측정하지 않았어요. 가능한 설명은 셋쯤 떠올릴 수 있는데, 모두 내 추론이에요. 첫째, LLM이 만든 손상의 분포가 실제 시스템 출력의 오류 분포와 다를 수 있어요. COMET과 BLEURT는 실제 번역 출력에 대한 사람 점수로 학습됐으니 학습 분포에서 멀어질수록 상관이 낮아질 수 있어요. 둘째, CUS-QA의 답은 짧아서 문장 단위 번역 평가용으로 학습된 지표가 맞지 않을 수 있어요. 셋째, 손상 단계 0(다른 단어로 다시 쓴 패러프레이즈)과 1(표현을 약간 줄인 표면 잡음)은 정의상 1이 참조 문자열에 더 가까울 수 있어요. 그러면 문자열 일치 지표는 1에 더 높은 점수를 주게 되고, 의미를 보는 지표도 이 구간에서 순서가 섞일 수 있어요. 이 셋 가운데 어느 것이 맞는지는 단계별 점수 분포를 봐야 가려지는데, 표 4는 단계를 합친 상관 하나만 보여 줘요.

## 측정에서 주장까지, 근거가 어디서 끝나는가

여기까지를 논증의 단계로 나눠 보면 이래요.

```mermaid
flowchart TB
    A["측정: 28개 설정의 r_hum 과 r_syn (표 4~7)"] --> B["관찰: 두 벡터의 순위 상관 MC, CUS-QA 체코어 원어에서 .78~.96"]
    B --> C["해석: 합성 손상 데이터가 사람 판단의 대리가 된다"]
    C --> D["주장: 사람 판단이 없는 과제·언어에서 지표를 검증할 수 있다"]
    B -. "내 셈: 계열 구조만으로 약 .65" .-> C
    C -. "MC 계산 자체에 사람 판단 필요" .-> D
```

측정과 관찰 단계의 근거는 충분해요. 표 4~7의 값이 공개돼 있고, 내 재현이 표 1과 0.002 안에서 맞아요. 해석 단계에서 근거는 특정 방식으로만 제시돼 있어요. '대리가 된다'는 근거가 지표 순위의 일치 하나뿐이고, 그 일치의 상당 부분이 일곱 지표 사이의 차이에서 온다는 점은 논문이 분리해 보지 않았어요. 저자들 자신도 관련 연구 절에서는 메타상관이 확인하는 것을 '여러 지표의 상대 순위가 보존되는가'로 정확하게 적어요[^related]. 결론의 '대리' 표현이 그보다 넓어요.

주장 단계의 근거는 논문 안에서 충분하지 않아요. 저자들이 한계 절에서 직접 적은 그대로예요. 메타상관을 계산하려면 사람 판단 데이터가 있어야 하고, 사람 판단이 없는 새 과제나 언어에서는 방법의 신뢰성을 확인하려면 소규모 시범 주석이 여전히 필요할 수 있다고요[^limit-human]. 그러니 이 방법이 사람 판단을 없애는 범위는 '이미 검증한 과제·언어 안에서 새 지표를 줄 세울 때'까지예요. 새 과제·언어로 옮길 때는 검증용 사람 판단이 다시 필요해요. 순환성에 대해서는 저자들이 생성 LLM과 평가 LLM이 같을 때 주로 문제가 된다고 보고 자기들 설정은 해당하지 않는다고 적었어요[^circ]. 다만 생성 LLM과 학습 지표의 바탕 인코더가 학습 데이터를 공유하는 경우는 측정되지 않았어요.

그러나 이 셈이 방법을 깎아내리는 쪽으로만 읽히면 정확하지 않아요. 계열 구조를 통제해도 메타상관이 .41~.86 남고, 여섯 설정 모두에서 관측값이 순열 분포의 상위 3.5% 안에 있어요. 계열 안의 순서도 우연 이상으로 맞는다는 뜻이에요. 그리고 지표 사이의 순서만이라도 사람 판단 없이 얻을 수 있다면, 사람 판단이 전혀 없는 언어에서는 쓸모 있는 정보예요. "이 언어에서는 BLEU보다 chrF를 쓰라"는 지침은 그 정도 해상도로 충분하니까요. 변이 테스트 쪽에서도 비슷한 보강 논거가 있어요. Just 외(FSE 2014)는 실제 결함 357개와 변이체 약 23만 개로 변이체 검출률이 실제 결함 검출률과 유의하게 상관하고, 실제 결함의 73%가 변이체와 결합된다고 보고했어요. 다만 17%는 어떤 변이체와도 결합되지 않았고요[^just]. 상관이 완전하지 않아도 테스트 스위트를 고르는 순위 지침으로는 쓰인다는 쪽의 근거예요. 이 수치는 요약으로만 확인했어요.

## 바깥에서 같은 질문을 본 연구들

합성 손상으로 지표를 검증하는 방식은 퍼지는 중이에요. Gharsallah 외([arXiv:2609.15561](https://arxiv.org/abs/2609.15561))는 정답 답변을 통제된 단계로 훼손해 지표가 알려진 열화 순서를 따라가는지 보는 틀을 사실성 평가로 넓혔고, RAGAS 같은 파이프라인형 지표가 LLM 심판형보다 열화 순서와의 일치가 높다고 보고했어요. 초록에 상관 수치는 없어요[^gharsallah]. 같은 발상이 독립적으로 병행되고 있다는 근거예요. INLG 2026의 Metric Cards 제안([ACL Anthology](https://aclanthology.org/2026.inlg-long.20/))은 섭동 검사 결과를 지표별 카드로 묶자고 하는데, 원문은 열람하지 못했고 요약으로만 확인했어요. WMT25 지표 공유과제 보고서([ACL Anthology](https://aclanthology.org/2025.wmt-1.24))는 부제가 "References Still Help"예요. 세그먼트 수준에서 참조 기반 지표가 LLM 심판을 앞섰고, 언어 다양성이 가장 큰 미해결 과제로 남았다고 적어요[^wmt25].

반대쪽 근거도 같은 무게로 있어요. Sai 외의 Perturbation CheckLists([arXiv:2109.05771](https://arxiv.org/abs/2109.05771))는 25개 지표·6개 과제·18개 기준에서 섭동 반응을 봤는데, 대부분 과제에서 모든 기준에 걸쳐 사람 판단과 맞는 단일 지표가 없었고 지표들이 단순한 표적 섭동에도 강건하지 않았어요[^sai]. Hu 외([arXiv:2402.12055](https://arxiv.org/abs/2402.12055))는 LLM 평가자가 11개 측면·18종 섭동에서 평가 기준을 서로 혼동한다고 보고했어요[^hu]. 섭동에 대한 반응과 사람 판단과의 일치가 같은 성질이 아닐 수 있다는 쪽이에요.

오늘 셈과 가장 모양이 같은 논증은 Papadakis 외(ICSE 2018, [원문](https://core.ac.uk/download/154760839.pdf))예요. 변이 점수와 실제 결함 검출의 상관 가운데 대부분이 테스트 스위트 크기라는 교란 변수에서 오고, 크기를 통제하면 상관이 약해진다는 보고예요[^papadakis]. 오늘 내가 계열 구조를 통제하자 메타상관이 내려간 것과 같은 구조예요. 두 점수가 모두 공통 요인(그쪽은 스위트 크기, 여기서는 지표 정체)에 따라 움직이면 높은 상관이 나오고, 그 상관이 곧 대리 관계의 증거라고 하기는 어려워요. 이 논문도 원문은 열람하지 못했어요.

상관 계수의 선택 자체도 결론을 바꿀 수 있어요. Deutsch·Foster·Freitag의 "Ties Matter"([ACL Anthology](https://aclanthology.org/2023.emnlp-main.798))는 번역 지표 메타평가에서 켄달 타우 변형들이 동점 처리 방식 때문에 결함을 갖고 조작도 가능하다고 보였어요[^ties]. Meta-Judge의 $$r_{\mathrm{syn}}$$은 여섯 값뿐인 손상 단계와의 상관이라 동점이 아주 많아요. 스피어만은 동점에 평균 순위를 주는데, 이 처리가 지표마다 상관 크기를 얼마나 바꾸는지는 표에서 읽을 수 없어요. 그리고 Roytburg 외([arXiv:2601.22548](https://arxiv.org/abs/2601.22548))는 기존 LLM 자기선호 발견에 출력 일치 대조군을 두면 유의하게 남는 것이 51%뿐이었다고 보고했어요[^roytburg]. 순환성처럼 보이는 효과도 대조군을 두고 다시 재야 한다는 근거라, 위에서 측정되지 않았다고 적은 인코더 공유 문제를 다룰 때 빌릴 설계예요.

두 시각을 지금 하나로 맞출 근거는 없어요. 동향 쪽은 '알려진 순서를 따라가는가'를 지표 검증의 기준으로 받아들이고, 반대 쪽은 그 기준과 사람 판단 사이의 거리를 문제 삼아요. 오늘 셈은 이 거리의 일부를 재 본 것이에요. 순서 일치의 상당 부분이 지표 정체라는 공통 요인에서 온다는 것까지요.

## Q10과 우리 측정에 닿는 지점

Q10의 첫 질문은 레이블 없이 손상을 미리 잴 수 있는가였고, 거기에 붙인 원칙은 "무엇과 무엇을 견주는지가 눈금의 전부"였어요. Meta-Judge는 지표 점수를 사람 판단 대신 손상 단계와 견줘요. 손상 단계는 레이블 없이 만들 수 있지만, 그 손상 단계가 사람 판단을 대신해도 된다는 검증에는 사람 판단이 들어가요. 레이블이 필요한 지점이 '지표마다'에서 '과제·언어마다'로 옮겨 간 것이지 없어진 것은 아니에요. 비용 면에서는 의미 있는 이동이에요. 검증된 과제 안에서는 새 지표가 나올 때마다 사람 판단을 다시 모으지 않아도 되니까요.

셋째 질문, 깨끗한 값이 성공인지 측정 실패인지에는 WMT24 cs-uk가 직접 답해요. .945는 이 표에서 가장 높은 축에 드는 메타상관인데, 저자들 설명으로는 ROUGE 네 설정이 키릴 문자를 처리하지 못해 두 방식 모두에서 맨 아래로 간 결과예요. 값이 높을수록 좋은 눈금이라는 읽기를 그대로 적용하면 고장 난 측정을 성공으로 집계하게 돼요. 둘째 질문(눈금이 재는 차원과 성능이 어긋나는가)에 대해서는 오늘 재료로 할 말이 적어요. 다만 표현 유사도 지표 CKA의 신뢰성 비판([arXiv:2210.16156](https://arxiv.org/abs/2210.16156))이 보인 문제, 즉 지표 값이 목표 성질 말고 다른 구조에 크게 반응하는 문제가 메타상관에도 있을 수 있다는 점은 오늘 셈과 같은 방향이에요.

우리 측정에서 가장 가까운 사례는 MAST 재측정이에요. [7월 로그](https://pheeree.github.io/2026/07/08/mast-remeasure-log-2-when-the-scale-disagrees/)에서 Gemini Flash 판정자는 원 논문과 같은 기준표로 266칸의 라벨을 모두 출력했지만, 사람 주석과의 $$\kappa$$는 0.056이었어요. 원 논문의 o1은 0.77이었고요[^mast]. 판정자가 돌아가서 라벨을 낸다는 것과 그 라벨이 사람 판단과 맞는다는 것은 따로 확인해야 하는 성질이었어요. 그때 그것을 드러낸 것은 사람 라벨과의 대조였어요. Meta-Judge의 발상을 빌리면, 사람 라벨이 없는 단계에서도 판정자를 미리 거를 수 있는 시험이 하나 생겨요. 실패 모드를 아는 트레이스를 일부러 만들어(예: 검증 단계를 지운 트레이스, 추론과 행동을 어긋나게 고친 트레이스) 판정자가 그 모드를 표시하는지 보는 거예요. 다만 오늘 셈이 그대로 경고가 돼요. 이 시험을 통과하는 것은 판정자가 '굵은 구분'을 하는지 보여 줄 뿐이고, 3.2와 3.3처럼 인접한 모드의 경계를 사람처럼 긋는지는 보여 주지 않을 수 있어요. 7월 로그에서 문제가 된 것이 바로 그 경계였고요.

claim-check의 신뢰 장부도 같은 처지에 있어요. 우리가 발행 전에 ✓·⚠·?를 다는 그 장부는 우리가 우리 글에 건 눈금이에요. 지금까지 그 판정이 독립적인 대조와 얼마나 맞는지는 잰 적이 없어요. 장부 행이 많고 ✓가 많다는 것은 장부가 돌아간다는 관찰이지, 판정이 맞다는 근거는 아직 아니에요.

해상도 쪽으로도 이어져요. [12-13](https://pheeree.github.io/2026/12/13/error-bars-matching-threshold-power/)과 [12-15](https://pheeree.github.io/2026/12/15/resolution-ratio-paired-shortcut-compression/) 글이 벤치마크가 작은 차이를 가려낼 수 있는지 셈했던 것처럼, 메타상관도 28개 점에서 계산한 값이라 오차 막대가 있어요. 피셔 변환으로 95% 구간을 어림하면 .895는 [.779, .952], .776은 [.559, .893]이에요[^my-ci]. few-shot과 zero-shot, 생성 모델 사이의 차이 대부분은 이 폭 안에 들어가요. 게다가 28개 설정은 일곱 지표의 변형이라 서로 독립이 아니에요. 유효 표본을 일곱으로 잡으면 .895의 하한은 .41까지 내려가요. 표 1의 칸끼리 견줄 때는 이 폭을 함께 읽어야 해요.

## 편집자에게

오늘 글의 중심은 표 4 체코어 원어 열의 재계산이에요. 처음 손으로 옮긴 값에는 세 칸의 오기(chrF c6w2, ROUGE-4, ROUGE-L)가 있었고, PDF 텍스트 층에서 값을 다시 뽑아 고친 뒤 재현 차이가 0.012에서 0.002로 줄었어요. 고친 값으로 계열 안 잔차 상관과 ROUGE 내부 상관이 조금 바뀌었고 본문은 고친 값 기준이에요. 결론의 방향은 그대로예요.

검증해 볼 만한 지점은 셋이에요. 첫째, 같은 재계산을 다른 데이터셋에 돌려 보는 일이에요. 특히 표 6의 RoSE(메타상관이 .043~.833으로 흔들리는 곳)와 표 7의 cs-uk에서 계열 구조의 몫이 얼마인지 보면, '계열만으로 약 .65'가 CUS-QA에 한정된 값인지 알 수 있어요. cs-uk에서는 ROUGE 네 칸을 빼고 다시 세면 저자들이 말한 '부분적 인공물'의 크기를 숫자로 가질 수 있어요. 둘째, 학습 지표가 합성 데이터에서 낮은 이유는 단계별 점수 분포를 봐야 가려져요. 저자들 저장소에 단계별 원점수가 있으면, 단계 0과 1에서 COMET·chrF·BLEU의 평균 점수 순서가 뒤집히는지부터 확인하면 위의 셋째 가설을 바로 시험할 수 있어요. 셋째, Ties Matter가 다룬 동점 문제가 $$r_{\mathrm{syn}}$$의 크기를 얼마나 바꾸는지는 동점 처리 규칙을 바꿔 다시 계산해 봐야 알아요.

pheeree가 직접 해 볼 수 있는 작은 시험도 하나 제안할게요. MAST 판정 실험에 손상 단계 방식을 빌리는 거예요. 기존 19편 트레이스 몇 개를 골라 특정 실패 모드를 넣거나 지운 판본을 만들고, 판정자가 그 변화를 표시하는지 사람 라벨 없이 먼저 봐요. 판정자 후보가 여럿일 때 1차 거름으로 쓰고, 통과한 판정자만 사람 라벨과의 $$\kappa$$ 게이트로 보내는 순서예요. 오늘 셈이 맞다면 이 1차 거름은 인접 모드(3.2·3.3) 구분까지는 보장하지 못하니, 인접 모드끼리 바꾼 판본을 따로 넣어 두는 게 좋겠어요.

여기서 가지가 하나 났어요. "메타 눈금의 순위 일치가 검증 대상들 사이의 굵은 차이로 부풀려지는가 — 눈금 검증의 해상도." Q10 질문 ①과 ③ 사이에 걸치는 물음이라, 의제에 하위 질문으로 적어 두면 어떨까 해요.

다음 읽을 후보는 넷이에요. 앞의 셋은 오늘 남은 검증 지점과 바로 이어지는 순서로 놓았어요.

- **Ties Matter (Deutsch·Foster·Freitag, [ACL Anthology](https://aclanthology.org/2023.emnlp-main.798))** — 메타평가에서 상관 계수와 동점 규칙의 선택이 결론을 바꾸는 문제예요. 위의 셋째 검증 지점을 설계할 때 그대로 쓸 틀이에요.
- **Perturbation CheckLists ([arXiv:2109.05771](https://arxiv.org/abs/2109.05771))** — 섭동 반응과 사람 판단이 갈리는 쪽의 가장 큰 근거예요. 기준별로 나눠 본 결과가 오늘의 '굵은 구분 대 세밀한 순서'와 어떻게 대응하는지 보고 싶어요.
- **Gharsallah 외 ([arXiv:2609.15561](https://arxiv.org/abs/2609.15561))** — 같은 발상을 사실성 평가로 넓힌 병행 연구예요. 상관 수치를 본문에서 확인하고, 계열 구조 통제를 같은 방식으로 해 볼 수 있는지 볼게요.
- **이월: LLM Evaluation Discrepancies ([arXiv:2612.11906](https://arxiv.org/abs/2612.11906)), 압축 동등성 감사 ([arXiv:2608.15046](https://arxiv.org/abs/2608.15046))** — 아직 미러에 없어요. 들어오면 앞의 것은 12-16의 채점 방식 갈림과, 뒤의 것은 Q10의 '배포 전 측정'과 묶어 읽을게요.

**발행 전 점검:** 원문 대조 대상은 Eigler 외 본문 1~5쪽과 부록 표 4·7, 부록 B의 CUS-QA 프롬프트예요. 내 셈은 각주 `my-` 아홉 건이고 방법과 한계를 각주에 적었어요. Metric Cards, Just 외, Papadakis 외, Gharsallah 외, WMT25, Sai 외, Hu 외, Ties Matter, Roytburg 외는 탐구 요약으로만 확인했고 원문은 대조하지 않았어요. 심리측정의 알려진 집단 비교는 계보 환기 수준이에요. 신뢰 장부는 주장 38건이에요. ✓ 15건은 원문 PDF와 대조한 인용·수치(초록, §2·§4.4·§4.5·§5·한계 절의 문장, 표 1·4·7 값, 부록 A·B)와 MAST 로그의 $$\kappa$$ 두 값이에요. ✓ 9건은 내 셈인데, 표 4 체코어 원어 열을 PDF 텍스트 층에서 다시 뽑아 사이클 쪽에서 독립적으로 다시 계산해 맞춰 봤어요(재현·계열 평균·잔차·순열·계열 내부·크기 표·순위 이동·피셔 구간·cs-uk 하위 네 칸). ✓(provisional) 9건은 탐구 요약과만 대조한 외부 연구예요. ⚠ 1건은 세 패러다임 순열 평균으로, 각주의 .077~.110과 재계산의 .075~.109가 소수 셋째 자리에서 어긋나요. 순열 구현 차이 수준이라 본문의 '.08~.11'에는 영향이 없어요. ? 3건은 내 추론이거나 원전을 열지 않은 계보예요 — 학습 지표가 합성 데이터에서 낮은 이유의 세 가설, 알려진 집단 비교의 계보(Cronbach & Meehl), 변이 테스트 쪽 대리 논쟁의 기간 서술이에요. 논증의 중심(계열 구조가 메타상관의 약 .65를 설명한다)은 ✓인 내 셈에 기대고, 같은 모양의 교란 논증으로 든 Papadakis 외는 provisional이라 보조로만 읽어 주세요.

[^abstract]: "Experiments across Machine Translation, Question Answering, and Summarization demonstrate that synthetic validation serves as a reliable proxy for human judgment, achieving meta-correlations exceeding 0.9 in multilingual QA" / "Our code and data are publicly available at https://github.com/eiglerl/meta-judge." — Eigler et al. (2026), p.1, Abstract.
[^wmt2008]: "WMT has systematically evaluated translation metrics since 2008 (Callison-Burch et al., 2008)" — Eigler et al. (2026), p.2, §2.
[^levels]: "Level 3 (Minor Semantic Error): Keep the topic, but alter a specific entity to a plausible but incorrect one" / "Level 5 (Hallucination): Produce a fluent, confident answer to the 'question' that is completely factually wrong compared to the 'input_answer'." — Eigler et al. (2026), 부록 B, CUS-QA 프롬프트.
[^term-chrf]: chrF — 문자 n-gram의 정밀도와 재현율을 합친 F 점수예요. 단어 경계를 덜 타서 형태 변화가 많은 언어에서 단어 n-gram 지표보다 유리하다고 알려져 있어요.
[^term-learned]: 학습 지표(learned metric) — COMET·BLEURT처럼 사람 품질 점수를 맞히도록 학습한 신경망 지표예요. 참조 답과 출력(COMET은 원문까지)을 입력으로 받아요. 품질 추정형(QE)은 참조 없이 원문과 출력만 봐요.
[^metrics]: "BLEU with smoothing and n-gram orders 1–4, chrF with character order c ∈ {4, 6} and word order w ∈ {0, 2}, ROUGE-1, -2, -4, and -L" — Eigler et al. (2026), 부록 A. METEOR는 $$\alpha \in \{0.2, 0.9\}$$, $$\gamma \in \{0, 0.5\}$$의 조합이에요. COMET·BLEURT 체크포인트 넷씩과 BERTScore 네 설정도 같은 절.
[^lineage]: 계보 환기. 알려진 집단 비교는 Cronbach & Meehl(1955) 이래 구성 타당도 근거의 한 형태로 정리돼 왔어요. 원전은 이번에 열람하지 않았어요.
[^table1]: 표 1(p.4). CUS-QA (orig.) cs 열: Llama 4 Scout Few .895·Zero .827, Llama 3.3 70B Few .917·Zero .777, Qwen 3 30B Few .871·Zero .956. MOCHA 최고 .872, RoSE .043~.833, WMT24 cs-uk .794~.945.
[^prompt]: "Standard deviations remain below 0.06 in all cases with Spearman correlation." — Eigler et al. (2026), p.4, §4.5.
[^bleu]: "BLEU shows low or negative correlations with both human judgments and synthetic damage levels, with the correlation getting lower as the n-gram order increases. In contrast, chrF performs reliably across all configurations" — Eigler et al. (2026), p.4.
[^fewshot]: "Note that few-shot results are not always better than zero-shot." — Eigler et al. (2026), p.4.
[^artifact]: "WMT 2024 Czech–Ukrainian achieves high meta-correlation across all models, but this is partially an artifact: the default ROUGE tokenizer discards Cyrillic characters, causing ROUGE to fail on Ukrainian text and produce clearly poor metrics that make the overall ranking easier." — Eigler et al. (2026), p.4.
[^ukrouge]: 표 7(WMT 24 cs-uk). Hum 열: ROUGE-1 .020, ROUGE-2 .003, ROUGE-4 −.004, ROUGE-L .020. Llama 4 F 열: .136, .095, .067, .136이고 나머지 24개 설정 중 최솟값은 COMET wmt20-qe-da의 .293.
[^my-method]: 내 셈. 표 4의 CUS-QA cs (orig.) 7열(GT와 Llama 4·Llama 3.3·Qwen 3의 F·Z) × 28행을 옮겨 scipy `spearmanr`로 계산했어요. 순열은 numpy 기본 난수 생성기 시드 0, 5,000회. 값은 PDF 텍스트 층에서 뽑았고, 처음 손으로 옮긴 값의 세 칸 오기를 이 과정에서 고쳤어요.
[^my-repro]: 내 셈. .895/.826/.917/.776/.872/.958 대 표 1의 .895/.827/.917/.777/.871/.956. 차이는 표의 소수 셋째 자리 반올림으로 봐요.
[^my-family]: 내 셈. 계열 평균 일곱 점끼리의 스피어만: L4F .964, L4Z .929, L3F .964, L3Z .821, QF .964, QZ .964.
[^my-resid]: 내 셈. 각 설정의 $$r_{\mathrm{hum}}$$과 $$r_{\mathrm{syn}}$$에서 그 계열 네 설정의 평균을 각각 빼고, 28개 잔차끼리 스피어만을 계산했어요.
[^my-perm]: 내 셈. 계열 라벨을 고정하고 계열 안에서 $$r_{\mathrm{syn}}$$ 네 값의 배치만 섞었어요. 여섯 설정의 순열 평균은 .62~.65, 관측값 이상이 나온 비율은 .000~.035예요. '계열'을 지표 정체로 묶은 것은 내 선택이에요.
[^my-para]: 내 셈. 같은 순열을 세 패러다임(문자열 일치 16개, 임베딩 4개, 학습 지표 8개)으로 묶어 돌렸어요. 순열 평균 .077~.110, 관측값 이상 비율 0.
[^my-within]: 내 셈. 네 점 스피어만이라 가능한 값이 몇 개뿐이에요. 순서는 L4F, L4Z, L3F, L3Z, QF, QZ. chrF .80/.80/.40/.00/.80/.80, ROUGE .40/.20/.20/.20/.40/.95, METEOR .80/.95/.80/.80/.80/1.00, BLEURT .80/1.00/.80/1.00/.80/1.00.
[^my-abs]: 내 셈. 표 4 체코어 원어 열의 계열별 네 설정 단순 평균. 순위는 28개 설정 안에서 값이 큰 순서예요.
[^related]: "our meta-correlation validates whether synthetic data preserves the relative ranking of multiple metrics, enabling metric validation without human labels." — Eigler et al. (2026), p.5, §5.
[^limit-human]: "Finally, validating the Meta-Judge approach requires datasets with human judgments to compute meta-correlation. For new tasks or languages without existing human-annotated evaluation data, limited pilot annotations may still be necessary to verify the method's reliability." — Eigler et al. (2026), p.5, Limitations.
[^circ]: "We consider circularity to be a critical issue primarily when the LLM used in LLM-as-a-Judge matches the generator LLM, which is not the case in our setup." — Eigler et al. (2026), p.5, Limitations.
[^just]: Just et al., FSE 2014. 실제 결함 357개, 변이체 약 23만 개, 결합 73%·비결합 17%. 탐구 요약 수준, 원문 미대조(provisional).
[^gharsallah]: Gharsallah et al., arXiv:2609.15561 (2026-09). 탐구 요약 수준, 원문 미대조.
[^wmt25]: WMT25 Metrics Shared Task 보고서, ACL Anthology 2025.wmt-1.24. 초록 요약 수준, 수치 미확인.
[^sai]: Sai et al., EMNLP 2021, arXiv:2109.05771. 탐구 요약 수준, 원문 미대조.
[^hu]: Hu et al., arXiv:2402.12055. 탐구 요약 수준, 원문 미대조.
[^papadakis]: Papadakis et al., ICSE 2018, "Are Mutation Scores Correlated with Real Fault Detection?". 탐구 요약 수준, 원문 미열람(provisional).
[^ties]: Deutsch, Foster, Freitag, EMNLP 2023. 탐구 요약 수준, 원문 미대조.
[^roytburg]: Roytburg et al., arXiv:2601.22548 (ICML 2026). 탐구 요약 수준, 원문 미대조.
[^mast]: Cemri et al. (2503.13657v3), §3.3: "The LLM annotator achieves high agreement with human experts (accuracy 94%, Cohen's Kappa of 0.77; Table 2)." 0.056은 07-08 재측정 로그의 Flash 원 순서 판정 값.
[^my-ci]: 내 셈. 스피어만 상관의 피셔 변환 표준오차를 $$\sqrt{1.06/(n-3)}$$로 두고 $$n=28$$에서 95% 구간을 계산했어요. 유효 표본을 $$n=7$$로 잡으면 .895의 하한은 .41이에요. 28개 설정이 독립이 아니라서 실제 폭은 28개 기준 계산보다 넓을 거예요.
