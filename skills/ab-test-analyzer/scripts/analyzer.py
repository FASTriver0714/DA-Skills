"""
Main A/B Test Analyzer Engine
데이터 진단 → 자동 검정 선택 → 결과 해석
"""

import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Tuple, Optional, Union
from pathlib import Path

from power_analysis import PowerAnalysis
from validity_checks import ValidityChecker
from report_generator import ReportGenerator


class ABTestAnalyzer:
    """
    자동 검정 선택 및 A/B 테스트 분석 엔진
    
    핵심 원칙: 데이터가 검정 방법을 결정한다
    1. 데이터 타입 진단 (이진형, 연속형, 비율형)
    2. 데이터 분포 진단 (정규성, 등분산 등)
    3. 적절한 검정 방법 자동 선택
    4. 결과 해석 및 리포트 생성
    """
    
    def __init__(self, alpha: float = 0.05, verbose: bool = True):
        self.alpha = alpha
        self.verbose = verbose
        self.power_analysis = PowerAnalysis(alpha=alpha)
        self.validity_checker = ValidityChecker(alpha=alpha)
        self.report_generator = ReportGenerator()
        self.selected_method = None
        self.analysis_result = {}
    
    def diagnose_data_type(self, data: np.ndarray) -> str:
        """
        데이터 타입 진단
        
        :param data: 분석 대상 데이터
        :return: 데이터 타입 (binary, continuous, ratio)
        """
        
        # NaN 제거
        data = data[~np.isnan(data)]
        
        # 이진형 (0과 1만 포함)
        unique_vals = np.unique(data)
        if len(unique_vals) <= 2 and np.allclose(unique_vals, unique_vals.astype(int)):
            if set(unique_vals).issubset({0, 1}):
                return "binary"
        
        # 0 비율 확인 (비율형 지표)
        zero_ratio = np.mean(data == 0)
        if zero_ratio > 0.3:  # 0이 30% 이상
            return "ratio"
        
        return "continuous"
    
    def test_normality(self, data: np.ndarray) -> Tuple[float, bool]:
        """
        Shapiro-Wilk 정규성 검정
        
        :return: (p_value, is_normal)
        """
        data = data[~np.isnan(data)]
        
        # 표본이 5000 이상이면 표본 추출 (Shapiro-Wilk은 5000 이하)
        if len(data) > 5000:
            sample_data = np.random.choice(data, 5000, replace=False)
        else:
            sample_data = data
        
        stat, p_value = stats.shapiro(sample_data)
        is_normal = p_value > self.alpha
        
        return p_value, is_normal
    
    def test_equal_variance(self, group1: np.ndarray, group2: np.ndarray) -> Tuple[float, bool]:
        """
        Levene 등분산 검정
        
        :return: (p_value, is_equal_variance)
        """
        group1 = group1[~np.isnan(group1)]
        group2 = group2[~np.isnan(group2)]
        
        stat, p_value = stats.levene(group1, group2)
        is_equal = p_value > self.alpha
        
        return p_value, is_equal
    
    def analyze_binary(
        self,
        group_a: np.ndarray,
        group_b: np.ndarray,
        group_names: Tuple = ("A", "B")
    ) -> Dict:
        """
        이진형 지표 분석 (전환율, 클릭률 등)
        자동으로 Chi-squared 또는 Fisher's exact test 선택
        """
        
        # 표본 수
        n_a = np.sum(group_a == 1)
        n_b = np.sum(group_b == 1)
        total_a = len(group_a)
        total_b = len(group_b)
        
        # 지표값 (전환율)
        rate_a = n_a / total_a if total_a > 0 else 0
        rate_b = n_b / total_b if total_b > 0 else 0
        
        # 기댓값 계산 (Chi-squared 사전 진단)
        observed = np.array([[n_a, total_a - n_a], [n_b, total_b - n_b]])
        col_sum = observed.sum(axis=0)
        row_sum = observed.sum(axis=1)
        total = observed.sum()
        expected = np.outer(row_sum, col_sum) / total
        
        # 소표본 체크 (기댓값 < 5인 셀이 20% 이상)
        small_cells = np.sum(expected < 5)
        small_cell_ratio = small_cells / expected.size
        
        # 검정 선택
        if small_cell_ratio >= 0.2:
            # Fisher's exact test
            self.selected_method = "Fisher's Exact Test"
            oddsratio, p_value = stats.fisher_exact(observed)
            stat_value = oddsratio
            
            # 효과 크기 (Cramér's V 사용)
            cramers_v = self._calculate_cramers_v(observed)
            effect_size = cramers_v
            effect_size_name = "Cramér's V"
        else:
            # Chi-squared test
            self.selected_method = "Chi-squared Test"
            chi2, p_value, dof, ex = stats.chi2_contingency(observed)
            stat_value = chi2
            
            # 효과 크기
            cramers_v = self._calculate_cramers_v(observed)
            effect_size = cramers_v
            effect_size_name = "Cramér's V"
        
        # 신뢰구간 (비율 차이)
        se = np.sqrt((rate_a * (1 - rate_a) / total_a) + (rate_b * (1 - rate_b) / total_b))
        z_critical = stats.norm.ppf(1 - self.alpha / 2)
        ci_lower = (rate_b - rate_a) - z_critical * se
        ci_upper = (rate_b - rate_a) + z_critical * se
        
        # 부트스트랩 신뢰구간
        bootstrap_ci = self._bootstrap_ci(group_a, group_b, metric_type='binary')
        
        result = {
            'method': self.selected_method,
            'group_a_name': group_names[0],
            'group_b_name': group_names[1],
            'metric_type': 'binary',
            'group_a_rate': rate_a,
            'group_b_rate': rate_b,
            'group_a_count': n_a,
            'group_b_count': n_b,
            'group_a_total': total_a,
            'group_b_total': total_b,
            'rate_difference': rate_b - rate_a,
            'rate_difference_pct': (rate_b - rate_a) / rate_a * 100 if rate_a > 0 else 0,
            'p_value': p_value,
            'statistic': stat_value,
            'ci': (ci_lower, ci_upper),
            'bootstrap_ci': bootstrap_ci,
            'effect_size': effect_size,
            'effect_size_name': effect_size_name,
            'is_significant': p_value < self.alpha,
            'method_selection_reason': f"소표본 체크: {small_cell_ratio:.1%}의 셀이 기댓값 < 5"
        }
        
        return result
    
    def analyze_continuous(
        self,
        group_a: np.ndarray,
        group_b: np.ndarray,
        group_names: Tuple = ("A", "B")
    ) -> Dict:
        """
        연속형 지표 분석 (매출, 체류시간 등)
        정규성 + 등분산 검정을 통해 자동으로 검정 방법 선택
        """
        
        group_a = group_a[~np.isnan(group_a)]
        group_b = group_b[~np.isnan(group_b)]
        
        # 기술 통계
        mean_a = np.mean(group_a)
        mean_b = np.mean(group_b)
        std_a = np.std(group_a, ddof=1)
        std_b = np.std(group_b, ddof=1)
        
        # 정규성 검정
        p_norm_a, is_normal_a = self.test_normality(group_a)
        p_norm_b, is_normal_b = self.test_normality(group_b)
        is_normal = is_normal_a and is_normal_b
        
        # 등분산 검정
        p_var, is_equal_var = self.test_equal_variance(group_a, group_b)
        
        # 검정 방법 선택 로직
        if is_normal:
            if is_equal_var:
                # Independent t-test
                self.selected_method = "Independent t-test"
                stat_value, p_value = stats.ttest_ind(group_a, group_b)
                
                # 효과 크기 (Cohen's d)
                pooled_std = np.sqrt(((len(group_a)-1)*std_a**2 + (len(group_b)-1)*std_b**2) / (len(group_a) + len(group_b) - 2))
                cohens_d = (mean_b - mean_a) / pooled_std if pooled_std > 0 else 0
                effect_size = cohens_d
                effect_size_name = "Cohen's d"
            else:
                # Welch's t-test (이분산)
                self.selected_method = "Welch's t-test"
                stat_value, p_value = stats.ttest_ind(group_a, group_b, equal_var=False)
                
                # 효과 크기
                cohens_d = (mean_b - mean_a) / np.sqrt((std_a**2 + std_b**2) / 2)
                effect_size = cohens_d
                effect_size_name = "Cohen's d"
        else:
            # 비모수 검정: Mann-Whitney U test
            self.selected_method = "Mann-Whitney U Test"
            stat_value, p_value = stats.mannwhitneyu(group_a, group_b)
            
            # 효과 크기 (r = Z / sqrt(N))
            n_total = len(group_a) + len(group_b)
            z_score = stats.norm.ppf(p_value)  # p_value에서 z 계산
            effect_size = abs(z_score) / np.sqrt(n_total)
            effect_size_name = "r (effect size)"
        
        # 신뢰구간
        se = np.sqrt(std_a**2 / len(group_a) + std_b**2 / len(group_b))
        z_critical = stats.norm.ppf(1 - self.alpha / 2)
        ci_lower = (mean_b - mean_a) - z_critical * se
        ci_upper = (mean_b - mean_a) + z_critical * se
        
        # 부트스트랩
        bootstrap_ci = self._bootstrap_ci(group_a, group_b, metric_type='continuous')
        
        result = {
            'method': self.selected_method,
            'group_a_name': group_names[0],
            'group_b_name': group_names[1],
            'metric_type': 'continuous',
            'group_a_mean': mean_a,
            'group_b_mean': mean_b,
            'group_a_std': std_a,
            'group_b_std': std_b,
            'group_a_n': len(group_a),
            'group_b_n': len(group_b),
            'mean_difference': mean_b - mean_a,
            'mean_difference_pct': (mean_b - mean_a) / mean_a * 100 if mean_a != 0 else 0,
            'p_value': p_value,
            'statistic': stat_value,
            'ci': (ci_lower, ci_upper),
            'bootstrap_ci': bootstrap_ci,
            'effect_size': effect_size,
            'effect_size_name': effect_size_name,
            'is_significant': p_value < self.alpha,
            'normality_a_pvalue': p_norm_a,
            'normality_b_pvalue': p_norm_b,
            'is_normal': is_normal,
            'equal_variance_pvalue': p_var,
            'is_equal_variance': is_equal_var,
            'method_selection_reason': f"정규성: {is_normal}, 등분산: {is_equal_var}"
        }
        
        return result
    
    def analyze_ratio(
        self,
        group_a: np.ndarray,
        group_b: np.ndarray,
        group_names: Tuple = ("A", "B")
    ) -> Dict:
        """
        비율형 지표 분석 (0 많은 데이터)
        Two-part model: 0 비율 비교 + 0 제외 후 연속형 검정
        """
        
        group_a = group_a[~np.isnan(group_a)]
        group_b = group_b[~np.isnan(group_b)]
        
        # 0 비율
        zero_rate_a = np.mean(group_a == 0)
        zero_rate_b = np.mean(group_b == 0)
        
        # Part 1: 0 비율 비교 (전환 여부)
        conversion_a = (group_a != 0).astype(int)
        conversion_b = (group_b != 0).astype(int)
        part1_result = self.analyze_binary(conversion_a, conversion_b, group_names)
        
        # Part 2: 0 제외 후 연속형 (구매액)
        non_zero_a = group_a[group_a != 0]
        non_zero_b = group_b[group_b != 0]
        
        if len(non_zero_a) > 0 and len(non_zero_b) > 0:
            part2_result = self.analyze_continuous(non_zero_a, non_zero_b, group_names)
        else:
            part2_result = None
        
        # 전체 평균
        mean_a = np.mean(group_a)
        mean_b = np.mean(group_b)
        
        result = {
            'method': 'Two-Part Model (Zero-Inflated)',
            'metric_type': 'ratio',
            'overall_mean_a': mean_a,
            'overall_mean_b': mean_b,
            'zero_rate_a': zero_rate_a,
            'zero_rate_b': zero_rate_b,
            'conversion_analysis': part1_result,
            'amount_analysis': part2_result,
            'is_significant': part1_result.get('is_significant', False) or (part2_result and part2_result.get('is_significant', False)),
            'method_selection_reason': 'Zero-inflated 데이터 감지. Part1: 0 여부 비교, Part2: 0 제외 후 연속형 검정'
        }
        
        return result
    
    def analyze(
        self,
        group_a: np.ndarray,
        group_b: np.ndarray,
        metric_type: Optional[str] = None,
        group_names: Tuple = ("A", "B")
    ) -> Dict:
        """
        메인 분석 함수: 자동 데이터 진단 → 검정 선택 → 실행
        
        :param group_a: 컨트롤 그룹 데이터
        :param group_b: 트리트먼트 그룹 데이터
        :param metric_type: 지표 타입 (auto 감지하거나 명시)
        :param group_names: 그룹 이름
        :return: 분석 결과
        """
        
        # 데이터 정제
        group_a = np.array(group_a)
        group_b = np.array(group_b)
        
        # 메트릭 타입 진단
        if metric_type is None:
            detected_type_a = self.diagnose_data_type(group_a)
            detected_type_b = self.diagnose_data_type(group_b)
            metric_type = detected_type_a
        
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"📊 A/B Test Analysis")
            print(f"{'='*60}")
            print(f"✓ Detected Metric Type: {metric_type.upper()}")
            print(f"✓ Sample Size - {group_names[0]}: {len(group_a)}, {group_names[1]}: {len(group_b)}")
        
        # 분석 실행
        if metric_type == "binary":
            result = self.analyze_binary(group_a, group_b, group_names)
        elif metric_type == "ratio":
            result = self.analyze_ratio(group_a, group_b, group_names)
        else:  # continuous
            result = self.analyze_continuous(group_a, group_b, group_names)
        
        # 결과 출력
        if self.verbose:
            print(f"\n✓ Selected Test Method: {result['method']}")
            print(f"  Reason: {result.get('method_selection_reason', '')}")
            print(f"\n✓ Test Results:")
            if metric_type == 'binary':
                print(f"  {group_names[0]} Conversion Rate: {result['group_a_rate']:.4f}")
                print(f"  {group_names[1]} Conversion Rate: {result['group_b_rate']:.4f}")
                print(f"  Difference: {result['rate_difference_pct']:+.2f}%")
            else:
                print(f"  {group_names[0]} Mean: {result['group_a_mean']:.4f}")
                print(f"  {group_names[1]} Mean: {result['group_b_mean']:.4f}")
                print(f"  Difference: {result['mean_difference_pct']:+.2f}%")
            
            print(f"\n✓ Statistical Results:")
            print(f"  p-value: {result['p_value']:.6f}")
            print(f"  {result['effect_size_name']}: {result['effect_size']:.4f}")
            print(f"  95% CI: [{result['ci'][0]:.4f}, {result['ci'][1]:.4f}]")
            print(f"  Significant: {'✅ YES' if result['is_significant'] else '❌ NO'}")
        
        self.analysis_result = result
        return result
    
    @staticmethod
    def _calculate_cramers_v(observed: np.ndarray) -> float:
        """Cramér's V 효과 크기 계산"""
        chi2_stat = (observed[0,0] * observed[1,1] - observed[0,1] * observed[1,0]) ** 2 * observed.sum()
        chi2_stat /= observed.sum(axis=0).prod() * observed.sum(axis=1).prod()
        chi2_stat = abs(chi2_stat) if chi2_stat != 0 else 0
        
        n = observed.sum()
        min_dim = min(observed.shape) - 1
        cramers_v = np.sqrt(chi2_stat / (n * min_dim)) if n > 0 and min_dim > 0 else 0
        return cramers_v
    
    @staticmethod
    def _bootstrap_ci(
        group_a: np.ndarray,
        group_b: np.ndarray,
        metric_type: str = 'continuous',
        n_bootstrap: int = 10000,
        ci: float = 0.95
    ) -> Tuple:
        """부트스트랩 신뢰구간"""
        
        diffs = []
        for _ in range(n_bootstrap):
            sample_a = np.random.choice(group_a, len(group_a), replace=True)
            sample_b = np.random.choice(group_b, len(group_b), replace=True)
            
            if metric_type == 'binary':
                diff = sample_b.mean() - sample_a.mean()
            else:
                diff = sample_b.mean() - sample_a.mean()
            
            diffs.append(diff)
        
        diffs = np.array(diffs)
        alpha = 1 - ci
        lower = np.percentile(diffs, alpha/2 * 100)
        upper = np.percentile(diffs, (1 - alpha/2) * 100)
        
        return (lower, upper)


if __name__ == "__main__":
    # 테스트: 이진형 지표
    print("\n" + "="*60)
    print("TEST 1: Binary Metric (Conversion Rate)")
    print("="*60)
    
    np.random.seed(42)
    control_binary = np.random.binomial(1, 0.05, 5000)
    treatment_binary = np.random.binomial(1, 0.065, 5000)
    
    analyzer = ABTestAnalyzer(verbose=True)
    result = analyzer.analyze(control_binary, treatment_binary, group_names=("Control", "Treatment"))
    
    # 테스트: 연속형 지표
    print("\n" + "="*60)
    print("TEST 2: Continuous Metric (Revenue)")
    print("="*60)
    
    control_continuous = np.random.normal(100, 20, 1000)
    treatment_continuous = np.random.normal(110, 25, 1000)
    
    result = analyzer.analyze(control_continuous, treatment_continuous, 
                             metric_type='continuous',
                             group_names=("Control", "Treatment"))
