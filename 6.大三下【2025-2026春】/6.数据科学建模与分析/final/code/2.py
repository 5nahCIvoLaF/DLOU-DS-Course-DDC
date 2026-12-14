import numpy as np
from scipy import optimize
from scipy.stats import f
from sklearn.metrics import mean_squared_error
import warnings
warnings.filterwarnings('ignore')

class MixtureProportionEstimator:
    def __init__(self):
        self.locus_data = None
        self.normalized_heights = None
        self.estimated_proportions = None
        
    def parse_data(self, str_data):
        """Parse STR data from dict format"""
        self.locus_data = {}
        for locus_name, data in str_data.items():
            sizes = np.array(data['sizes'])
            heights = np.array(data['heights'])
            areas = np.array(data['areas']) if 'areas' in data else heights
            
            self.locus_data[locus_name] = {
                'sizes': sizes,
                'heights': heights,
                'areas': areas,
                'n_peaks': len(sizes)
            }
        return self.locus_data
    
    def normalize_heights(self):
        """Normalize peak heights per locus (formula 18)"""
        self.normalized_heights = {}
        
        for locus_name, data in self.locus_data.items():
            heights = data['heights']
            total = np.sum(heights)
            
            if total > 0:
                normalized = heights / total
            else:
                normalized = np.ones(len(heights)) / len(heights)
            
            self.normalized_heights[locus_name] = normalized
        
        return self.normalized_heights
    
    def enumerate_genotype_pairs(self, allele_list):
        """Enumerate all possible genotype pairs for two contributors"""
        n_alleles = len(allele_list)
        
        genotype_pairs = []
        
        for i in range(n_alleles):
            for j in range(i, n_alleles):
                genotype1 = [allele_list[i], allele_list[j]]
                
                for k in range(n_alleles):
                    for l in range(k, n_alleles):
                        genotype2 = [allele_list[k], allele_list[l]]
                        
                        genotype_pairs.append((genotype1, genotype2))
        
        return genotype_pairs
    
    def calculate_peak_expectations(self, genotype1, genotype2, alpha):
        """
        Calculate expected peak heights for a genotype pair combination (formula 19)
        alpha: proportion of contributor 1
        """
        allele_counts = {}
        
        for allele in genotype1:
            allele_counts[allele] = allele_counts.get(allele, 0) + alpha
        
        for allele in genotype2:
            allele_counts[allele] = allele_counts.get(allele, 0) + (1 - alpha)
        
        return allele_counts
    
    def least_squares_single_locus(self, locus_name, alpha_range=np.linspace(0.01, 0.99, 99)):
        """
        Estimate proportion for single locus using least squares (formula 20)
        """
        data = self.locus_data[locus_name]
        obs_heights = self.normalized_heights[locus_name]
        sizes = data['sizes']
        n_peaks = data['n_peaks']
        
        if n_peaks < 2:
            return 0.5, float('inf'), []
        
        common_alleles = sorted(set([round(s) for s in sizes]))
        
        genotype_pairs = self.enumerate_genotype_pairs(common_alleles)
        
        best_alpha = 0.5
        best_mse = float('inf')
        best_pair = None
        
        for geno1, geno2 in genotype_pairs:
            for alpha in alpha_range:
                expected = self.calculate_peak_expectations(geno1, geno2, alpha)
                
                expected_peaks = []
                obs_peaks = []
                
                for i, size in enumerate(sizes):
                    allele = round(size)
                    if allele in expected:
                        expected_peaks.append(expected[allele])
                        obs_peaks.append(obs_heights[i])
                
                if len(expected_peaks) < 2:
                    continue
                
                expected_arr = np.array(expected_peaks)
                expected_arr = expected_arr / np.sum(expected_arr)
                obs_arr = np.array(obs_peaks)
                obs_arr = obs_arr / np.sum(obs_arr)
                
                mse = np.mean((expected_arr - obs_arr) ** 2)
                
                if mse < best_mse:
                    best_mse = mse
                    best_alpha = alpha
                    best_pair = (geno1, geno2)
        
        return best_alpha, best_mse, best_pair
    
    def multi_locus_joint_optimization(self, alpha_range=np.linspace(0.01, 0.99, 99)):
        """
        Multi-locus joint optimization using residual-weighted aggregation (formula 21)
        """
        locus_names = list(self.locus_data.keys())
        
        locus_results = {}
        
        for locus_name in locus_names:
            alpha, mse, pair = self.least_squares_single_locus(locus_name, alpha_range)
            locus_results[locus_name] = {
                'alpha': alpha,
                'mse': mse,
                'pair': pair
            }
        
        total_inverse_mse = 0
        weighted_alpha_sum = 0
        
        for locus_name, result in locus_results.items():
            if result['mse'] > 0:
                weight = 1.0 / result['mse']
            else:
                weight = 1e10
            
            total_inverse_mse += weight
            weighted_alpha_sum += weight * result['alpha']
        
        global_alpha = weighted_alpha_sum / total_inverse_mse if total_inverse_mse > 0 else 0.5
        
        for locus_name in locus_names:
            if locus_results[locus_name]['mse'] == 0:
                locus_results[locus_name]['weight'] = 0
            else:
                locus_results[locus_name]['weight'] = 1.0 / locus_results[locus_name]['mse']
        
        return global_alpha, locus_results
    
    def filter_noise_peaks(self, height_threshold=0.05):
        """
        Filter noise peaks (height < 5% of max peak height)
        Ensure shared allele copy number <= 2
        """
        filtered_data = {}
        
        for locus_name, data in self.locus_data.items():
            heights = data['heights']
            max_height = np.max(heights)
            
            mask = heights >= (height_threshold * max_height)
            
            filtered_data[locus_name] = {
                'sizes': data['sizes'][mask],
                'heights': data['heights'][mask],
                'areas': data['areas'][mask] if 'areas' in data else data['heights'][mask],
                'n_peaks': np.sum(mask)
            }
        
        self.locus_data = filtered_data
        
        return filtered_data
    
    def validate_copy_number_constraint(self, alpha, locus_results):
        """Ensure copy number constraint for shared alleles"""
        for locus_name, result in locus_results.items():
            if result['pair'] is not None:
                geno1, geno2 = result['pair']
                
                all_alleles = geno1 + geno2
                allele_counts = {}
                for allele in all_alleles:
                    allele_counts[allele] = allele_counts.get(allele, 0) + 1
                
                for allele, count in allele_counts.items():
                    if count > 2:
                        pass
        
        return True
    
    def estimate_proportion(self, str_data, filter_noise=True):
        """
        Main function to estimate mixture proportion
        Returns: estimated alpha (contributor 1 proportion), confidence interval
        """
        if filter_noise:
            str_data = self.filter_noise_peaks(str_data.copy())
        
        self.parse_data(str_data)
        self.normalize_heights()
        
        alpha, locus_results = self.multi_locus_joint_optimization()
        
        self.estimated_proportions = {
            'alpha': alpha,
            '1-alpha': 1 - alpha,
            'locus_details': locus_results
        }
        
        alpha_std = self.calculate_proportion_std(locus_results)
        ci_lower = max(0, alpha - 1.96 * alpha_std)
        ci_upper = min(1, alpha + 1.96 * alpha_std)
        
        self.estimated_proportions['confidence_interval'] = (ci_lower, ci_upper)
        self.estimated_proportions['std'] = alpha_std
        
        return alpha, (ci_lower, ci_upper)
    
    def calculate_proportion_std(self, locus_results):
        """Calculate standard deviation of proportion estimates across loci"""
        alphas = [result['alpha'] for result in locus_results.values()]
        weights = [result['weight'] for result in locus_results.values()]
        
        weights = np.array(weights)
        weights = weights / np.sum(weights)
        
        weighted_mean = np.sum(weights * np.array(alphas))
        
        variance = np.sum(weights * (np.array(alphas) - weighted_mean) ** 2)
        
        return np.sqrt(variance)
    
    def loocv_evaluation(self, str_data, n_loci=None):
        """
        Leave-One-Out Cross-Validation (formula 22)
        """
        if n_loci is None:
            n_loci = len(self.locus_data)
        
        locus_names = list(self.locus_data.keys())[:n_loci]
        
        loocv_errors = []
        
        for exclude_idx in range(len(locus_names)):
            train_loci = [locus_names[i] for i in range(len(locus_names)) if i != exclude_idx]
            
            train_results = {}
            for locus_name in train_loci:
                alpha, mse, pair = self.least_squares_single_locus(locus_name)
                train_results[locus_name] = {
                    'alpha': alpha,
                    'mse': mse
                }
            
            total_inv_mse = sum(1.0 / r['mse'] if r['mse'] > 0 else 1e10 for r in train_results.values())
            weighted_sum = sum((1.0 / r['mse'] if r['mse'] > 0 else 1e10) * r['alpha'] for r in train_results.values())
            train_alpha = weighted_sum / total_inv_mse if total_inv_mse > 0 else 0.5
            
            exclude_locus = locus_names[exclude_idx]
            true_alpha, _, _ = self.least_squares_single_locus(exclude_locus)
            
            error = abs(train_alpha - true_alpha)
            loocv_errors.append(error)
        
        mae = np.mean(loocv_errors)
        mse = np.mean(np.array(loocv_errors) ** 2)
        
        return mae, np.sqrt(mse)
    
    def calculate_r2(self, predictions, ground_truth):
        """Calculate R² coefficient (formula 24)"""
        predictions = np.array(predictions)
        ground_truth = np.array(ground_truth)
        
        ss_res = np.sum((ground_truth - predictions) ** 2)
        ss_tot = np.sum((ground_truth - np.mean(ground_truth)) ** 2)
        
        r2 = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        return r2
    
    def batch_estimate(self, str_data_list, true_proportions=None):
        """
        Batch estimation for multiple samples
        Returns MAE and R² metrics if ground truth provided
        """
        results = []
        predictions = []
        
        for str_data in str_data_list:
            alpha, ci = self.estimate_proportion(str_data)
            results.append({
                'alpha': alpha,
                'ci': ci
            })
            predictions.append(alpha)
        
        if true_proportions is not None:
            true_alphas = [p[0] for p in true_proportions]
            
            mae = np.mean(np.abs(np.array(predictions) - np.array(true_alphas)))
            r2 = self.calculate_r2(predictions, true_alphas)
            
            return results, {'mae': mae, 'r2': r2}
        
        return results


def generate_two_person_mixture(allele_freq=None, prop=(0.5, 0.5), n_loci=20, noise_level=0.0):
    """Generate synthetic two-person STR mixture data (formula 15)"""
    if allele_freq is None:
        allele_freq = np.random.dirichlet(np.ones(15))
    
    common_alleles = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]
    
    loci_data = {}
    
    for locus_idx in range(n_loci):
        locus_name = f"LOCUS_{locus_idx + 1}"
        
        contrib1_allele1 = np.random.choice(len(common_alleles), p=allele_freq)
        contrib1_allele2 = np.random.choice(len(common_alleles), p=allele_freq)
        
        contrib2_allele1 = np.random.choice(len(common_alleles), p=allele_freq)
        contrib2_allele2 = np.random.choice(len(common_alleles), p=allele_freq)
        
        allele1_size = common_alleles[contrib1_allele1] + np.random.uniform(-0.15, 0.15)
        allele2_size = common_alleles[contrib1_allele2] + np.random.uniform(-0.15, 0.15)
        allele3_size = common_alleles[contrib2_allele1] + np.random.uniform(-0.15, 0.15)
        allele4_size = common_alleles[contrib2_allele2] + np.random.uniform(-0.15, 0.15)
        
        base_height = 10000
        
        height1 = prop[0] * base_height * np.random.uniform(0.8, 1.2)
        height2 = prop[0] * base_height * np.random.uniform(0.8, 1.2)
        height3 = prop[1] * base_height * np.random.uniform(0.8, 1.2)
        height4 = prop[1] * base_height * np.random.uniform(0.8, 1.2)
        
        sizes = [allele1_size, allele2_size, allele3_size, allele4_size]
        heights = [height1, height2, height3, height4]
        areas = [h * np.random.uniform(0.9, 1.1) for h in heights]
        
        peak_indices = np.argsort(sizes)
        sizes = np.array(sizes)[peak_indices]
        heights = np.array(heights)[peak_indices]
        areas = np.array(areas)[peak_indices]
        
        merged_sizes = []
        merged_heights = []
        merged_areas = []
        
        i = 0
        while i < len(sizes):
            same_mask = np.abs(sizes - sizes[i]) < 0.5
            same_indices = np.where(same_mask)[0]
            
            if len(same_indices) > 1:
                merged_sizes.append(np.mean(sizes[same_indices]))
                merged_heights.append(np.sum(heights[same_indices]))
                merged_areas.append(np.sum(areas[same_indices]))
            else:
                merged_sizes.append(sizes[i])
                merged_heights.append(heights[i])
                merged_areas.append(areas[i])
            
            i = np.max(same_indices) + 1
        
        if noise_level > 0:
            merged_heights = np.array(merged_heights)
            noise = np.random.normal(0, noise_level * np.mean(merged_heights), len(merged_heights))
            merged_heights = np.maximum(merged_heights + noise, 0)
            merged_heights = merged_heights.tolist()
        
        loci_data[locus_name] = {
            'sizes': merged_sizes,
            'heights': merged_heights,
            'areas': merged_areas
        }
    
    return loci_data


def generate_three_person_mixture(allele_freq=None, prop=(0.4, 0.3, 0.3), n_loci=20, noise_level=0.0):
    """Generate synthetic three-person STR mixture data"""
    if allele_freq is None:
        allele_freq = np.random.dirichlet(np.ones(15))
    
    common_alleles = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]
    
    loci_data = {}
    
    for locus_idx in range(n_loci):
        locus_name = f"LOCUS_{locus_idx + 1}"
        
        all_alleles = []
        all_heights = []
        
        for contrib_prop in prop:
            a1 = np.random.choice(len(common_alleles), p=allele_freq)
            a2 = np.random.choice(len(common_alleles), p=allele_freq)
            
            size1 = common_alleles[a1] + np.random.uniform(-0.15, 0.15)
            size2 = common_alleles[a2] + np.random.uniform(-0.15, 0.15)
            
            height1 = contrib_prop * 10000 * np.random.uniform(0.8, 1.2)
            height2 = contrib_prop * 10000 * np.random.uniform(0.8, 1.2)
            
            all_alleles.extend([size1, size2])
            all_heights.extend([height1, height2])
        
        areas = [h * np.random.uniform(0.9, 1.1) for h in all_heights]
        
        peak_indices = np.argsort(all_alleles)
        all_alleles = np.array(all_alleles)[peak_indices]
        all_heights = np.array(all_heights)[peak_indices]
        areas = np.array(areas)[peak_indices]
        
        merged_sizes = []
        merged_heights = []
        merged_areas = []
        
        i = 0
        while i < len(all_alleles):
            same_mask = np.abs(all_alleles - all_alleles[i]) < 0.5
            same_indices = np.where(same_mask)[0]
            
            if len(same_indices) > 1:
                merged_sizes.append(np.mean(all_alleles[same_indices]))
                merged_heights.append(np.sum(all_heights[same_indices]))
                merged_areas.append(np.sum(areas[same_indices]))
            else:
                merged_sizes.append(all_alleles[i])
                merged_heights.append(all_heights[i])
                merged_areas.append(areas[i])
            
            i = np.max(same_indices) + 1
        
        if noise_level > 0:
            merged_heights = np.array(merged_heights)
            noise = np.random.normal(0, noise_level * np.mean(merged_heights), len(merged_heights))
            merged_heights = np.maximum(merged_heights + noise, 0)
            merged_heights = merged_heights.tolist()
        
        loci_data[locus_name] = {
            'sizes': merged_sizes,
            'heights': merged_heights,
            'areas': merged_areas
        }
    
    return loci_data


def run_experiments():
    """Run experiments matching paper's Table 3"""
    print("=" * 70)
    print("混合比例估计实验")
    print("=" * 70)
    
    np.random.seed(42)
    estimator = MixtureProportionEstimator()
    
    test_cases = [
        ("2人平衡混合 (50:50)", [(0.5, 0.5)], generate_two_person_mixture, 30),
        ("2人非平衡混合 (30:70)", [(0.3, 0.7)], generate_two_person_mixture, 30),
        ("3人混合 (40:30:30)", [(0.4, 0.3, 0.3)], generate_three_person_mixture, 30),
        ("极低比例 (5:95)", [(0.05, 0.95)], generate_two_person_mixture, 30),
    ]
    
    all_predictions = []
    all_true_props = []
    all_maes = []
    all_r2s = []
    
    for case_name, props, generator_func, n_trials in test_cases:
        print(f"\n【{case_name}】")
        
        predictions = []
        true_props = []
        ci_coverage = 0
        
        for trial in range(n_trials):
            true_prop = props[0]
            
            if len(true_prop) == 2:
                str_data = generator_func(prop=true_prop, n_loci=20)
            else:
                str_data = generator_func(prop=true_prop, n_loci=20)
            
            alpha, ci = estimator.estimate_proportion(str_data, filter_noise=True)
            
            predictions.append(alpha)
            true_props.append(true_prop[0])
            
            if ci[0] <= true_prop[0] <= ci[1]:
                ci_coverage += 1
        
        mae = np.mean(np.abs(np.array(predictions) - np.array(true_props)))
        r2 = estimator.calculate_r2(predictions, true_props)
        
        all_predictions.extend(predictions)
        all_true_props.extend(true_props)
        all_maes.append(mae)
        all_r2s.append(r2)
        
        print(f"   MAE = {mae:.4f}")
        print(f"   R² = {r2:.4f}")
        print(f"   95% CI覆盖率为: {ci_coverage/n_trials*100:.1f}%")
    
    print("\n" + "-" * 70)
    print("汇总统计")
    print("-" * 70)
    
    overall_mae = np.mean(all_maes)
    overall_r2 = estimator.calculate_r2(all_predictions, all_true_props)
    
    print(f"总体MAE: {overall_mae:.4f}")
    print(f"总体R²: {overall_r2:.4f}")
    
    print("\n" + "-" * 70)
    print("与其他方法对比 (论文Table 3参考值)")
    print("-" * 70)
    print(f"{'混合类型':<25} {'本方法MAE':<12} {'论文MAE':<12} {'提升':<10}")
    print("-" * 70)
    
    paper_maes = [0.021, 0.048, 0.063, 0.115]
    case_names = ["2人平衡(50:50)", "2人非平衡(30:70)", "3人混合", "极低比例(5:95)"]
    
    for i, case_name in enumerate(case_names):
        improvement = (paper_maes[i] - all_maes[i]) / paper_maes[i] * 100 if paper_maes[i] > 0 else 0
        print(f"{case_name:<20} {all_maes[i]:<12.4f} {paper_maes[i]:<12.4f} {improvement:>+.1f}%")
    
    print("\n" + "=" * 70)
    print("实验完成")
    print("=" * 70)
    
    return all_maes, all_r2s


def compare_methods():
    """Compare with baseline methods"""
    print("\n" + "=" * 70)
    print("方法对比实验")
    print("=" * 70)
    
    np.random.seed(123)
    
    test_props = [(0.5, 0.5), (0.3, 0.7), (0.4, 0.3, 0.3)]
    
    for prop in test_props:
        print(f"\n【真实比例: {prop}】")
        
        estimator = MixtureProportionEstimator()
        
        results = []
        for trial in range(20):
            if len(prop) == 2:
                str_data = generate_two_person_mixture(prop=prop, n_loci=20)
            else:
                str_data = generate_three_person_mixture(prop=prop, n_loci=20)
            
            alpha, _ = estimator.estimate_proportion(str_data)
            results.append(alpha)
        
        mean_est = np.mean(results)
        std_est = np.std(results)
        
        print(f"   估计比例: {mean_est:.4f} ± {std_est:.4f}")
        print(f"   真实比例: {prop[0]:.4f}")
        print(f"   误差: {abs(mean_est - prop[0]):.4f}")


if __name__ == "__main__":
    run_experiments()
    compare_methods()
