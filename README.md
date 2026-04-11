# DA-Skills

데이터 분석 실무에서 반복되는 분석 패턴을 재사용 가능한 스킬로 모듈화한 컬렉션.

[한국어](#한국어) | [English](#english)

---

## 한국어

### 이 레포지토리에 대해

**DA-Skills**는 데이터 분석가가 실무에서 자주 수행하는 분석 작업을 표준화하고 자동화한 스킬 모음이다. 각 스킬은 "데이터 투입 → 자동 진단 → 분석 실행 → 리포트 생성"의 파이프라인을 따르며, 통계학 배경 없이도 올바른 방법론이 적용되도록 설계했다.

**핵심 원칙**: 데이터가 방법론을 결정한다. 사용자가 검정 방법이나 분석 단위를 직접 선택할 필요 없이, 데이터의 특성을 먼저 진단한 뒤 최적의 방법을 자동으로 적용한다.

### 스킬 목록

| 스킬 | 설명 | 주요 기능 | 상태 |
|------|------|----------|------|
| [A/B Test Analyzer](./skills/ab-test-analyzer/SKILL.md) | A/B 테스트 전체 라이프사이클 분석 | 자동 검정 선택, Power Analysis, SRM 검증, 비즈니스 임팩트 추정 | v1.0.0 ✅ |
| [Cohort Analysis](./skills/cohort-analysis/cohort-analysis-SKILL.md) | 코호트 리텐션 분석 및 행동 기반 세분화 | 자동 기간 판단, 리텐션 히트맵, 행동 코호트 비교 | v1.0.0 ✅ |

### 각 스킬 요약

#### A/B Test Analyzer

A/B 테스트의 실험 설계부터 사후 분석, 의사결정까지 전 과정을 자동화한다.

**자동 검정 선택 로직**: 데이터 타입(이진형/연속형/비율형)과 분포 특성(정규성, 등분산)을 진단하여 적절한 통계 검정을 자동으로 선택한다.

| 지표 유형 | 조건 | 검정 방법 |
|----------|------|----------|
| 이진형 (전환율, 클릭률) | 기본 / 소표본 | Chi-squared / Fisher's exact |
| 연속형 (매출, 체류시간) | 정규+등분산 / 정규+이분산 / 비정규 | t-test / Welch's t-test / Mann-Whitney U |
| 비율형 (ARPU, 0이 많은 데이터) | Zero-inflated | Two-part model |

**분석 파이프라인**: 실험 설계(Power Analysis) → 유효성 검증(SRM, Novelty Effect, 이상치) → 통계 검정 → 효과 크기 + 비즈니스 임팩트 → Go/No-Go 판단

자세한 사용법은 [SKILL.md](./skills/ab-test-analyzer/SKILL.md), 통계 방법론은 [methodology.md](./skills/ab-test-analyzer/references/methodology.md) 참고.

#### Cohort Analysis

사용자 코호트별 리텐션을 분석하고, 행동 기반 세분화를 통해 핵심 이탈 구간과 개선 포인트를 도출한다.

**자동 기간 판단**: 데이터 전체 기간에 따라 일별/주별/월별 리텐션 단위를 자동 결정한다.

| 데이터 기간 | 분석 단위 |
|------------|----------|
| ≤ 30일 | 일별 (Day 0, 1, 2...) |
| 31~90일 | 주별 (Week 0, 1, 2...) |
| 90일 초과 | 월별 (Month 0, 1, 2...) |

**시간 기반 코호트**: 가입월(또는 첫 이벤트) 기준 코호트 → 리텐션 테이블 → 히트맵 + 리텐션 커브 시각화

**행동 기반 코호트**: 사용자 정의 조건(예: "첫 7일 내 3회 이상 구매")으로 코호트를 나눠 리텐션을 비교하고, 핵심 행동(Aha Moment)을 발견한다.

자세한 사용법은 [cohort-analysis-SKILL.md](./skills/cohort-analysis/cohort-analysis-SKILL.md) 참고.

### 설치 방법

```bash
# Claude Code 플러그인으로 설치
/plugins add FASTriver0714/DA-Skills

# 또는 직접 클론
git clone https://github.com/FASTriver0714/DA-Skills.git
```

### 기술 스택

- **Python 3.8+**
- scipy (통계 검정), numpy (수치 계산), pandas (데이터 처리)
- matplotlib, seaborn (시각화)

```bash
pip install numpy pandas scipy matplotlib seaborn
```

### 디렉토리 구조

```
DA-Skills/
├── README.md
├── LICENSE
├── marketplace.json
└── skills/
    ├── ab-test-analyzer/
    │   ├── SKILL.md
    │   ├── scripts/
    │   │   ├── analyzer.py
    │   │   ├── power_analysis.py
    │   │   ├── validity_checks.py
    │   │   └── report_generator.py
    │   ├── references/
    │   │   └── methodology.md
    │   └── sample_data/
    │       ├── conversion_test.csv
    │       └── revenue_test.csv
    └── cohort-analysis/
        └── cohort-analysis-SKILL.md
```

### Roadmap

- [ ] Funnel Analysis — 퍼널 단계별 전환율 분석 및 이탈 구간 진단
- [ ] RFM Segmentation — 고객 세분화 및 세그먼트별 전략 제안
- [ ] Time Series Anomaly Detection — 지표 이상 탐지 및 알림
- [ ] Bayesian A/B Testing — 기존 A/B Test Analyzer에 베이지안 옵션 추가
- [ ] 인터랙티브 대시보드 (Streamlit)

---

## English

### About This Repository

**DA-Skills** is a collection of standardized, reusable data analysis skills. Each skill follows a consistent pipeline — data ingestion → automatic diagnosis → analysis execution → report generation — so the right methodology is applied without requiring a statistics background.

**Core Principle**: Data determines the methodology. Each skill diagnoses data characteristics first, then automatically selects the optimal method.

### Available Skills

| Skill | Description | Key Features | Status |
|-------|-------------|-------------|--------|
| [A/B Test Analyzer](./skills/ab-test-analyzer/SKILL.md) | End-to-end A/B test lifecycle analysis | Auto test selection, Power Analysis, SRM validation, business impact estimation | v1.0.0 ✅ |
| [Cohort Analysis](./skills/cohort-analysis/cohort-analysis-SKILL.md) | Cohort retention analysis with behavioral segmentation | Auto period detection, retention heatmap, behavioral cohort comparison | v1.0.0 ✅ |

### Installation

```bash
# Via Claude Code plugin
/plugins add FASTriver0714/DA-Skills

# Or clone directly
git clone https://github.com/FASTriver0714/DA-Skills.git
```

See each skill's SKILL.md for detailed usage and examples.

---

## 참고 자료

- Cohen, J. (1988). *Statistical Power Analysis for the Behavioral Sciences.*
- Fay, M. P., & Proschan, M. A. (2010). Wilcoxon–Mann–Whitney or t-test?
- Fisher, R. A. (1935). *The design of experiments.*

---

## 라이센스

MIT License

---

## Author

**Kangmin (강민)**

📧 [GitHub Profile](https://github.com/FASTriver0714)
