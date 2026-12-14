import numpy as np
from scipy import stats
from scipy.special import softmax
from scipy.ndimage import gaussian_filter1d
from sklearn.mixture import GaussianMixture
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

class STRAnalyzer:
    def __init__(self, max_contributors=5):
        self.max_contributors = max_contributors
        self.em_model = None
        self.rf_model = None
        self.scaler = StandardScaler()
        
    def parse_str_data(self, str_data):
        """
        Parse STR data into locus information
        str_data: dict {locus_name: {'sizes': [], 'heights': [], 'areas': []}}
        """
        loci = {}
        for locus_name, data in str_data.items():
            sizes = np.array(data['sizes'])
            heights = np.array(data['heights'])
            areas = np.array(data['areas']) if 'areas' in data else heights
            loci[locus_name] = {
                'sizes': sizes,
                'heights': heights,
                'areas': areas,
                'n_peaks': len(sizes)
            }
        return loci
    
    def extract_local_features(self, locus_data):
        """Extract gene-level (local) features from a single locus"""
        heights = locus_data['heights']
        areas = locus_data['areas']
        sizes = locus_data['sizes']
        n_peaks = locus_data['n_peaks']
        
        features = {'n_peaks': n_peaks}
        
        if n_peaks >= 2:
            mean_h = np.mean(heights)
            std_h = np.std(heights)
            features['cv_h'] = std_h / mean_h if mean_h > 0 else 0
            
            areas_norm = areas / np.sum(areas) if np.sum(areas) > 0 else np.ones(n_peaks) / n_peaks
            features['area_entropy'] = -np.sum(areas_norm * np.log(areas_norm + 1e-10))
            
            peak_distances = np.diff(sizes)
            features['sigma_delta_s'] = np.std(peak_distances) if len(peak_distances) > 0 else 0
        else:
            features['cv_h'] = 0
            features['area_entropy'] = 0
            features['sigma_delta_s'] = 0
            
        return features
    
    def extract_global_features(self, loci_features):
        """Extract sample-level (global) features across all loci"""
        n_peaks_all = [f['n_peaks'] for f in loci_features.values()]
        
        mean_n = np.mean(n_peaks_all)
        std_n = np.std(n_peaks_all)
        skewness = stats.skew(n_peaks_all) if std_n > 0 else 0
        features = {
            'gamma_n': skewness,
            'n_loci': len(loci_features),
            'mean_peaks': mean_n,
            'std_peaks': std_n
        }
        
        return features
    
    def compute_correlation_matrix(self, loci_data):
        """Compute cross-locus peak height correlation matrix"""
        n_loci = len(loci_data)
        corr_matrix = np.zeros((n_loci, n_loci))
        locus_names = list(loci_data.keys())
        
        for i, li in enumerate(locus_names):
            for j, lj in enumerate(locus_names):
                if i == j:
                    corr_matrix[i, j] = 1.0
                elif i < j:
                    heights_i = loci_data[li]['heights']
                    heights_j = loci_data[lj]['heights']
                    
                    if len(heights_i) > 1 and len(heights_j) > 1:
                        corr = np.corrcoef(heights_i, heights_j)[0, 1]
                        corr_matrix[i, j] = corr if not np.isnan(corr) else 0
                        corr_matrix[j, i] = corr_matrix[i, j]
        
        return corr_matrix
    
    def extract_all_features(self, str_data):
        """Extract all features from STR data"""
        loci = self.parse_str_data(str_data)
        
        local_features_list = []
        for locus_name in loci:
            local_feat = self.extract_local_features(loci[locus_name])
            local_features_list.append(local_feat)
        
        global_feat = self.extract_global_features(loci)
        
        corr_matrix = self.compute_correlation_matrix(loci)
        
        eigenvalues = np.linalg.eigvalsh(corr_matrix)
        global_feat['corr_eigenvalues'] = eigenvalues
        
        all_features = {}
        for i, (locus_name, local_feat) in enumerate(zip(loci.keys(), local_features_list)):
            all_features[locus_name] = {**local_feat, **global_feat}
        
        return all_features, loci
    
    def construct_feature_vector(self, features_dict):
        """Construct unified feature vector from feature dictionary"""
        local_keys = ['n_peaks', 'cv_h', 'area_entropy', 'sigma_delta_s']
        global_keys = ['gamma_n', 'n_loci', 'mean_peaks', 'std_peaks']
        
        vectors = []
        for locus_name, feat in features_dict.items():
            vec = []
            for key in local_keys:
                vec.append(feat.get(key, 0))
            for key in global_keys:
                vec.append(feat.get(key, 0))
            
            corr_eig = feat.get('corr_eigenvalues', np.zeros(len(features_dict)))
            vec.extend(corr_eig[:5].tolist() if len(corr_eig) >= 5 else corr_eig.tolist())
            
            vectors.append(vec)
        
        return np.array(vectors)
    
    def fit_mixed_gaussian(self, feature_vectors):
        """Fit Gaussian Mixture Model for contributor number estimation"""
        X = self.scaler.fit_transform(feature_vectors)
        
        n_components_range = range(2, self.max_contributors + 1)
        best_model = None
        best_bic = np.inf
        best_k = 2
        
        for n_components in n_components_range:
            gmm = GaussianMixture(
                n_components=n_components,
                covariance_type='full',
                n_init=10,
                max_iter=200,
                random_state=42
            )
            gmm.fit(X)
            bic = gmm.bic(X)
            
            if bic < best_bic:
                best_bic = bic
                best_model = gmm
                best_k = n_components
        
        self.em_model = best_model
        return best_k
    
    def em_algorithm(self, X, max_iter=100, tol=1e-6):
        """EM algorithm for parameter estimation"""
        n_samples, n_features = X.shape
        
        gmm = GaussianMixture(
            n_components=self.em_model.n_components,
            covariance_type='full',
            n_init=1,
            max_iter=1,
            random_state=42
        )
        
        gmm.means_init = self.em_model.means_
        gmm.covariances_init = self.em_model.covariances_
        gmm.weights_init = self.em_model.weights_
        
        log_likelihood_old = -np.inf
        
        for iteration in range(max_iter):
            responsibilities = gmm.predict_proba(X)
            log_likelihood = gmm.score(X) * n_samples
            
            if abs(log_likelihood - log_likelihood_old) < tol:
                break
                
            log_likelihood_old = log_likelihood
            
            gmm.fit(X)
        
        return gmm
    
    def markov_random_field(self, loci_features, corr_matrix, k_estimate):
        """Integrate multi-locus joint probability using MRF"""
        beta = 0.5
        
        n_loci = len(loci_features)
        energy = 0.0
        
        for i in range(n_loci):
            for j in range(i + 1, n_loci):
                weight_ij = corr_matrix[i, j]
                diff = abs(loci_features[i]['n_peaks'] - loci_features[j]['n_peaks'])
                energy += beta * weight_ij * diff
        
        prior = np.exp(-energy)
        
        return prior
    
    def estimate_contributor_number(self, str_data):
        """Main function to estimate contributor number"""
        features_dict, loci = self.extract_all_features(str_data)
        feature_vectors = self.construct_feature_vector(features_dict)
        
        k_em = self.fit_mixed_gaussian(feature_vectors)
        
        corr_matrix = self.compute_correlation_matrix(loci)
        mrf_prior = self.markov_random_field(features_dict, corr_matrix, k_em)
        
        k_combined = int(k_em * (0.5 + 0.5 * mrf_prior))
        k_combined = np.clip(k_combined, 2, self.max_contributors)
        
        return k_combined
    
    def train_random_forest_classifier(self, train_data, train_labels):
        """Train Random Forest classifier for contributor number prediction"""
        X = np.array(train_data)
        y = np.array(train_labels)
        
        X_scaled = self.scaler.fit_transform(X)
        
        self.rf_model = RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        self.rf_model.fit(X_scaled, y)
        
        return self
    
    def predict_with_rf(self, str_data):
        """Predict contributor number using Random Forest"""
        features_dict, loci = self.extract_all_features(str_data)
        feature_vectors = self.construct_feature_vector(features_dict)
        
        X_scaled = self.scaler.transform(feature_vectors)
        prediction = self.rf_model.predict(X_scaled)
        
        return int(prediction[0])


def generate_synthetic_data(n_contributors, n_loci=20, prop=None, allele_freq=None):
    """Generate synthetic STR混合样本 data for testing"""
    if allele_freq is None:
        allele_freq = np.random.dirichlet(np.ones(15))
    
    if prop is None:
        prop = np.random.dirichlet(np.ones(n_contributors))
    
    common_alleles = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]
    
    loci_data = {}
    for locus_idx in range(n_loci):
        locus_name = f"LOCUS_{locus_idx + 1}"
        
        sizes = []
        heights = []
        areas = []
        
        for contributor in range(n_contributors):
            allele1_idx = np.random.choice(len(common_alleles), p=allele_freq)
            allele2_idx = np.random.choice(len(common_alleles), p=allele_freq)
            
            allele1_size = common_alleles[allele1_idx] + np.random.uniform(-0.1, 0.1)
            allele2_size = common_alleles[allele2_idx] + np.random.uniform(-0.1, 0.1)
            
            peak_height = prop[contributor] * 10000 * np.random.uniform(0.7, 1.3)
            peak_area = peak_height * np.random.uniform(0.8, 1.2)
            
            sizes.extend([allele1_size, allele2_size])
            heights.extend([peak_height, peak_height])
            areas.extend([peak_area, peak_area])
        
        peak_indices = np.argsort(sizes)
        sizes = np.array(sizes)[peak_indices]
        heights = np.array(heights)[peak_indices]
        areas = np.array(areas)[peak_indices]
        
        merged_sizes = []
        merged_heights = []
        merged_areas = []
        
        i = 0
        while i < len(sizes):
            same_allele_mask = np.abs(sizes - sizes[i]) < 0.5
            same_indices = np.where(same_allele_mask)[0]
            
            if len(same_indices) > 1:
                combined_height = np.sum(heights[same_indices])
                combined_area = np.sum(areas[same_indices])
                merged_sizes.append(np.mean(sizes[same_indices]))
                merged_heights.append(combined_height)
                merged_areas.append(combined_area)
            else:
                merged_sizes.append(sizes[i])
                merged_heights.append(heights[i])
                merged_areas.append(areas[i])
            
            i = np.max(same_indices) + 1
        
        loci_data[locus_name] = {
            'sizes': merged_sizes,
            'heights': merged_heights,
            'areas': merged_areas
        }
    
    return loci_data


def add_noise_to_data(loci_data, noise_level=0.2):
    """Add Gaussian noise to STR data for robustness testing"""
    noisy_data = {}
    
    for locus_name, data in loci_data.items():
        noisy_heights = data['heights'] + np.random.normal(0, noise_level * np.mean(data['heights']), len(data['heights']))
        noisy_heights = np.maximum(noisy_heights, 0)
        
        noisy_data[locus_name] = {
            'sizes': data['sizes'],
            'heights': noisy_heights.tolist(),
            'areas': data['areas']
        }
    
    return noisy_data


def calculate_metrics(predictions, ground_truth):
    """Calculate classification metrics"""
    predictions = np.array(predictions)
    ground_truth = np.array(ground_truth)
    
    accuracy = np.mean(predictions == ground_truth)
    
    confusion = np.zeros((6, 6))
    for p, t in zip(predictions, ground_truth):
        if 2 <= p <= 5 and 2 <= t <= 5:
            confusion[t - 2, p - 2] += 1
    
    tp = np.diag(confusion)
    fp = np.sum(confusion, axis=0) - tp
    fn = np.sum(confusion, axis=1) - tp
    
    recall = tp / (tp + fn + 1e-10)
    precision = tp / (tp + fp + 1e-10)
    specificity = []
    for i in range(4):
        tn = np.sum(confusion) - np.sum(confusion[i, :]) - np.sum(confusion[:, i]) + confusion[i, i]
        fp_val = np.sum(confusion[:, i]) - confusion[i, i]
        specificity.append(tn / (tn + fp_val + 1e-10))
    
    weighted_accuracy = np.average(accuracy)
    
    return {
        'accuracy': accuracy,
        'recall': recall,
        'precision': precision,
        'specificity': specificity,
        'weighted_accuracy': weighted_accuracy
    }


if __name__ == "__main__":
    np.random.seed(42)
    
    print("=" * 60)
    print("混合STR图谱贡献者人数识别系统")
    print("=" * 60)
    
    analyzer = STRAnalyzer(max_contributors=5)
    
    print("\n[1] 生成合成训练数据...")
    train_data = []
    train_labels = []
    
    for n_contrib in [2, 3, 4, 5]:
        for _ in range(50):
            prop = np.random.dirichlet(np.ones(n_contrib))
            str_data = generate_synthetic_data(n_contrib, n_loci=20, prop=prop)
            
            features_dict, loci = analyzer.extract_all_features(str_data)
            feature_vec = analyzer.construct_feature_vector(features_dict)
            
            mean_features = np.mean(feature_vec, axis=0)
            train_data.append(mean_features)
            train_labels.append(n_contrib)
    
    print(f"   训练样本数: {len(train_data)}")
    
    print("\n[2] 训练随机森林分类器...")
    analyzer.train_random_forest_classifier(train_data, train_labels)
    
    print("\n[3] 生成测试数据...")
    test_data = []
    test_labels = []
    
    for n_contrib in [2, 3, 4, 5]:
        for trial in range(20):
            prop = np.random.dirichlet(np.ones(n_contrib))
            str_data = generate_synthetic_data(n_contrib, n_loci=20, prop=prop)
            
            features_dict, loci = analyzer.extract_all_features(str_data)
            feature_vec = analyzer.construct_feature_vector(features_dict)
            
            mean_features = np.mean(feature_vec, axis=0)
            test_data.append(mean_features)
            test_labels.append(n_contrib)
    
    print(f"   测试样本数: {len(test_data)}")
    
    print("\n[4] 独立测试 (合成数据无噪声)...")
    predictions = []
    for i, test_vec in enumerate(test_data):
        test_scaled = analyzer.scaler.transform([test_vec])
        pred = analyzer.rf_model.predict(test_scaled)[0]
        predictions.append(pred)
    
    metrics = calculate_metrics(predictions, test_labels)
    print(f"   准确率: {metrics['accuracy']*100:.2f}%")
    print(f"   各类别召回率: {metrics['recall']}")
    print(f"   各类别精确率: {metrics['precision']}")
    
    print("\n[5] 噪声鲁棒性测试...")
    noise_levels = [0.1, 0.15, 0.2, 0.25]
    base_predictions = predictions.copy()
    
    for noise_level in noise_levels:
        noisy_predictions = []
        for i, test_vec in enumerate(test_data):
            noisy_vec = test_vec + np.random.normal(0, noise_level * np.std(test_vec), test_vec.shape)
            noisy_scaled = analyzer.scaler.transform([noisy_vec])
            pred = analyzer.rf_model.predict(noisy_scaled)[0]
            noisy_predictions.append(pred)
        
        base_correct = np.sum(np.array(base_predictions) == np.array(test_labels))
        noisy_correct = np.sum(np.array(noisy_predictions) == np.array(test_labels))
        decay_rate = (base_correct - noisy_correct) / base_correct * 100 if base_correct > 0 else 0
        
        print(f"   噪声σ={noise_level}: 衰减率 = {decay_rate:.2f}%")
    
    print("\n[6] 端到端系统测试...")
    for n_contrib in [2, 3, 4]:
        props = [
            [0.5, 0.5],
            [0.3, 0.7],
            [0.4, 0.3, 0.3],
            [0.25, 0.25, 0.25, 0.25]
        ]
        
        str_data = generate_synthetic_data(n_contrib, n_loci=20, prop=props[n_contrib-2])
        estimated_k = analyzer.estimate_contributor_number(str_data)
        rf_k = analyzer.predict_with_rf(str_data)
        
        print(f"   {n_contrib}人混合 - GMM估计: {estimated_k}, RF预测: {rf_k}")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
