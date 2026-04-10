# Kangmin Data Skills

Production-Ready Data Analysis Skills for Claude Copilot.

[한국어 버전](#한국어-소개) | [English](#english-introduction)

---

## English Introduction

### About This Repository

**kangmin-data-skills** is a collection of professional-grade data analysis skills designed for Claude Copilot users. Each skill is built with real-world production requirements in mind, not just tutorials.

**Philosophy**: Data determines the methodology. Users don't need statistical backgrounds to get correct analysis.

### Available Skills

#### 🔬 **A/B Test Analyzer** (v1.0.0)
*Production-ready A/B testing analysis with automatic statistical test selection*

- **What it does**: Analyzes A/B test results end-to-end (design → execution monitoring → post-analysis → decision-making)
- **Key feature**: Automatically selects the right statistical test based on your data type
- **Supports**: Binary metrics (conversion rates), continuous metrics (revenue, time), and ratio metrics (ARPU)

**Supported Test Methods**:
| Data Type | Condition | Test Method | Effect Size |
|-----------|-----------|------------|------------|
| **Binary** | Basic | Chi-squared | Cramér's V |
| Binary | Small sample | Fisher's exact | Cramér's V |
| Binary | 3+ groups | Chi-squared + Bonferroni | Cramér's V |
| **Continuous** | Normal + Equal variance | Independent t-test | Cohen's d |
| Continuous | Normal + Unequal variance | Welch's t-test | Cohen's d |
| Continuous | Non-normal | Mann-Whitney U | r |
| **Ratio** | Zero-inflated | Two-part model | Mixed |

### Installation

```bash
# Via Claude Copilot marketplace
/plugins add FASTriver0714/kangmin-data-skills

# Or manually clone
git clone https://github.com/FASTriver0714/kangmin-data-skills.git
```

### Quick Start

#### 1. Pre-Experiment Design (Power Analysis)

```
@ab-test-analyzer: I want to improve conversion rate from 5% to 6%.
Daily traffic: 10,000 users.
Timeline: 2 weeks.

What sample size do I need?
```

**Output**: Required sample size, expected experiment duration, detectable effect size

#### 2. Post-Experiment Analysis

```
@ab-test-analyzer: Analyze my A/B test results.

Control: 80 conversions / 5,000 users
Treatment: 105 conversions / 5,000 users

What should I do?
```

**Output**: 
- Statistical test (Chi-squared selected + reason)
- p-value, confidence interval, effect size
- Business impact (yearly revenue projection)
- Go/No-Go recommendation

#### 3. Revenue Metric Analysis (Zero-Inflated Data)

```
@ab-test-analyzer: I have revenue data with lots of zeros.

Data: group (A, B), revenue (with many 0s)
Format: sample_data.csv

Analyze the impact of new UI on user revenue.
```

**Output**:
- Two-part analysis: conversion rate ↑ X% + purchase amount ↑ Y%
- Comprehensive report with visualizations

---

## 한국어 소개

### 이 리포지토리에 대해

**kangmin-data-skills**는 Claude Copilot 사용자를 위한 실무급 데이터 분석 스킬 모음입니다. 각 스킬은 튜토리얼이 아닌 프로덕션 환경의 실제 요구사항에 맞게 설계되었습니다.

**설계 철학**: 데이터가 분석 방법을 결정한다. 사용자가 통계학 배경 없어도 올바른 분석이 가능하도록.

### 포함된 스킬

#### 🔬 **A/B Test Analyzer** (v1.0.0)
*자동 통계 검정 선택으로 실무급 A/B 테스트 분석*

- **기능**: A/B 테스트의 전체 라이프사이클 분석 (사전 설계 → 실행 모니터링 → 사후 분석 → 의사결정)
- **핵심 특징**: 데이터 특성에 맞게 자동으로 최적의 통계 검정 선택
- **지원**: 이진형 지표(전환율), 연속형 지표(매출, 시간), 비율형 지표(ARPU)

### 설치 방법

```bash
# Claude Copilot 마켓플레이스에서
/plugins add FASTriver0714/kangmin-data-skills

# 또는 직접 클론
git clone https://github.com/FASTriver0714/kangmin-data-skills.git
```

### 빠른 시작

#### 1. 실험 사전 설계 (표본 크기 계산)

```
@ab-test-analyzer: 현재 구매 전환율이 5%인데, 6%로 개선하고 싶어.
일일 트래픽: 10,000명
실험 기간: 2주 예정

필요한 표본 크기를 계산해줄 수 있나?
```

**결과**: 필요 표본 크기, 예상 실험 기간, 통계적 파워

#### 2. 실험 완료 후 분석

```
@ab-test-analyzer: 3주간 진행한 A/B 테스트 결과분석해줄 수 있나?

컨트롤 그룹: 구매 80명 / 5,000명
변형 그룹: 구매 105명 / 5,000명

어떻게 판단해야 할까?
```

**결과**:
- 통계 검정 방법 선택 (Chi-squared 테스트 + 선택 근거)
- p-value, 신뢰구간, 효과 크기
- 비즈니스 임팩트 (연간 환산 매출 증대)
- Go/No-Go 판단

#### 3. 매출 지표 분석 (0이 많은 데이터)

```
@ab-test-analyzer: 신규 UI 개선이 사용자 매출에 미친 영향을 분석해줄 수 있나?

데이터: group (A, B), revenue (0이 많음)
형식: sample_data.csv

Two-part 모델로 분석해줄 수 있나?
```

**결과**:
- Part 1: 구매 여부 비교 (구매율 X% ↑)
- Part 2: 구매액 비교 (구매액 Y% ↑)
- 종합 리포트 및 시각화

---

## 📚 A/B Test Analyzer - 기능 설명

### 4가지 단계 분석

#### 1️⃣ 실험 설계 (Pre-Test)
- 표본 크기 계산 (Power Analysis)
- 필요 실험 기간 추정
- A/A 테스트 가이드

#### 2️⃣ 자동 검정 선택
데이터를 먼저 진단하고 적절한 검정을 자동 선택:

- **이진형** (전환율, 클릭률)
  - 기본: Chi-squared test
  - 소표본: Fisher's exact test

- **연속형** (매출, 체류시간)
  - 정규 + 등분산: t-test
  - 정규 + 이분산: Welch's t-test
  - 비정규: Mann-Whitney U test

- **비율형** (ARPU, 0이 많은 데이터)
  - Two-part model: 0 비율 비교 + 0 제외 후 연속형 검정

#### 3️⃣ 유효성 검증
- SRM (Sample Ratio Mismatch) 체크
- Novelty/Primacy Effect 탐지
- 이상치 검출
- 세그먼트별 분석

#### 4️⃣ 의사결정 지원
- 통계적 유의성 + 실질적 유의성 구분
- Go/No-Go 추천
- 비즈니스 임팩트 예측
- 마크다운 리포트 + 시각화 자동 생성

### 출력 리포트 구성

1. **Executive Summary** — 한 줄 결론
2. **실험 설계 요약** — 표본, 기간, 지표
3. **데이터 품질 검증** — SRM, 이상치 등
4. **선택된 검정 방법** — 방법 + 선택 근거
5. **통계 결과** — p-value, 신뢰구간, 효과 크기
6. **시각화** — 비교 바차트, 신뢰구간 플롯
7. **세그먼트 분석** — 디바이스, 유저 타입별
8. **비즈니스 임팩트** — 연간 매출 환산
9. **권고사항** — 다음 단계

---

## 📂 디렉토리 구조

```
kangmin-data-skills/
├── README.md                  # 이 파일
├── LICENSE                    # MIT License
├── marketplace.json           # 플러그인 마켓플레이스 메타데이터
├── .gitignore                
└── skills/
    └── ab-test-analyzer/
        ├── SKILL.md           # 스킬 설명 (트리거 키워드 포함)
        ├── scripts/
        │   ├── analyzer.py           # 메인: 데이터 진단 → 검정 선택 → 실행
        │   ├── power_analysis.py     # 표본 크기/파워 분석
        │   ├── validity_checks.py    # SRM, novelty effect 검사
        │   └── report_generator.py   # 리포트 + 시각화 생성
        ├── references/
        │   └── methodology.md        # 통계 방법론 + 검정 선택 로직
        └── sample_data/
            ├── conversion_test.csv   # 이진형 지표 샘플
            └── revenue_test.csv      # 연속형 지표 샘플
```

---

## 🛠️ 기술 스택

- **Python 3.8+**
- **scipy**: 통계 검정 (stats)
- **numpy**: 수치 계산
- **pandas**: 데이터 처리
- **matplotlib / seaborn**: 시각화

### 의존성 설치

```bash
pip install numpy pandas scipy matplotlib seaborn
```

---

## 📖 사용 예시

### Python 스크립트로 직접 사용

```python
from scripts.analyzer import ABTestAnalyzer
import pandas as pd

# 데이터 로드
df = pd.read_csv('skills/ab-test-analyzer/sample_data/conversion_test.csv')

# 그룹별 데이터 분리
control = df[df['group'] == 'A']['converted'].values
treatment = df[df['group'] == 'B']['converted'].values

# 분석 실행
analyzer = ABTestAnalyzer(alpha=0.05, verbose=True)
result = analyzer.analyze(control, treatment, group_names=("Control", "Treatment"))

# 결과 해석
if result['is_significant']:
    print(f"✅ 통계적으로 유의미한 결과")
    print(f"효과 크기 ({result['effect_size_name']}): {result['effect_size']:.4f}")
else:
    print(f"❌ 유의미한 차이 없음")
```

### Power Analysis 예시

```python
from scripts.power_analysis import PowerAnalysis

pa = PowerAnalysis(alpha=0.05, power=0.80)

# 이진형 지표 표본 크기 계산
sample_size = pa.sample_size_for_proportions(
    baseline_rate=0.05,
    mde=0.01  # 1% 포인트 증가
)

print(f"필요 표본: {sample_size['total_sample_size']:,} 명")
print(f"A그룹: {sample_size['control_sample_size']:,}, B그룹: {sample_size['treatment_sample_size']:,}")
```

---

## 📊 지원하는 검정 방법

| # | 지표 유형 | 조건 | 검정 방법 | 효과 크기 |
|---|---------|------|---------|---------|
| 1 | **이진형** | 기본 | Chi-squared | Cramér's V |
| 2 | 이진형 | 소표본 E<5 | Fisher's exact | Cramér's V |
| 3 | 이진형 | 3+ 그룹 | Chi-squared + Bonferroni | Cramér's V |
| 4 | **연속형** | 정규 + 등분산 | t-test | Cohen's d |
| 5 | 연속형 | 정규 + 이분산 | Welch's t-test | Cohen's d |
| 6 | 연속형 | 비정규 | Mann-Whitney U | r |
| 7 | 연속형 | 3+ 그룹 | ANOVA / K-W test | η |
| 8 | **비율형** | Zero-inflated | Two-part model | 혼합 |

---

## 🔍 검정 방법 자동 선택 로직

### 이진형 지표 (전환율, 클릭률)

```
기댓값 < 5인 셀이 20% 이상?
├─ YES → Fisher's Exact Test
└─ NO  → Chi-squared Test
```

### 연속형 지표 (매출, 시간)

```
데이터가 정규분포?
├─ YES
│  └─ 두 그룹의 분산이 같은가?
│     ├─ YES → Independent t-test
│     └─ NO  → Welch's t-test
│
└─ NO → Mann-Whitney U Test (비모수)
```

### 비율형 지표 (0이 30% 이상)

```
Part 1: 0 여부 비교 (Chi-squared)
├─ 구매 여부 차이 검정
│
Part 2: 0 제외 후 연속형 (Mann-Whitney U)
├─ 구매액 차이 검정
│
최종: Part1 × Part2 효과 통합
```

자세한 설명은 [methodology.md](./skills/ab-test-analyzer/references/methodology.md)를 참고하세요.

---

## 🎯 의사결정 기준

| p-value | 효과 크기 | 권고 |
|---------|----------|------|
| < 0.05 | 큼 (d > 0.5) | ✅ **GO** |
| < 0.05 | 작음 (d < 0.2) | ⚠️ **CONTINUE** |
| ≥ 0.05 | - | ❌ **NO-GO** |

---

## 📚 참고 자료

- [Methodology Guide](./skills/ab-test-analyzer/references/methodology.md) - 통계 방법론 상세 설명
- [SKILL.md](./skills/ab-test-analyzer/SKILL.md) - 스킬 사용 설명
- [Sample Data](./skills/ab-test-analyzer/sample_data/) - 테스트 데이터

### 학술 참고문헌

1. Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences.
2. Fay, M. P., & Proschan, M. A. (2010). Wilcoxon–Mann–Whitney or t-test?
3. Fisher, R. A. (1935). The design of experiments.
4. Evan Miller's Blog - "How Not to Run an A/B Test"

---

## 🤝 기여 방법

버그 리포트, 기능 제안, 개선사항은 GitHub Issues를 통해 알려주세요.

---

## 📄 라이센스

MIT License - 자유롭게 사용, 수정, 배포 가능합니다.

---

## 👨‍💼 About Author

**Kangmin (강민)** - Data Analyst & Statistics Enthusiast

- 실무 데이터 분석 경험 기반 스킬 개발
- 통계 방법론을 비전공자도 이해하기 쉽게 전달하는 것이 목표

📧 Contact: [GitHub Profile](https://github.com/FASTriver0714)

---

## 📈 Roadmap

- [ ] 다중 변형 A/B/C/D 테스트 분석
- [ ] 세그먼트별 이질성 분석 (Heterogeneous Treatment Effects)
- [ ] 시계열 분석 (Interrupted Time Series Design)
- [ ] Bayesian A/B Testing 옵션
- [ ] 인터랙티브 대시보드 (Streamlit)

---

**Version**: 1.0.0  
**Last Updated**: 2024-01-15  
**Status**: Production Ready ✅
