"""
Power Analysis for A/B Testing
표본 크기 계산 및 통계적 파워 분석
"""

import numpy as np
from scipy import stats
from typing import Dict, Tuple


class PowerAnalysis:
    """
    A/B 테스트의 표본 크기 및 파워 분석
    """
    
    def __init__(self, alpha: float = 0.05, power: float = 0.80):
        """
        :param alpha: 유의수준 (Type I error)
        :param power: 통계적 파워 (1 - Type II error)
        """
        self.alpha = alpha
        self.power = power
        self.z_alpha = stats.norm.ppf(1 - alpha / 2)  # 양측 검정
        self.z_beta = stats.norm.ppf(power)
    
    def sample_size_for_proportions(
        self, 
        baseline_rate: float, 
        mde: float,
        allocation_ratio: float = 1.0
    ) -> Dict:
        """
        이진형 지표(전환율, 클릭률)의 표본 크기 계산
        
        :param baseline_rate: 컨트롤 그룹의 기존 전환율 (0~1)
        :param mde: Minimum Detectable Effect = 목표 전환율 - 기존 전환율
        :param allocation_ratio: B그룹 표본 / A그룹 표본 (기본값: 1.0)
        :return: 표본 크기 정보
        """
        
        # 새로운 전환율
        new_rate = baseline_rate + mde
        
        # 표본 크기 계산 (양측 검정)
        p1 = baseline_rate
        p2 = new_rate
        
        # 평균 전환율
        p_avg = (p1 + p2) / 2
        variance = p1 * (1 - p1) + p2 * (1 - p2)
        
        # 필요한 표본 크기 (그룹당)
        n_per_group = ((self.z_alpha + self.z_beta) ** 2 * variance) / (p2 - p1) ** 2
        n_per_group = np.ceil(n_per_group)
        
        # 할당 비율을 고려한 표본 크기
        n_control = np.ceil(n_per_group / (1 + allocation_ratio))
        n_treatment = np.ceil(n_per_group * allocation_ratio / (1 + allocation_ratio))
        
        return {
            "metric_type": "binary",
            "baseline_rate": baseline_rate,
            "target_rate": new_rate,
            "mde_percentage": mde * 100,
            "control_sample_size": int(n_control),
            "treatment_sample_size": int(n_treatment),
            "total_sample_size": int(n_control + n_treatment),
            "allocation_ratio": allocation_ratio
        }
    
    def sample_size_for_continuous(
        self,
        baseline_mean: float,
        baseline_std: float,
        mde: float,
        allocation_ratio: float = 1.0
    ) -> Dict:
        """
        연속형 지표(매출, 체류시간)의 표본 크기 계산
        
        :param baseline_mean: 컨트롤 그룹의 평균값
        :param baseline_std: 컨트롤 그룹의 표준편차
        :param mde: Minimum Detectable Effect = 목표값 - 기존값 (절대값)
        :param allocation_ratio: B그룹 표본 / A그룹 표본
        :return: 표본 크기 정보
        """
        
        # 효과 크기 (Cohen's d)
        cohens_d = mde / baseline_std
        
        # 표본 크기 계산
        variance = 2 * (baseline_std ** 2)
        n_per_group = ((self.z_alpha + self.z_beta) ** 2 * variance) / (mde ** 2)
        n_per_group = np.ceil(n_per_group)
        
        # 할당 비율을 고려한 표본 크기
        n_control = np.ceil(n_per_group / (1 + allocation_ratio))
        n_treatment = np.ceil(n_per_group * allocation_ratio / (1 + allocation_ratio))
        
        return {
            "metric_type": "continuous",
            "baseline_mean": baseline_mean,
            "target_mean": baseline_mean + mde,
            "baseline_std": baseline_std,
            "mde_absolute": mde,
            "cohens_d": cohens_d,
            "control_sample_size": int(n_control),
            "treatment_sample_size": int(n_treatment),
            "total_sample_size": int(n_control + n_treatment),
            "allocation_ratio": allocation_ratio
        }
    
    def estimate_experiment_duration(
        self,
        daily_traffic: int,
        total_sample_size: int,
        traffic_split: float = 0.5
    ) -> Dict:
        """
        일일 트래픽 기반 실험 예상 기간 추정
        
        :param daily_traffic: 일일 트래픽 수
        :param total_sample_size: 필요한 총 표본 크기
        :param traffic_split: 실험에 할당할 트래픽 비율
        :return: 예상 기간 정보
        """
        
        effective_daily_traffic = daily_traffic * traffic_split
        days_needed = np.ceil(total_sample_size / effective_daily_traffic)
        weeks_needed = days_needed / 7
        
        return {
            "daily_traffic": daily_traffic,
            "effective_daily_traffic": int(effective_daily_traffic),
            "traffic_split_percentage": traffic_split * 100,
            "total_sample_size": total_sample_size,
            "estimated_days": int(days_needed),
            "estimated_weeks": round(weeks_needed, 2)
        }
    
    def print_power_analysis_report(self, analysis_dict: Dict) -> str:
        """
        파워 분석 결과를 사람 친화적으로 포맷팅
        """
        report = []
        report.append("\n" + "="*60)
        report.append("📊 POWER ANALYSIS REPORT")
        report.append("="*60)
        
        if analysis_dict["metric_type"] == "binary":
            report.append(f"\n[이진형 지표 분석]")
            report.append(f"기존 전환율: {analysis_dict['baseline_rate']*100:.2f}%")
            report.append(f"목표 전환율: {analysis_dict['target_rate']*100:.2f}%")
            report.append(f"최소 탐지 효과 (MDE): {analysis_dict['mde_percentage']:.2f}%")
        else:
            report.append(f"\n[연속형 지표 분석]")
            report.append(f"기존 평균: {analysis_dict['baseline_mean']:.2f}")
            report.append(f"목표 평균: {analysis_dict['target_mean']:.2f}")
            report.append(f"최소 탐지 효과 (절대값): {analysis_dict['mde_absolute']:.2f}")
            report.append(f"Cohen's d: {analysis_dict['cohens_d']:.3f}")
        
        report.append(f"\n[필요 표본 크기]")
        report.append(f"컨트롤 그룹 (A): {analysis_dict['control_sample_size']:,} 명")
        report.append(f"트리트먼트 그룹 (B): {analysis_dict['treatment_sample_size']:,} 명")
        report.append(f"총 필요 표본: {analysis_dict['total_sample_size']:,} 명")
        report.append(f"할당 비율: 1 : {analysis_dict['allocation_ratio']:.1f}")
        
        report.append(f"\n[통계 파라미터]")
        report.append(f"유의수준 (α): {self.alpha}")
        report.append(f"통계적 파워 (1-β): {self.power}")
        report.append(f"신뢰도: 95%")
        
        return "\n".join(report)


if __name__ == "__main__":
    # 테스트 예시
    pa = PowerAnalysis(alpha=0.05, power=0.80)
    
    # 이진형 지표: 5% → 6% 전환율 개선
    binary_analysis = pa.sample_size_for_proportions(
        baseline_rate=0.05,
        mde=0.01  # 1% 포인트 증가
    )
    print(pa.print_power_analysis_report(binary_analysis))
    
    # 실험 기간 추정
    duration = pa.estimate_experiment_duration(
        daily_traffic=10000,
        total_sample_size=binary_analysis["total_sample_size"],
        traffic_split=1.0
    )
    print(f"\n[예상 실험 기간]")
    print(f"예상 소요 일수: {duration['estimated_days']} 일")
    print(f"예상 소요 주수: {duration['estimated_weeks']} 주")
