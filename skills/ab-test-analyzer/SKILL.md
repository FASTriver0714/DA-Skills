---
name: ab-test-analyzer
description: "Production-ready A/B test analyzer with automatic statistical test selection. Use when: analyzing A/B tests, A/B testing, split testing, conversion rate analysis, experiment analysis, statistical significance testing, hypothesis testing, experiment results, sample size calculation, power analysis, experiment design, statistical analysis of experiments, comparing two groups, multi-variant testing (A/B/C/D), running A/B tests, interpreting test results, experiment validity checks, novelty effects, segment analysis, business impact estimation. Supports binary (conversion rates), continuous (revenue, time), and ratio metrics (ARPU). Automatically selects appropriate tests (Chi-squared, t-test, Mann-Whitney U, etc.) based on data characteristics. Generates comprehensive reports with visualizations and business recommendations."
---

# A/B Test Analyzer Skill

Production-ready A/B test analyzer for the complete experiment lifecycle: design → execution monitoring → post-analysis → decision-making.

## Overview

**ab-test-analyzer**는 실무에서 바로 사용 가능한 A/B 테스트 분석 자동화 스킬입니다. 데이터의 특성을 먼저 진단한 후 적절한 통계 검정 방법을 자동으로 선택하여 실행하므로, 통계학 배경이 없어도 올바른 분석을 수행할 수 있습니다.

### 주요 기능

**1. 실험 설계 (Pre-Test)**
- 표본 크기 계산 (Power Analysis)
- 실험 기간 추정
- A/A 테스트 필요성 판단

**2. 자동 검정 선택 (Data-Driven)**
- 이진형 지표 → Chi-squared 또는 Fisher's exact test
- 연속형 지표 → t-test 또는 Mann-Whitney U test  
- 비율형 지표 → Zero-inflated 감지 + Two-part model
- 다중 변형 → ANOVA/Kruskal-Wallis + Bonferroni 보정

**3. 실험 유효성 검증**
- SRM (Sample Ratio Mismatch) 체크
- Novelty/Primacy effect 탐지
- 세그먼트별 분석

**4. 의사결정 지원**
- 통계적 유의성 + 실질적 유의성 구분
- 예상 비즈니스 임팩트 (연간 환산)
- Go/No-Go 추천
- 마크다운 리포트 + 시각화 자동 생성

## 사용 예시

### 1. 신규 기능 A/B 테스트 사전 설계

```
@ab_test_analyzer: 신규 결제 페이지 개선으로 
구매 전환율을 현재 5%에서 6%로 높이고 싶어요.
일일 트래픽은 10,000명이고, 
2주간 실험하려고 합니다.

필요한 표본 크기와 통계적 파워를 계산해줄 수 있나요?
```

→ 필요한 A그룹/B그룹 인원, 예상 실험 기간, 검출 가능한 최소 효과 크기 제시

### 2. 완료된 A/B 테스트 결과 분석

```
@ab_test_analyzer: 3주간 진행한 A/B 테스트 결과를 분석해줄 수 있나요?

컨트롤 그룹: 구매한 사람 80명 / 총 5000명
변형 그룹: 구매한 사람 105명 / 총 5000명

데이터 품질도 확인해주고, 
의사결정에 필요한 추천을 해줄 수 있나요?
```

→ 자동으로 Chi-squared test 선택, 유의성 검증, 신뢰구간, 비즈니스 임팩트 추정

### 3. 매출 관련 실험 분석

```
@ab_test_analyzer: 신규 UI 개선이 사용자 매출에 미친 영향을 분석해줄 수 있나요?

sample_data.csv에 
- group (A, B)
- revenue (사용자당 매출, 많은 0값 포함)
데이터가 있습니다.
```

→ Zero-inflated 검출, Two-part model 적용, 시각화 생성

## 지원하는 검정 방법

| 지표 유형 | 조건 | 검정 방법 | 효과 크기 |
|---------|------|---------|---------|
| **이진형** | 기본 | Chi-squared test | Cramér's V |
| 이진형 | 소표본 (E < 5) | Fisher's exact test | Cramér's V |
| 이진형 | 3+ 그룹 | Chi-squared + Bonferroni | Cramér's V |
| **연속형** | 정규 + 등분산 | Independent t-test | Cohen's d |
| 연속형 | 정규 + 이분산 | Welch's t-test | Cohen's d |
| 연속형 | 비정규 | Mann-Whitney U test | r (효과크기) |
| 연속형 | 3+ 그룹 | ANOVA 또는 Kruskal-Wallis | η (eta) |
| **비율형** | 0 많음 | Two-part model | 혼합 |

모든 검정에는 95% 신뢰구간과 부트스트랩 비모수 신뢰구간이 제공됩니다.

## 기술 스택

- **Python**: scipy, statsmodels, numpy, pandas, matplotlib, seaborn
- **입력**: CSV 파일 또는 요약 통계 (그룹별 표본 크기, 평균, 표준편차)
- **출력**: 마크다운 리포트 + PNG 시각화

## 스킬 구조

```
ab-test-analyzer/
├── SKILL.md                  # 이 파일
├── scripts/
│   ├── analyzer.py           # 메인: 데이터 진단 → 검정 자동 선택 → 실행
│   ├── power_analysis.py     # 사전 표본 크기/파워 분석
│   ├── validity_checks.py    # SRM, novelty effect, 데이터 품질
│   └── report_generator.py   # 리포트 + 시각화 생성
├── references/
│   └── methodology.md        # 검정 선택 로직 + 통계 방법론 설명
└── sample_data/
    ├── conversion_test.csv   # 이진형 지표 샘플
    └── revenue_test.csv      # 연속형 지표 샘플
```

## 출력 리포트 구성

1. **Executive Summary** — 한 줄 결론
2. **실험 설계 요약** — 표본 크기, 기간, 대상
3. **데이터 품질 체크** — SRM, 이상치, 데이터 분포
4. **선택된 검정 방법** — 자동 선택된 방법 + 선택 근거
5. **검정 결과** — p-value, 신뢰구간, 효과 크기
6. **시각화** — 비교 바차트, 신뢰구간, 시계열 추이
7. **세그먼트 분석** — 디바이스, 유저 유형별 세부 결과
8. **비즈니스 임팩트** — 연간 환산 기대 효과
9. **권고사항** — Go/No-Go 판단 및 다음 단계

## 설치 및 사용

Copilot 플러그인 마켓플레이스에서 다음과 같이 설치:

```
/plugins add FASTriver0714/kangmin-data-skills
```

그 후 Copilot 채팅에서 `@ab-test-analyzer` 또는 위의 키워드로 트리거:

```
@ab-test-analyzer: [실험 설계 또는 분석 요청]
```

## 만든 배경

데이터 분석 업무에서 A/B 테스트는 필수입니다. 하지만 기존 분석 스킬들은:
- 통계 방법이 고정되어 있거나
- 데이터 특성을 고려하지 않아 부적절한 검정을 추천하거나  
- 통계 배경이 없는 사용자가 이해하기 어려운 결과를 제시하곤 합니다.

이 스킬은 **데이터가 검정 방법을 결정한다**는 원칙으로 설계했습니다:
- 사용자가 데이터를 제공하면, 스킬이 먼저 데이터를 진단합니다
- 데이터의 특성(정규성, 표본 크기, 분산 등)에 맞는 검정을 자동 선택합니다
- 선택 근거를 명확히 설명합니다
- 통계 배경이 없어도 올바른 의사결정을 할 수 있도록 비즈니스 언어로 추천합니다

## 참고 문헌

- [scipy.stats documentation](https://docs.scipy.org/doc/scipy/reference/stats.html)
- [statsmodels A/B testing](https://www.statsmodels.org/)
- Cohen (1988). Statistical Power Analysis for the Behavioral Sciences
- Fay & Proschan (2010). Wilcoxon-Mann-Whitney or t-test?

---

**Version**: 1.0.0  
**Author**: Kangmin (@FASTriver0714)  
**License**: MIT
