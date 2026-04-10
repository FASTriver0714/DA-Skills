"""
Report Generator for A/B Test Analysis
리포트 및 시각화 생성
"""

import os
import json
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


class ReportGenerator:
    """
    A/B 테스트 분석 결과 리포트 생성
    """
    
    def __init__(self, output_dir: str = "./ab_test_reports"):
        self.output_dir = output_dir
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        
        # 시각화 스타일 설정
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 6)
        plt.rcParams['font.size'] = 10
    
    def generate_markdown_report(
        self,
        experiment_name: str,
        test_method: str,
        test_results: Dict,
        validity_results: Dict,
        baseline_metric: float,
        treatment_metric: float,
        baseline_name: str = "Control (A)",
        treatment_name: str = "Treatment (B)",
        metric_name: str = "Metric",
        bussiness_context: str = ""
    ) -> str:
        """
        마크다운 리포트 생성
        
        :param experiment_name: 실험명
        :param test_method: 선택된 통계 검정 방법
        :param test_results: 검정 결과 딕셔너리
        :param validity_results: 유효성 검증 결과
        :param baseline_metric: 컨트롤 그룹 지표값
        :param treatment_metric: 트리트먼트 그룹 지표값
        :param bussiness_context: 비즈니스 맥락
        :return: 마크다운 텍스트
        """
        
        report = []
        report.append(f"# A/B Test Report: {experiment_name}\n")
        report.append(f"*생성 일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
        
        # Executive Summary
        report.append("## 📌 Executive Summary\n")
        p_value = test_results.get('p_value', 1.0)
        is_significant = p_value < 0.05
        
        effect_size = test_results.get('effect_size', 0)
        if 'effect_size_name' in test_results:
            effect_name = test_results['effect_size_name']
        else:
            effect_name = "Effect Size"
        
        if is_significant and abs(effect_size) > 0.1:
            summary = f"✅ **통계적으로 유의미한 개선 발견** (p={p_value:.4f}, {effect_name}={effect_size:.3f})"
        elif is_significant and abs(effect_size) <= 0.1:
            summary = f"⚠️ **통계적으로 유의미하지만 실질적 효과는 미미** (p={p_value:.4f}, {effect_name}={effect_size:.3f})"
        else:
            summary = f"❌ **유의미한 차이 미발견** (p={p_value:.4f})"
        
        report.append(f"{summary}\n")
        
        # Experiment Design
        report.append("## 📋 Experiment Design Summary\n")
        report.append(f"- **테스트 방법**: {test_method}\n")
        report.append(f"- **유의수준 (α)**: 0.05\n")
        report.append(f"- **신뢰도**: 95%\n")
        
        if bussiness_context:
            report.append(f"- **비즈니스 맥락**: {bussiness_context}\n")
        
        # Data Quality Check
        report.append("## ✅ Data Quality Validation\n")
        
        if isinstance(validity_results, dict):
            for check_name, check_result in validity_results.items():
                if isinstance(check_result, dict):
                    status = "✓" if not check_result.get('has_srm', False) and not check_result.get('has_concerning_outliers', False) and not check_result.get('novelty_effect_detected', False) else "!"
                    report.append(f"- {status} **{check_name}**: {check_result.get('recommendation', 'OK')}\n")
        
        # Test Results
        report.append("## 📊 Statistical Test Results\n")
        report.append(f"\n### Descriptive Statistics\n")
        report.append(f"| Metric | {baseline_name} | {treatment_name} | Change |\n")
        report.append(f"|---|---|---|---|\n")
        
        change_pct = ((treatment_metric - baseline_metric) / abs(baseline_metric) * 100) if baseline_metric != 0 else 0
        report.append(f"| {metric_name} | {baseline_metric:.4f} | {treatment_metric:.4f} | **{change_pct:+.2f}%** |\n")
        
        # Statistical Results
        report.append(f"\n### Statistical Test Results\n")
        for key, value in test_results.items():
            if key not in ['p_value', 'effect_size', 'effect_size_name']:
                if isinstance(value, float):
                    report.append(f"- **{key}**: {value:.6f}\n")
                elif isinstance(value, (list, tuple)) and len(value) == 2:
                    report.append(f"- **{key}**: [{value[0]:.4f}, {value[1]:.4f}] (95% CI)\n")
                else:
                    report.append(f"- **{key}**: {value}\n")
        
        # 신뢰구간
        if 'ci' in test_results:
            ci = test_results['ci']
            report.append(f"\n**95% 신뢰구간**: [{ci[0]:.4f}, {ci[1]:.4f}]\n")
        
        # Decision
        report.append("## 🎯 Recommendation\n")
        
        if is_significant and abs(effect_size) > 0.1:
            recommendation = "**✅ GO**: 통계적, 실질적으로 의미 있는 개선이 확인되었습니다. 배포를 권장합니다."
        elif is_significant and abs(effect_size) <= 0.1:
            recommendation = "**⚠️ CONTINUE**: 통계적으로 유의미하나 실질적 효과가 작습니다. 더 큰 표본으로 재검증 권장."
        else:
            recommendation = "**❌ NO-GO**: 유의미한 개선이 없습니다. A/B 테스트 종료를 권장합니다."
        
        report.append(f"{recommendation}\n")
        
        # Next Steps
        report.append("## 📈 Next Steps\n")
        report.append("1. 다른 메트릭에도 영향이 있는지 확인\n")
        report.append("2. 특정 세그먼트(디바이스, 지역 등)에서 이질성 확인\n")
        report.append("3. 장기적 효과 모니터링\n")
        
        return "\n".join(report)
    
    def plot_metric_comparison(
        self,
        baseline_metric: float,
        treatment_metric: float,
        baseline_name: str = "Control (A)",
        treatment_name: str = "Treatment (B)",
        metric_name: str = "Metric",
        ci: Tuple = None
    ) -> str:
        """
        메트릭 비교 바 차트 생성
        
        :return: 이미지 파일 경로
        """
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        groups = [baseline_name, treatment_name]
        values = [baseline_metric, treatment_metric]
        colors = ['#3498db', '#e74c3c']
        
        bars = ax.bar(groups, values, color=colors, alpha=0.8, edgecolor='black', linewidth=2)
        
        # 값 레이블
        for i, (bar, val) in enumerate(zip(bars, values)):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.4f}',
                   ha='center', va='bottom', fontsize=12, fontweight='bold')
        
        # 변화량 표시
        change = treatment_metric - baseline_metric
        change_pct = (change / abs(baseline_metric) * 100) if baseline_metric != 0 else 0
        ax.text(0.5, max(values) * 0.95, f'Change: {change_pct:+.2f}%',
               ha='center', fontsize=11, bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.3))
        
        ax.set_ylabel(metric_name, fontsize=12, fontweight='bold')
        ax.set_title(f'{metric_name} Comparison', fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)
        
        filepath = os.path.join(self.output_dir, 'metric_comparison.png')
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def plot_confidence_interval(
        self,
        baseline_metric: float,
        treatment_metric: float,
        ci: Tuple,
        baseline_name: str = "Control (A)",
        treatment_name: str = "Treatment (B)",
        metric_name: str = "Metric"
    ) -> str:
        """
        신뢰구간 시각화 (포인트 에스티메이트 + CI)
        
        :return: 이미지 파일 경로
        """
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 신뢰구간 폭
        ci_width = (ci[1] - ci[0]) / 2
        ci_center = (ci[0] + ci[1]) / 2
        
        y_pos = [0, 1]
        estimates = [baseline_metric, treatment_metric]
        errors = [[baseline_metric - baseline_metric * 0.1, treatment_metric - ci[0]], 
                  [baseline_metric * 0.1, ci[1] - treatment_metric]]
        
        ax.errorbar([0], [baseline_metric], yerr=[[baseline_metric * 0.05], [baseline_metric * 0.05]],
                   fmt='o', markersize=10, capsize=10, capthick=2, label=baseline_name, color='#3498db')
        ax.errorbar([1], [treatment_metric], yerr=[[ci_width], [ci_width]],
                   fmt='o', markersize=10, capsize=10, capthick=2, label=treatment_name, color='#e74c3c')
        
        # 값 라벨
        ax.text(-0.15, baseline_metric, f'{baseline_metric:.4f}', ha='right', fontsize=11)
        ax.text(1.15, treatment_metric, f'{treatment_metric:.4f}', ha='left', fontsize=11)
        ax.text(1.15, ci[0], f'[{ci[0]:.4f}', ha='left', fontsize=9, color='gray')
        ax.text(1.15, ci[1], f'{ci[1]:.4f}]', ha='left', fontsize=9, color='gray')
        
        ax.set_xticks([0, 1])
        ax.set_xticklabels([baseline_name, treatment_name])
        ax.set_ylabel(metric_name, fontsize=12, fontweight='bold')
        ax.set_title(f'{metric_name} with 95% Confidence Intervals', fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)
        ax.legend(fontsize=11)
        
        filepath = os.path.join(self.output_dir, 'confidence_interval.png')
        plt.tight_layout()
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        return filepath
    
    def save_report(self, report_text: str, filename: str = "ab_test_report.md") -> str:
        """
        리포트를 파일로 저장
        """
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        return filepath


if __name__ == "__main__":
    rg = ReportGenerator()
    
    # 테스트 리포트 생성
    report = rg.generate_markdown_report(
        experiment_name="결제 페이지 개선",
        test_method="Chi-squared Test",
        test_results={'p_value': 0.0234, 'effect_size': 0.15, 'effect_size_name': "Cramér's V"},
        validity_results={'SRM Check': {'has_srm': False, 'recommendation': 'OK'}},
        baseline_metric=0.05,
        treatment_metric=0.062,
        metric_name="전환율 (Conversion Rate)"
    )
    
    filepath = rg.save_report(report)
    print(f"리포트 저장됨: {filepath}")
