import os
import re
import time
import random
import json
import urllib.parse
from collections import defaultdict
import jieba
import jieba.analyse
import jieba.posseg as pseg
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import nltk

# 初始化NLTK资源
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')


class EnhancedNLPProcessor:
    """增强版自然语言处理引擎"""

    def __init__(self):
        # 初始化停用词
        self.cn_stopwords = self._load_cn_stopwords()
        self.en_stopwords = set(stopwords.words('english'))

        # 加载专业词典
        self._load_tech_dictionaries()

        # 预编译正则表达式
        self.price_pattern = re.compile(
            r'(?:价格|price|售价|单价|报价)\s*[:：]?\s*[¥￥\$]?(\d+\.?\d*)|'
            r'[¥￥\$](\d+\.?\d*)\b'
        )
        self.sales_pattern = re.compile(r'(\d+[+人]?付款|已售\d+|销量\d+)')
        self.location_pattern = re.compile(r'([\u4e00-\u9fa5]{2,5}?(?:省|市|区|县))')

        # 技术关键词库
        self.tech_keywords = {
            '大数据': ['hadoop', 'spark', 'flink', 'hive', 'hbase', '大数据'],
            '数据库': ['mysql', 'redis', 'mongodb', 'oracle', 'sql'],
            '编程语言': ['python', 'java', 'c++', 'c#', 'scala', 'go', 'php']
        }

    def _load_cn_stopwords(self):
        """加载中文停用词"""
        base_stopwords = {
            '的', '了', '和', '是', '就', '都', '而', '及', '与', '在',
            '淘宝', '天猫', '包邮', '优惠', '促销', '现货', '中国', '详情',
            '查看', '收藏', '搜索', '宝贝', '店铺', '旺旺', '在线'
        }
        # 添加更多电商相关停用词
        ecommerce_stopwords = {
            '满减', '券后', '赠品', '包邮', '折扣', '特价', '秒杀', '活动',
            '新款', '正品', '旗舰店', '专营店', '官方', '自营', '现货'
        }
        return base_stopwords.union(ecommerce_stopwords)

    def _load_tech_dictionaries(self):
        """加载技术领域专业词典"""
        # 大数据相关
        jieba.add_word('大数据开发', freq=2000, tag='n')
        jieba.add_word('全栈开发', freq=1500, tag='n')
        jieba.add_word('Hadoop', freq=1000, tag='nz')
        jieba.add_word('Spark', freq=1000, tag='nz')
        jieba.add_word('Flink', freq=800, tag='nz')
        jieba.add_word('Hive', freq=800, tag='nz')

        # 编程语言
        jieba.add_word('Python', freq=1200, tag='nz')
        jieba.add_word('Java', freq=1200, tag='nz')
        jieba.add_word('C++', freq=800, tag='nz')

        # 尝试加载外部词典
        try:
            jieba.load_userdict('tech_dict.txt')
        except:
            pass

    def clean_text(self, html):
        """深度清理HTML，仅保留文本内容"""
        soup = BeautifulSoup(html, 'html.parser')

        # 移除所有标签，只保留文本
        for tag in soup(['script', 'style', 'iframe', 'noscript', 'svg']):
            tag.decompose()

        text = soup.get_text('\n', strip=True)

        # 清理文本
        text = re.sub(r'\n{3,}', '\n\n', text)  # 合并多余空行
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)  # 移除控制字符
        text = re.sub(r'[\u200b-\u200d\uFEFF]', '', text)  # 移除零宽字符

        return text

    def clean_and_segment(self, text):
        """深度清理和分词"""
        # 移除特殊字符和HTML残留
        text = re.sub(r'<[^>]+>|&[a-z]+;', '', text)
        text = re.sub(r'[\u200b-\u200d\uFEFF]', '', text)

        # 处理价格和数字格式
        text = re.sub(r'(\d+)[,，](\d+)', r'\1\2', text)  # 去除数字分隔符

        # 中文分词
        words = pseg.cut(text)

        # 过滤停用词和无效词
        filtered_words = []
        for word, flag in words:
            word_lower = word.lower()
            if (len(word) > 1 and
                    word_lower not in self.cn_stopwords and
                    not word.isdigit() and
                    flag not in ['x', 'm']):  # 过滤标点和数字
                filtered_words.append((word, flag))

        return filtered_words

    def extract_product_info(self, text):
        """从文本提取商品结构化信息"""
        # 提取价格
        price_matches = self.price_pattern.findall(text)
        prices = [m[0] or m[1] for m in price_matches if m[0] or m[1]]
        price = prices[0] if prices else None

        # 提取销量
        sales_match = self.sales_pattern.search(text)
        sales = sales_match.group(1) if sales_match else None

        # 提取发货地
        location_match = self.location_pattern.search(text)
        location = location_match.group(1) if location_match else None

        # 清理并分段文本
        cleaned_words = self.clean_and_segment(text)

        # 提取技术特征
        tech_features = self._extract_tech_features([w[0] for w in cleaned_words])

        # 构建标题
        title_words = []
        for word, flag in cleaned_words:
            if flag.startswith(('n', 'v', 'eng')):  # 名词、动词、英文
                title_words.append(word)
        title = ' '.join(title_words[:15])  # 限制标题长度

        # 提取关键词
        keywords = self._extract_keywords(title_words)

        return {
            'title': title,
            'price': price,
            'sales': sales,
            'location': location,
            'tech_features': tech_features,
            'keywords': keywords
        }

    def _extract_tech_features(self, words):
        """提取技术特征"""
        features = defaultdict(list)

        # 识别技术领域
        for word in words:
            word_lower = word.lower()
            for category, keywords in self.tech_keywords.items():
                if any(kw in word_lower for kw in keywords):
                    features[category].append(word)

        # 识别开发类型
        dev_types = ['开发', '设计', '分析', '算法', '架构']
        features['dev_type'] = [w for w in words if w in dev_types]

        # 识别服务类型
        service_types = ['代做', '代写', '定制', '接单', '培训']
        features['service'] = [w for w in words if w in service_types]

        return dict(features)

    def _extract_keywords(self, words):
        """提取关键词"""
        word_list = [w[0] for w in words]
        text = ' '.join(word_list)

        # 中文关键词提取
        keywords = jieba.analyse.extract_tags(
            text,
            topK=10,
            withWeight=False,
            allowPOS=('n', 'vn', 'v', 'eng', 'l', 'nr')
        )

        # 过滤停用词
        keywords = [kw for kw in keywords if kw.lower() not in self.cn_stopwords]
        return keywords[:8]  # 返回前8个关键词

    def analyze_products(self, text_block):
        """分析整个文本块提取多个商品"""
        # 按潜在商品分隔符分割文本
        split_pattern = re.compile(
            r'(?:\n{2,}|[¥￥\$]\d+\.?\d+|'
            r'\d+人付款|\d+\+人付款|已售\d+|'
            r'包邮|[\u4e00-\u9fa5]{2,5}?(?:省|市|区|县))'
        )

        chunks = []
        start = 0
        for match in split_pattern.finditer(text_block):
            chunk = text_block[start:match.start()].strip()
            if chunk:
                chunks.append(chunk)
            start = match.start()

        # 处理最后一个块
        final_chunk = text_block[start:].strip()
        if final_chunk:
            chunks.append(final_chunk)

        # 分析每个块
        products = []
        for chunk in chunks:
            if len(chunk) < 20:  # 跳过太短的块
                continue

            product = self.extract_product_info(chunk)
            if product['price'] or product['title']:
                products.append(product)

        return products[:50]  # 限制最大数量


class TaobaoScraper:
    """淘宝爬虫主类"""

    def __init__(self):
        self.output_dir = "taobao_data"
        os.makedirs(self.output_dir, exist_ok=True)
        self.wait_time = random.uniform(5, 10)
        self.max_retry = 3
        self.nlp_processor = EnhancedNLPProcessor()

    def init_driver(self):
        """初始化浏览器"""
        options = Options()
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        options.binary_location = r"G:\DOWNLOAD\chrome-win64\chrome.exe"
        driver = webdriver.Chrome(
            service=Service(r"C:\Users\YKSHb\Desktop\chromedriver-win64\chromedriver.exe"),
            options=options
        )

        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        })
        return driver

    def safe_get(self, driver, url):
        """安全访问页面"""
        try:
            driver.get(url)
            time.sleep(random.uniform(2, 4))
            return "淘宝" in driver.title or "taobao" in driver.current_url
        except:
            return False

    def run(self, search_query="大数据开发"):
        """主运行流程"""
        retry_count = 0
        while retry_count < self.max_retry:
            driver = self.init_driver()
            try:
                print(f"\n=== 第 {retry_count + 1} 次尝试 ===")

                # 访问淘宝
                print("访问淘宝首页...")
                if not self.safe_get(driver, "https://www.taobao.com"):
                    raise Exception("无法访问淘宝首页")
                time.sleep(random.uniform(3, 5))

                # 访问搜索页
                url = f"https://s.taobao.com/search?q={urllib.parse.quote(search_query)}"
                print(f"访问搜索页: {url}")
                if not self.safe_get(driver, url):
                    raise Exception("无法访问搜索页")

                # 等待页面加载
                print("等待页面加载...")
                time.sleep(self.wait_time)

                # 模拟滚动
                for _ in range(2):
                    driver.execute_script("window.scrollBy(0, 500)")
                    time.sleep(1)

                # 获取页面文本
                html = driver.page_source
                with open(os.path.join(self.output_dir, 'raw_page.html'), 'w', encoding='utf-8') as f:
                    f.write(html)

                # 提取商品信息
                print("提取商品信息...")
                clean_text = self.nlp_processor.clean_text(html)
                products = self.nlp_processor.analyze_products(clean_text)

                if not products:
                    raise Exception("未提取到商品信息")

                # 保存结果
                self.save_results(products)
                break

            except Exception as e:
                print(f"尝试失败: {str(e)}")
                retry_count += 1
                if retry_count < self.max_retry:
                    print(f"等待 {10 * retry_count} 秒后重试...")
                    time.sleep(10 * retry_count)
            finally:
                driver.quit()

    def save_results(self, products):
        """保存结果"""
        # JSON格式
        with open(os.path.join(self.output_dir, 'products.json'), 'w', encoding='utf-8') as f:
            json.dump(products, f, ensure_ascii=False, indent=2)

        # 文本格式
        text_output = []
        for prod in products:
            tech_features = ', '.join([
                f"{cat}:{', '.join(feats)}"
                for cat, feats in prod['tech_features'].items()
                if feats
            ])

            text_output.append(
                f"商品名称: {prod['title']}\n"
                f"价格: ¥{prod['price']}\n"
                f"销量: {prod.get('sales', '未知')}\n"
                f"发货地: {prod.get('location', '未知')}\n"
                f"技术特征: {tech_features}\n"
                f"关键词: {', '.join(prod.get('keywords', []))}\n"
            )

        with open(os.path.join(self.output_dir, 'products.txt'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(text_output))

        print(f"\n共提取 {len(products)} 个商品")
        if products:
            print("\n示例结果:")
            print('\n'.join(text_output[:3]))


if __name__ == "__main__":
    scraper = TaobaoScraper()
    scraper.run()
