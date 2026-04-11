---
name: cohort-analysis
description: Production-ready cohort retention analysis with automatic period detection. Use when: cohort analysis, 코호트 분석, retention analysis, 리텐션 분석, user retention, 사용자 유지율, 잔존율, churn analysis, 이탈 분석, retention curve, retention heatmap, 리텐션 히트맵, cohort retention table, 코호트 리텐션 테이블, user lifecycle, behavioral cohort, 행동 기반 코호트, signup cohort, 가입 코호트, monthly retention, weekly retention, daily retention, retention rate, 재방문율, 복귀율, time-based cohort, 시간 기반 코호트, first purchase cohort, onboarding cohort, user segmentation by behavior, 사용자 세분화. Supports event log data (user_id, event_date, event_type) and transaction data (user_id, purchase_date, amount). Automatically selects retention period (daily/weekly/monthly) based on data timespan. Generates retention heatmap, retention curve, and markdown report with business insights.
---

# Cohort Retention Analysis Skill

사용자 코호트별 리텐션을 분석하고, 행동 기반 세분화를 통해 핵심 인사이트를 도출하는 스킬.

## Overview

**cohort-analysis**는 사용자 리텐션 분석을 자동화하는 스킬이다. 이벤트 로그 또는 트랜잭션 데이터를 입력하면, 코호트 정의 → 리텐션 테이블 계산 → 시각화 → 인사이트 도출까지 전체 과정을 수행한다.

핵심 원칙: **데이터 기간이 분석 단위를 결정한다.** 사용자가 별도로 지정하지 않으면 데이터의 전체 기간에 따라 일별/주별/월별 리텐션을 자동 선택한다.

### 주요 기능

**1. 시간 기반 코호트 분석**
- 가입월(또는 첫 이벤트 발생월) 기준으로 사용자를 코호트로 그룹화
- 코호트별 리텐션 테이블 계산
- 리텐션 히트맵 + 리텐션 커브 시각화

**2. 행동 기반 코호트 분석**
- 사용자가 자연어로 정의한 행동 조건에 따라 코호트를 나눔
- 예: "첫 7일 내 3회 이상 구매한 유저 vs 아닌 유저"
- 두 코호트 간 리텐션 커브를 비교하여 핵심 행동(Aha Moment) 발견

**3. 자동 기간 판단**
- 전체 데이터 기간 ≤ 30일 → 일별 (Day 0, 1, 2...)
- 30일 < 기간 ≤ 90일 → 주별 (Week 0, 1, 2...)
- 90일 초과 → 월별 (Month 0, 1, 2...)
- 사용자가 직접 지정하면 해당 단위를 우선 적용

**4. 리포트 자동 생성**
- 마크다운 리포트 + PNG 시각화
- 코호트별 리텐션 요약, 주요 이탈 구간, 개선 포인트 제시

## 입력 데이터 요구사항

### 이벤트 로그 형태
최소 필요 컬럼:
| 컬럼명 | 설명 | 예시 |
|--------|------|------|
| user_id | 사용자 고유 식별자 | "user_001" |
| event_date | 이벤트 발생 일시 | "2024-03-15" |
| event_type | 이벤트 유형 (선택) | "login", "purchase", "page_view" |

### 트랜잭션 데이터 형태
최소 필요 컬럼:
| 컬럼명 | 설명 | 예시 |
|--------|------|------|
| user_id | 사용자 고유 식별자 | "user_001" |
| purchase_date | 구매 일시 | "2024-03-15" |
| amount | 구매 금액 (선택) | 29000 |

컬럼명이 위와 정확히 일치하지 않아도 된다. 데이터를 먼저 확인한 뒤, 사용자 식별자 컬럼과 날짜 컬럼을 자동으로 추론하되, 불확실하면 사용자에게 확인한다.

## 분석 절차

이 스킬이 트리거되면 아래 절차를 순서대로 따른다.

### Step 1: 데이터 검증 및 전처리

1. CSV 파일을 읽고 컬럼 구조를 확인한다
2. 날짜 컬럼을 datetime으로 변환한다
3. 결측치, 중복 레코드를 체크하고 요약 통계를 출력한다
   - 전체 사용자 수
   - 전체 이벤트/트랜잭션 수
   - 데이터 기간 (최소~최대 날짜)
   - 이벤트 유형별 분포 (있는 경우)
4. 이상 데이터를 보고한다 (미래 날짜, 음수 금액 등)

### Step 2: 코호트 정의

**시간 기반 코호트 (기본)**:
1. 각 사용자의 첫 이벤트 발생일을 구한다
2. 자동 기간 판단 규칙에 따라 리텐션 단위를 결정한다 (또는 사용자가 지정한 단위를 사용)
3. 첫 이벤트 발생일 기준으로 코호트를 할당한다
   - 월별이면 가입 '월' 기준 (예: 2024-01, 2024-02)
   - 주별이면 가입 '주' 기준 (예: Week of 2024-03-11)
   - 일별이면 가입 '일' 기준

**행동 기반 코호트 (사용자가 조건을 지정한 경우)**:
1. 사용자가 지정한 행동 조건을 아래 3가지 요소로 파싱한다
   - **기간**: "첫 N일" → 각 사용자의 첫 이벤트로부터 N일 이내
   - **행동**: 이벤트 유형 또는 트랜잭션 (예: "구매", "로그인", "페이지뷰")
   - **기준값**: 횟수, 금액, 또는 여부 (예: "3회 이상", "50,000원 이상", "완료 여부")
   
   파싱 예시:
   - "첫 7일 내 구매 3회 이상" → 기간=7일, 행동=purchase, 기준=count≥3
   - "온보딩 완료한 유저" → 기간=전체, 행동=onboarding_complete, 기준=존재 여부
   - "첫 구매까지 3일 이내" → 기간=전체, 행동=first purchase, 기준=days_to_first≤3
   
   조건을 파싱할 수 없거나 모호한 경우, 사용자에게 구체적으로 확인한다 (예: "기간은 가입 후 며칠 이내인가요? 기준 횟수는?")
2. 조건을 만족하는 그룹과 만족하지 않는 그룹으로 나눈다
3. 각 그룹의 크기를 출력하고, 두 그룹에 대해 각각 리텐션을 계산한다

### Step 3: 리텐션 테이블 계산

1. 각 코호트에 대해 기간별 활성 사용자 수를 집계한다
   - Period 0: 코호트 최초 기간 (항상 100%)
   - Period N: 코호트 사용자 중 N번째 기간에 활동한 사용자 비율
2. 절대 수치 테이블과 비율(%) 테이블을 모두 생성한다
3. 코호트 크기에 따른 처리:
   - N ≥ 10: 정상 포함
   - N < 10: 리텐션 테이블에는 포함하되, 히트맵에서 해당 행에 "*" 표시를 추가하고, 리포트에 "코호트 [이름]은 사용자 N명으로 리텐션율의 신뢰도가 낮습니다"라는 경고를 명시한다
   - N < 3: 리텐션율 계산에서 제외하고, 리포트에 제외 사실과 사유를 명시한다

리텐션 계산 방식:
```
retention_rate[cohort][period] = (period에 활동한 cohort 사용자 수) / (cohort 전체 사용자 수) × 100
```

"활동"의 정의는 해당 기간 내 1건 이상의 이벤트가 존재하는 것이다. 사용자가 특정 이벤트만 기준으로 삼고 싶다고 지정하면 (예: "purchase 이벤트만 기준으로") 해당 이벤트로 필터링한다.

### Step 4: 시각화

반드시 아래 두 가지 시각화를 생성한다.

**1. 리텐션 히트맵**
- X축: Period (0, 1, 2, ...)
- Y축: 코호트 (가입 시점) — **Y축 라벨에 코호트 크기를 포함**한다 (예: "2024-01 (n=120)")
- 셀 값: 리텐션율 (%)
- 색상: 높을수록 진한 파랑 (sns.heatmap, cmap='Blues', annot=True, fmt='.0f')

```python
import matplotlib.pyplot as plt
import seaborn as sns

# Y축 라벨에 코호트 크기 포함
cohort_labels = [f"{cohort} (n={size})" for cohort, size in zip(cohort_names, cohort_sizes)]
retention_table.index = cohort_labels

plt.figure(figsize=(max(12, periods * 1.2), max(6, cohorts * 0.6)))
sns.heatmap(retention_table, annot=True, fmt='.0f', cmap='Blues', 
            vmin=0, vmax=100, linewidths=0.5)
plt.title('Cohort Retention Heatmap (%)')
plt.xlabel('Period')
plt.ylabel('Cohort')
plt.tight_layout()
plt.savefig('retention_heatmap.png', dpi=150, bbox_inches='tight')
```

**2. 리텐션 커브**
- X축: Period
- Y축: 리텐션율 (%)
- 행동 기반 코호트: 두 그룹을 비교하는 선 (범례 포함)
- Y축 범위: 0~100%

시간 기반 코호트의 표시 규칙:
- 코호트 7개 이하: 모든 코호트를 색상 구분하여 표시 + 범례 포함
- 코호트 8개 이상: 전체 코호트를 연한 회색(alpha=0.15)으로 배경 표시하고, **최근 3개 코호트만 색상을 지정하여 강조** + 전체 평균 선 (굵은 검정) + 범례에 강조된 코호트명과 "Average" 표시

```python
plt.figure(figsize=(10, 6))

if len(cohorts) <= 7:
    for cohort in cohorts:
        plt.plot(periods, retention_rates[cohort], linewidth=1.5, label=cohort)
else:
    # 전체 코호트를 연한 배경으로
    for cohort in cohorts:
        plt.plot(periods, retention_rates[cohort], alpha=0.15, linewidth=0.8, color='grey')
    # 최근 3개 코호트 강조
    highlight_colors = ['#e74c3c', '#3498db', '#2ecc71']
    for cohort, color in zip(cohorts[-3:], highlight_colors):
        plt.plot(periods, retention_rates[cohort], linewidth=2, color=color, label=cohort)

plt.plot(periods, avg_retention, color='black', linewidth=2.5, label='Average')
plt.xlabel('Period')
plt.ylabel('Retention Rate (%)')
plt.ylim(0, 100)
plt.title('Retention Curve by Cohort')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('retention_curve.png', dpi=150, bbox_inches='tight')
```

### Step 5: 인사이트 도출

분석 결과를 바탕으로 다음 항목을 리포트에 포함한다. 각 항목은 서로 겹치지 않게 작성하며, 같은 수치를 반복하지 않는다.

1. **전체 리텐션 트렌드**: 평균 리텐션 커브의 형태를 판단한다
   - 초기 급락 후 안정화 패턴인지, 지속 감소 패턴인지 명시
   - 안정화 구간이 있다면: "Period N 이후 평균 리텐션 X%에서 안정화" 형태로 기술
   - 안정화 구간의 판단 기준: 연속 3개 Period에서 리텐션 변동폭이 ±3%p 이내이면 안정화로 판단
2. **최대 이탈 구간**: 연속 Period 간 리텐션 감소폭이 가장 큰 구간 1개만 제시 (예: "Period 0→1에서 평균 40%p 이탈")
3. **코호트 간 차이**: 동일 Period에서의 리텐션율을 기준으로 비교한다
   - 비교 방법: 초기 3개 코호트 vs 최근 3개 코호트의 Period 1 리텐션 평균을 비교
   - 차이가 ±2%p 이내이면 "유의미한 차이 없음"으로 판단
   - 차이가 있으면 "최근 코호트가 X%p 높음/낮음 → 제품 개선 효과 있음/없음"으로 기술
4. **행동 기반 비교 (해당되는 경우)**: 두 그룹 간 Period 1, 3, 6 리텐션을 비교하고, 차이의 크기와 시사점을 기술
5. **권고사항**: 이탈이 집중되는 구간에 대한 구체적인 개선 방향을 제시. 단, 앞의 인사이트와 중복되는 수치를 반복하지 않고 "위 결과를 바탕으로" 형태로 연결한다

### Step 6: 리포트 생성

마크다운 리포트를 아래 구조로 생성한다:

```
# 코호트 리텐션 분석 리포트

## 1. Executive Summary
- 한 줄 핵심 결론

## 2. 데이터 개요
- 분석 기간, 전체 사용자 수, 이벤트 수
- 코호트 수, 리텐션 단위 (자동 선택 근거 포함)

## 3. 리텐션 히트맵
- [retention_heatmap.png]
- 히트맵 해석

## 4. 리텐션 커브
- [retention_curve.png]
- 커브 해석

## 5. 주요 인사이트
- 최대 이탈 구간
- 코호트 간 트렌드 변화
- (행동 기반 코호트 분석 시) 그룹 간 비교

## 6. 권고사항
- 이탈 감소를 위한 제안
- 추가 분석 제안 (행동 기반 세분화, 세그먼트별 분석 등)
```

## 사용 예시

### 1. 기본 월별 코호트 리텐션 분석

```
@cohort-analysis: 우리 서비스의 월별 리텐션을 분석해줄 수 있나?

데이터: user_events.csv
컬럼: user_id, event_date, event_type
기간: 2024년 1월 ~ 6월
```

→ 자동으로 월별 리텐션 선택, 가입월 기준 코호트 생성, 히트맵 + 커브 + 리포트 출력

### 2. 행동 기반 코호트 비교

```
@cohort-analysis: 첫 7일 내에 3회 이상 구매한 유저와 
그렇지 않은 유저의 리텐션 차이를 비교해줘.

데이터: transactions.csv
컬럼: user_id, purchase_date, amount
```

→ 행동 조건으로 두 그룹을 나누고, 리텐션 커브를 비교하여 핵심 행동이 장기 잔존에 미치는 영향을 분석

### 3. 주별 리텐션으로 단기 분석

```
@cohort-analysis: 최근 2개월간 사용자 리텐션을 주별로 분석해줘.

데이터: app_logs.csv
컬럼: uid, timestamp, action
```

→ 컬럼명이 다르지만 자동 추론하여 매핑, 주별 리텐션 테이블 + 시각화 생성

## 기술 스택

- **Python 3.8+**
- **pandas**: 데이터 처리, 코호트 그룹화, 리텐션 계산
- **matplotlib**: 리텐션 커브 시각화
- **seaborn**: 리텐션 히트맵 시각화
- **numpy**: 수치 계산

## 출력 파일

| 파일 | 설명 |
|------|------|
| retention_heatmap.png | 코호트별 리텐션 히트맵 |
| retention_curve.png | 리텐션 커브 (코호트별 + 평균) |
| cohort_retention_report.md | 분석 리포트 (인사이트 + 권고사항 포함) |
| retention_table.csv | 리텐션 테이블 원본 데이터 (재활용 가능) |

## 주의사항

- 코호트 크기가 10명 미만인 경우, 해당 코호트의 리텐션율은 신뢰도가 낮으므로 경고를 표시한다
- 데이터에 봇이나 테스트 계정이 포함되어 있으면 리텐션이 왜곡될 수 있으므로, 이상치 탐지 결과를 리포트에 포함한다
- 리텐션의 "활동" 정의는 분석 목적에 따라 달라질 수 있다. 사용자가 명시하지 않으면 "해당 기간 내 1건 이상의 이벤트 발생"을 기본값으로 사용한다

---

**Version**: 1.0.0
**Author**: Kangmin (@FASTriver0714)
**License**: MIT
