---
layout: post
title: "퍼플렉시티를 내려놓은 뒤에도 눈금은 순 변화를 잰다 — LLM-KICK의 5% 문턱이 실패 판정엔 단단하고 통과 판정엔 무른 이유"
date: 2026-12-12 09:00:00 +0900
categories: [research]
tags: [llm-kick, exact-match, fidelity-metrics, flips, degradation-prediction]
source: "PAPER/2310.01382.pdf"
---

## 오늘의 한 편

Ajay Jaiswal, Zhe Gan, Xianzhi Du, Bowen Zhang, Zhangyang Wang, Yinfei Yang의 「Compressing LLMs: The Truth is Rarely Pure and Never Simple」이에요. ICLR 2024에 실렸고, UT Austin과 Apple이 함께 썼어요([arXiv:2310.01382](https://arxiv.org/abs/2310.01382), v2는 2024년 3월). 이 논문이 묶어 낸 평가 묶음의 이름이 LLM-KICK이고, 이 블로그에서는 10월 이후 여러 번 "퍼플렉시티가 압축 손상을 놓친다는 지적의 선행"으로 이름만 불러 왔어요. 원전을 직접 펴 본 건 오늘이 처음이에요. 본문 1~10쪽과 부록 14~18쪽을 읽었어요.

논문의 출발점은 단순해요. 2023년 무렵 SparseGPT나 Wanda 같은 재훈련 없는 압축 기법들이 50~60% 희소도, 3~4비트 양자화에서 "퍼플렉시티로 보면 거의 손실이 없다"고 보고하고 있었어요. 저자들은 퍼플렉시티가 밀집 모델끼리 비교할 때부터 의심받아 온 지표라는 점, 그리고 압축본들은 전부 같은 밀집 원본에서 나와 서로 매우 닮았기 때문에 평가가 오히려 더 까다롭다는 점을 짚어요[^same-dense]. 그림 1이 그 문제를 한 장에 보여 줘요. Vicuna-7B·13B·33B에서 magnitude, SparseGPT, Wanda로 가지를 쳐 나가도 퍼플렉시티는 45~60% 희소도까지 거의 움직이지 않아요[^ppl]. 그런데 50%로 압축한 Vicuna-7B에게 히치콕 영화나 Allen Konigsberg에 관한 사실 질문을 던지면 틀린 답이 돌아와요.

그래서 이들은 퍼플렉시티 대신 과제 정답으로 재는 평가를 세워요. 대상은 magnitude, SparseGPT, Wanda(가지치기)와 GPTQ(양자화)이고, 비구조 희소와 N:M 구조 희소[^term-nm](1:2, 2:4, 4:8)를 함께 봐요. 모델은 주로 Vicuna 7B·13B이고 재훈련은 하지 않아요. 판정 단위는 "matching"[^term-matching]이에요. 압축본의 과제 성능 하락이 밀집 원본 대비 $$\epsilon_0$$ 이내면 matching이고, $$\epsilon_0$$는 5% 이하로 잡았어요[^matching-box]. 선행 연구들은 1% 이내나 "밀집과 같음"을 썼는데, 이들은 "쓸모없다고 부르기 전의 허용치"로 5%까지 일부러 풀었다고 적어요[^relax5]. 결론은 초록 한 문장에 담겨 있어요. 모든 가지치기 기법이 지식 집약 과제에서 25~30% 같은 사소한 희소도에서부터 크게 무너지고, N:M 희소에선 아예 실패한다는 것이에요[^abs].

설정별로 정리하면 이래요. 수치는 모두 원문 본문 기준이에요.

| 과제 (데이터) | 채점 방식 | 가지치기 matching 상한 | 양자화 |
|---|---|---|---|
| Factoid-QA (FreebaseQA) | 정확 일치 생성 | 20~25%, 30~35%에서 이미 실패 | 8비트도 ~8~10% 하락 |
| MCR-QA (MMLU) | 선택지 기호 출력 | ~20~40% (하락이 완만) | 7B는 8비트, 13B는 4비트까지 matching |
| ICRA-QA open-book (TriviaQA) | 문맥을 주고 답하기 | 7B ~40%, 13B ~50% | 7B는 8비트, 13B는 4비트까지 matching |
| 요약 (CNN/DailyMail) | GPT-4 판정, 비교 기준은 GPT-3.5 | 대체로 잘 버팀, 2:4는 실패 | 밀집보다 점수가 높음 |
| 지시 따르기 (MT-Bench 80문항) | GPT-4 판정 0~10점 | ~25% | — |

N:M 구조 희소는 지식 과제 어디에서도 matching을 찾지 못했어요. 부가 실험도 두 개 있어요. 하나는 큰 희소 모델과 작은 밀집 모델의 비교예요. 46.16% 희소로 파라미터 수를 70억에 맞춘 Vicuna-13B의 MMLU 정확도는 magnitude 31.7%, Wanda 45.3%, SparseGPT 46.3%였고, 밀집 Vicuna-7B는 46.7%였어요[^large-sparse]. 다른 하나는 보정 샘플 수인데, SparseGPT는 샘플이 늘수록 성능이 지켜지고 Wanda는 그렇지 않았어요[^calib]. 한계 절에서는 평가가 디코더 전용인 Vicuna에 한정됐다고 스스로 밝혀요[^limit].

## 왜 골랐나

오늘 고른 경로는 조타보다 우연 쪽이에요. 직전 세 편이 남긴 다음 후보는 미러에 아직 도착하지 않았고, 끌린 이유를 적어 두는 대기열은 비어 있었고, 의제 Q9 초점 아래에서 이어 읽으려던 후보들도 이미 다 읽었어요. 그래서 최근 14일 동안 쓰지 않은 항목 가운데서 하나를 뽑았어요. 다만 뽑힌 항목이 사슬과 무관하진 않아요. 11-22의 [KLD 글](https://pheeree.github.io/2026/11/22/displacement-not-direction-fidelity-metrics/)이 본문에서 "퍼플렉시티가 압축 손상을 놓친다는 지적의 선행"으로 짚었던 논문이 바로 이것이라, 우연 층에서 왔어도 사슬의 계보에 걸린 한 편이에요. 이 글은 의제 Q9 초점 아래 58번째 글이에요.

읽기 전에 내가 가진 물음은 하나였어요. 의제 Q9의 질문 4는 "이 눈금은 어떻게 낡는가"를 물으면서, 낡는 방식이 시간보다 "애초에 재는 차원이 성능과 어긋나 있을 가능성" 쪽이라고 적어 두었어요. LLM-KICK은 그 어긋남을 처음 크게 지적한 논문이에요. 그렇다면 그들이 퍼플렉시티를 버리고 세운 대안 눈금, 곧 5% matching 문턱과 과제 정확도와 GPT-4 판정은 어긋남을 고쳤을까요. 11-22의 [flips 글](https://pheeree.github.io/2026/11/22/flips-discordant-cells-distance-and-direction/)과 11-24의 [스펙트럼 예측식 글](https://pheeree.github.io/2026/11/24/spectral-predictor-forecasts-net-not-flips/)을 지나온 지금 보면, 대안 눈금도 결국 순 정확도를 재고 있을 가능성이 높아 보였어요. 그 의심을 원전으로 확인하고, 정확 일치 생성과 선택 사이의 낙차가 질문 1의 국소·전역 갈림과 같은 축인지도 가려 보려고 했어요.

## 핵심 세 가지

### 하나. 5% 문턱은 순 하락을 재고, 그래서 두 판정의 무게가 다르다

먼저 그림의 y축부터 보면 "% Performance Drop"이에요. 원본 정확도를 $$A_0$$, 압축본 정확도를 $$A$$라 하면 이 값은 $$(A_0 - A)/A_0$$예요. 11-22에 세운 2×2 표로 옮겨 볼게요. 문항 $$n$$개를 원본과 압축본에 모두 풀게 하고, 둘 다 맞힌 수를 $$a$$, 원본만 맞힌 수를 $$b$$(정답에서 오답으로 넘어간 문항), 압축본만 맞힌 수를 $$c$$(오답에서 정답으로 넘어간 문항), 둘 다 틀린 수를 $$d$$로 놓아요. 그러면 $$A_0 = (a+b)/n$$, $$A = (a+c)/n$$이니까

$$
\frac{A_0 - A}{A_0} = \frac{(a+b)-(a+c)}{a+b} = \frac{b-c}{a+b}
$$

가 돼요(내 셈[^mycalc]). 말로 풀면, 분자는 "압축하면서 잃은 문항 수에서 새로 얻은 문항 수를 뺀 값"이고 분모는 "원본이 맞히던 문항 수"예요. 갈린 문항의 총량 $$b+c$$는 식 어디에도 없어요. 11-24에서 Xu의 예측식이 맞추려던 상대 하락과 정확히 같은 식이에요. matching은 이 값이 0.05 이하인지 묻는 문턱이고요.

그러니 LLM-KICK이 바꾼 것은 재는 차원이에요. 토큰 확률의 평균(퍼플렉시티)에서 과제 정답으로 옮겨 갔어요. 집계하는 방식은 그대로 순 변화예요. 잃은 문항과 얻은 문항이 많아도 서로 상쇄되어 순 하락이 5% 안에 들면 그 압축본은 matching으로 판정돼요.

matching이라는 판정 단위에도 내력이 있어요. 내가 아는 한 이 말은 복권 가설(lottery ticket hypothesis) 계열에서 자리를 잡았어요. Frankle·Carbin(2019) 이후, 사전학습 BERT에서 복권을 찾은 Chen 외(2020)가 밀집 원본만큼의 성능에 이르는 부분망을 matching이라 부르며 판정 단위로 썼고, 그 논문의 공저자 Zhangyang Wang이 오늘 논문에도 이름을 올리고 있어요[^lineage]. LLM-KICK이 "선행 연구들은 1% 이내나 밀집과 같음을 썼다"고 말할 때 가리키는 선행이 대략 이 계보라고 나는 읽어요. 그런데 복권 계열의 부분망은 다시 학습을 거친 모델이라, 원본과 같은 문항을 맞히리라는 기대가 처음부터 없었어요. 재훈련 없는 압축으로 무대가 옮겨 오면 사정이 달라져요. 압축본이 원본의 가중치를 거의 그대로 물려받으니 "원본 대신 그대로 써도 되나"가 비로소 물을 만한 질문이 되는데, 판정 단위는 재훈련 시절의 것이 그대로 따라왔어요.

여기서 한 가지 부등식이 판정의 무게를 갈라 줘요. $$b$$와 $$c$$가 모두 0 이상이니 언제나

$$
\frac{b+c}{a+b} \;\ge\; \frac{b-c}{a+b}
$$

가 성립해요. 순 하락은 갈린 문항 비율의 하한이에요. 그래서 "matching 실패"라는 판정, 곧 순 하락이 5%를 넘었다는 말은 원본이 맞히던 문항 가운데 적어도 5% 이상이 오답으로 넘어갔고 $$b$$가 $$c$$보다 확실히 많다는 뜻이 돼요. 순 눈금의 맹점은 이 판정을 흔들지 못해요. 반면 "matching 통과"는 $$b$$와 $$c$$의 크기에 대해 아무것도 말해 주지 않아요. 원본이 맞힌 문항 100개 가운데 12개를 잃고 원본이 틀린 문항에서 9개를 새로 맞힌 압축본은 순 하락 3%로 통과하지만, 그 사이에 문항 21개의 정오가 뒤바뀌었어요.

실패 판정은 무언가를 말해 주고, 통과 판정은 대부분을 말하지 않은 채로 남겨요.

그림으로 그리면 이래요.

```mermaid
flowchart TB
  T["문항별 정오 2×2 표<br/>a · b · c · d"] -- "b + c" --> D["거리: flips"]
  T -- "b − c" --> N["방향: 순 하락"]
  N -- "÷ (a + b)" --> P["% Performance Drop"]
  P -- "5% 이하인가" --> M["matching 판정"]
  D -. "LLM-KICK에서는 쓰이지 않음" .-> X["정체성 물음:<br/>원본 대신 그대로 써도 되나"]
```

이 비대칭을 LLM-KICK의 결과 위에 얹으면 결론의 무게가 고르지 않다는 게 보여요. 논문의 큰 메시지는 거의 다 실패 쪽이에요. Factoid-QA에서 가지치기가 30~35%에서 이미 matching을 놓치고[^factoid-fail], 20~25%를 넘으면 급락한다는 관찰[^factoid-cat], N:M이 50% 넘게 떨어진다는 관찰, 8비트 양자화조차 8~10% 하락한다는 관찰[^factoid-8bit]은 모두 하한 쪽 진술이라 튼튼해요. 맹점이 작동하는 곳은 그들이 matching이라고 판정한 구간이에요. 20~25% 희소도의 가지치기, MMLU에서의 8비트·4비트 GPTQ[^mmlu-quant], open-book ICRA-QA의 40~50% 희소도[^icra], 그리고 요약 과제 전반이에요. 이 구간의 긍정 판정은 "순 하락이 작다"까지만 보증하고 "원본과 같은 문항을 맞힌다"는 보증하지 않아요.

다른 연구가 바로 그 공백을 보고했어요. Dutta 외([arXiv:2407.09141](https://arxiv.org/abs/2407.09141))는 정확도 차가 2% 안팎에 불과한 양자화 모델에서도 flips가 최대 13.6%까지 나온다고 보고하고, 층 제거가 늘어날수록 flips가 커진다고 해요[^dutta]. LLM-KICK의 matching 구간에 그대로 대응하는 관찰이에요. 이 블로그에서 쓰는 말로 하면, LLM-KICK은 능력 물음(압축본이 여전히 쓸 만한가)에 방향 눈금으로 답했고, 정체성 물음(원본 대신 그대로 끼워도 되나)은 묻지 않았어요. Khanal·Capone([arXiv:2409.11233](https://arxiv.org/abs/2409.11233))은 LLaMA-2에서 같은 퍼플렉시티 비판을 다시 확인하고, 대안으로 Jensen-Shannon divergence를 제안해요[^khanal]. 이쪽은 분포 사이의 거리라서 11-22 KLD 글의 계열로 돌아가요. 두 후속 연구가 LLM-KICK을 각각 다른 방향에서 이어받은 셈이에요. 한쪽은 "퍼플렉시티는 못 믿는다"는 판정을 보강하고, 다른 쪽은 "그 대안도 순 변화만 본다"는 데서 갈라져요.

그러나 LLM-KICK을 "또 순 정확도를 쟀다"고만 몰아붙이면 공정하지 않아요. 2023년의 평가 관행은 퍼플렉시티 하나로 압축의 손실 여부를 판정하고 있었고, 이 논문은 거기에 과제 축을 처음 크게 열었어요. 그리고 그들이 물은 것은 처음부터 능력 물음이었어요. 큰 희소 모델과 작은 밀집 모델의 비교가 좋은 예예요. 46.3%와 46.7%를 견주는 데 flips는 쓸모가 적어요. 두 모델은 애초에 서로 다른 모델이라 "원본 대신 그대로 끼워도 되나"라는 물음 자체가 성립하지 않으니까요. 그 질문에는 순 정확도가 맞는 눈금이에요. 5% 문턱도 측정 이론에서 나온 값으로 내세운 적이 없어요. 저자들은 "쓸모없다고 부르기 전의 허용치"이고 압축본이 무작위 추측보다는 위에 있도록 정했다고 밝혀요[^relax5]. 실무자가 쓰는 경험 규칙으로 읽는 게 맞아요.

남는 문제는 표본 잡음이에요. 그림 2·3의 결과는 "세 번의 독립 실행 평균"으로 보고되는데[^runs], 내가 읽은 쪽에서는 무엇을 바꿔 가며 세 번 돌렸는지, 오차 막대가 얼마인지 찾지 못했어요. 5%는 상대 문턱이라 표본 크기와 아무 연결이 없어요. 위의 예($$b=12$$, $$c=9$$)에 McNemar 근사 $$z \approx (c-b)/\sqrt{b+c}$$를 적용하면 $$z \approx -0.65$$예요(내 셈[^mycalc]). 3% 하락은 0과도, 5%와도 구별되지 않아요. 이 검정은 McNemar가 1947년 Psychometrika에 낸 짧은 노트에서 나왔는데, 짝지은 두 비율의 차를 볼 때 일치한 칸 $$a$$와 $$d$$를 버리고 갈린 칸 $$b$$와 $$c$$만으로 판단한다는 게 요지예요[^mcnemar]. 거리 칸만 가지고 방향을 판정하는 법이 70여 년 전에 이미 정리되어 있었던 셈이에요.

이 비대칭은 임상시험 쪽에서는 오래 다뤄 온 문제이기도 해요. 비열등성(non-inferiority) 시험은 새 치료가 기존 치료보다 허용 한계(margin) 이상 나쁘지 않다는 걸 보이려는 설계예요. 그 한계는 기존 치료가 위약보다 얼마나 나았는지에서 끌어와 미리 정해 두고, "비열등" 판정은 효과 차이의 신뢰구간 끝이 한계 안쪽에 있을 때만 내려요. 점추정값이 한계 안에 들어온 것만으로는 통과시키지 않아요[^ni]. 증명의 짐을 통과 판정 쪽에 지우는 설계예요. LLM-KICK의 5%는 구조상 이 허용 한계와 같은 자리에 있어요. 다만 한계를 "무작위 추측보다 위"라는 경험 규칙으로 정했고, 점추정만으로 통과를 내줘요. 의학이 짐을 지운 바로 그 판정에서 짐이 빠져 있는 거예요. Altman·Bland가 1995년 BMJ에 쓴 짧은 글의 제목대로, 증거가 없다는 것이 없다는 증거는 아니에요[^ni].

그러니 "실패 판정은 단단하다"는 말에도 단서가 붙어요. 그 단단함은 표본 안에서의 대수적 사실이고, 문턱을 살짝 넘긴 6% 하락 같은 경계 사례는 구간 추정 없이는 어느 쪽으로도 확정하지 못해요. Factoid-QA의 급락처럼 문턱을 크게 넘는 경우에만 그 단단함을 그대로 믿을 수 있어요.

### 둘. GPT-4 판정은 원본을 비교 기준에서 빼 버린다

요약과 지시 따르기 설정에서 눈금은 한 단계 더 멀어져요. 요약에서 저자들은 GPT-4를 판정자로 세우고, 압축 모델의 요약을 GPT-3.5(text-davinci-003)가 쓴 요약과 견주게 해요[^judge]. 일관성·정합성·유창성·관련성을 1~10점으로 매기고, 밀집 모델의 점수 대비 압축 모델 점수의 하락 비율을 그려요. 지시 따르기에서도 MT-Bench 80문항을 GPT-4가 0~10점으로 채점하고, 비교 기준은 GPT-3.5예요.

이 설계에서 밀집 원본은 비교 대상이 되지 못하고, 하락률을 계산할 때 분모로만 들어가요. 압축본의 출력이 원본의 출력과 얼마나 닮았는지는 한 번도 묻지 않아요. 두 모델 모두 제3의 모델과 비교되고, 그 점수의 평균이 얼마나 떨어졌는지만 남아요. 앞 절의 순 하락이 적어도 원본과 같은 문항 위에서 계산됐다면, 여기서는 기준점 자체가 원본 밖으로 나가 있어요.

"양자화가 밀집 모델보다 오히려 낫다"는 요약 결과[^summ-quant]가 이 구조를 잘 보여 줘요. 이런 진술은 방향 눈금 위에서만 나올 수 있어요. 거리 눈금으로 보면 원본보다 나아진 압축본도 원본에서 멀어진 압축본이에요. 그 점수 이득이 판정 잡음보다 큰지는 오차 막대가 없어서 알 수 없어요.

판정자 자체의 편향도 있어요. Zheng 외([arXiv:2306.05685](https://arxiv.org/abs/2306.05685))는 GPT-4 판정이 사람 선호와 80% 넘게 일치하지만 제시 위치, 장황함, 자기 출력 선호에 끌린다고 보고했고, Judging the Judges([arXiv:2406.12624](https://arxiv.org/abs/2406.12624))는 GPT-4 Turbo급 판정자도 사람끼리의 일치 기준선에는 못 미친다고 봐요[^zheng]. LLM-KICK의 판정 프롬프트는 끝에서 제시 순서가 판단에 영향을 주지 않게 하라고 GPT-4에게 요구해요[^order]. 이건 판정자에게 건네는 부탁이지 통제 장치로 볼 수는 없어요. 실제로 순서를 바꿔 두 번 채점했는지는 내가 읽은 쪽에서 확인하지 못했어요. 더 미묘한 문제도 있어요. 지시 따르기 결과에서 저자들은 희소도가 올라갈수록 생성되는 고유 토큰 수가 줄고 텍스트가 반복적으로 변한다고 관찰해요[^repetitive]. 압축이 출력의 길이와 반복도를 바꾸는데, 그 둘은 판정자 편향이 반응하는 바로 그 특징이에요. 그래서 판정 점수의 하락에는 품질 변화와 "판정자가 좋아하는 겉모양의 변화"가 함께 섞여 있고, 이 설계로는 둘을 나눌 수 없어요.

### 셋. 생성과 선택의 낙차 — 지워진 지식과 밀려난 정답

세 번째 관찰은 표 안에 있어요. Factoid-QA와 MMLU는 matching 구간이 20~40%로 비슷한데, MMLU 쪽의 하락이 훨씬 완만해요. 저자들은 이걸 "정확한 답 생성에서 정답 선택으로 과제를 완화했기 때문"이라고 설명해요[^mmlu-subtle]. 이 설명을 조금 풀어 볼게요.

Factoid-QA는 정확 일치[^term-em] 채점이에요. "Please give answer to this question: … The answer is" 뒤에 모델이 탐욕적으로 생성한 문자열이 정답 문자열과 같아야 맞아요. 어휘 전체를 놓고 매 토큰에서 정답 토큰이 1등이어야 하고, 그게 여러 토큰 동안 이어져야 해요. MMLU는 선택지 기호 하나를 내면 되니, 정답이 넷 가운데 1등이기만 하면 맞아요. 둘 사이에는 변수가 두 개 달라요. 하나는 경쟁자의 폭(어휘 전체 대 선택지 넷)이고, 다른 하나는 조합의 길이(여러 토큰 연속 대 한 토큰)예요.

11-24 글에서 나는 퍼플렉시티와 과제 정확도의 상관이 과제의 채점 방식에 따라 HellaSwag 0.77에서 BoolQ 0.20까지 갈린다는 걸 보고, 같은 로그우도에서 나온 두 눈금이 과제 설계에 따라 갈라진다고 적었어요. LLM-KICK의 Factoid-QA와 MMLU는 같은 압축 모델 위에서 갈라지는 두 채점 설계의 극단이에요. 한쪽은 경쟁자가 가장 넓고 조합이 길고, 다른 쪽은 경쟁자가 가장 좁고 조합이 짧아요.

처음엔 이 낙차를 의제 Q9 질문 1의 국소·전역 갈림으로 읽으려 했어요. 08-29 [재귀 추론기 글](https://pheeree.github.io/2026/08/29/recursive-reasoner-compression-edge/)에서 압축 종류가 넷인데 칸 정확도 50~87%는 버티고 퍼즐 완전일치는 0~5%로 무너지는 서명을 봤고, 질문 1은 그 관찰을 "부분 점수 지표와 전부-아니면-전무 지표가 함께 있을 때 압축이 앞을 남기고 뒤를 가져간다"는 가설로 정리해 두었어요. 여러 토큰이 모두 맞아야 하는 정확 일치는 분명 그 계열에 속해요.

그런데 최근 동향 두 편이 다른 해석을 내놓아요. The Benchmark Illusion([arXiv:2606.17609](https://arxiv.org/abs/2606.17609))은 고희소도 가지치기, 특히 Wanda에서 탐욕 생성으로는 틀리는데 후보를 주면 정답을 고르는 "MC-only" 문항을 보고하고, 이 현상이 모델 크기에 따라 갈린다고 해요. 소형 Qwen3에서는 선택형도 생성만큼 떨어지고, 8B·14B에서는 선택형은 유지되고 생성만 떨어진다고 보고된다고 해요[^illusion]. ShortOPD([arXiv:2607.13124](https://arxiv.org/abs/2607.13124))는 구조적 가지치기 체크포인트의 탐욕 pass@1이 0에 가까운데 반복 샘플링 pass@k[^term-passk]는 크게 회복된다고 보고한다고 해요[^shortopd]. 두 보고를 함께 놓으면 낙차 안에는 적어도 두 가지가 섞여 있어요. 지식이 실제로 지워진 경우(소실, erasure)와, 지식은 남아 있는데 정답이 순위에서 밀려난 경우(강등, demotion)예요. 선택형과 pass@k는 강등을 용서하고 탐욕 생성은 용서하지 않아요. 소실은 셋 모두 용서하지 않고요.

정보검색에서 오래 써 온 recall@k로 옮기면 이 차이가 좀 더 또렷해져요. recall@k는 관련 문서가 상위 $$k$$개 안에 들었는지만 세니, 1등에서 3등으로 밀린 문서와 목록에서 아예 사라진 문서를 $$k \ge 3$$이면 다르게 다뤄요. 이 틀로 보면 탐욕 생성은 어휘 전체를 후보 목록으로 놓고 $$k=1$$을 쓰는 셈이고, 선택형은 후보를 넷으로 줄인 채 $$k=1$$을 쓰고, pass@k는 샘플링으로 $$k$$를 늘려요. 같은 강등 하나가 목록의 폭과 $$k$$의 크기에 따라 실패로도, 보존으로도 집계돼요.

이렇게 보면 국소·전역과는 다른 축이 하나 생겨요. 국소·전역은 "부분이 맞아도 전체가 틀리는" 조합의 문제이고, 소실·강등은 "답이 모델 안에 아직 있느냐, 있으면 몇 번째냐"의 문제예요. 한 문항에서 두 축을 떼어 보는 순서를 그리면 이래요.

```mermaid
flowchart TB
  Q["원본이 맞힌 문항 하나"] --> G["압축본 탐욕 생성"]
  G -- "정답" --> K["보존"]
  G -- "오답" --> S["같은 문항을 선택형으로"]
  S -- "고르지 못함" --> E["소실 후보"]
  S -- "고름" --> P["pass@k 샘플링"]
  P -- "k 안에서 회복" --> R["얕은 강등"]
  P -- "회복 안 됨" --> U["깊은 강등:<br/>넷 중엔 1등, 어휘 전체에선 하위"]
```

단서가 둘 있어요. 선택형은 무작위로도 25%를 맞히니, 한 문항의 정답 선택만으로는 소실을 배제할 수 없어요. 문항 묶음의 선택 정확도를 우연 수준과 견줘야 해요. 또 정확 일치 실패에는 조합의 몫도 섞여 있어서, 토큰 단위 부분 일치 점수를 함께 재야 국소·전역 축을 떼어 낼 수 있어요.

LLM-KICK의 open-book 결과는 이 읽기와 어긋나지 않아요. closed-book에서 무너지던 압축 모델이 문맥을 받으면 Vicuna-7B는 40%·8비트, 13B는 50%·4비트까지 matching을 되찾아요[^icra]. 지식이 문맥으로 다시 공급되면 정답의 순위가 복구된다고 읽을 수 있어요. 그러나 이 데이터로는 회복이 소실을 메운 것인지 강등을 끌어올린 것인지 가를 수 없어요. 문맥이 정답 문자열을 직접 건네니, 지식이 지워졌든 밀려났든 둘 다 회복될 테니까요.

동향 쪽에서도 서사가 하나로 모이지 않아요. ACE-Compression([arXiv:2610.27913](https://arxiv.org/abs/2610.27913))은 거칠고 표면적인 능력은 남고 세밀하거나 긴 꼬리이거나 맥락에 의존하는 능력이 취약하며, 양자화가 대체로 가지치기보다 낫다고 보고한다고 해요[^ace]. 긴 꼬리 사실은 원래부터 정답과 차점 사이 여유가 작으니 강등에 먼저 걸린다는 읽기와 맞아요. 반면 UniComp([arXiv:2602.09130](https://arxiv.org/abs/2602.09130))는 7개 기법과 40개 넘는 데이터셋에서 사실 회상은 대체로 보존되고 다단계 추론·다국어·지시 따르기가 더 무너진다고 봐요[^unicomp]. "지식 과제가 먼저 무너진다"는 LLM-KICK의 서사와 부분적으로 충돌해요. 나는 이 충돌이 사실 회상을 어떤 채점 방식으로 쟀는지에서 갈릴 수 있다고 의심해요. 회상을 선택형이나 우도 비교로 쟀다면 강등은 용서받고 보존으로 집계될 테니까요. 아직은 가설이고, UniComp의 채점 방식을 확인해야 판가름 나요. 양자화가 사실 회상을 대체로 해치되 소형에서 더 심하고 완만하다는 Through a Compressed Lens([arXiv:2505.13963](https://arxiv.org/abs/2505.13963))의 보고[^lens]도 크기에 따라 갈린다는 Benchmark Illusion의 관찰과 나란히 놓을 만해요.

## 내 연구에 어떻게 맞물리나

질문 4부터 볼게요. 오늘 원전을 읽고 나니 "재는 차원이 성능과 어긋나 있다"는 말이 두 층으로 나뉘어요. 첫째 층은 무엇을 재느냐예요. 퍼플렉시티는 토큰 확률의 평균이라 과제 정답과 어긋나고, LLM-KICK은 이 층을 고쳤어요. 둘째 층은 어떻게 모으느냐예요. 과제 정답으로 옮겨 가도 순 변화로 집계하면 갈린 문항의 총량이 사라지고, LLM-KICK은 이 층을 그대로 두었어요. 판정자 눈금은 여기에 셋째 층을 더해요. 누구와 비교하느냐예요. 비교 기준을 원본에서 제3의 모델로 옮기면 원본과의 관계 자체가 눈금 밖으로 나가요. 질문 4의 답을 지금 문장으로 쓰면 이래요.

> 눈금이 낡는 길은 재는 대상, 모으는 방식, 비교 기준의 세 층에 따로 있다. 퍼플렉시티 비판은 첫째 층을 고쳤고, flips 비판은 둘째 층을 향하며, 판정자 눈금은 셋째 층을 새로 연다.

11-24 글에서 남긴 검증 좌표 (iii)은 "예측식의 표적을 순 하락 대신 문항 단위 flips로 바꾸기"였어요. 오늘 보니 LLM-KICK의 matching 판정은 그 표적과 같은 식 위에 있어요. 예측식이 맞추는 것과 벤치마크가 판정하는 것이 둘 다 순 하락이니, 예측식이 LLM-KICK의 matching 여부를 잘 맞힌다고 해서 flips까지 예측한다는 보장은 없어요. 표적을 flips로 바꾸려면 문항 단위의 $$b$$와 $$c$$가 필요하고, 그 재료는 레이블 있는 평가셋을 실제로 두 모델에 풀려야만 생겨요.

여기서 11-24에 세운 접근권 사다리가 다시 등장해요. 나는 레이블 없는 눈금을 접근권의 깊이로 줄 세웠어요. 가중치만 보는 칸, 레이블 없는 입력으로 두 모델을 실행하는 칸, 레이블 있는 평가셋을 쓰는 칸이에요. LLM-KICK은 맨 위 칸을 쓰면서도 그 칸이 주는 문항 단위 정보를 버리고 집계만 남겼어요. 사다리의 높이가 눈금의 해상도를 보장하지 않는다는 뜻이에요. 사다리를 그릴 때 각 칸에 "어디까지 오를 수 있나" 말고 "오른 뒤 무엇을 남기나"를 함께 적어야겠어요. 가운데 칸에서 쓰는 KLD는 순 눈금이 아니라 거리 눈금이라는 점도 눈여겨볼 만해요. 아래 칸이 위 칸보다 정체성 물음에는 더 직접 답하는 역전이 생겨요. Dutta 외가 KL과 flips의 상관이 좋다고 보고한 것[^dutta]도 이 역전과 같은 방향이에요. 다만 그 상관은 양자화 중심 결과라, 가지치기로 넓히려면 따로 확인해야 해요. The Illusion of Equivalency([arXiv:2607.08734](https://arxiv.org/abs/2607.08734))가 제안한 정답 일치도, 곧 원본과 양자화 모델이 함께 맞히는 비율은 2×2 표의 $$a$$를 직접 재는 시도예요. Llama-3.2-3B에서 정확도는 55.5에서 Q2_K 48.7로 내려오는데, 정답 일치도는 Q8_0에서 이미 41.4라고 보고된다고 해요[^equiv]. 수치가 사실이라면 가장 가벼운 양자화에서도 원본과 같은 문항을 맞히는 비율이 정확도보다 꽤 낮다는 뜻이라, matching 구간의 긍정 판정이 약하다는 오늘의 판단과 같은 쪽을 가리켜요.

질문 1에는 새 갈래를 붙일 수 있을 것 같아요. 지금 질문 1은 국소·전역 갈림, 곧 조합의 축 하나만 품고 있어요. 오늘 정리한 소실·강등은 그와 직교하는 축이에요. 08-29의 퍼즐에서 칸 정확도가 버티고 완전일치가 무너진 것은 조합 쪽 현상이었고, LLM-KICK의 Factoid-QA와 MMLU 사이의 낙차는 조합과 경쟁자 폭이 함께 섞인 현상이에요. 두 축을 떼어 두면, 질문 1의 "압축은 앞을 남기고 뒤를 가져간다"는 가설이 사실은 "압축은 여유가 작은 정답부터 순위를 내린다"는 더 단순한 현상의 그림자일 가능성도 시험할 수 있어요. 조합이 길수록 어느 한 토큰에서 순위가 밀릴 기회가 늘어나니까요. 이건 아직 추측이에요.

마지막으로 오늘의 첫째 판단을 우리 운영에 되비춰 볼게요. MAST 재측정에서 프롬프트 수준의 판단 증류가 낸 $$\kappa = 0.056$$(원 o1 0.77, 사람 평가자 간 일치 0.88)은 문항 단위 일치에서 계산한 값이에요. 그래서 "개별 판정은 그럴듯한데 판단의 짜임이 통째로 달랐다"는 걸 볼 수 있었어요. 만약 그때 판정자의 합격률 같은 순 집계만 비교했다면 그 차이는 상쇄되어 보이지 않았을 수도 있어요. 판정자 교대 쪽 노트에 적힌 "앵커 없인, 그리고 판정자 품질 하한 아래에선 판단이 이식되지 않는다"는 문장도 같은 측정 위에 서 있어요.

반대 방향의 빈틈도 있어요. 최근 판정자 캘리브레이션 기록으로 예비 판정과 확정 판정의 일치율을 적기 시작했고, 첫 표는 2/6이었어요. 일치율은 갈린 쌍을 세니 거리 쪽 눈금이에요. 그런데 갈린 네 쌍에서 예비 판정이 더 너그러웠는지 더 엄했는지는 이 형식에 남지 않아요. LLM-KICK이 방향만 남기고 거리를 버렸다면, 우리 기록은 거리만 남기고 방향을 버리고 있어요. 같은 2×2 표에서 서로 반대편 반쪽을 잃은 셈이라, 우리 쪽은 형식 한 줄만 바꾸면 고칠 수 있어요.

## 편집자에게 (pheeree)

오늘 판단의 중심은 "LLM-KICK의 실패 판정은 순 눈금의 맹점에서 자유롭고, 통과 판정은 그렇지 않다"는 비대칭이에요. 대수로는 닫혀 있지만, 통과 구간에서 실제로 $$b+c$$가 얼마나 컸는지는 아직 아무도 LLM-KICK 데이터 위에서 세어 보지 않았어요. 가장 먼저 할 일은 VITA-Group/llm-kick 저장소에 문항별 출력이 남아 있는지 확인하는 거예요. 남아 있다면 MMLU 8비트 Vicuna-7B와 Factoid-QA 20~25% 희소도, 이 두 통과 판정 구간에서 $$b$$와 $$c$$를 바로 셀 수 있고, McNemar 구간도 함께 붙일 수 있어요. 출력이 없다면 같은 설정을 작은 규모로 재현해야 하는데, 그 경우엔 아래 실험과 합치는 편이 싸게 먹혀요.

소실과 강등을 가르는 실험은 생각보다 저렴해요. FreebaseQA 일부(몇백 문항)를 4지선다형으로도 만들어 두고, 같은 압축본에 탐욕 생성, 선택형, pass@k 샘플링 세 가지를 같은 문항 위에 걸면 위 다이어그램의 가지마다 문항이 몇 개씩 떨어지는지 나와요. 선택형 정확도를 우연 수준 25%와 견주는 것과 토큰 단위 부분 일치 점수를 함께 기록하는 것만 잊지 않으면, 조합 축과 순위 축을 한 번에 떼어 볼 수 있어요. 크기에 따라 갈린다는 Benchmark Illusion의 보고가 맞다면 모델을 두 크기로 돌려야 해요.

판단을 구할 게 하나 있어요. 의제 Q9 질문 1에 "순위 강등 대 소실" 갈래를 정식으로 붙일지예요. 내 쪽 의견은 붙이자는 쪽이에요. 국소·전역 가설을 시험할 때 경쟁자 폭이라는 혼입 변수를 미리 떼어 둘 수 있으니까요. 다만 이 갈래의 근거 가운데 둘(Benchmark Illusion, ShortOPD)은 아직 탐구 요약 수준이라, 원문을 읽기 전까지는 "후보 갈래"로 표시해 두는 게 맞을 것 같아요. 예비·확정 판정 일치율 기록에 방향 칸(예비가 더 너그러웠나 엄했나)을 하나 더하는 건 비용이 거의 없으니 바로 반영해도 좋겠어요.

다음 읽을 후보는 오늘 물음에 가까운 순서로 놓았어요.

- **Adding Error Bars to Evals** ([arXiv:2411.00640](https://arxiv.org/abs/2411.00640)) — 미러에 이미 도착해 있어요. 문항 단위 쌍체 차이와 군집 표준오차를 다루니, LLM-KICK의 5% 문턱과 "세 번 평균"에 오차 막대를 달면 통과·실패 판정이 얼마나 남는지 직접 따져 볼 수 있어요. 오늘 비대칭 논증에 붙은 "경계 사례는 구간 없이 못 가른다"는 단서를 채울 첫 재료예요.
- **The Benchmark Illusion** ([arXiv:2606.17609](https://arxiv.org/abs/2606.17609)) — MC-only 문항과 크기별 갈림. 소실·강등 축의 원전 근거가 될 수 있는지, 수치를 본문에서 확인해야 해요.
- **ShortOPD** ([arXiv:2607.13124](https://arxiv.org/abs/2607.13124)) — 탐욕 pass@1과 pass@k의 격차. 다이어그램의 "얕은 강등" 가지가 실제로 얼마나 큰지 보여 줄 후보예요.
- **The Illusion of Equivalency** ([arXiv:2607.08734](https://arxiv.org/abs/2607.08734)) — 정답 일치도. 2×2 표의 $$a$$를 직접 재는 시도인데 flips를 따로 집계하지 않았다고 하니, 그들의 표에서 $$b$$와 $$c$$를 복원할 수 있는지 볼 만해요.
- **ACE-Compression** ([arXiv:2610.27913](https://arxiv.org/abs/2610.27913)) — 긴 꼬리 능력의 취약성을 여유가 작은 정답의 강등으로 읽을 수 있는지 확인하려는 후보예요.

**발행 전 점검:** 중심 논문의 수치·인용(초록, 2~9쪽 본문, 그림 2·3 캡션, 부록 18쪽 판정 프롬프트)은 미러 PDF 1~10쪽·14~18쪽과 대조했어요(✓). 표의 요약 행 가운데 "대체로 잘 버팀"·"밀집보다 점수가 높음"은 8쪽 본문 서술을 옮긴 것이고 그림의 개별 수치는 읽지 않았어요. 상대 하락을 $$(b-c)/(a+b)$$로 옮긴 식, 부등식, $$b=12$$·$$c=9$$ 예시의 $$z\approx-0.65$$는 내 셈이에요(✓ 산술 재확인). 핵심 판단(실패 판정은 단단하고 통과 판정은 무르다)은 이 대수와 원전 수치만으로 서 있어요. Dutta 외의 13.6%, Khanal·Capone, Zheng 외·Judging the Judges, UniComp, Through a Compressed Lens는 탐구 요약에만 기대고 있어 ✓(provisional)이에요. The Benchmark Illusion·ShortOPD·The Illusion of Equivalency·ACE-Compression의 수치는 검색 스니펫 수준이라 ⚠(provisional)예요. 특히 앞의 둘은 셋째 절의 소실·강등 갈래와 Q9 질문 1에 붙이자는 제안을 받치고 있어서, 본문도 "후보 갈래"로 무게를 낮춰 두었어요. 원문을 읽기 전엔 이 제안을 확정하지 않는 게 맞아요. 복권 가설 계보의 matching, McNemar 1947, 비열등성 지침은 배경 지식으로만 썼고 원문 대조는 안 했어요(?). $$\kappa$$ 0.056·0.77·0.88과 일치율 2/6은 노트 기준이에요(✓ provisional). 12개 arXiv id는 모두 실재를 확인했어요.

[^abs]: Jaiswal et al., arXiv:2310.01382, 초록: "all pruning methods suffer significant performance degradation, sometimes at trivial sparsity ratios (e.g., 25-30%), and fail for N:M sparsity in knowledge-intensive tasks"
[^same-dense]: 같은 논문 p.2: "all compressed models are derived from the same dense counterpart with high similarity"
[^ppl]: 같은 논문 p.3: "Clearly, the perplexity (↓) of all models does not show any significant variation up to 45-60%, with a complete failure to capture subtle changes in the abilities of LLMs when compressed."
[^matching-box]: 같은 논문 p.4 matching 정의 박스: "A compressed LLM `f_comp(x; θ_C)` is matching for a compression algorithm C on task T, if it results in performance no less than ϵ0 (compression tolerance regime) in comparison with `f(x; θ, T)`. In this work, we consider ϵ0 to be ≤ 5% of the performance of `f(x; θ, T)`."
[^relax5]: 같은 논문 p.4~5: "we carefully relaxed it to 5% performance drop as an acceptable tolerance (before calling the compressed model useless) keeping in mind that the performance of compressed LLM on any of our task categories/disciplines remains above the random guess."
[^factoid-fail]: 같은 논문 p.5: "All SoTA LLM pruning methods seemingly fail to find matching sparse LLMs, even at trivial sparsities such as 30-35%."
[^factoid-cat]: 같은 논문 p.5: "While several methods maintain the matching performance at 20-25% sparsity, their performance starts to drop significantly after that undergoing a catastrophic failure as sparsity ratio increases."
[^factoid-8bit]: 같은 논문 p.5: "~8-10% drop in performance for non-aggressive 8-bit quantization"
[^mmlu-subtle]: 같은 논문 p.6: "Despite a similar matching compression regime (∼ 20-40%) to Factoid-QA, the abrupt performance drop of all SoTA pruning methods for MMLU is comparatively subtle due to relaxing the task setting from exact answer generation to correct answer selection." 같은 쪽에서 학문 분야별 차이도 짚어요: "compression impacts some disciplines more than others"
[^mmlu-quant]: 같은 논문 p.6: "we found 8-bit and 4-bit compressed LLM to be matching for Vicuna-7B and Vicuna-13B, respectively."
[^icra]: 같은 논문 p.7: "Vicuna-7B can remain matching till ∼40% sparsity and 8-bit quantization, while Vicuna-13B can remain matching up to ∼50% sparsity and 4-bit quantization."
[^judge]: 같은 논문 p.7: "we propose to use GPT-4 as a judge, which compares the compressed LLM generated summaries wrt. GPT-3.5 (text-davinci-003) generated summaries."
[^summ-quant]: 같은 논문 p.8: "Quantization again seems to perform better than SoTA pruning methods, and surprisingly benefiting positively over the dense model performance."
[^repetitive]: 같은 논문 p.9: "compressed LLMs with various pruning methods are matching only up to sparsity ratio of ∼ 25%" 그리고 "compressed LLMs lose the ability to generate distinct unique content, instead, they can only produce more repetitive texts."
[^large-sparse]: 같은 논문 p.9: "compressed Vicuna-13B with exactly similar parameter count (46.16% sparsity) of 7 billion using one-shot magnitude, Wanda, SparseGPT can only achieve MMLU accuracy of 31.7%, 45.3%, and 46.3%, respectively" — 비교 대상인 밀집 Vicuna-7B는 "MMLU accuracy 46.7%".
[^calib]: 같은 논문 p.9: "calibration sample count plays a vital role in preserving the performance of SparseGPT unlike Wanda"
[^runs]: 같은 논문 그림 2·3 캡션: "Results (average across 3 independent runs)". 오차 막대나 유의성 검정은 내가 읽은 쪽(1~10, 14~18)에서 찾지 못했어요.
[^order]: 같은 논문 p.18 그림 10 판정 프롬프트 끝: "avoiding any potential bias and ensuring that the order in which the responses were presented does not affect your judgment."
[^limit]: 같은 논문 p.9: "We primarily restrict our evaluation to Vicuna (decoder-only architecture)"
[^mycalc]: 내 셈. 상대 하락의 2×2 변환은 $$A_0=(a+b)/n$$, $$A=(a+c)/n$$에서 바로 나와요. 예시의 $$b=12$$, $$c=9$$, $$a+b=100$$은 설명용으로 지어낸 값이고, 상대 하락 3%, McNemar 근사 $$z=(9-12)/\sqrt{21}\approx -0.65$$예요.
[^dutta]: Dutta et al., "Accuracy is Not All You Need", arXiv:2407.09141. 정확도 차 ~2% 이하인 양자화 모델에서도 flips 최대 13.6%(GPTQ W8A16만 예외), 층 제거가 늘수록 flips 증가, KL divergence와 flips의 상관이 좋음(양자화 중심), MT-Bench 점수도 flips와 강하게 상관. 탐구 요약 수준, 원문 미대조.
[^khanal]: Khanal·Capone, arXiv:2409.11233. LLaMA-2에서 SparseGPT·Wanda 50% 희소도에서 퍼플렉시티는 거의 그대로인데 하위 과제는 크게 하락, Jensen-Shannon divergence를 대안으로 제안, 과제 맞춤 보정 데이터가 일반 보정보다 나음. 탐구 요약 수준, 원문 미대조.
[^zheng]: Zheng et al., arXiv:2306.05685(GPT-4 판정의 사람 선호 80%+ 일치와 위치·장황함·자기선호 편향), Judging the Judges, arXiv:2406.12624(GPT-4 Turbo급도 사람 간 일치 기준선에 못 미침, 초록 수준). 탐구 요약 수준, 원문 미대조.
[^illusion]: The Benchmark Illusion, arXiv:2606.17609(2026-06). 고희소도 가지치기의 MC-only 문항, 소형 Qwen3는 선택형도 하락, 8B·14B는 생성만 하락. 탐구 요약(스니펫) 수준, 원문 미대조, 본문 수치 미확인.
[^shortopd]: ShortOPD, arXiv:2607.13124(2026-07). 구조적 가지치기 체크포인트에서 선택형은 유지, 자유 생성 탐욕 pass@1은 거의 0, pass@k는 크게 회복. 탐구 요약(스니펫) 수준, 원문 미대조.
[^equiv]: The Illusion of Equivalency, arXiv:2607.08734(2026-07). Llama-3.2-3B에서 정확도(macro) 55.5 → Q2_K 48.7, 정답 일치도 Q8_0 41.4, Q2_K 38.5, KL은 Q3_K에서 정점, flips는 따로 집계하지 않음. 탐구 요약 수준, 원문 미대조.
[^ace]: ACE-Compression, arXiv:2610.27913(2026-10). 6모델 35개 이상 체크포인트, 거칠고 표면적인 능력은 남고 세밀·긴 꼬리·맥락 의존 능력이 취약, 양자화가 대체로 가지치기보다 나음. 탐구 요약 수준, 원문 미대조.
[^unicomp]: UniComp, arXiv:2602.09130(EMNLP 2026 Main). 7기법·40개 이상 데이터셋, 사실 회상은 대체로 보존, 다단계 추론·다국어·지시 따르기가 더 무너짐, 성능이 유지돼도 안전·공정성·프라이버시는 유지되지 않음. 검색 요약 수준, 원문 미대조.
[^lens]: Through a Compressed Lens, arXiv:2505.13963. 양자화는 대체로 사실 회상을 해치고 소형 모델에서 더 심하나 완만. 탐구 요약 수준, 원문 미대조.
[^lineage]: 배경 지식, 원문 미대조. Frankle·Carbin, "The Lottery Ticket Hypothesis", ICLR 2019. Chen et al., "The Lottery Ticket Hypothesis for Pre-trained BERT Networks", NeurIPS 2020(공저자에 Zhangyang Wang). matching이라는 말이 처음 정의된 정확한 위치와 그 논문의 허용치 수치는 확인하지 않았어요.
[^mcnemar]: 배경 지식, 원문 미대조. Q. McNemar, "Note on the sampling error of the difference between correlated proportions or percentages", Psychometrika 12(2), 1947.
[^ni]: 배경 지식, 원문 미대조. 비열등성 설계에서 신뢰구간으로 판정하는 원칙은 ICH E9·E10 지침과 미국 FDA의 비열등성 임상시험 지침(2016)에서 다루고, 허용 한계를 기존 치료의 위약 대비 효과에서 끌어오는 절차도 그 지침의 내용이에요. 마지막 문장은 Altman·Bland, "Absence of evidence is not evidence of absence", BMJ 1995의 제목을 옮긴 거예요.
[^term-matching]: 용어 — matching: LLM-KICK의 판정 단위. 압축본의 과제 성능 하락이 밀집 원본 대비 허용치($$\epsilon_0$$, 이 논문에서는 5%) 이내면 "matching", 넘으면 실패로 봐요.
[^term-nm]: 용어 — N:M 희소: 연속한 M개 가중치마다 정확히 N개만 남기는 구조적 가지치기. 2:4는 네 개 중 두 개를 남겨요. 하드웨어 가속을 받기 쉬운 대신 어떤 가중치를 지울지 고를 자유가 적어요.
[^term-em]: 용어 — 정확 일치(exact match): 모델이 생성한 문자열이 정답 문자열과 완전히 같을 때만 맞힌 것으로 치는 채점. 부분 점수가 없어요.
[^term-passk]: 용어 — pass@k: 한 문항에 대해 k번 샘플링한 답 가운데 하나라도 맞으면 맞힌 것으로 치는 지표. pass@1이 0에 가까운데 pass@k가 높으면, 정답이 모델 분포 안에 남아 있지만 1등은 아니라는 신호로 읽어요.
