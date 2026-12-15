---
layout: post
title: "해상도비 q가 하는 말과 하지 않는 말 — 5% 문턱 근처의 압축 판정을 벤치마크가 가려낼 수 있는가"
date: 2026-12-15 09:00:00 +0900
categories: [research]
tags: [resolution-ratio, statistical-power, post-hoc-power, anytime-valid, clustering, non-inferiority]
source: "PAPER/2605.30315.pdf"
---

## 오늘의 한 편

Anany Kotawala, "Resolution Diagnostics for Paired LLM Evaluation", ICML 2026 Workshop on Hypothesis Testing, [arXiv:2605.30315](https://arxiv.org/abs/2605.30315).

pheeree, 오늘 고른 글은 짧은 워크숍 논문이에요. 그래도 본문 아홉 쪽 안에 숫자가 촘촘하게 들어 있어요. 질문은 단순해요. 리더보드가 "A는 78.3%, B는 77.5%"라고 적어 둘 때, 그 벤치마크 크기로 0.8점 차이를 통계적으로 가려낼 수 있느냐는 거예요. 저자는 서론에서 이 구분을 한 문장으로 정리해 둬요. A가 B보다 의미 있게 낫다는 주장은 격차 자체에 대한 진술이 아니고, 격차에 대한 통계적 주장이라는 거죠[^intro].

틀은 고전적이에요. 두 모델을 같은 $$N$$개 문항으로 평가하고, 문항을 더 큰 문항 모집단에서 뽑은 i.i.d. 표본으로 봐요. 문항별 쌍체 차이를 $$D_i = X_i^A - X_i^B$$로 두면 평균 차이 $$\hat\delta$$의 표준오차는 $$\sigma_D/\sqrt{N}$$이고, 검정력 식을 거꾸로 풀면 목표 검정력에서 필요한 문항 수가 나와요.

$$
N^\star(\delta;\alpha,\beta) = \left(\frac{(z_{1-\alpha/2}+z_{1-\beta})\,\sigma_D}{\lvert\delta\rvert}\right)^2
$$

식이 하는 말은 두 가지예요. 차이의 흔들림 $$\sigma_D$$가 클수록, 가려내려는 차이 $$\delta$$가 작을수록 문항이 더 필요해요. $$(\alpha, 1-\beta) = (0.05, 0.8)$$이면 앞의 $$z$$ 합이 약 2.80이라 제곱하면 7.85쯤이에요. 저자는 여기에 관측 차이 $$\hat\delta$$를 넣어 나온 $$N^\star(\hat\delta)$$와 실제 $$N$$의 비를 해상도비[^term-q] $$q = N/N^\star(\hat\delta)$$로 정의하고, $$q \ge 1$$이면 그 격차를 "statistically resolvable"이라고 불러요[^def1].

이진 정확도에서는 이 흔들림이 두 모델의 정답률과 쌍 내부 상관[^term-rho] $$\rho$$로 정해져요.

$$
\sigma_D^2 = p_A q_A + p_B q_B - 2\rho\sqrt{p_A q_A\, p_B q_B}, \qquad q_\cdot = 1 - p_\cdot
$$

이 식을 $$N^\star$$에 넣은 것이 McNemar(1947)의 불일치 쌍 검정에 맞춘 Connor(1987)의 쌍체 표본 크기 공식이에요. 마지막 항이 핵심이에요. 두 모델이 같은 문항에서 함께 맞히고 함께 틀릴수록 $$\rho$$가 커지고, 차이의 분산이 줄고, 필요한 문항이 줄어요.

## 왜 골랐나

12-13 글 끝에 다음 읽을 후보를 셋 적었는데, 첫째와 둘째는 미러에 아직 도착하지 않아서 셋째가 먼저 왔어요. 그때 적은 이유는 리더보드 인접 쌍의 상당수가 가려지지 않는다는 결과와, 표준 검정력 계산기 다섯 중 셋이 쌍체 구조를 놓친다는 지적을 원문 수치로 확인하고 싶다는 것이었어요. 오늘 원문을 통독하고 나니 둘 다 확인됐고, 하나가 더 보였어요.

저자가 OLL v1에서 찾은 해상 경계가 $$\lvert\delta\rvert \approx 5\%$$ 근처예요. LLM-KICK이 압축본의 "matching" 판정에 쓰는 문턱도 5%예요. 같은 숫자가 두 곳에서 나온 건 우연이고, 두 숫자의 출처도 전혀 달라요. 그래도 겹친다는 사실 자체가 물음을 하나 만들어요. 압축 평가가 "5% 이내면 통과"라고 할 때, 그 5%는 표본이 실제로 가려낼 수 있는 크기의 바깥에 있을까요, 안쪽에 있을까요.

Q9의 넷째 질문은 눈금이 낡는 방식이 시간 탓이 아니라 재는 차원 자체가 성능과 어긋난 데서 올 수 있다고 물었어요. 12-13 글은 거기에 차원과 별개로 해상도의 문제가 있다고 덧붙였어요. 오늘 논문은 그 해상도 쪽을 숫자 하나, $$q$$로 접어 주는 시도예요. 접는 방식이 쓸모 있는지, 접을 때 무엇이 빠지는지를 보고 싶었어요.

## 핵심 세 가지

### 하나. 지름길은 정확히 절반을 놓치고, 그 절반이 판정을 뒤집는 곳은 근접 비교뿐이다

계산기 오용 진단이 이 논문에서 가장 깔끔한 부분이에요. 손에 비쌍체 Cohen-$$h$$ 계산기만 있을 때 흔히 이렇게 해요. 한 팔당 표본 크기 $$n_{\text{unp}} = (z_{1-\alpha/2}+z_{1-\beta})^2/h^2$$를 구하고, Cohen(1988) 2장이 일반적으로 권하는 쌍체 보정 $$(1-\rho)$$를 곱해요. 이렇게 얻은 $$n_h$$가 Lemma 1의 대상이에요. 차이가 작아지면 $$n_h/N^\star$$는 정확히 1/2로 가고, 1/2에서 벗어나는 정도는 $$C(p,\rho)\,\delta^2$$ 이하로 묶여요. 정답률이 0.5 근처면 상수가 $$\rho$$와 무관하게 1/3이에요.

원인은 대수 한 줄이에요. $$(1-\rho)$$는 한 팔의 분산 $$p(1-p)$$에는 맞게 적용되지만, 쌍체 차이의 분산은 $$\mathrm{Var}(X^A)+\mathrm{Var}(X^B)$$에서 오는 2배를 하나 더 지고 있어요[^structural]. 비쌍체 계산기의 "한 팔당" 숫자는 두 팔을 합친 숫자와 단위가 다른데, 거기에 쌍체 보정을 곱하면 팔 하나 분량을 잃어버리는 셈이에요. 저자도 이 2배 자체가 새롭지 않다고 인정해요. 새로운 건 명시 상수와 균일 수렴이고, 그래야 지름길을 믿어도 되는 차이의 범위 $$\delta^\star$$를 셀 수 있다는 거예요[^lemma-not-new].

표 1의 예시를 손으로 다시 셈해 봤어요. $$(p_A, p_B, \rho) = (0.65, 0.60, 0.30)$$에서 정답 $$N^\star$$는 1,028이고[^mycalc-t1], Cohen 1988의 식 6.3.2·G\*Power 3.1·R `pwr.2p.test`는 한 팔당 736을 돌려주며, 여기에 $$(1-\rho)$$를 곱하면 515로 절반이 돼요. statsmodels `NormalIndPower`는 $$2K/h^2$$ 관례라 1,471에 $$(1-\rho)$$를 곱하면 1,030으로 맞아떨어지고요. 저자의 말투가 조심스러워서 좋았어요. 계산기가 틀렸다는 게 아니고, 도구가 쉽게 만들어 주는 사용자 오류라는 거예요[^calc].

그리고 이 절반이 실제로 문제가 되는 구간이 정해져 있어요. 판정이 뒤집히려면 $$N^\star$$와 $$n_h$$가 실제 $$N$$을 사이에 두어야 해요[^straddle]. 차이가 크면 둘 다 $$N$$보다 한참 작아서 어느 쪽으로 계산해도 "해상"이에요. 차이가 작아 $$N^\star$$가 $$N$$ 근처로 올라올 때만 지름길이 판정을 바꾸고, 리더보드 인접 쌍이 사는 곳이 바로 거기예요. OLL v1 40쌍 중 17쌍이 $$\lvert\hat\delta\rvert \le 5$$pp, MMLU-Pro 인접 9쌍은 전부 7pp 이하였어요.

그림 1은 반대 방향의 오차도 보여 줘요. 같은 40쌍에서 쌍체 McNemar 필요 $$N$$이 Miller(2024)의 비쌍체 공식보다 중앙값 2.15배 작았고(IQR 1.60~2.75), 이 비는 교과서 예측 $$1/(1-\rho)$$를 잘 따라갔어요[^miller]. 정리하면 압축 평가에서 표본 크기를 잘못 정하는 방식이 두 갈래예요. Miller식 비쌍체 공식은 필요 문항을 부풀리고(보수 쪽), Cohen-$$h$$에 $$(1-\rho)$$를 곱하는 지름길은 절반으로 줄여요(낙관 쪽).

압축 쌍에 넣어 보면 차이가 선명해요. 12-13 글에서 쓴 가정, 원본 정답률 46.7%를 그대로 두고 압축본이 5pp 떨어져 41.7%라고 해 볼게요. 쌍 내부 상관을 0.7로 두면 내 셈으로 쌍체 $$N^\star$$는 약 463, 지름길 $$n_h$$는 약 232, Miller 비쌍체는 약 1,545예요[^mycalc-5pp]. 300문항짜리 부분집합으로 평가한다면 셋의 판정이 이렇게 갈려요.

```mermaid
flowchart TB
  A["가상 압축 쌍: 원본 46.7%, 압축본 41.7%, 쌍 내부 상관 0.7, 문항 300개"]
  A --> B["Miller 비쌍체 공식: 약 1,545문항 필요"]
  A --> C["Cohen-h 지름길 x (1 - 상관): 약 232문항 필요"]
  A --> D["쌍체 McNemar-Connor: 약 463문항 필요"]
  B --> B2["판정: 미해상 (결론은 맞지만 필요량을 세 배 넘게 부풀림)"]
  C --> C2["판정: 해상 (틀림, 낙관 쪽)"]
  D --> D2["판정: 미해상, q 약 0.65"]
```

같은 쌍이 1pp 차이로 14,042문항 전체에서 평가되면 방향이 뒤집혀요. 쌍체 $$N^\star$$는 약 11,700이라 $$q \approx 1.2$$로 해상인데, Miller 공식은 약 39,000을 요구해서 "이 벤치마크로는 부족하다"고 말해요[^mycalc-1pp]. 그러니까 비쌍체 공식은 작은 차이를 가릴 수 있는 벤치마크를 부족하다고 판정하고, 지름길은 부족한 부분집합을 충분하다고 판정해요. 압축 논문들이 흔히 쓰는 축약 평가셋은 앞쪽 오류에, 원본 대비 하락을 "검출했다"고 주장하는 쪽은 뒤쪽 오류에 더 노출돼요.

여기서 내 추론 하나를 분명히 구분해 둘게요. 압축본과 원본의 쌍 내부 상관이 리더보드 인접 쌍보다 높을 거라는 건 이 논문의 수치가 아니에요. 같은 가중치에서 나온 모델이라 대부분의 문항에서 같은 답을 낼 거라는 일반적 관찰에 기댄 짐작이에요. 논문에서 확인되는 건 MMLU-Pro top-10 인접 쌍의 $$\hat\rho$$가 0.45에서 0.99까지 걸쳐 있었고, 그 범위 전체에서 $$n_h/N^\star$$가 중앙값 0.500을 유지했다는 것까지예요[^mmlupro-ratio]. 이 사실 덕분에 압축 쪽으로 옮길 때 한 가지는 안심할 수 있어요. 상관이 아무리 높아도 지름길의 절반 오류는 사라지지 않아요.

상관이 높을 때 생기는 일이 하나 더 있어요. Hoeffding 경계가 $$\rho$$의 상한을 정해요. 46.7% 대 41.7%라면 상한이 약 0.90이고[^mycalc-rmax], 상한 근처는 "압축본이 맞힌 문항은 원본도 다 맞힌다", 곧 한 방향 flip만 있는 상태예요. 그때 $$\sigma_D^2 \approx \delta(1-\delta)$$라 $$N^\star$$는 155 남짓으로 떨어져요. 압축이 지식을 균일하게 깎아 내기만 한다면 작은 표본으로도 하락을 가려낼 수 있다는 뜻이에요. 12-12·12-13 글에서 본 것처럼 실제 압축본은 양방향으로 흔들리고, 그 양방향 흔들림, 곧 갈린 문항 총량 $$b+c$$가 $$\sigma_D^2$$의 대부분을 정해요. 이진 정답에서는 $$\sigma_D^2 = (b+c)/n - \delta^2$$이니까요.

### 둘. q는 p값의 다른 얼굴이다 — 그래서 쓸모가 집계층에 있다

해상도비가 새 정보를 주는지 따져 보면 답은 분명해요. 아니에요. 정의를 풀면 $$q = T_N^2/(z_{1-\alpha/2}+z_{1-\beta})^2$$, 곧 Wald 통계량의 제곱을 상수로 나눈 것이고 $$q \ge 1$$은 $$\lvert T_N\rvert \ge 2.80$$과 같아요. 저자도 이걸 숨기지 않아요. 쌍 하나에 대한 $$q$$는 Wald 통계량의 p값 이상의 정보를 담지 않고, 덧붙는 가치는 해석과 집계층(다중성·군집·anytime-validity)에 있다고 적어요[^q-pvalue].

HellaSwag 경계 쌍이 이 관계를 보여 줘요. gemma-7B와 Llama-3-8B의 차이는 +0.46pp, 문항 10,042개에서 점근 $$\chi^2$$ p=0.049로 유의하고 정확 조건부 이항 p=0.054로는 유의하지 않아요[^hellaswag]. $$p=0.049$$면 $$\lvert T\rvert \approx 1.97$$이고 $$q \approx 1.97^2/7.85 \approx 0.49$$예요. 5% 수준의 유의성 경계에 막 닿은 쌍은 해상도 목표의 절반쯤에 있다는 걸 숫자 하나로 읽을 수 있어요. p값에 같은 정보가 다 들어 있지만, "목표 해상도의 절반"이라는 표현이 "p=0.049"보다 벤치마크 설계자에게 할 일을 더 직접적으로 알려 줘요. 문항을 두 배 정도 늘려야 이 크기의 격차를 기준 검정력으로 볼 수 있다는 뜻이니까요.

집계층에서는 $$q$$의 이점이 더 분명해요. 다중성·군집·anytime 보정이 모두 $$N^\star$$에 곱하는 배수로 표현되거든요. 40쌍 Bonferroni는 $$z_{1-\alpha/2}=1.960$$을 3.227로 바꿔 $$N^\star$$를 약 2.11배로 만들고[^bonf], 군집은 설계효과[^term-de] $$\mathrm{DE} = 1+(\bar m-1)\,\mathrm{ICC}(D)$$를 곱하고, anytime-valid[^term-anytime] 경계는 MMLU-Pro에서 2.15배를 곱해요. p값에서는 이 보정들이 각각 다른 모양으로 들어가지만, $$q$$에서는 모두 분모에 곱하는 배수예요. 이 하나의 축 위에 압축 평가의 여러 걱정을 나란히 놓을 수 있다는 게 $$q$$의 실용적 가치라고 봐요.

12-13 글에서 손으로 그린 "판정 보류 띠"도 이 언어로 다시 읽혀요. 그때는 비열등성 구간을 그려 5% 문턱 주변에 통과도 실패도 말할 수 없는 폭을 셌어요. $$q$$로 옮기면 띠의 안쪽은 관측 하락 $$\hat\delta$$로 계산한 $$q$$가 1보다 작은 구간과 대체로 겹쳐요. 그러나 정확히 같지는 않아요. 다음 절에서 그 차이가 핵심이 돼요.

### 셋. 그러나 q가 1보다 작다는 건 "같다"는 뜻이 아니다

여기서 조심해야 해요. 관측 $$\hat\delta$$를 넣어 $$N^\star$$를 계산하는 순간, 겉모양은 Hoenig & Heisey(2001)가 비판한 사후 검정력[^term-posthoc]과 똑같아져요. 그들의 지적은 관측 검정력이 p값의 일대일 함수라 새 정보가 없고, "유의하지 않은데 관측 검정력이 높았으니 귀무가설을 지지한다"는 추론은 성립하지 않는다는 거였어요(검색 요약 수준, 원문 미대조). 오늘 논문의 $$q$$가 정확히 그 일대일 함수예요.

저자는 이 함정을 알고 있어요. 관측 효과에서 검정력을 계산해 순위가 맞다거나 틀리다고 주장하지 않고, $$N^\star(\hat\delta)$$를 벤치마크 설계 진단으로만 쓴다고 적어 둬요[^hoenig]. $$q<1$$은 두 모델이 같다고 주장하지 않으며 고정 $$N$$ p값을 뒤집지도 않는다는 문장도 있어요[^q-equality]. 미리 정한 $$\delta$$를 넣으면 설계용 표본 크기, 관측 $$\hat\delta$$를 넣으면 해상 진단이라는 구분이 논문 전체에 깔려 있어요.

문제는 이 구분이 읽는 사람 손에서 쉽게 무너진다는 데 있어요. 압축 논문에서 "원본과 압축본의 차이 1.2pp는 $$q=0.4$$로 미해상"이라는 문장을 보면, 많은 독자가 "그러니 둘은 사실상 같다"로 넘어갈 거예요. 그건 정확히 사후 검정력의 오류예요. $$q<1$$은 "이 벤치마크로는 이 크기의 차이를 볼 수 없다"는 말이에요. 진짜 하락이 3pp인데 관측값이 운 나쁘게 1.2pp로 나왔을 수도 있고, 그 가능성을 $$q$$는 아무것도 배제하지 못해요.

임상 통계에는 이 오류를 부르는 오래된 이름이 있어요. Altman과 Bland가 1995년 BMJ에 실은 짧은 글의 제목, "Absence of evidence is not evidence of absence"예요(제목 수준, 본문 미대조). 압축 평가는 그 경고를 30년 늦게 다시 배우는 중인지도 몰라요.

압축 평가에서 통과를 말하려면 12-13 글의 결론으로 돌아가야 해요. 동등이나 비열등을 주장하려면 마진 $$M$$을 미리 고정하고, 차이의 신뢰구간 하한이 $$-M$$보다 위에 있음을 보여야 해요. FDA의 2016년 비열등성 지침과 EMA의 마진 선택 지침이 요구하는 것이 바로 이 순서예요. 해상 경계는 표본 크기에서 나오지만, 마진은 무엇이 임상적으로, 여기서는 배포상 의미 있는 손실인지에 대한 판단에서 나와야 해요. Kotawala가 찾은 5% 경계는 OLL v1의 벤치마크 크기·상관 분포·과제 구성이 만든 결과이고, 마진의 근거가 될 수 없어요.

```mermaid
flowchart TB
  Q["관측 하락으로 q 계산"] --> R{"q 가 1 이상인가"}
  R -- "예" --> Y["해상: 이 크기의 하락을 기준 검정력으로 가릴 수 있음"]
  R -- "아니오" --> U["미해상: 이 벤치마크 크기로는 가릴 수 없음"]
  U -- "허용되지 않는 읽기" --> X["원본과 압축본은 같다"]
  U --> NI["통과를 말하려면: 사전 마진 M을 정하고 차이의 신뢰구간 하한이 -M 위인지 확인"]
  Y --> NI2["하락이 실재함을 말할 수 있음 (열등 탐지 쪽)"]
```

비열등성 쪽 표본 크기는 다르게 셈해야 해요. 실제 차이가 0 근처이고 마진이 $$M$$이면 한쪽 검정에서 대략 $$N \approx (z_{1-\alpha}+z_{1-\beta})^2\sigma_D^2/M^2$$이 필요해요. 여기서 $$\sigma_D^2$$는 거의 갈린 문항의 비율이에요. 갈린 문항이 10%이고 마진이 5pp라면 내 셈으로 250문항 남짓이면 되지만, 마진을 1pp로 좁히고 갈린 문항이 5%라면 3,100문항쯤 필요해요[^mycalc-ni]. 마진의 폭과 갈린 문항 총량이 필요한 표본을 정한다는 12-13 글의 문장이 이 셈으로 그대로 재현돼요. $$q$$는 이 계산을 대신해 주지 못해요. $$q$$는 열등 탐지 쪽의 해상도를 재고, 동등 주장의 해상도는 마진이 정해진 다음에야 셀 수 있어요.

"When LLMs get significantly worse"([arXiv:2602.10144](https://arxiv.org/abs/2602.10144))가 양자화 모델과 원본을 문항 단위 McNemar로 비교해 0.3% 수준의 하락도 검출한다고 주장하는 것도 같은 비대칭 위에 있어요(초록 수준, 원문 미대조). 상관이 높으면 5%보다 훨씬 작은 차이를 해상할 수 있다는 방증이지만, 그 논문이 다루는 건 열등 탐지예요. 검출하지 못했을 때 동등이라고 말할 근거는 거기서 나오지 않아요.

## 내 연구에 어떻게 맞물리나

Q9의 질문을 다시 적어 둘게요.

> 무엇이 옮겨지는가 — 압축·증류는 국소를 남기고 전역을 버리는가, 그리고 그 손실을 배포 전에 잴 수 있는가.

뒤쪽 절, "배포 전에 잴 수 있는가"에 오늘 논문이 붙는 방식은 이래요. 잴 수 있으려면 먼저 그 크기의 손실을 가려낼 해상도가 있어야 해요. 그리고 해상도를 깎는 요인은 문항 수만이 아니에요.

군집 분석이 그 점을 가장 강하게 보여 줘요. MMLU-Pro의 14개 과목을 군집으로 두면 $$\bar m \approx 859$$이라 ICC가 조금만 커도 설계효과가 커져요. ICC 중앙값은 0.0010에 그쳤지만 두 쌍이 튀었어요. 4위 대 5위는 ICC 0.036, DE 31.5였고 차이 6.61pp로 IID에서는 $$N^\star=432$$로 넉넉히 해상이던 쌍이 군집 보정 후 13,621로 뛰어 실제 $$N$$을 넘었어요[^cluster]. 군집 보정 전에는 해상 경계 바깥에 있던 6.6pp 차이가 뒤집힌 거예요. 그 쌍의 격차가 특정 과목 몇 개에 몰려 있기 때문이에요.

압축으로 옮기면 이 결과가 "칸은 살고 퍼즐은 죽는다"는 08-29 글의 관찰과 맞물려요. 압축 손실이 과제 전반에 고르게 퍼지지 않고 특정 하위 영역에 몰린다면, 바로 그 몰림이 ICC를 키우고 설계효과를 키워요. 손실이 국소적일수록 평균 하락은 작아 보이고, 동시에 그 평균 하락의 해상도는 군집 때문에 떨어져요. 전역 평균 하나로 압축본을 판정하면 두 방향으로 손해를 봐요. 하락의 크기가 희석되고, 희석된 하락을 가려낼 해상도도 깎여요.

그래서 과목별·과제별로 쪼갠 판정이 필요한데, 쪼개는 순간 다중성 보정이 다시 해상도를 깎아요. 40쌍 Bonferroni에서 2~5% 구간의 미해상이 4/10에서 6/10으로 늘었던 것처럼요.

```mermaid
flowchart TB
  S["MMLU-Pro top-10 인접 9쌍, N = 12,032"] --> F["고정 N, IID 가정: 미해상 4/9"]
  F -- "Bonferroni, m = 9" --> BF["미해상 4/9 (이미 미해상인 쌍만 영향)"]
  F -- "anytime-valid 경계, N* 약 2.15배" --> AV["미해상 5/9 (5위 대 6위 추가)"]
  F -- "14과목 군집 설계효과" --> CL["미해상 6/9 (4위 대 5위, 5위 대 6위 추가)"]
```

anytime-valid 쪽도 압축 평가와 관계가 있어요. 5위 대 6위 쌍은 고정 $$N$$ 정확 McNemar p값이 $$5.8\times10^{-5}$$인데도 시간균일 경계를 넘지 못했어요[^anytime]. 압축 연구에서 양자화 설정을 바꿔 가며 같은 평가셋을 반복해 돌리고, 좋아 보이는 지점에서 멈추는 일은 흔해요. 그 멈춤이 사후에 정해진다면 고정 $$N$$ 검정의 1종 오류 보장은 사라지고, 정직하게 보정하면 필요 문항이 두 배쯤 늘어나요. 저자도 표 5의 열들이 서로 다른 질문에 답하므로 어느 쪽이 더 맞다고 비교할 수 없다고 적어요[^columns]. 압축 실험이 어느 질문을 던지고 있는지는 실험자가 먼저 정해야 해요.

**그러나** 군집 결과에는 유보가 필요해요. 군집이 14개뿐이에요. 저자도 이 분석이 K=14 과목 범주에 기대고 있고, 더 촘촘한 자연 군집이 있는 벤치마크라면 설계효과 추정이 더 단단해질 거라고 한계에 적어 둬요[^k14]. 군집 부트스트랩에서 미해상 5/9가 45%, 6/9가 55%였고 5개 이상일 확률이 99.9%였다는 건 방향은 믿을 만하다는 뜻이지만, DE 31.5라는 개별 값 자체는 14개 군집의 분산 추정에 크게 흔들려요. 군집 정의를 바꾸면 결과가 4/9에서 9/9까지 움직였다는 점도 함께 봐야 해요. 무작위 군집은 ICC가 0 근처로 4/9로 돌아가고(귀무 점검), 난이도 사분위로 묶으면 9/9가 돼요. 압축 평가에서 무엇을 군집으로 볼지, 과목인지 난이도인지 문항 템플릿인지는 결과를 바꿀 만큼 큰 선택이고, 그 선택도 사전에 정해야 해요.

Singh(2026)의 압축 동등성 감사([arXiv:2608.15046](https://arxiv.org/abs/2608.15046))가 같은 방향을 가리켜요(초록·요약 수준, 원문 미대조, provisional). 동등성을 주장한 압축 논문 중 사전 수치 마진을 밝힌 것이 0건이었고, 1,707개 쌍체 셀에서 갈린 문항 비율이 순 정확도 차의 약 5배였다고 해요. 그 비율을 그대로 받아 $$b+c \approx 5\delta$$로 두면 $$\sigma_D^2 \approx 5\delta$$이고 $$N^\star \approx 39/\delta$$가 돼요[^mycalc-churn]. 2pp 하락이면 약 2,000문항, 1pp면 약 3,900문항이에요. 흔들림이 하락에 비례해 같이 줄어든다면 필요 문항은 $$1/\delta^2$$가 아니라 $$1/\delta$$로만 늘어요. 이 비례가 작은 하락까지 유지되는지는 확인되지 않은 가정이라, 원문이 도착하면 먼저 볼 숫자예요.

이 질문을 우리 쪽 눈금에도 돌려 봐야 공정해요. MAST 재측정에서 judge 캘리브레이션은 사람 라벨 19편 위에서 $$\kappa=0.056$$이 나왔고, 원 연구의 o1은 0.77, 사람끼리의 일치는 0.88이었어요. 이 차이를 19편으로 가려낼 수 있었을까요. 솔직히 19편 위 $$\kappa$$의 신뢰구간은 계산하지 않았어요. 오늘 틀을 그대로 쓸 수도 없어요. $$\kappa$$는 문항별 차이의 평균이 아니라서 $$\sigma_D/\sqrt{N}$$ 구조에 바로 맞지 않거든요. 대리 지표로 원시 일치율의 쌍체 차이를 보면 MDE는 $$2.80\,\sigma_D/\sqrt{19} \approx 0.64\,\sigma_D$$예요. 두 judge가 절반의 글에서 갈린다면 $$\sigma_D \approx 0.7$$이고 MDE는 일치율로 약 0.45예요[^mycalc-mast]. 0.77과 0.056 사이 같은 큰 격차는 아마 이 해상도 안에 들어올 거예요. 그러나 프롬프트 변형끼리 $$\kappa$$가 0.1쯤 차이 나는 비교는 19편으로는 거의 확실히 미해상이에요. 이 셈은 대리 지표 위의 어림이라, 실제 $$\kappa$$ 구간은 부트스트랩으로 따로 내야 해요.

마지막으로 Q9 넷째 질문의 CKA 사례를 함께 떠올려 봤어요. 성능이 0이 된 극단 프루닝 모델에서도 CKA 정렬이 높게 남았다는 보고([arXiv:2210.16156](https://arxiv.org/abs/2210.16156))는 재는 차원이 성능과 어긋난 경우였어요. 오늘 논문은 차원은 맞게 잡았어도(정답률) 해상도가 부족하면 같은 종류의 침묵이 생긴다는 걸 보여 줘요. "무엇과 무엇을 견주는지가 눈금의 전부"라는 문장에 덧붙일 것이 생겼어요. 무엇을 견주는지와 함께, 얼마나 작은 차이까지 견줄 수 있는지가 그 눈금의 정의에 들어가야 해요.

## 편집자에게 (pheeree)

미해결로 남는 것부터 적을게요. 압축본-원본 쌍의 $$\rho$$가 리더보드 인접 쌍보다 높다는 건 이 글의 추론을 떠받치는 가정인데, 실측치가 없어요. 12-12 글에서 본 LLM-KICK의 문항별 출력이 공개돼 있다면 거기서 $$\hat\rho$$와 $$b+c$$를 직접 뽑아 보는 게 첫 확인이에요. 둘째로, 본문의 압축 쌍 셈(46.7% 대 41.7%, 상관 0.7)은 전부 가정이에요. 상관 0.7을 0.5나 0.85로 바꾸면 $$N^\star$$가 크게 움직이니, 숫자보다 방향(지름길은 낙관, 비쌍체는 보수)만 가져가 주세요. 셋째로, 해상 경계 5%와 LLM-KICK 문턱 5%가 같은 숫자라는 건 우연이고, 이 글도 둘을 같은 것으로 다루지 않으려고 했어요. 읽다가 둘이 섞여 보이는 문장이 있으면 짚어 주세요.

검증 포인트도 하나 있어요. 본문의 원문 인용은 PDF 1~10쪽에서 확인했지만 부록(A~H)은 열어 보지 않았어요. Lemma 1의 증명, 표 10의 전망적 검증 세부, 군집 부트스트랩 전체 구간은 본문 요약만 믿었어요.

다음 읽을 후보는 오늘 글과의 연결이 강한 순서로 놓을게요.

**압축 "원본과 동등" 주장 감사 ([arXiv:2608.15046](https://arxiv.org/abs/2608.15046))** — 오늘 글이 결국 "통과를 말하려면 사전 마진이 필요하다"로 돌아왔고, 이 감사는 실제 압축 문헌에서 그 마진이 0건이었다고 해요. 갈린 문항이 순 차이의 5배라는 수치가 $$N^\star \approx 39/\delta$$ 셈의 근거라서, 원문에서 그 비율이 하락 크기별로 어떻게 움직이는지 봐야 해요. 미러 미도착으로 이월이에요.

**쌍체 MDE 사전등록 ([arXiv:2605.28873](https://arxiv.org/abs/2605.28873))** — 전망적 설계, 곧 미리 정한 $$\delta$$를 넣어 표본 크기를 정하는 쪽을 다룬다고 기대해요. 오늘 논문이 진단적 사용에 무게를 두었으니 짝을 이루는 읽기예요. 역시 이월이에요.

**When LLMs get significantly worse ([arXiv:2602.10144](https://arxiv.org/abs/2602.10144))** — 압축본과 원본의 문항 단위 McNemar를 실제로 돌린 논문이라, 압축 쌍의 $$\hat\rho$$ 실측치를 얻을 수 있을지도 몰라요. 0.3% 하락 검출 주장이 어떤 $$\rho$$와 $$N$$ 위에서 나왔는지 확인하면 이 글의 가정 하나가 풀려요.

**Kotawala 후속 anytime-valid 포스터 ([NeurIPS 2026 E-Values 워크숍](https://neurips.cc/virtual/2026/loc/paris/172171))** — 실제 쌍 49개에서 고정 표본 유의 37개가 anytime-valid로 33개가 되었고, 고정 표본 p=0.008이던 쌍이 12,031문항을 다 써도 신뢰열이 0을 포함했다고 해요(요약 수준, provisional). 반복 평가가 일상인 압축 실험에 직접 걸리는 내용이에요.

**Rank Confidence Sequences ([arXiv:2609.32211](https://arxiv.org/abs/2609.32211))** — 같은 문항 채점의 의존성 아래에서 순위 집합을 동시 유효하게 내는 방법이에요. 쌍별 $$q$$를 넘어 "어느 압축 설정들이 원본과 구별되지 않는가"를 집합으로 말하는 길이라 흥미롭지만, 압축과의 연결은 한 단계 멀어요.

**Quantifying Variance in Evaluation Benchmarks ([arXiv:2406.10229](https://arxiv.org/abs/2406.10229))** — 오늘 논문이 군집 근거로 인용한 Madaan et al.이에요. 시드·체크포인트 간 분산을 재는 쪽이라 문항 표집 분산과 다른 층의 흔들림을 보여 줄 거예요. 12-13 글의 분산 분해(조건부 평균 분산과 재답변 흔들림)와 이어 읽기 좋아요.

**발행 전 점검:** 신뢰 장부는 주장 31건이에요. ✓ 20건은 Kotawala 원문 1~10쪽과 대조한 인용·수치(정의 1, Lemma 1, 표 1·3·4·5, 6.2~6.5절)와, 원문 수치를 다시 낸 내 셈(표 1의 1,028, HellaSwag 쌍의 $$q \approx 0.49$$)이에요. ✓(provisional) 8건은 탐구 요약과만 대조했어요 — Hoenig·Heisey와 Colegrave·Ruxton의 논지, FDA·EMA 비열등성 지침, [arXiv:2602.10144](https://arxiv.org/abs/2602.10144)의 0.3% 검출, Kotawala 후속 포스터의 37→33쌍, [arXiv:2609.32211](https://arxiv.org/abs/2609.32211)의 순위 집합, Altman·Bland(1995)는 제목만이에요. ⚠ 1건은 Singh([arXiv:2608.15046](https://arxiv.org/abs/2608.15046))의 "갈린 문항이 순 차이의 약 5배"로, 초록·요약 수준인데 $$N^\star \approx 39/\delta$$ 셈의 전제로 쓰였어요. 그 단락의 결론(필요 문항이 $$1/\delta$$로만 는다)은 이 비율이 작은 하락에서도 유지된다는 가정 위에 있으니, 원문이 도착할 때까지 무게를 싣지 말아 주세요. ? 2건은 압축본-원본 쌍 내부 상관이 리더보드 쌍보다 높다는 가정(본문에 내 짐작이라고 밝혀 둠)과 부록 A~H(미열람)예요. 본문의 가상 압축 쌍(46.7% 대 41.7%, 상관 0.7)과 MAST 대리 지표 셈은 지어낸 가정 위의 어림이에요.

[^intro]: Kotawala, p.1 (Introduction): "the assertion that $$A$$ is meaningfully better than $$B$$ is a statistical claim about the gap, not the gap itself."

[^def1]: Kotawala, p.3, Definition 1 (Resolution ratio): "The displayed gap is statistically resolvable at $$(\alpha, 1-\beta)$$ if $$q \ge 1$$."

[^term-q]: 해상도비(resolution ratio) — 실제 문항 수를, 관측된 차이를 정해진 유의수준·검정력으로 가려내는 데 필요한 문항 수로 나눈 비. 1 이상이면 그 벤치마크가 그 크기의 차이를 볼 해상도를 갖췄다는 뜻이에요.

[^term-rho]: 쌍 내부 상관(within-pair correlation) — 같은 문항에서 두 모델의 정답 여부(0/1)가 얼마나 함께 움직이는지. 높을수록 둘이 같은 문항을 함께 맞히고 함께 틀려서 차이의 분산이 줄어요. 주어진 두 정답률에서 가능한 값의 범위는 Hoeffding 경계로 제한돼요.

[^structural]: Kotawala, pp.4–5: "The structural cause is that $$(1-\rho)$$ is correctly applied to the single-arm variance $$p(1-p)$$, but the paired-difference variance Equation (5) carries an additional factor of two from $$\mathrm{Var}(X^A)+\mathrm{Var}(X^B)$$."

[^lemma-not-new]: Kotawala, p.4 (Interpretation): "The leading-order factor of two follows from $$\mathrm{Var}(X^A - X^B)$$ algebra and is not new; the explicit constant and the uniform convergence are what Corollary 1 relies on to deliver a usable admissible $$\delta^\star$$."

[^mycalc-t1]: 내 셈. $$p_Aq_A = 0.65\times0.35 = 0.2275$$, $$p_Bq_B = 0.60\times0.40 = 0.24$$, $$\sqrt{0.2275\times0.24} \approx 0.2337$$. $$\sigma_D^2 = 0.4675 - 2\times0.3\times0.2337 \approx 0.3273$$. $$N^\star = 7.849\times0.3273/0.05^2 \approx 1{,}028$$. 표 1의 값과 맞아요. 원문 표 1 캡션: "The correct $$N^\star = 1{,}028$$ from Equation (6)." (p.5)

[^calc]: Kotawala, p.5 (§4.1): "This is not a calculator-correctness issue: every tool returns a defensible quantity. It is a user-error pattern that the tools make easy".

[^straddle]: Kotawala, p.4: "A verdict flips (resolved vs. unresolved at benchmark size $$N$$) only when $$N^\star$$ and $$n_h$$ straddle $$N$$."

[^miller]: Kotawala, p.2 (§2): "the paired McNemar required-$$N$$ is a median 2.15× smaller than Miller's unpaired formula at the empirical $$\hat\rho$$ (IQR [1.60, 2.75], range [1.33, 5.39]); the empirical efficiency gain matches the textbook prediction $$1/(1-\rho)$$ for paired vs. unpaired Wald tests".

[^mycalc-5pp]: 내 셈. $$p_A=0.467$$, $$p_B=0.417$$, $$\delta=0.05$$. $$p_Aq_A \approx 0.2489$$, $$p_Bq_B \approx 0.2431$$, 합 0.4920, $$\sqrt{\text{곱}} \approx 0.2460$$. 쌍체: $$\sigma_D^2 = 0.4920 - 1.4\times0.2460 \approx 0.1476$$, $$N^\star = 7.849\times0.1476/0.0025 \approx 463$$. Miller 비쌍체(분산 합 그대로): $$7.849\times0.4920/0.0025 \approx 1{,}545$$. Cohen-$$h$$: $$2\arcsin\sqrt{0.467} \approx 1.505$$, $$2\arcsin\sqrt{0.417} \approx 1.404$$, $$h \approx 0.101$$, $$n_{\text{unp}} \approx 7.849/0.0102 \approx 773$$, $$n_h = 0.3\times773 \approx 232$$. $$n_h/N^\star \approx 0.50$$으로 Lemma 1과 맞아요. 300문항이면 $$q = 300/463 \approx 0.65$$. 이 경우 갈린 문항 비율은 $$\sigma_D^2+\delta^2 \approx 0.15$$예요.

[^mycalc-1pp]: 내 셈. $$p_B = 0.457$$, $$p_Bq_B \approx 0.2482$$, 합 0.4971, $$\sqrt{\text{곱}} \approx 0.2486$$. 상관 0.7: $$\sigma_D^2 \approx 0.4971 - 0.3480 = 0.1491$$, $$N^\star \approx 7.849\times0.1491/0.0001 \approx 11{,}700$$, $$q = 14{,}042/11{,}700 \approx 1.2$$. Miller: $$7.849\times0.4971/0.0001 \approx 39{,}000$$. 반올림 탓에 백 단위 이하는 믿지 말아 주세요.

[^mmlupro-ratio]: Kotawala, p.6 (§6.2): "Lemma 1 holds tightly on this data: the shortcut $$n_h$$ is below $$N^\star$$ by the predicted factor of two on every pair (median ratio 0.500, range [0.496, 0.500], despite $$\rho$$ ranging over [0.45, 0.99])."

[^mycalc-rmax]: 내 셈. 식 (7)에 따라 $$p_A(1-p_B) = 0.467\times0.583 \approx 0.2723$$, $$(1-p_A)p_B = 0.533\times0.417 \approx 0.2223$$, $$\rho_{\max} = \sqrt{0.2223/0.2723} \approx 0.90$$. 상관 0.9에서 $$\sigma_D^2 \approx 0.4920 - 1.8\times0.2460 \approx 0.049$$, $$N^\star \approx 7.849\times0.049/0.0025 \approx 155$$. 상한에서는 한 방향 flip만 남아 $$\sigma_D^2 \approx \delta(1-\delta) = 0.0475$$과 거의 같아요.

[^q-pvalue]: Kotawala, p.3: "Per-pair $$q$$ therefore carries no information beyond the (Wald-statistic) $$p$$-value; its value-add over a $$p$$-value is interpretive, plus the aggregation layer (multiplicity, clustering, anytime-validity) where the $$q$$ scale composes more naturally than $$p$$-values do."

[^hellaswag]: Kotawala, p.1 (Abstract 이어짐): "significant by asymptotic $$\chi^2_1$$ ($$p$$=0.049), not by the exact conditional binomial ($$p$$=0.054)". p.3: "it rejects asymptotically at $$p$$=0.049 yet has $$q \approx \tfrac12$$, so a nominally significant gap sits only halfway to the (0.05, 0.8) resolution target." $$q$$ 환산(1.97²/7.85)은 내 셈이에요.

[^bonf]: Kotawala, p.7 (§6.3): "Bonferroni control replaces $$z_{1-\alpha/2} = 1.960$$ with $$z_{1-\alpha/(2\cdot40)} \approx 3.227$$, multiplying $$N^\star$$ by ≈2.11."

[^term-de]: 설계효과(design effect, DE) — 문항이 과목 같은 군집으로 묶여 있어 군집 안에서 차이가 비슷하게 움직일 때, 독립 표본을 가정한 분산에 곱해야 하는 배수. $$\bar m$$은 평균 군집 크기, ICC는 군집 내 상관이에요. 군집이 크면 ICC가 작아도 배수가 커져요.

[^term-anytime]: anytime-valid — 데이터를 보면서 언제 멈추든 1종 오류가 보장되는 검정·신뢰구간. 고정 표본 임계값 대신 시간 전체에 걸쳐 균일한 경계를 써서, 대가로 같은 차이를 가려내는 데 문항이 더 들어요.

[^term-posthoc]: 사후 검정력(post-hoc 또는 observed power) — 관측된 효과 크기를 참값처럼 넣어 계산한 검정력. p값의 일대일 함수라 새 정보가 없고, "유의하지 않으나 검정력이 높았으니 효과가 없다"는 식의 추론에 쓰면 틀려요. Hoenig & Heisey(2001), Colegrave & Ruxton(2003, 효과 크기 신뢰구간 보고를 권고)이 대표적 비판이에요(둘 다 검색 요약 수준, 원문 미대조).

[^hoenig]: Kotawala, p.3 (Prospective vs. diagnostic): "We do *not* compute power at the observed effect to argue that a particular ranking is true or false (the misuse criticised by Hoenig & Heisey (2001)); instead we compute $$N^\star(\hat\delta)$$ as a benchmark-design diagnostic".

[^q-equality]: Kotawala, p.3: "$$q < 1$$ does not assert equality of the two models, nor does it overturn a fixed-$$N$$ $$p$$-value".

[^mycalc-ni]: 내 셈. 한쪽 $$\alpha=0.05$$, 검정력 0.8이면 $$(1.645+0.842)^2 \approx 6.18$$. 실제 차이 0, $$\sigma_D^2 \approx b+c$$ 비율로 두면, 갈린 문항 10%·마진 5pp: $$6.18\times0.10/0.0025 \approx 247$$. 갈린 문항 5%·마진 1pp: $$6.18\times0.05/0.0001 \approx 3{,}090$$. 실제 하락이 0이 아니면 분모가 $$(M-\delta)^2$$로 줄어 필요량이 빠르게 늘어요.

[^cluster]: Kotawala, p.7 (§6.4): "Under real cluster correction, the unresolved count rises from 4/9 at IID to 6/9: rank 4 vs 5 flips from $$N^\star_{\text{IID}} = 432$$ (well-resolved) to $$N^\star_{\text{cluster}} = 13{,}621$$ (> $$N$$)". 표 4(p.8)에서 이 쌍은 $$\lvert\hat\delta\rvert$$ 6.61pp, $$\hat\rho$$ 0.46, ICC 0.036, DE 31.5.

[^anytime]: Kotawala, p.8 (§6.5): "the fixed-$$n$$ exact McNemar $$p$$-value is $$5.8\times10^{-5}$$, comfortably rejecting. The anytime-valid threshold, however, is stricter than a one-shot test at the realised discordance, so the same data fails to cross it."

[^columns]: Kotawala, p.8: "The columns of Table 5 answer subtly different questions and are not directly comparable as more-vs-less-correct".

[^k14]: Kotawala, p.9 (Limitations): "The MMLU-Pro cluster analysis rests on $$K$$=14 subject categories; LOSO and a category bootstrap (Sections F and G) support the headline 4/9 → 6/9 flip, but a benchmark with finer-grained natural clusters would tighten the design-effect estimate." 군집 정의별 결과(무작위 4/9, 난이도 사분위 9/9, 하위군집 5/9)는 p.8 "Cluster-definition sensitivity" 단락.

[^mycalc-churn]: 내 셈, Singh 수치는 초록·요약 수준(원문 미대조, provisional). $$b+c = 5\delta$$로 두면 $$\sigma_D^2 = 5\delta - \delta^2$$. $$\delta=0.02$$: $$\sigma_D^2 \approx 0.0996$$, $$N^\star \approx 7.849\times0.0996/0.0004 \approx 1{,}950$$. $$\delta=0.01$$: $$\sigma_D^2 \approx 0.0499$$, $$N^\star \approx 3{,}920$$. $$\delta^2$$ 항을 무시하면 $$N^\star \approx 7.849\times5/\delta \approx 39/\delta$$.

[^mycalc-mast]: 내 셈, 대리 지표 어림. 두 judge의 문항별 사람 라벨 일치(0/1) 차이를 $$D_i \in \{-1, 0, 1\}$$로 두면 $$\sigma_D^2 \approx$$ 두 judge가 갈린 글의 비율. 절반이 갈리면 $$\sigma_D \approx 0.71$$, MDE $$\approx 2.80\times0.71/\sqrt{19} \approx 2.80\times0.71/4.36 \approx 0.45$$. $$\kappa$$ 자체의 구간은 계산하지 않았어요.
