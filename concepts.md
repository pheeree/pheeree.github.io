---
layout: page
title: 개념 지도 (Concepts)
permalink: /concepts/
---

이 블로그가 되풀이해 쓰는 개념들을 줄기별로 모았어요. 글마다 용어를 다시 설명하다 보니 같은 말이 조금씩 다르게 적히는 일이 생겼고, 그래서 정의는 여기 한 곳에 두기로 했습니다.

읽는 법은 두 가지예요. 글을 읽다 모르는 말을 만나면 여기로 와서 그 줄기를 통째로 보면 주변 개념까지 함께 잡힙니다. 아니면 먼저 한 줄기를 읽고 그 줄기의 글들로 들어가도 되고요. 각 항목 끝의 날짜는 그 말이 처음 쓰인 글이에요.

여기 없는 용어는 그 글에서만 쓰인 말이라 해당 글의 각주에 있습니다. 이 페이지는 **되풀이되는 것만** 담아요 — 사전이 아니라 지도라서요.

---

## 압축과 증류

큰 모델을 작게 만드는 길은 크게 둘이에요. 가중치를 직접 줄이거나(양자화·가지치기), 작은 모델에게 큰 모델을 흉내 내게 하거나(증류). 이 줄기의 질문은 **줄이고 나서 무엇이 남고 무엇이 사라지는가**입니다.

**지식 증류 (knowledge distillation, KD)** — 큰 교사 모델의 출력(보통 소프트맥스 확률)을 작은 학생 모델이 따라 하도록 학습시키는 압축 방법이에요. 표준형은 교사와 학생 분포 사이의 KL을 줄입니다. [10-19](https://pheeree.github.io/2026/10/19/logit-distance-representational-similarity-distillation/)

**온폴리시 증류 (on-policy distillation, OPD)** — 학생이 교사를 따라 배우되, 교사가 쓴 문장이 아니라 **학생이 스스로 생성한 문장 위에서** 토큰마다 교사의 다음 토큰 분포를 받아 그 차이를 줄이는 방식이에요. 교사 문장만 보고 배운 모델이 정작 추론할 때는 자기 문장을 조건으로 이어가며 오차를 쌓는 문제(→ 노출 편향)의 답으로 나왔습니다. 계보는 Hinton 2015의 지식 증류에서 Kim & Rush 2016의 시퀀스 수준 확장을 거쳐, MiniLLM(Gu 외 2024)이 reverse KL을 정책 경사로 최적화하는 형태를 세우고 GKD(Agarwal 외 2024)가 온·오프폴리시 혼합 비율과 발산 선택을 일반화한 데로 이어져요. [09-12](https://pheeree.github.io/2026/09/12/opd-data-overfed-algorithm-starved/)

**KL 발산과 그 방향 (KL divergence, forward/reverse)** — 두 확률분포의 차이를 재는 값인데 **방향에 따라 성질이 달라져요**. 교사 분포를 기준으로 학생을 재는 forward KL은 교사가 확률을 준 모든 곳을 학생이 덮게 만들어 분포가 넓게 퍼집니다(mass-covering). 학생 분포를 기준으로 재는 reverse KL은 반대로, 학생이 교사가 지지하지 않는 곳에 확률을 두는 것은 강하게 벌하되 교사가 지지하는 봉우리 하나에 몰아 주는 것은 벌하지 않아 분포가 한 봉우리로 좁아져요(mode-seeking). 온폴리시 증류가 reverse KL을 쓰는 건 학생이 교사의 지지 바깥으로 새는 것을 막기 위해서인데, 그 대가로 다양성을 잃을 수 있다는 게 이 방향의 알려진 긴장입니다. 압축 손실을 잴 때는 원본의 다음 토큰 분포를 기준 $$p$$, 압축본을 $$q$$로 두고 위치마다 계산해 평균해요. [09-14](https://pheeree.github.io/2026/09/14/esr-cascading-alignment-submode-commitment/)

**훈련 후 양자화 (post-training quantization, PTQ)** — 이미 훈련이 끝난 모델의 가중치를 낮은 비트폭 정수로 바꾸는 압축이에요. 재훈련이 필요한 QAT(양자화 인지 훈련)와 대비됩니다. GPTQ는 층별 재구성 오차를 최소화하며 가중치를 차례로 반올림하는 계열, AWQ는 활성값 크기를 기준으로 중요한 채널을 덜 손상시키는 계열이고요. EORA 같은 저랭크 보정은 양자화로 생긴 오차를 작은 랭크의 보정 행렬로 흡수하려는 시도예요. [09-11](https://pheeree.github.io/2026/09/11/quantization-two-failure-modes-phase-transition-debate/)

**N:M 희소 (N:M sparsity)** — 연속한 M개 가중치마다 정확히 N개만 남기는 구조적 가지치기예요. 2:4는 네 개 중 두 개를 남깁니다. 하드웨어 가속을 받기 쉬운 대신 어떤 가중치를 지울지 고를 자유가 적어요. [10-17](https://pheeree.github.io/2026/10/17/dass-glu-dependency-aware-sparsity/)

**보정 데이터 (calibration set)** — 압축 결정에 쓰려고 모델에 흘려 보는 소량의 표본이에요. 레이블이 필요 없습니다. [11-07](https://pheeree.github.io/2026/11/07/slicegpt-low-variance-directions-gauge/)

**격차 회복률 (gap recovery rate)** — 증류로 얼마나 얻었는지를 절대 점수로 재면 교사가 강할수록 커 보이므로, 교사와 학생 사이에 원래 있던 점수 차이를 분모로 두고 그중 얼마가 실제로 닫혔는지를 비율로 재요. 같은 2점 상승이라도 격차가 4점이던 쌍과 40점이던 쌍에서 뜻이 전혀 다르기 때문입니다. [09-16](https://pheeree.github.io/2026/09/16/opd-thinking-pattern-consistency-new-knowledge/)

**샤프닝 (sharpening)** — 확률 분포를 이미 확률이 높은 쪽으로 더 몰아 날카롭게 만드는 일이에요. 새로운 답을 찾기보다 기존 선호를 굳힙니다. [11-19](https://pheeree.github.io/2026/11/19/unsupervised-rlvr-collapse-step-prior-gauge/)

**마이크로스케일링 블록 스케일 (microscaling, MX)** — 낮은 비트의 값 여러 개(MXFP4는 32개, NVFP4는 16개)를 한 블록으로 묶고, 블록마다 공유 스케일 하나를 두어 표현 범위를 맞추는 양자화 형식이에요. 지수 하나를 여러 가수가 나눠 쓰는 블록 부동소수점의 계열입니다. 손잡이는 둘이에요. 블록 크기(작을수록 블록 안 값들이 비슷해 오차가 줄어요)와 스케일의 정밀도(MXFP4의 E8M0은 2의 거듭제곱만, NVFP4의 E4M3은 가수 3비트까지 표현해요). [09-03](https://pheeree.github.io/2026/09/03/recursive-reasoning-quantization-activation-granularity/) · [12-19](https://pheeree.github.io/2026/12/19/mxfp4-qsnr-ladder-resolution/)

**하다마드 회전 (Hadamard rotation)** — 양자화 전에 벡터에 직교 행렬(성분이 ±1인 하다마드 행렬을 정규화한 것)을 곱해, 몇몇 채널에 몰린 큰 값을 모든 채널에 고르게 펴는 처리예요. 직교 변환이라 쿼리와 키에 같은 회전을 걸면 내적, 곧 어텐션 점수는 그대로 보존됩니다. 가중치를 2비트로 내린 QuIP(2023)의 비간섭 처리에서 출발해, QuaRot이 활성값과 KV 캐시로 넓혔어요. 채널 쪽 이상치는 고르게 하지만 **토큰마다 크기가 다른 문제는 건드리지 못해서**, KV 캐시에서는 그 위에 토큰 스케일을 따로 맞추는 처방이 얹히곤 해요. [10-18](https://pheeree.github.io/2026/10/18/kvarn-kv-cache-error-accumulation-token-scale/) · [12-20](https://pheeree.github.io/2026/12/20/oscar-kv-cache-gauge-ladder-skipped-rung/)

**양자화 인지 훈련 (quantization-aware training, QAT)** — 학습 중 순전파에서 가중치를 배포할 비트폭으로 실제로 반올림해 보고, 역전파에서는 반올림의 기울기를 1로 두고 통과시키는(직선 통과 추정량, STE) 방식으로 고정밀 잠재 가중치를 갱신해요. 모델이 반올림된 상태에서 손실을 줄이도록 배우니 훈련 후 양자화(PTQ)보다 낮은 비트에서 강하지만, 모든 가중치의 기울기를 계산해야 해서 비싸요. 그래서 최근 갈래는 학습할 범위를 줄이는 쪽으로 가요 — 그룹 영점·스케일만 학습하거나(QA-LoRA·PEQA), 2차 근사로 고른 소수의 열만 학습하거나(SALTQ). [12-21](https://pheeree.github.io/2026/12/21/saltq-second-moment-gauge-random-control/)

**블록 재구성 (block-wise reconstruction)** — 훈련 후 양자화에서 모델을 블록(트랜스포머 블록 하나 같은 단위) 단위로 끊어, 같은 보정 입력을 넣었을 때 원래 블록과 양자화한 블록의 출력 차이를 줄이도록 반올림 방향과 스케일을 조정하는 방식이에요. 가중치를 가장 가까운 격자점으로 반올림하는 대신 올릴지 내릴지를 학습하는 AdaRound(2020)를 층에서 블록으로 넓힌 BRECQ(2021)가 대표이고, 원래 BRECQ는 출력 원소마다 손실 기울기의 제곱(대각 피셔)으로 무게를 줬어요. 실무에서는 그 무게를 빼고 평균 제곱 오차를 쓰는 경우가 많은데, 그러면 **블록 출력의 모든 원소가 같은 무게로 세어져서**, 하류에서 크게 증폭되는 원소와 거의 흔적을 남기지 않는 원소가 구별되지 않아요. [12-23](https://pheeree.github.io/2026/12/23/ptq4sam3d-boundary-tokens-instance-resolution/)

**혼합 정밀도 할당 (mixed-precision quantization, MPQ)** — 모든 가중치를 같은 비트로 내리는 대신, 단위(층·열 묶음·출력 채널)마다 비트폭을 달리 주되 평균 비트 수를 예산으로 묶는 양자화예요. 거의 모든 방법이 두 걸음으로 움직여요 — 단위마다 양자화로 얼마나 다치는지 점수를 매기고, 그 점수로 예산을 나눠요. 그래서 할당의 질은 점수(눈금)의 질이고, 점수를 *오차가 생긴 자리*에서 재는지 *하류로 흘러간 자리*에서 재는지가 갈래를 가릅니다. 계보는 헤시안 대각합으로 층별 비트를 정한 HAWQ(2019~2020)에서, 활성값 통계(SliM-LLM)·기울기 가중 재구성 오차(SignRoundV2)·다음 층 야코비안을 거친 응답(DepthQuant)으로 이어져요. 서로 다른 단위끼리 견주는 일이라 **단위마다 하류 전달 경로가 다르다**는 점이 국소 눈금의 약점이 돼요. [12-24](https://pheeree.github.io/2026/12/24/depthquant-observation-depth-comparison-axis/)

**활성 헤시안 (경험적 그람 행렬, activation Hessian)** — 층 $$Y = XW^\top$$에서 보정 입력 $$X$$로 만든 $$H = X^\top X$$예요. 가중치 행의 오차 $$e$$가 그 층 출력에 만드는 제곱 오차가 정확히 $$e^\top H e$$라서, 이 행렬은 출력 오차를 가중치 오차의 이차식으로 바꿔 주는 무게표 노릇을 해요. 대각 성분은 채널마다 활성값이 실어 나르는 에너지, 비대각 성분은 두 채널이 함께 움직이는 정도예요. $$H$$가 단위 행렬이면 이 식은 가중치 제곱 오차로 돌아가니, 가중치 공간의 오차 눈금은 "모든 채널이 똑같이, 서로 독립적으로 쓰인다"는 특수한 경우예요. 반쪽 제곱 출력 오차의 헤시안과 같아서 GPTQ 계열은 이 이름으로 부르고, SoScale·MacroFit은 스케일을 고르는 점수로, SALTQ는 학습할 열을 고르는 2차 모멘트로 써요. 대각만 쓰면 싸지만 채널 사이에서 오차가 더해지거나 상쇄되는 몫을 놓쳐요. [12-26](https://pheeree.github.io/2026/12/26/macrofit-weight-output-gauge-split-resolution/)

---

## 학습과 감독

무엇을 신호로 주어 모델을 움직이는가. 정답을 그대로 보여 주는 쪽부터, 맞았는지만 알려 주는 쪽, 학습 때만 쓸 수 있는 정보를 끼워 넣는 쪽까지 스펙트럼이 있어요. 이 줄기의 질문은 **그 신호가 실제로 무엇을 가르치는가**입니다.

**지도 미세조정 (supervised fine-tuning, SFT)** — 사전학습된 모델을 입력-정답 쌍으로 더 학습시켜 정답을 그대로 생성하게 하는 방식이에요. [11-12](https://pheeree.github.io/2026/11/12/critique-guided-distillation-what-transfers/)

**교사 강제 (teacher forcing)** — 다음 토큰을 예측시킬 때 모델이 앞서 낸 토큰 대신 정답(또는 참조 모델의) 앞 토큰을 입력으로 넣어 주는 방식이에요. 앞의 오차가 다음 입력으로 넘어가지 않으니, 스텝 하나의 예측 능력을 되먹임과 떼어 잴 수 있습니다. [10-09](https://pheeree.github.io/2026/10/09/pruning-representation-hierarchy-scorer-vs-generator/)

**노출 편향 (exposure bias)** — 자기회귀 모델을 정답 문장으로만 훈련하면, 정작 추론 시점에는 자기가 만든 (틀릴 수도 있는) 앞부분을 보고 다음을 이어야 해요. 훈련 때 본 적 없는 입력을 마주하는 셈이라 한 번 어긋나면 되돌아오기 어렵고 오차가 뒤로 갈수록 쌓입니다. 2015년의 scheduled sampling은 훈련 도중 정답 자리에 모델 자신의 출력을 조금씩 섞는 처방이었고, 온폴리시 증류는 아예 학생 출력 위에서만 가르치는 극단으로 같은 문제를 풀어요. [09-15](https://pheeree.github.io/2026/09/15/lgr-supervision-fidelity-decay-lookahead-reward/)

**검증 가능한 보상 강화학습 (RLVR)** — 사람이 매긴 선호나 학습된 보상 모델 대신, 정답을 기계적으로 검증할 수 있는 과제에서 맞았는지 틀렸는지만으로 보상을 주는 강화학습이에요. 수학 문제의 최종 답이나 코드의 테스트 통과 여부가 전형적인 신호입니다. 보상이 정확하다는 게 장점이고, 한 궤적에 하나씩만 나온다는 게 부담이에요 — 수백 수천 토큰을 쓴 풀이 하나에 숫자 하나가 돌아오니 그 숫자를 중간의 어느 선택에 얼마씩 나눠 줄지가 곧바로 문제가 됩니다. [09-12](https://pheeree.github.io/2026/09/12/opd-data-overfed-algorithm-starved/)

**어드밴티지 (advantage)** — 강화학습에서 지금 고른 행동이 그 상태의 평균적 가치보다 얼마나 나은지를 재는 양이에요. 증류에서는 교사 로그확률과 학생 로그확률의 차가 그 자리를 대신하는데, 값이 크면 교사가 그 토큰을 학생보다 훨씬 선호한다는 뜻이라 갱신 방향이 강해집니다. [09-17](https://pheeree.github.io/2026/09/17/opd-position-bias-trust-region-projection/)

**특권 정보 (privileged information, PI)** — 학습 때만 주어지고 시험 때는 주어지지 않는 정보예요. 정답이나 풀이가 그런 것이고요. Vapnik·Vashist의 LUPI(learning using privileged information)에서 온 말입니다. [11-12](https://pheeree.github.io/2026/11/12/critique-guided-distillation-what-transfers/)

**라벨 스무딩 (label smoothing)** — 원-핫 정답에 작은 확률을 덜어 전체 어휘에 고르게 나눠 주는 정규화예요. 모델이 지나치게 확신하는 것을 막습니다. [10-14](https://pheeree.github.io/2026/10/14/putri-structured-pruning-perplexity-vs-chance/)

---

## 측정과 눈금

같은 모델도 어떻게 재느냐에 따라 다르게 보여요. 이 줄기의 질문은 **지표가 무엇을 비추고 무엇을 못 비추는가**, 그리고 **눈금 자체가 어떻게 낡는가**입니다.

**퍼플렉시티 (perplexity, PPL)** — 모델이 실제 다음 토큰에 매긴 확률의 기하평균 역수예요(평균 음의 로그우도의 지수와 같습니다). 낮을수록 텍스트를 덜 놀라워한다는 뜻이고, 어휘에서 균등하게 찍으면 어휘 크기와 같은 값이 나와요. 토큰 단위 예측의 평균이라 **과제 수준의 판단을 직접 재지는 않습니다** — 이 간극이 압축 평가에서 되풀이 문제가 돼요. [10-14](https://pheeree.github.io/2026/10/14/putri-structured-pruning-perplexity-vs-chance/)

**pass@k** — 한 문항에 k개 샘플을 뽑았을 때 적어도 하나가 정답일 확률이에요. pass@1은 단일 샘플(또는 탐욕 출력)의 정답률이고, pass@k와 pass@1의 차이는 **정답이 분포 안에 있되 맨 위에 오지 않는 정도**를 보여 줍니다. [10-16](https://pheeree.github.io/2026/10/16/opd-survey-off-metric-loss-local-global/)

**로그우도 채점 (log-likelihood scoring)** — 객관식 문항에서 모델이 답을 직접 쓰게 하지 않고, 보기마다 그 보기 토큰의 로그 확률을 계산해 가장 큰 보기를 모델의 답으로 삼는 평가 방식이에요. 분포 전체 중 후보 몇 개의 **상대 순서만** 봅니다. 그래서 생성으로는 못 맞히는 문항도 선택형으로는 맞히는 일이 생겨요. [10-09](https://pheeree.github.io/2026/10/09/pruning-representation-hierarchy-scorer-vs-generator/)

**matching** — 압축본의 과제 성능 하락이 원본 대비 허용치(흔히 5%) 이내면 "맞췄다"로 세는 판정 단위예요. 허용치를 어디에 두느냐가 결론을 가릅니다. [12-12](https://pheeree.github.io/2026/12/12/llm-kick-perplexity-blind-task-ruler-net/)

**RULER** — 긴 문맥 모델의 실제 사용 가능 길이를 재는 합성 벤치마크예요. 바늘 찾기(NIAH)의 여러 변형, 변수 추적, 단어 빈도 추출, 질의응답 등 13개 과제로 이뤄집니다. [10-31](https://pheeree.github.io/2026/10/31/sparse-delta-memory-state-scaling/)

**코언의 카파 ($$\kappa$$)** — 두 판정자가 같은 대상에 매긴 라벨이 얼마나 일치하는지를, **우연히 맞을 확률을 빼고** 재는 값이에요. 1이면 완전 일치, 0이면 우연과 다를 바 없는 수준입니다. 0.77이면 실무에서 쓸 만한 일치로 보고 0.056이면 사실상 무작위인데, 같은 기준표를 쓰면서 판정 모델만 바꿨을 때 이 폭으로 떨어졌다면 일치를 만든 것이 기준표가 아니라 그 모델이었다는 뜻이 돼요. [09-17](https://pheeree.github.io/2026/09/17/opd-position-bias-trust-region-projection/)

**스피어만 순위 상관 (Spearman)** — 두 지표가 매기는 순위가 얼마나 같은지 보는 상관계수로, 값의 크기는 쓰지 않고 순서만 써요. +1이면 순위가 같고 0이면 무관, −1이면 정반대입니다. 비교 대상이 넷뿐이면 가능한 값이 몇 개 안 되어 우연히 큰 값이 나오기 쉬워요. [10-01](https://pheeree.github.io/2026/10/01/sae-benchmark-reliability-audit-decoder-permutation/)

**켄달 타우 ($$\tau$$)** — 두 순위에서 모든 쌍을 보고, 같은 방향으로 놓인 쌍과 반대로 놓인 쌍의 차를 전체 쌍 수로 나눈 값이에요. 동점이 있으면 보정판 $$\tau_b$$를 씁니다. [11-08](https://pheeree.github.io/2026/11/08/dipsvd-calibration-perplexity-gauge/)

**변동계수 (coefficient of variation, CV)** — 표준편차를 평균으로 나눈 값이라 점수의 크기가 다른 지표끼리 흔들림을 견줄 수 있어요. 다만 **평균이 0에 가까우면 작은 흔들림도 큰 비율이 되므로**, 점수 자체가 0 근처인 구간에서 변동계수가 뛰는 데는 그 사정이 섞여 있습니다. [10-01](https://pheeree.github.io/2026/10/01/sae-benchmark-reliability-audit-decoder-permutation/)

**분포 밖 (out-of-distribution, OOD)** — 학습 데이터와 다른 분포에서 온 평가 데이터예요. [10-21](https://pheeree.github.io/2026/10/21/strong-teacher-not-needed-distillation-pretraining/)

**메타평가·메타상관 (meta-evaluation, meta-correlation)** — 평가 지표 자체를 평가하는 일이에요. 보통은 지표 점수와 사람 판단의 상관을 재고, 그 상관이 높은 지표를 좋은 지표로 봅니다(WMT 번역 지표 공유과제가 2008년부터 해 온 방식). 메타상관은 한 단계 더 올라가, **두 가지 검증 방식이 매긴 지표 순위가 서로 얼마나 같은지**를 다시 상관으로 잰 값이에요. 그래서 메타상관이 높다는 것은 "지표들의 줄 세우기가 같다"는 뜻이지, 각 지표의 상관 크기까지 맞는다는 뜻은 아닙니다. [12-18](https://pheeree.github.io/2026/12/18/meta-judge-metric-family-meta-correlation/)

**QSNR (양자화 신호 대 잡음비)** — 원래 텐서의 원소 제곱합을, 원래 텐서와 양자화한 텐서의 차이의 제곱합으로 나눈 비를 데시벨로 적은 값이에요. 3 dB가 오르면 오차 에너지가 약 절반이 됩니다. 레이블 없이 텐서 하나로 계산되어 양자화 형식을 빠르게 견주는 데 쓰여요. 다만 제곱합이라 **큰 원소의 오차가 값을 지배하고**, 층 하나의 국소 오차라서 출력 수준의 손상과 비례하지 않을 수 있어요. [12-19](https://pheeree.github.io/2026/12/19/mxfp4-qsnr-ladder-resolution/)

**피셔 정보와 2차 근사 민감도 (Fisher information)** — 로그우도 기울기의 외적을 모델 자신의 출력 분포로 평균한 행렬이에요. 원래 모델과 조금 움직인 모델 사이의 KL 발산을 2차까지 전개하면 그 계수가 피셔 정보라서, 가중치 오차가 출력 분포를 얼마나 바꾸는지 레이블 없이 어림하는 데 쓰여요. 계보는 헤시안 대각으로 지울 가중치를 고른 Optimal Brain Damage(1989)·비대각까지 쓴 Optimal Brain Surgeon(1993)에서, 층별 헤시안으로 비트를 나눈 HAWQ(2019~2021)를 거쳐 피셔로 텐서별 형식을 고르는 할당기로 이어져요. 기울기를 코퍼스 정답으로 계산하면 경험적 피셔, 모델 분포에서 뽑은 토큰으로 계산하면 참 피셔이고 둘은 다를 수 있어요. 실제로는 텐서 사이 블록을 버리는 근사를 얹어 텐서별 점수의 합으로 쓰는데, **같은 텐서 안에서 형식을 견줄 때와 텐서 사이에서 비트를 나눌 때** 근사의 영향이 달라요. [12-22](https://pheeree.github.io/2026/12/22/hw-aware-quant-fisher-gauge-comparison-axis/)

**맥니마 검정 (McNemar's test)** — 같은 문항 묶음에 두 시스템(또는 두 설정)이 매긴 맞음·틀림을 짝지어, **둘이 엇갈린 문항만으로** 차이를 검정하는 방법이에요. 한쪽만 맞힌 문항 수를 $$b$$, 다른 쪽만 맞힌 수를 $$c$$라 하면 통계량은 $$(b-c)^2/(b+c)$$이고(연속성 보정판은 분자에서 1을 뺍니다), 둘 다 맞히거나 둘 다 틀린 문항은 쓰지 않아요. 문항 난이도가 짝 안에서 상쇄되니 같은 정확도 차이라도 두 정확도의 표준오차를 따로 보는 것보다 훨씬 예민합니다. 1947년 Quinn McNemar가 짝지은 비율의 차를 검정하려고 제안했어요. [12-25](https://pheeree.github.io/2026/12/25/solm-aggregation-dilution-centroid-gauge/)

**묶음 사이 상관과 묶음 안 상관 (생태학적 상관, ecological correlation)** — 자료가 몇 개의 묶음(지역·모델 계열·양자화 방식)으로 나뉠 때, 묶음의 평균끼리 낸 상관과 한 묶음 안에서 낸 상관은 서로 다른 양이에요. 크기도 다르고 부호가 반대일 수도 있어요. 1950년 W. S. Robinson이 주 단위 상관으로 개인의 행동을 짐작하면 틀린다는 것을 보이며 붙인 이름이고, 묶음을 합치면 관계가 뒤집히는 심슨의 역설과 이웃한 개념이에요. 눈금을 검증할 때 자주 걸려요. 서로 다른 방식들을 한데 모아 낸 상관이 높으면 **방식을 고르는 데는** 쓸 수 있지만, **한 방식을 개선했을 때** 성능이 따라 오르는지는 묶음 평균을 뺀 상관을 따로 내야 알 수 있어요. [12-27](https://pheeree.github.io/2026/12/27/leech-world-model-between-within-arm-gauge/)

**인증서 (certificate)** — 어떤 양이 정해진 값을 넘지 않는다(또는 밑돌지 않는다)는 것을, 그 양을 직접 재지 않고 **증명된 부등식으로** 보여 주는 계산값이에요. 상관으로 검증한 눈금은 틀리는 경우가 있지만, 인증서는 가정과 구현이 맞는 한 틀리지 않아요. 대신 두 가지를 따로 물어야 해요. 하나는 **얼마나 느슨한가**(최악의 경우를 기준으로 삼아 실제보다 몇 배 크게 잡히기 쉬워요), 다른 하나는 **무엇에 대한 보증인가**예요. 고정점의 변위나 유지한 어텐션 질량처럼 중간 단계의 양을 보증해도, 그 뒤의 과제 성능은 보증 밖에 있어요. 확률적 보증은 "언제나"를 "정해진 확률로"로 바꿔 느슨함을 줄인 판이에요. [09-08](https://pheeree.github.io/2026/09/08/mondeq-quantization-margin-certificate/) · [12-28](https://pheeree.github.io/2026/12/28/penumbra-mass-certificate-check-resolution/)

**PSNR·SSIM·LPIPS (복원 화질 지표)** — 복원한 이미지를 정답 이미지와 견주는 세 가지 점수예요. **PSNR**은 픽셀 차이의 평균 제곱을 데시벨로 적은 값이라 클수록 가깝고, 흐릿하게 평균을 내 버린 이미지에 후해요. **SSIM**(2004)은 밝기·대비·국소 구조가 얼마나 닮았는지를 0~1로 재요. **LPIPS**(2018)는 사전학습된 신경망의 특징 공간에서 거리를 재는 값이라 작을수록 사람 눈에 가깝다고 보고, 결이 살아 있는지에 민감해요. 셋이 늘 같은 순서를 내지는 않아요. Blau와 Michaeli(2018)는 왜곡(PSNR 쪽)과 지각 품질(LPIPS·FID 쪽)을 동시에 최적으로 만들 수 없다는 상충을 보였고, 그래서 한 방법이 PSNR로는 원본을 넘고 LPIPS로는 원본보다 나쁜 일이 생겨요. 생성 모델에서는 정답 이미지 대신 실제 이미지 분포와의 거리인 **FID**를 쓰는데, 표본 수에 따라 편향이 달라져 1점 안쪽의 차이는 읽기 어려워요. [12-29](https://pheeree.github.io/2026/12/29/trecq-dm-transition-risk-cross-term-gauge/)

---

## 표상과 해석

모델 안에서 무엇이 어떻게 적혀 있는가. 활성화 벡터를 뜯어 부품으로 나누려는 시도와, 두 모델의 내부가 같은지 재려는 시도가 이 줄기에 있어요. 질문은 **그 부품이 진짜 단위인가**입니다.

**희소 오토인코더 (sparse autoencoder, SAE)** — 신경망 내부의 활성화 벡터를 원래 차원보다 훨씬 넓은 사전으로 펼친 뒤 다시 원래 차원으로 되돌리도록 학습시키되, 펼친 단계에서 소수의 축만 켜지도록 강제하는 구조예요. 인코더가 펼치고 디코더가 되돌리며, 각 특징의 정체성은 **디코더 쪽 열벡터의 방향**이 나릅니다. 이 분업을 붙들고 있어야 결과를 읽을 수 있어요 — 인코더는 어느 특징이 켜질지를, 디코더는 켜진 특징이 무슨 방향인지를 정하니까요. [09-24](https://pheeree.github.io/2026/09/24/sae-unstable-features-reproducible-subspaces/)

**$$L_0$$와 사전 크기 $$D$$** — $$L_0$$는 활성값 벡터에서 0이 아닌 원소의 개수로, 토큰 하나를 설명하는 데 부품 몇 개를 썼는지를 세요. 미분이 안 되므로 학습에서는 통상 $$L_1$$ 페널티로 대리하거나 TopK처럼 상위 $$k$$개만 남기는 하드 제약으로 겁니다. 사전 크기 $$D$$는 고를 수 있는 부품의 총수고요. 둘은 서로를 밀어내요 — 부품을 적게 쓰려면 부품 종류가 많아야 하고, 종류가 많아지면 어느 것을 썼는지 적는 비용이 오릅니다. [09-28](https://pheeree.github.io/2026/09/28/mdl-sae-description-length-independent-additivity/)

**설명분산 (explained variance, EV)** — SAE가 복원한 벡터가 원래 활성화 벡터의 변동을 얼마나 되살리는지를 0과 1 사이로 잰 값이에요. 1이면 완벽 복원, 0이면 평균만큼도 못 맞힌 것입니다. "사전이 정보를 잃지 않았는가"의 최소 요건으로 쓰이는데, **잘 복원한다고 그 부품들이 의미 있는 단위라는 보장은 없다**는 점이 이 분야의 상시 긴장이에요. [09-24](https://pheeree.github.io/2026/09/24/sae-unstable-features-reproducible-subspaces/)

**자동 해석 (automatic interpretability)** — 특징이 강하게 켜진 예문들을 언어모델에게 보여 주고 "이 특징은 무엇에 반응하는가"를 한 문장으로 적게 한 뒤, 그 설명만 가지고 다른 예문에서 이 특징이 켜질지 맞히게 해 정확도를 점수로 매기는 파이프라인이에요. 사람 손을 덜어 주는 대신, **규칙성만 있으면 그럴듯한 설명이 붙는다**는 취약점이 이 방식의 상수입니다. [09-24](https://pheeree.github.io/2026/09/24/sae-unstable-features-reproducible-subspaces/)

**RAVEL 인과 편집** — 개체의 속성 하나만 바꾸고 나머지는 그대로 두는 개입이 성공하는지를 재는 벤치마크예요. 어떤 도시의 "나라" 속성만 바꾸고 "언어" 속성은 유지되게 개입할 수 있는가 하는 식이고요. SAE 특징이 진짜 인과 단위라면 특징 하나를 건드려 속성 하나만 움직일 수 있어야 하므로, 해석가능성 주장에 가장 가까운 시험대예요. [09-29](https://pheeree.github.io/2026/09/29/sae-sanity-checks-random-baseline/)

**엔트로피와 설명 길이** — 어떤 값이 분포 $$p$$를 따라 나타날 때, 그 값을 평균적으로 가장 짧게 적는 부호의 길이가 엔트로피 $$H(p) = -\sum_z p(z) \log_2 p(z)$$예요. 자주 나오는 값에 짧은 부호를, 드문 값에 긴 부호를 주면 도달하는 하한이라는 뜻입니다. 그래서 "설명 길이"를 실제로 계산할 때는 특징마다 얼마나 자주 어떤 값으로 켜지는지를 세어 이 식에 넣어요. [09-28](https://pheeree.github.io/2026/09/28/mdl-sae-description-length-independent-additivity/)

**CKA (Centered Kernel Alignment)** — 두 표상 집합이 표본들 사이의 관계를 얼마나 같게 그리는지 재는 0~1 사이의 유사도예요. Kornblith 외(2019)가 신경망 표상 비교에 들여왔습니다. [11-06](https://pheeree.github.io/2026/11/06/reef-fingerprint-outlives-function/)

**디코더 코사인 매칭** — 두 SAE가 같은 개념을 배웠는지 확인할 때, 특징의 인덱스는 학습마다 뒤섞이므로 이름으로는 맞출 수 없고 **디코더 열벡터의 방향을** 견줘요. 열벡터를 단위 길이로 정규화해 두면 코사인 유사도가 내적과 같아지고, 두 방향이 이루는 각이 작을수록 1에 가깝습니다. 임계값을 넘으면 "같은 특징"으로 세는데, 그 임계값이 얼마여야 하는가는 **관행으로 정해져 있을 뿐 원리로 정해져 있지 않아요**. [09-24](https://pheeree.github.io/2026/09/24/sae-unstable-features-reproducible-subspaces/)

**재매개변수화 (reparameterization)** — 모델이 계산하는 함수는 그대로 두고 가중치만 다른 값으로 바꾸는 변환이에요. 뉴런의 순서를 바꾸는 순열, 한 층을 $$s$$로 나누고 다음 층에 $$s$$를 곱하는 채널 배율, 표상 공간의 회전이 대표적이에요. SmoothQuant와 AWQ의 준비 단계도 채널 배율을 옮기는 재매개변수화예요. 함수가 같아도 가중치나 중간 활성값의 좌표에서 계산하는 양(노름, 기울기 크기, 은닉 상태의 코사인, 2차 모멘트의 고유값)은 달라질 수 있어서, 눈금이 함수를 재는지 좌표를 재는지 가리는 대조군으로 쓸 수 있어요. [11-07](https://pheeree.github.io/2026/11/07/slicegpt-low-variance-directions-gauge/) · [01-01](https://pheeree.github.io/2027/01/01/same-function-different-edits-coordinate-gauge/)

---

## 모델 구조

압축이 무엇을 건드리는지 읽으려면 건드려지는 물건의 모양을 알아야 해요. 이 줄기는 그 최소한의 배경입니다.

**GQA (Grouped-Query Attention)** — 쿼리 헤드 여러 개가 키·값 투영 하나를 공유하도록 묶는 어텐션이에요. "32/8"은 쿼리 헤드 32개와 키·값 헤드 8개, 곧 네 쿼리가 한 그룹이라는 뜻입니다. [10-14](https://pheeree.github.io/2026/10/14/putri-structured-pruning-perplexity-vs-chance/)

**KV 캐시** — 자기회귀 생성에서 이미 처리한 토큰들의 키(K)·값(V) 벡터를 층마다 저장해 두는 메모리예요. 다음 토큰을 만들 때 다시 계산하지 않고 읽어 쓰며, 생성이 길어질수록 선형으로 커집니다. [10-18](https://pheeree.github.io/2026/10/18/kvarn-kv-cache-error-accumulation-token-scale/)

**전문가 혼합 (mixture of experts, MoE)** — 한 레이어의 피드포워드 블록을 여러 개의 작은 블록(전문가)으로 쪼개 두고, 라우터가 토큰마다 그중 몇 개만 골라 통과시키는 구조예요. 파라미터 총량은 크게 유지하면서 토큰 하나당 실제 연산은 작게 가져가려는 설계고, 대신 "어느 전문가가 필요할지"가 실행 시점까지 정해지지 않아요. 가중치 전체는 여전히 어딘가에 놓여 있어야 하므로, 메모리가 넉넉하지 않은 기기에서는 연산이 아니라 **가중치의 이동**이 비용의 중심이 됩니다. [09-26](https://pheeree.github.io/2026/09/26/freetoken-bandwidth-adaptive-edge-moe-serving/)

**GLU (Gated Linear Unit)** — 입력을 두 행렬로 각각 투영해 한쪽에 활성화 함수를 씌운 뒤 원소별로 곱하고, 다시 하향 투영하는 FFN 구조예요. 한쪽 갈래가 다른 갈래의 통과량을 조절하는 문 구실을 합니다. [10-16](https://pheeree.github.io/2026/10/16/slimmoe-staged-pruning-distillation/)

**RMSNorm** — 벡터를 원소 제곱평균의 제곱근으로 나눠 크기를 맞추는 정규화예요. 학습 가능한 스케일 $$\gamma$$를 곱하면 정규화 뒤의 크기를 모델이 조절할 수 있습니다. 단위 L2 정규화와 달리 결과 노름이 대략 $$\sqrt{d}$$가 돼요. [10-30](https://pheeree.github.io/2026/10/30/hippocampal-linear-attention-write-time-surprise/)

**top-K와 top-p, 그리고 지지집합** — top-K는 확률이 높은 순으로 K개 후보만 남기는 것이고, top-p는 확률을 큰 것부터 더해 누적이 $$p$$를 넘는 지점까지만 남기는 것이에요. 앞쪽은 개수를 고정하고 뒤쪽은 질량을 고정한다는 차이가 있어서, 모델이 확신할 때는 top-p 쪽이 후보를 더 좁게 잡습니다. 지지집합(support)은 확률이 0이 아닌 점들의 집합을 뜻하고요. 잘라 낸 뒤 남은 후보들의 확률 합이 1이 아니게 되므로 다시 1로 맞추는 재정규화가 따라붙어요. [09-18](https://pheeree.github.io/2026/09/18/opd-local-support-matching-failure-modes/)

**어텐션 싱크 (attention sink)** — 내용과 무관하게 첫 토큰이나 구두점 같은 몇몇 토큰에 어텐션 점수가 크게 몰리는 현상, 또는 그 토큰이에요. 소프트맥스는 점수의 합이 1이어야 해서 "아무것도 보지 않음"을 고를 수 없으므로, 헤드가 값 벡터가 작은 토큰에 질량을 몰아 출력에 거의 영향을 주지 않는 쪽으로 학습된다는 설명이 널리 쓰여요. 이 토큰들은 쿼리·키·값의 노름이 유난히 작게 나타나는 경우가 많아서, 여러 토큰이 양자화 범위를 나눠 쓰는 방식에서는 범위를 넓히는 쪽으로 작용하고, 손상되면 어텐션 분포 전체가 흔들려요. 그래서 KV 캐시 양자화는 이 토큰을 고정밀로 따로 두거나 노름 차이를 맞추는 식으로 다뤄요. [11-11](https://pheeree.github.io/2026/11/11/kvquant-kv-cache-scaling-granularity/) · [12-20](https://pheeree.github.io/2026/12/20/oscar-kv-cache-gauge-ladder-skipped-rung/)

**추측 디코딩 (speculative decoding)** — 작은 초안 모델이 다음 토큰 여러 개를 먼저 제안하고, 큰 목표 모델이 그 후보들을 순전파 한 번에 함께 검증해 맞는 앞부분만 받아들이는 생성 방식이에요. 받아들이는 규칙을 목표 모델의 분포에 맞게 짜면 출력 분포는 목표 모델 혼자 생성할 때와 같아요(Leviathan 외 2023, Chen 외 2023). 한 걸음에 토큰 하나를 만들 때는 가중치를 읽는 메모리 대역폭이 속도를 정하는데, 후보 여러 개를 한 번에 검증하면 가중치 한 번 읽기를 여러 토큰이 나눠 써서 행렬-벡터 곱이 행렬-행렬 곱이 되고 대역폭에 여유가 생겨요. 후보를 나무 모양으로 펼쳐 한 번에 검증하는 토큰 수를 늘리는 갈래(SpecInfer, Medusa, EAGLE)가 이어졌어요. [12-30](https://pheeree.github.io/2026/12/30/queso-recovery-test-set-resolution/)

**회전 위치 임베딩 (RoPE, rotary position embedding)** — 쿼리와 키의 좌표를 두 개씩 짝지어 토큰의 위치 번호에 비례하는 각도만큼 돌리는 위치 표현이에요(Su 외 2021). 쌍마다 도는 속도가 달라서 빠른 쌍은 가까운 거리를, 느린 쌍은 먼 거리를 구별해요. 쿼리와 키의 내적에는 두 각도의 차이만 남으므로, 정확한 산술에서는 첫 토큰의 번호를 몇으로 시작하든 어텐션이 같아요. 키를 돌린 뒤에 양자화하면 반올림 격자가 키와 함께 돌지 않아 이 성질이 깨지고, 돌리기 전에 양자화하면 유지돼요. 다만 유지된다는 것과 원래 모델과의 어긋남이 작다는 것은 별개예요. [11-11](https://pheeree.github.io/2026/11/11/kvquant-kv-cache-scaling-granularity/) · [12-31](https://pheeree.github.io/2026/12/31/rope-key-quantization-harmonics-origin-gauge/)
