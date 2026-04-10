# A/B Test Analyzer - Statistical Methodology Guide

## 📚 핵심 원칙: 데이터가 검정 방법을 결정한다

이 스킬의 가장 중요한 설계 원칙은 **데이터의 특성에 맞는 검정 방법을 자동으로 선택**하는 것입니다.
사용자가 통계학 배경 없이도 올바른 분석을 할 수 있도록 설계했습니다.

---

## 🔍 데이터 타입 진단 로직

### 1. 이진형 (Binary) 지표
**특징**: 0 또는 1의 두 가지 값만 존재

**예시**:
- 구매 여부 (구매/미구매)
- 클릭 여부 (클릭/미클릭)
- 가입 여부 (가입/미가입)
- 특정 행동 완료 여부

**코드 진단**:
```python
if unique_values in {0, 1} and all values are integers:
    metric_type = "binary"
```

---

### 2. 연속형 (Continuous) 지표
**특징**: 넓은 범위의 숫자 값, 특히 매출이나 시간처럼 양적 속성

**예시**:
- 사용자당 매출 (ARPU)
- 세션 체류시간
- 페이지뷰 수
- 전환 금액

**코드 진단**:
```python
if data contains floating point values or various magnitudes:
    metric_type = "continuous"
```

---

### 3. 비율형 (Ratio) 지표
**특징**: 0의 비율이 높은 연속형 데이터 (Zero-Inflated)

**예시**:
- 사용자당 매출 (많은 사용자가 구매하지 않음 = 0)
- 월 구독료 (대부분이 0, 일부만 결제)
- 애드온 구매액 (대부분 미구매)

**코드 진단**:
```python
if continuous and zero_ratio > 30%:
    metric_type = "ratio"
```

---

## ✅ 통계 검정 방법 선택 알고리즘

### 이진형 지표 분석

#### Step 1: 소표본 체크
```
Chi-squared 검정의 전제: 모든 셀의 기댓값 ≥ 5

만약 기댓값 < 5인 셀이 20% 이상:
    ➜ Fisher's Exact Test 사용
else:
    ➜ Chi-squared Test 사용
```

**기댓값 계산**:
```
E_ij = (행 합계 × 열 합계) / 전체 합계
```

#### Step 2: 효과 크기 계산
**Cramér's V**:
```
V = √(χ² / (n × (min(r,c)-1)))

- 0 ~ 0.1: 미미한 효과
- 0.1 ~ 0.3: 작은 효과
- 0.3 이상: 중간 이상의 효과
```

#### Step 3: 신뢰구간
**율 차이에 대한 95% 신뢰구간**:
```
(p_B - p_A) ± z_{0.975} × SE
SE = √(p_A(1-p_A)/n_A + p_B(1-p_B)/n_B)
```

---

### 연속형 지표 분석

#### Step 1: 정규성 검정 (Shapiro-Wilk)
```
H0: 데이터가 정규분포를 따른다
H1: 데이터가 정규분포를 따르지 않는다

if p_value < 0.05:
    데이터는 비정규분포
else:
    데이터는 정규분포로 간주
```

**주의**: 표본이 매우 크면 (n > 5000) Shapiro-Wilk이 작은 편차도 유의미하게 판단할 수 있으므로, 
실제 분포의 모양도 함께 확인해야 합니다.

#### Step 2: 등분산 검정 (Levene)
```
H0: 두 그룹의 분산이 같다
H1: 두 그룹의 분산이 다르다

if p_value < 0.05:
    분산이 다르다 (이분산)
else:
    분산이 같다 (등분산)
```

#### Step 3: 검정 방법 선택 트리
```
Is Normal?
├─ YES
│  └─ Equal Variance?
│     ├─ YES → Independent t-test
│     └─ NO  → Welch's t-test (개선된 t-test)
│
└─ NO  → Mann-Whitney U Test (비모수 검정)
```

#### Step 4: 효과 크기

**Cohen's d** (파라메트릭 검정용):
```
d = (μ_B - μ_A) / σ_pooled

σ_pooled = √(((n_A-1)σ_A² + (n_B-1)σ_B²) / (n_A + n_B - 2))

해석:
- |d| < 0.2: 미미한 효과
- 0.2 ≤ |d| < 0.5: 작은 효과
- 0.5 ≤ |d| < 0.8: 중간 효과
- |d| ≥ 0.8: 큰 효과
```

**r** (비모수 검정용):
```
r = Z / √N
(Z: 표준정규분포값, N: 전체 표본 크기)

해석: 위와 동일
```

#### Step 5: 신뢰구간
```
(μ_B - μ_A) ± t_critical × SE

SE = √(σ_A²/n_A + σ_B²/n_B)
```

---

### 비율형 (Zero-Inflated) 지표 분석

Two-Part Model을 사용합니다:

#### Part 1: 0 여부 비교 (Conversion)
```
변환: y_i ∈ {0, 1} to (y_i > 0)
검정: Fisher's Exact 또는 Chi-squared
→ 결과 해석: "구매 가능성이 X% 증가"
```

#### Part 2: 0 제외 후 연속형 (Amount)
```
필터: y_i > 0인 데이터만 사용
검정: Mann-Whitney U 또는 t-test
→ 결과 해석: "구매자의 평균 구매액이 Y% 증가"
```

#### 최종 결론
```
Overall Effect = Part1 Effect × Part2 Effect
(예: 구매율 20% ↑ × 구매액 15% ↑ = 약 38% 매출 증가)
```

---

## 🛡️ 실험 유효성 검증

### 1. SRM (Sample Ratio Mismatch) 검사
```
설계: A/B = 50/50 기대
실제: 확인된 비율과 비교

Chi-squared Test:
H0: 실제 비율 = 설계 비율

p < 0.05 시 주의:
- 트래픽 할당 로직 버그 가능성
- 사용자 탈락의 그룹 차이
- 쿠키 샘플링 문제
```

### 2. Novelty/Primacy Effect 탐지
```
초기 vs 후기 효과 비교:
relative_change = |late_effect - early_effect| / |early_effect|

if relative_change > 15% and early_effect > late_effect:
    Novelty Effect 의심
    → 더 긴 실험 기간 권장
```

### 3. 이상치 (Outlier) 검사
```
IQR 방법:
이상치 = (Q1 - 1.5×IQR, Q3 + 1.5×IQR) 범위 밖

만약 이상치 > 5%:
    데이터 품질 검토 필요
```

---

## 📊 다중 비교 보정 (Multiple Testing Correction)

여러 지표를 동시에 분석할 때 위양성 가능성이 증가합니다.

### Bonferroni 보정
```
각 검정의 유의수준 = α / k
여기서 k = 검정 횟수

예: α=0.05, k=3인 경우
    각 검정: 0.05 / 3 ≈ 0.0167
```

### FDR (False Discovery Rate)
```
위양성 비율을 k% 이하로 제어
일반적으로 Bonferroni보다 덜 보수적
```

---

## 📈 Power Analysis (사전 샘플 크기 계산)

### 이진형 지표
```python
필요 표본 크기 = ((z_α + z_β)² × (p₁(1-p₁) + p₂(1-p₂))) / (p₂ - p₁)²

매개변수:
- z_α: 유의수준에 따른 표준정규값 (α=0.05 → 1.96)
- z_β: 파워에 따른 표준정규값 (power=0.8 → 0.84)
- p₁: 기존 전환율
- p₂: 목표 전환율
```

### 연속형 지표
```python
필요 표본 크기 = ((z_α + z_β)² × 2σ²) / (μ₂ - μ₁)²

매개변수:
- σ: 표준편차
- μ₁: 기존 평균
- μ₂: 목표 평균
```

---

## 🎯 의사결정 기준

### 통계적 유의성 + 실질적 유의성

| p-value | Effect Size | 권고 |
|---------|------------|------|
| < 0.05 | 큼 (d > 0.5) | ✅ GO |
| < 0.05 | 작음 (d < 0.2) | ⚠️ CONTINUE (더 큰 표본) |
| ≥ 0.05 | - | ❌ NO-GO |

---

## 📚 참고 문헌

1. **Cohen, J.** (1988). *Statistical Power Analysis for the Behavioral Sciences* (2nd ed.). Lawrence Erlbaum Associates.

2. **Fay, M. P., & Proschan, M. A.** (2010). Wilcoxon–Mann–Whitney or t-test? On assumptions for hypothesis tests and multiple interpretations of decision rules. *Statistics surveys*, 4, 1.

3. **Fisher, R. A.** (1935). The design of experiments. Oliver & Boyd.

4. **Evan Miller's Blog**: "How Not to Run an A/B Test" - 실무 권장사항
   https://www.evanmiller.org/

5. **scipy.stats Documentation**
   https://docs.scipy.org/doc/scipy/reference/stats.html

---

## 🔧 구현 가이드

### 빠른 시작
```python
from analyzer import ABTestAnalyzer

analyzer = ABTestAnalyzer(alpha=0.05, verbose=True)
result = analyzer.analyze(control_data, treatment_data)
```

### 결과 해석
```python
if result['is_significant']:
    print(f"✅ {result['effect_size_name']}: {result['effect_size']:.3f}")
else:
    print("❌ No significant difference detected")
```

### CSV에서 직접 분석
```python
import pandas as pd

df = pd.read_csv('ab_test_data.csv')
control = df[df['group'] == 'A']['metric'].values
treatment = df[df['group'] == 'B']['metric'].values

result = analyzer.analyze(control, treatment)
```

---

**Version**: 1.0.0  
**Last Updated**: 2024-01-15
