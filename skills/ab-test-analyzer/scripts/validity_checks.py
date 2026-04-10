"""
A/B Test Validity Checks
실험 유효성 검증: SRM, Novelty Effect, 데이터 품질
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Tuple, List


class ValidityChecker:
    """
    A/B 테스트 데이터의 유효성 검증
    """
    
    def __init__(self, alpha: float = 0.05):
        self.alpha = alpha
    
    def check_sample_ratio_mismatch(
        self,
        control_count: int,
        treatment_count: int,
        expected_ratio: float = 1.0,
        threshold: float = 0.01
    ) -> Dict:
        """
        SRM (Sample Ratio Mismatch) 검증
        실제 표본 비율이 설계된 비율과 일치하는지 확인
        
        :param control_count: 컨트롤 그룹 표본 크기
        :param treatment_count: 트리트먼트 그룹 표본 크기
        :param expected_ratio: 예상 비율 (treatment/control)
        :param threshold: 허용 범위 (%)
        :return: SRM 검증 결과
        """
        
        total = control_count + treatment_count
        control_ratio = control_count / total
        expected_control_ratio = 1 / (1 + expected_ratio)
        
        # Chi-squared 테스트
        observed = [control_count, treatment_count]
        expected = [total * expected_control_ratio, total * (1 - expected_control_ratio)]
        chi2_stat, p_value = stats.chisquare(observed, expected)
        
        # 실제 비율과 예상 비율의 차이 계산
        actual_ratio = treatment_count / control_count if control_count > 0 else 0
        ratio_diff_pct = abs(actual_ratio - expected_ratio) / expected_ratio * 100
        
        has_srm = p_value < self.alpha
        
        return {
            "has_srm": has_srm,
            "p_value": p_value,
            "chi2_statistic": chi2_stat,
            "control_count": control_count,
            "treatment_count": treatment_count,
            "actual_ratio": actual_ratio,
            "expected_ratio": expected_ratio,
            "ratio_diff_percentage": ratio_diff_pct,
            "severity": "HIGH" if p_value < 0.001 else ("MEDIUM" if p_value < 0.01 else "LOW"),
            "recommendation": "이상 탐지됨. 트래픽 할당 로직 검토 필요" if has_srm else "정상 범위"
        }
    
    def check_novelty_primacy_effect(
        self,
        df: pd.DataFrame,
        group_col: str,
        metric_col: str,
        time_col: str,
        metric_type: str = "binary"
    ) -> Dict:
        """
        Novelty/Primacy Effect 탐지
        시간에 따른 지표 변화를 감시하여 초기 효과 탐지
        
        :param df: 실험 데이터프레임
        :param group_col: 그룹 컬럼명 (A, B)
        :param metric_col: 지표 컬럼명
        :param time_col: 시간 컬럼명
        :param metric_type: 지표 유형 (binary, continuous)
        :return: Novelty effect 감지 결과
        """
        
        df = df.copy()
        df[time_col] = pd.to_datetime(df[time_col])
        
        # 시간대별 그룹 성과 비교
        df['date'] = df[time_col].dt.date
        daily_stats = []
        
        for date in sorted(df['date'].unique()):
            day_data = df[df['date'] == date]
            for group in df[group_col].unique():
                group_data = day_data[day_data[group_col] == group]
                
                if len(group_data) > 0:
                    if metric_type == "binary":
                        rate = group_data[metric_col].mean()
                        daily_stats.append({
                            'date': date,
                            'group': group,
                            'metric': rate,
                            'count': len(group_data)
                        })
                    else:
                        mean = group_data[metric_col].mean()
                        daily_stats.append({
                            'date': date,
                            'group': group,
                            'metric': mean,
                            'count': len(group_data)
                        })
        
        daily_df = pd.DataFrame(daily_stats)
        
        if len(daily_df) < 4:
            return {
                "novelty_effect_detected": False,
                "reason": "데이터 포인트가 충분하지 않음",
                "recommendation": "더 많은 데이터 수집 후 재분석"
            }
        
        # Early vs Late 비교
        early_data = daily_df[daily_df['date'] <= daily_df['date'].quantile(0.33)]
        late_data = daily_df[daily_df['date'] >= daily_df['date'].quantile(0.67)]
        
        early_control = early_data[(early_data['group'] == 'A') | (early_data['group'] == 'control')]
        early_treatment = early_data[(early_data['group'] == 'B') | (early_data['group'] == 'treatment')]
        late_control = late_data[(late_data['group'] == 'A') | (late_data['group'] == 'control')]
        late_treatment = late_data[(late_data['group'] == 'B') | (late_data['group'] == 'treatment')]
        
        if len(early_control) > 0 and len(early_treatment) > 0 and len(late_control) > 0 and len(late_treatment) > 0:
            # 조기 효과 크기 vs 후기 효과 크기
            early_diff = early_treatment['metric'].mean() - early_control['metric'].mean()
            late_diff = late_treatment['metric'].mean() - late_control['metric'].mean()
            
            # 효과 크기의 상대 변화
            if abs(early_diff) > 0:
                relative_change = abs(late_diff - early_diff) / abs(early_diff)
            else:
                relative_change = 0
            
            # Novelty effect 판단: 조기 효과가 후기보다 15% 이상 크면 의심
            novelty_suspected = relative_change > 0.15 and abs(early_diff) > abs(late_diff)
            
            return {
                "novelty_effect_detected": novelty_suspected,
                "early_period_effect": early_diff,
                "late_period_effect": late_diff,
                "relative_change_percentage": relative_change * 100,
                "recommendation": "초기 효과 과대조장 우려. 더 긴 실험 기간 권장" if novelty_suspected else "정상 수렴 패턴"
            }
        else:
            return {
                "novelty_effect_detected": False,
                "reason": "시간대별 데이터 그룹이 불충분",
                "recommendation": "재분석 불가"
            }
    
    def check_outliers(
        self,
        data: np.ndarray,
        method: str = "iqr",
        threshold: float = 3.0
    ) -> Dict:
        """
        이상치 탐지 (IQR 또는 Z-score)
        
        :param data: 분석 대상 데이터
        :param method: 탐지 방법 (iqr, zscore)
        :param threshold: IQR: 1.5 (기본), Z-score: 3.0 (기본)
        :return: 이상치 정보
        """
        
        data = data[~np.isnan(data)]
        
        if method == "iqr":
            Q1 = np.percentile(data, 25)
            Q3 = np.percentile(data, 75)
            IQR = Q3 - Q1
            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR
            outliers = data[(data < lower_bound) | (data > upper_bound)]
        else:  # zscore
            z_scores = np.abs(stats.zscore(data))
            outliers = data[z_scores > threshold]
        
        outlier_percentage = len(outliers) / len(data) * 100
        
        return {
            "outlier_count": len(outliers),
            "total_count": len(data),
            "outlier_percentage": outlier_percentage,
            "method": method,
            "has_concerning_outliers": outlier_percentage > 5,
            "recommendation": "이상치가 5% 초과. 데이터 품질 검토 필요" if outlier_percentage > 5 else "정상 수준"
        }
    
    def print_validity_report(self, results: Dict) -> str:
        """
        유효성 검증 결과를 포맷팅
        """
        report = []
        report.append("\n" + "="*60)
        report.append("✅ DATA VALIDITY CHECK REPORT")
        report.append("="*60)
        
        for key, value in results.items():
            if isinstance(value, dict):
                report.append(f"\n[{key.upper()}]")
                for k, v in value.items():
                    if isinstance(v, float):
                        report.append(f"{k}: {v:.4f}")
                    else:
                        report.append(f"{k}: {v}")
        
        return "\n".join(report)


if __name__ == "__main__":
    vc = ValidityChecker()
    
    # SRM 테스트
    srm_result = vc.check_sample_ratio_mismatch(
        control_count=5000,
        treatment_count=5100,
        expected_ratio=1.0
    )
    print("SRM 검증:", srm_result)
    
    # 이상치 검출
    data = np.random.normal(100, 15, 1000)
    data = np.append(data, [1000, 2000])  # 이상치 추가
    
    outlier_result = vc.check_outliers(data, method="iqr")
    print("\n이상치 검출:", outlier_result)
