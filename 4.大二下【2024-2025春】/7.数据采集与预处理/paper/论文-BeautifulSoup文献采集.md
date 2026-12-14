基于BeautifulSoup的大连海洋大学学报和PubMed数据爬取

Yue-xin GENG1

1(大连海洋大学 信息工程学院,大连 辽宁  116023)

通讯作者:

摘  要:    本文基于BeautifulSoup构建了一种文献采集方法，针对大连海洋大学学报和PubMed数据库实现了高效、稳定的数据爬取。系统采用双格式URL生成算法和三级解析架构，解决了期刊网站历史数据格式不统一和动态网页解析的难题。在大连海洋大学学报的采集任务中，系统成功获取1980-2025年间3087篇论文的完整元数据及全文PDF；在PubMed数据库中，通过关键词组合检索获取了117篇相关文献的详细信息。

关键词:    网络爬虫; BeautifulSoup; 文献采集; 大连海洋大学学报; PubMed

中图法分类号:    TP391

中文引用格式:

英文引用格式:

Web Scraping of Journal of Dalian Ocean University and PubMed Data Using BeautifulSoup

GENG Yue-Xin1

1(College of Information Engineering, Dalian Ocean University, Liaoning 116023, China)

Abstract:  This study proposes a literature collection method based on BeautifulSoup, achieving efficient and stable data crawling for the Journal of Dalian Ocean University and the PubMed database. The system employs a dual-format URL generation algorithm and a three-tier parsing architecture, addressing challenges including inconsistent historical data formats on journal websites and dynamic webpage parsing. In the collection task for the Journal of Dalian Ocean University, the system successfully retrieved complete metadata and full-text PDFs of 3,087 articles published between 1980 and 2025. For the PubMed database, detailed information of 117 relevant articles was obtained through combined keyword searches.

Key words:  web crawler; BeautifulSoup; literature collection; Journal of Dalian Ocean University; PubMed

随着信息技术的快速发展，学术数据的规模呈指数级增长，如何高效获取和分析海量文献数据已成为科研工作的重要挑战。大连海洋大学学报（Journal of Dalian Ocean University）作为国内海洋科学领域的重要学术期刊，积累了丰富的科研成果；而PubMed作为国际知名的生物医学文献数据库，收录了大量高质量的研究论文。然而，传统的手动检索方式效率低下，难以满足大规模数据分析的需求。

网络爬虫技术（Web Scraping）为自动化数据采集提供了有效解决方案。BeautifulSoup是Python中广泛使用的HTML/XML解析库，能够高效地从网页中提取结构化数据，适用于学术文献的批量获取与分析。本文基于BeautifulSoup构建数据爬取方法，实现对大连海洋大学学报和PubMed数据库的自动化采集，旨在提高文献检索效率，并为后续的文本挖掘、知识图谱构建等研究提供数据支持。

本文主要工作总结如下。

（1）基于Python语言的BeautifulSoup4库，设计并实现了一种网络爬虫方法。该方法整合了网页请求、HTML解析、异常处理等核心功能模块。通过优化XPath与CSS选择器的组合使用策略，提升了该方法的数据定位准确性和爬取效率。

（2）针对大连海洋大学学报网站的结构特征，实现了对期刊各期论文的元数据（包括题名、作者、机构、摘要、关键词、参考文献等）的完整抓取，并获取了全文PDF文件的下载链接。该方法累计采集了1980-2025年间论文数据3087篇。

（3）结合医学主题词表，建立了基于关键词组合检索的PubMed数据网络爬虫方法。通过模拟高级检索策略，获取了近五年内与目标研究主题相关的部分文献记录（包括PMID、DOI、作者信息、摘要等）。

## 研究对象

本文以大连海洋大学学报（https://xuebao.dlou.edu.cn/CN/home）和PubMed生物医学文献数据库（https://pubmed.ncbi.nlm.nih.gov）作为研究对象，进行文献数据的采集。

对于大连海洋大学学报，本文爬取了该期刊自1980创刊，至2025年最新一期的所有论文数据。这些数据包括论文的元数据信息，如标题、作者、单位、摘要、关键词、发表日期、DOI等，以及对应的PDF格式的论文全文。

对于PubMed，本文选取“Ruditapes pathway”作为关键词组合，检索对应关键词的论文数据。这些数据包括文献基本信息如PMID、DOI、作者信息、摘要等。

## 研究方法

本文所提方法主要基于BeautifulSoup4，下面介绍研究方法。

## 网站设计分析

网络爬虫技术在处理不同的网页设计时，要采用不同的方法，故需要先对网站设计进行分析。网站设计根据数据的加载方式可以分为静态网页和动态网页。

静态网页指通过标记语言将网页数据固定在网页上，即固定的网页。动态网页是指基于用户的请求与交互而通过实时数据生成的网页，相较静态网页，动态网页可以提供更符合用户需求的内容和功能[1]。一般来说，动态网页和静态网页可以通过查看网页源代码来区分，动态网页高度依赖JavaScript等语言和服务器端交互，内容根据用户操作动态生成，网页复杂度高。反之则可以认为是静态网页。

经分析，大连海洋大学学报网页和PubMed网页均采用动态网页设计，依赖JavaScript和服务器端交互，动态生成页面。但上述两个网页的数据均为显式给出，故可以采用处理静态网页的方法进行数据爬取。

## 爬虫技术选取

本文选取BeautifulSoup4作为爬虫技术。Python提供了多种网络数据爬虫工具，其中BeautifulSoup就是其中之一。BeautifulSoup是Python的一个库，最主要的功能就是从网页爬取数据。该库提供了系统化的API接口，能够高效解析HTML/XML文档并提取目标数据[2]。

爬虫方法设计

爬虫方法的核心流程如图1所示。

图1 爬虫方法核心流程

下面对网页请求方法、数据获取方法和数据存储方法进行展开。

网页请求方法

本文采用基于BeautifulSoup4的网页请求方法，针对大连海洋大学学报和PubMed数据库的不同技术特点，设计了如算法1所示的爬取方案。该算法集成了动态网页加载检测、请求头伪装、自动间隔重试等技术。

**算法1. 网页请求方法**

输入：目标期刊URL集合

输出：网页文件数据

Algorithm 1: 网页请求

1: procedure CRAWL_PAGE(url)

2:    headers ← 构造HTTP头(User-Agent, Accept-Language)

3:    for retry ← 1 to MAX_RETRY do

4:        try:

5:            response ← requests.get(url, headers=headers, timeout=15)

6:            if response.status_code == 200:

7:                if is_dynamic_page(response.text):

8:                    soup ← BeautifulSoup(render_with_selenium(response.text), 'html.parser')

9:                else:

10:                   soup ← BeautifulSoup(response.text, 'html.parser')

11:               metadata ← extract_metadata(soup)  ▷ 调用元数据提取模块

12:               return metadata

13:           else if response.status_code == 404:

14:               url ← try_alternative_format(url)  ▷ 尝试补零格式

15:       except Exception as e:

16:           log_error(e)

17:           sleep(random.uniform(0.5, 2))

18:   return None

## 数据获取方法

本文设计了一种多层次网页解析方法，针对学术文献网站的结构特点，采用三级解析架构。如算法2所示，首先获取期刊元数据，接着通过页面检测和多个并行的选择器方案获取和遍历文章列表，最后对每个单篇文章进行解析。

**算法2. 网页解析方法**

输入：网页文件数据

输出：网页内容元数据

Algorithm 2: 多级网页解析算法

1: procedure PARSE_PAGE(html)

2:    soup ← BeautifulSoup(html, 'html.parser')

3:

4:    # 一级解析：期刊元数据

5:    issue_meta ← EXTRACT_ISSUE_METADATA(soup)

6:

7:    # 二级解析：文章列表

8:    article_list ← []

9:    for article_node in soup.select('ul.article-list > li.noselectrow'):

10:       try:

11:           # 三级解析：单篇文章

12:           article_data ← {

13:               'title': EXTRACT_TITLE(article_node),

14:               'authors': EXTRACT_AUTHORS(article_node),

15:               'doi': EXTRACT_DOI(article_node),

16:               'abstract': EXTRACT_ABSTRACT(article_node),

17:               'metrics': EXTRACT_METRICS(article_node)

18:           }

19:           article_list.append(article_data)

20:       except ParseError as e:

21:           LOG_ERROR(e)

22:           continue

23:

24:   return {

25:       'issue_meta': issue_meta,

26:       'articles': article_list,

27:       'stats': CALC_STATS(article_list)

28:   }

数据存储方法

本文设计一种双层次的数据存储方法，如算法3所示。其中，第一层进行论文元数据的存储，第二层进行论文全文的存储（如果开放下载）。

**算法3. 数据存储方法**

输入：网页内容元数据

输出：存储到本地的文件

Algorithm 3: 双模态数据存储算法

PDF存储引擎核心操作

procedure PDFStorageEngine.execute(url, filename, retry_policy)

1:    filepath ← JOIN_PATH(self.storage_dir, SANITIZE_FILENAME(filename))

2:    for attempt in 1..retry_policy.max_attempts do

3:        try:

4:            response ← GET(url, timeout=15)

5:            if response.status = 200 then

6:                WRITE_BINARY(filepath, response.content)

7:                return filepath

8:        except NetworkException as e:

9:            SLEEP(retry_policy.backoff * (2 ** attempt))

10:   return None

元数据存储核心操作

procedure MetadataStorage.append(record)

1:    LOCK_FILE(self.filepath)  # 防止并发写入冲突

2:    try:

3:        with OPEN(self.filepath, 'a', encoding='utf-8-sig') as f:

4:            writer ← CSV_DICT_WRITER(f, fieldnames=self.header)

5:            VALIDATE_SCHEMA(record)  # 检查字段完整性

6:            writer.writerow(TRANSFORM_NULLS(record))

7:    finally:

8:        UNLOCK_FILE(self.filepath)

通过这一系列算法，即实现了和网页的交互及其数据的获取和存储。

方法的应用

本节对上述方法进行实现和应用。

爬取大连海洋大学学报

大连海洋大学学报的网址为https://xuebao.dlou.edu.cn/CN/home，在进入具体的期刊时，网址会相应地变化。以2025年第40卷第2期为例，该期的网址为https://xuebao.dlou.edu.cn/CN/Y2025/V40/I2。可以观察到，home字段被替换成了按某格式标准化的年份、卷号和期号。凭借着这种规律，就可以推导出其他期的网址。

将推导得到的网址列表进行遍历，就可以得到对应的网页文件。对网页文件进行网页元素定位，就可以得到论文元数据的所在位置。表1给出了部分论文元数据类型和对应的位置信息。

表1  大连海洋大学学报部分论文元数据对应位置信息

| 元数据类型 | 对应的位置信息（CSS选择器语法） |
| --- | --- |
| 文章标题和链接 | 'div', class_='j-title-1').find('a') |
| 作者信息 | 'div', class_='j-author' |
| 卷期 | 'div', class_='j-volumn-doi' |
| doi信息 | 'a', class_='j-doi' |
| 文章摘要 | 'div', class_='j-abstract' |

在该网站上运行爬虫方法，共爬取到3087篇文章，并进行了下载。图2-3分别展示了存储论文元数据的csv文件和下载的论文pdf文件（均为部分结果）。

图2 存储大连海洋大学学报论文元数据到本地

图3 存储大连海洋大学学报论文全文文件到本地

爬取PubMed数据库

PubMed的官网网址为https://pubmed.ncbi.nlm.nih.gov。本文选择Ruditapes（蛤仔属）和pathway（路径）作为关键词进行检索。检索后的网址为https://pubmed.ncbi.nlm.nih.gov/?term=Ruditapes+pathway，可以观察到关键词与检索后网址的对应关系。本文直接将检索后的网址作为入口，获取所有检索结果的论文元数据。

网页解析的方式与大连海洋大学学报的解析方式类似，此处从略。在该网站上运行爬虫方法，共爬取了117篇论文的元数据。

## 结论与讨论

本文基于BeautifulSoup4构建了一种学术文献采集方法，成功实现了对大连海洋大学学报和PubMed数据库的数据采集。系统采用双格式URL生成算法，有效解决了期刊网站历史数据格式不统一的问题。在数据采集过程中，开发的三级解析架构准确识别了两种数据源的差异化结构特征，实现了大连海洋大学学报论文信息的采集和PubMed搜索结果的采集。

需要指出，根据知网统计，大连海洋大学学报截至2025.7.8共出版3332篇文章，但本文只爬取了3087篇，原因可能有（1）本文所设计的采集方法存在缺陷，没有遍历所有期号。（2）学报官网有未收录的文献，如文章评论、目录等，但知网仍将其算作出版文章数量，导致在官网爬取到的文献数量偏低。关于具体的原因还有待进一步探索。

References:

赵朝进.基于PHP技术的动态网页设计和实现[J].电脑知识与技术,2023,19(33):21-23.DOI:10.14004/j.cnki.ckt.2023.1767.

欧阳元东.基于Python的网站数据爬取与分析的技术实现策略[J].电脑知识与技术,2020,16(13):262-263.DOI:10.14004/j.cnki.ckt.2020.1700.

鞠慧.热销图书爬取数据的BeautifulSoup库解析[J].福建电脑,2021,37(05):133-134.DOI:10.16707/j.cnki.fjpc.2021.05.038.

沈承放,莫达隆.beautifulsoup库在网络爬虫中的使用技巧及应用[J].电脑知识与技术,2019,15(28):13-16.DOI:10.14004/j.cnki.ckt.2019.3529.

迟殿委.基于Python的网页图片爬取[J].电脑编程技巧与维护,2019,(05):129-130+155.DOI:10.16184/j.cnki.comprg.2019.05.048.

## 附录1  关于“结论与讨论”的进一步研究

文章正文的“结论与讨论”指出：“据知网统计，大连海洋大学学报截至2025.7.8共出版3332篇文章，但本文只爬取了3087篇…关于具体的原因还有待进一步探索。”为了解决此问题，这里对本文采用的方法架构、对象结构进一步研究。

（一）对原有方法的改进

经URL的遍历验证，原有方法确实存在缺陷。学报网站的URL存在部分期号合并的情况，如1994年第9卷第1、2期则是合并保存在一个URL中，网址为https://xuebao.dlou.edu.cn/CN/Y1994/V9/I1%E3%80%812。其中，“%E3%80%81”是URL编码，表示中文字符“、”。

改进后的方法考虑了这一情况，把文章的获取量提升到了3158篇。但此数量与知网收录的文章数量仍有差距。

（二）对文章总数偏差的研究

首先研究其他数据库的文章收录计数机制。不失一般性，除了调查知网数据库外，这里还引入维普数据库进行调查。知网显示的出版文章数量为3332篇，维普为3455篇（显示为3182篇文献）。

在2009年，该期刊出了一增刊，文章数为65篇，官网未收录此增刊，但维普和知网均收录。以维普的3182为基准，在官网应当获取到的期刊数量应当为3182-65=3117篇，与3158不符，原因如下。

1. 维普只收录了此期刊1983年及之后的数据，1983年之前，此期刊的出版文献数量为30篇。

2. 有部分文章因为某些原因，该学报官网没有收录，如【梁殿超.我校有3项科研项目通过鉴定[J].大连水产学院学报,2006,21(01):71-71.】、【我校承担的省软科学重大科研项目通过鉴定[J].大连水产学院学报,2004,19(02):F003-F003.】等，共计11篇。

由此观之，能够从官网爬取的文献总数即为3158篇，与改进后的方法爬取的数目相吻合，可以验证改进后的方法已经可以爬取官网所收录的所有文献。

附录2  本文（正文）所使用的代码

1. 爬取大连海洋大学学报元数据

import requests

from bs4 import BeautifulSoup

import re

from urllib.parse import urljoin, quote

import time

from concurrent.futures import ThreadPoolExecutor, as_completed

import csv

from collections import defaultdict

import random

## 附录 2 · 爬虫实现代码

```python
# 全局配置

HEADERS = {

'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',

'Accept-Language': 'zh-CN,zh;q=0.9',

'Referer': 'https://xuebao.dlou.edu.cn/'

}

REQUEST_TIMEOUT = 20

MAX_RETRIES = 3

DELAY_RANGE = (0.5, 1.5)  # 随机延迟范围

def generate_valid_urls():

"""生成有效的URL格式（支持正序和倒序复合期号）"""

base_formats = [

"https://xuebao.dlou.edu.cn/CN/Y{year}/V{volume:02d}/I{issue}",  # 补零格式

"https://xuebao.dlou.edu.cn/CN/Y{year}/V{volume}/I{issue}"  # 原始格式

]

issue_urls = []

def add_url(year, volume, issue):

"""内部函数：添加有效格式的URL"""

for fmt in base_formats:

try:

# 处理复合期号URL编码

if '、' in str(issue):

encoded_issue = quote(str(issue))

url = fmt.format(year=year, volume=volume, issue=encoded_issue)

else:

url = fmt.format(year=year, volume=volume, issue=issue)

issue_urls.append(url)

except (ValueError, KeyError):

continue

# 特殊处理已知的倒序复合期号

special_composite_issues = {

1993: [(8, "3、2")],  # 1993年第8卷第3、2期

1994: [(9, "1、2")],  # 1994年第9卷第1、2期

1989: [(4, "3、4")]   # 1989年第4卷第3、4期

}

# 2025年（最新）

for issue in range(1, 3):

add_url(2025, 40, issue)

# 添加可能的复合期号

if issue == 1:

add_url(2025, 40, f"{issue}、{issue+1}")

# 2006-2024年（每年6期）

for year in range(2006, 2025):

volume = year - 1985

# 先处理特殊倒序期号

if year in special_composite_issues:

for vol, issue in special_composite_issues[year]:

add_url(year, vol, issue)

# 常规期号

for issue in range(1, 7):

add_url(year, volume, issue)

# 添加正序复合期号

if issue % 2 == 1 and issue < 6:

add_url(year, volume, f"{issue}、{issue+1}")

# 添加倒序复合期号可能性

if issue > 1:

add_url(year, volume, f"{issue}、{issue-1}")

# 1986-2005年（每年4期）

for year in range(1986, 2006):

volume = year - 1985

# 先处理特殊倒序期号

if year in special_composite_issues:

for vol, issue in special_composite_issues[year]:

add_url(year, vol, issue)

# 常规期号

for issue in range(1, 5):

add_url(year, volume, issue)

# 添加正序复合期号

if issue % 2 == 1 and issue < 4:

add_url(year, volume, f"{issue}、{issue+1}")

# 添加倒序复合期号可能性

if issue > 1:

add_url(year, volume, f"{issue}、{issue-1}")

# 1980-1985年（特殊卷期）

early_years = [

(1985, 1, '1'), (1984, 1, '1'), (1983, 4, '1'),

(1982, 3, '1'), (1981, 2, '1'), (1980, 1, '1')

]

for year, volume, issue in early_years:

add_url(year, volume, issue)

# 去重并保持原始顺序

seen = set()

return [url for url in issue_urls if not (url in seen or seen.add(url))]

def get_with_retry(url, session=None):

"""带重试机制的请求函数（增强版）"""

session = session or requests.Session()

for attempt in range(MAX_RETRIES):

try:

time.sleep(random.uniform(*DELAY_RANGE))

response = session.get(

url,

headers=HEADERS,

timeout=REQUEST_TIMEOUT,

allow_redirects=True

)

# 特别处理404状态

if response.status_code == 404:

print(f"确认无效URL（404）: {url}")

return None

response.raise_for_status()

response.encoding = 'utf-8'

# 检查是否返回有效内容

if len(response.text) < 1000 and "您访问的页面不存在" in response.text:

print(f"页面不存在: {url}")

return None

return response

except requests.exceptions.RequestException as e:

print(f"请求失败 [{url}] (尝试 {attempt + 1}/{MAX_RETRIES}): {str(e)}")

if attempt == MAX_RETRIES - 1:

return None

time.sleep(2 ** attempt)  # 指数退避

def parse_article_list(soup, issue_url):

"""解析文章列表（最终版）"""

articles = []

# 从URL中提取年份、卷号、期号（支持复合期号）

url_pattern = r'/CN/Y(\d{4})/V(\d+)/I([%\d、]+)'

match = re.search(url_pattern, issue_url)

if match:

year, volume, issue = match.groups()

issue = issue.replace('%E3%80%81', '、')  # URL解码顿号

else:

year, volume, issue = "", "", ""

# 解析期号信息（增强容错）

issue_info = soup.find('h3', class_='latest-issue')

pub_date = ""

if issue_info:

issue_text = issue_info.get_text(strip=True)

pub_date_match = re.search(r'刊出日期：(\d{4}-\d{2}-\d{2})', issue_text)

pub_date = pub_date_match.group(1) if pub_date_match else ""

# 定位文章列表（多重尝试）

article_list = soup.find('ul', class_='article-list')

if not article_list:

print(f"警告：未找到文章列表 [{issue_url}]")

return []

# 解析每篇文章

for li in article_list.find_all('li', class_='noselectrow'):

try:

# 标题和链接

title_tag = li.find('div', class_='j-title-1').find('a')

title = title_tag.get_text(strip=True)

link = urljoin(issue_url, title_tag['href'])

# 作者信息

authors_div = li.find('div', class_='j-author')

authors = authors_div.get_text(strip=True) if authors_div else ""

# 卷期页码信息

volumn_info = li.find('div', class_='j-volumn-doi')

pages = ""

if volumn_info:

volumn_text = volumn_info.get_text(strip=True)

pages_match = re.search(r'(\d+)\s*[-—]\s*(\d+)', volumn_text) or \

re.search(r'(\d+)\s*,\s*(\d+)', volumn_text)

if pages_match:

pages = '-'.join(pages_match.groups())

# DOI链接

doi = ""

doi_tag = li.find('a', class_='j-doi')

if doi_tag and 'doi.org' in doi_tag.get('href', ''):

doi = doi_tag['href']

# 摘要点击量

abstract_click = "0"

abstract_span = li.find('span', class_='article-abstract')

if abstract_span:

click_span = abstract_span.find('span', class_='red')

if click_span:

abstract_click = click_span.get_text(strip=True)

# PDF下载量

pdf_download = "0"

pdf_span = li.find('span', class_='article-pdf')

if pdf_span:

download_span = pdf_span.find('span', class_='red')

if download_span:

pdf_download = download_span.get_text(strip=True)

# 获取文章摘要

abstract = ""

abstract_div = li.find('div', class_='j-abstract')

if abstract_div:

abstract = ' '.join(abstract_div.get_text(strip=True).split())

articles.append({

'title': title,

'authors': authors,

'year': year,

'volume': volume.zfill(2),  # 卷号补零存储

'issue': issue,

'pub_date': pub_date,

'pages': pages,

'doi': doi,

'abstract': abstract[:500],

'abstract_clicks': abstract_click,

'pdf_downloads': pdf_download,

'link': link,

'issue_url': issue_url

})

except Exception as e:

print(f"解析文章时出错 [{issue_url}]: {str(e)}")

continue

return articles

def get_articles_with_retry(issue_url):

"""带重试机制的获取文章函数（最终版）"""

with requests.Session() as session:

session.headers.update(HEADERS)

# 尝试原始URL

response = get_with_retry(issue_url, session)

if not response:

return []

soup = BeautifulSoup(response.text, 'html.parser')

articles = parse_article_list(soup, issue_url)

# 如果原始URL失败且是单数字卷号，尝试补零格式

if not articles and re.search(r'/V(\d)/', issue_url):

modified_url = re.sub(r'/V(\d)/', r'/V0\1/', issue_url)

print(f"尝试补零格式: {issue_url} -> {modified_url}")

response = get_with_retry(modified_url, session)

if response:

soup = BeautifulSoup(response.text, 'html.parser')

articles = parse_article_list(soup, modified_url)

return articles

def crawl_all_articles(output_file='dalian_ocean_university_journal.csv'):

"""爬取所有文章并保存到CSV文件（最终版）"""

issue_urls = generate_valid_urls()

print(f"总共需要爬取 {len(issue_urls)} 个期刊URL（仅有效格式）")

all_articles = []

total_articles = 0

success_count = 0

with ThreadPoolExecutor(max_workers=5) as executor:

future_to_url = {

executor.submit(get_articles_with_retry, url): url

for url in issue_urls

}

for future in as_completed(future_to_url):

url = future_to_url[future]

try:

articles = future.result()

if articles:

all_articles.extend(articles)

total_articles += len(articles)

success_count += 1

print(f"进度: {success_count}/{len(issue_urls)} 期，共 {total_articles} 篇文章")

except Exception as e:

print(f"处理 {url} 时发生异常: {str(e)}")

if all_articles:

# 去重处理

unique_articles = []

seen_articles = defaultdict(int)

for article in all_articles:

unique_id = f"{article['title']}_{article['authors']}_{article['doi']}_{article['year']}_{article['volume']}_{article['issue']}"

if unique_id not in seen_articles:

seen_articles[unique_id] += 1

unique_articles.append(article)

print(f"去重完成: 原始文章数 {len(all_articles)}, 去重后 {len(unique_articles)}")

# 保存到CSV

if unique_articles:

keys = unique_articles[0].keys()

with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:

writer = csv.DictWriter(f, fieldnames=keys)

writer.writeheader()

writer.writerows(unique_articles)

print(f"所有文章已保存到 {output_file}，共 {len(unique_articles)} 篇")

else:

print("未获取到任何文章")

if __name__ == "__main__":

# 测试复合期号URL

test_url = "https://xuebao.dlou.edu.cn/CN/Y1993/V8/I3、2"

print(f"\n测试复合期号URL: {test_url}")

articles = get_articles_with_retry(test_url)

print(f"获取到 {len(articles)} 篇文章")

# 全量爬取

crawl_all_articles()

2. 爬取大连海洋大学学报论文全文

import requests

from bs4 import BeautifulSoup

import re

from urllib.parse import urljoin

import time

from concurrent.futures import ThreadPoolExecutor, as_completed

import csv

from collections import defaultdict

import os

import uuid

def generate_dual_format_urls():

"""生成包含补零和不补零两种格式的所有期号URL"""

base_formats = [

"https://xuebao.dlou.edu.cn/CN/Y{year}/V{volume:02d}/I{issue}",  # 补零格式

"https://xuebao.dlou.edu.cn/CN/Y{year}/V{volume}/I{issue}"  # 原始格式

]

issue_urls = []

def add_url(year, volume, issue):

"""内部函数：添加两种格式的URL"""

for fmt in base_formats:

try:

url = fmt.format(year=year, volume=volume, issue=issue)

issue_urls.append(url)

except ValueError:

continue

# 2025年（最新）

for issue in range(1, 3):

add_url(2025, 40, issue)

# 2006-2024年（每年6期）

for year in range(2006, 2025):

volume = year - 1985

for issue in range(1, 7):

add_url(year, volume, issue)

# 1986-2005年（每年4期）

for year in range(1986, 2006):

volume = year - 1985

for issue in range(1, 5):

add_url(year, volume, issue)

# 1980-1985年（特殊卷期）

early_years = [

(1985, 1, 1), (1984, 1, 1), (1983, 4, 1),

(1982, 3, 1), (1981, 2, 1), (1980, 1, 1)

]

for year, volume, issue in early_years:

add_url(year, volume, issue)

# 去重并保持原始顺序

seen = set()

return [url for url in issue_urls if not (url in seen or seen.add(url))]

def download_pdf(pdf_url, article_info, pdf_folder='pdf_downloads'):

"""下载PDF文件并保存到指定文件夹"""

try:

# 创建PDF下载文件夹

os.makedirs(pdf_folder, exist_ok=True)

# 生成安全的文件名

title = re.sub(r'[\\/*?:"<>|]', "_", article_info['title'][:50])  # 限制文件名长度

authors = re.sub(r'[\\/*?:"<>|]', "_", article_info['authors'].split(',')[0][:20])  # 只取第一作者

filename = f"{article_info['year']}_V{article_info['volume']}_I{article_info['issue']}_{authors}_{title}.pdf"

filename = filename.replace(" ", "_")

# 如果文件名太长，使用UUID代替

if len(filename) > 150:

filename = f"{uuid.uuid4().hex}.pdf"

filepath = os.path.join(pdf_folder, filename)

# 下载PDF文件

response = requests.get(pdf_url, stream=True, timeout=30)

if response.status_code == 200:

with open(filepath, 'wb') as f:

for chunk in response.iter_content(1024):

f.write(chunk)

print(f"成功下载: {filename}")

return filepath

else:

print(f"下载失败 [{pdf_url}], 状态码: {response.status_code}")

return None

except Exception as e:

print(f"下载PDF时出错 [{pdf_url}]: {str(e)}")

return None

def get_articles_with_retry(issue_url):

"""带重试机制的获取文章函数"""

original_articles = get_articles_from_issue(issue_url)

# 如果原始URL失败且是单数字卷号，尝试补零格式

if not original_articles and re.search(r'/V(\d)/', issue_url):

modified_url = re.sub(r'/V(\d)/', r'/V0\1/', issue_url)

print(f"尝试补零格式: {issue_url} -> {modified_url}")

time.sleep(0.5)  # 礼貌性延迟

return get_articles_from_issue(modified_url)

return original_articles

def get_articles_from_issue(issue_url):

"""获取某一期中的所有文章信息（包含PDF下载）"""

try:

response = requests.get(issue_url, timeout=15)

response.encoding = 'utf-8'

if response.status_code != 200:

print(f"请求失败 [{issue_url}]，状态码: {response.status_code}")

return []

soup = BeautifulSoup(response.text, 'html.parser')

articles = []

# 解析期号信息

issue_info = soup.find('h3', class_='latest-issue')

if issue_info:

issue_text = issue_info.get_text(strip=True)

year = re.search(r'(\d{4})年', issue_text)

year = year.group(1) if year else ""

vol_issue = re.search(r'第(\d+)卷,\s*第(\d+)期', issue_text)

volume = vol_issue.group(1) if vol_issue else ""

issue = vol_issue.group(2) if vol_issue else ""

pub_date = re.search(r'刊出日期：(\d{4}-\d{2}-\d{2})', issue_text)

pub_date = pub_date.group(1) if pub_date else ""

else:

# 从URL中提取年份、卷号、期号

url_pattern = r'/CN/Y(\d{4})/V(\d+)/I(\d+)'

match = re.search(url_pattern, issue_url)

if match:

year, volume, issue = match.groups()

else:

year, volume, issue = "", "", ""

pub_date = ""

# 解析文章列表

article_list = soup.find('ul', class_='article-list')

if not article_list:

print(f"未找到文章列表 [{issue_url}]")

return []

for li in article_list.find_all('li', class_='noselectrow'):

try:

# 文章标题和链接

title_tag = li.find('div', class_='j-title-1').find('a')

title = title_tag.get_text(strip=True)

link = urljoin(issue_url, title_tag['href'])

# 作者信息

authors_div = li.find('div', class_='j-author')

authors = authors_div.get_text(strip=True) if authors_div else ""

# 卷期页码信息

volumn_info = li.find('div', class_='j-volumn-doi')

pages = ""

if volumn_info:

volumn_text = volumn_info.get_text(strip=True)

pages_match = re.search(r'(\d+-\d+)', volumn_text)

if pages_match:

pages = pages_match.group(1)

# DOI链接

doi = ""

doi_tag = li.find('a', class_='j-doi')

if doi_tag and 'doi.org' in doi_tag.get('href', ''):

doi = doi_tag['href']

# 摘要点击量

abstract_click = "0"

abstract_span = li.find('span', class_='article-abstract')

if abstract_span:

click_span = abstract_span.find('span', class_='red')

if click_span:

abstract_click = click_span.get_text(strip=True)

# PDF下载量

pdf_download = "0"

pdf_span = li.find('span', class_='article-pdf')

if pdf_span:

download_span = pdf_span.find('span', class_='red')

if download_span:

pdf_download = download_span.get_text(strip=True)

# 获取文章摘要

abstract = ""

abstract_div = li.find('div', class_='j-abstract')

if abstract_div:

abstract = ' '.join(abstract_div.get_text(strip=True).split())

# 获取PDF下载链接 - 修正后的逻辑

pdf_url = ""

pdf_link = li.find('span', class_='article-pdf').find('a', class_='j-pdf')

if pdf_link and pdf_link.has_attr('onclick'):

onclick_js = pdf_link['onclick']

article_id = re.search(r"lsdy1\('PDF','(\d+)'\)", onclick_js)

if article_id:

pdf_url = f"https://xuebao.dlou.edu.cn/CN/article/downloadArticleFile.do?attachType=PDF&id={article_id.group(1)}"

article_data = {

'title': title,

'authors': authors,

'year': year,

'volume': volume.zfill(2),  # 卷号补零存储

'issue': issue,

'pub_date': pub_date,

'pages': pages,

'doi': doi,

'abstract': abstract[:500],

'abstract_clicks': abstract_click,

'pdf_downloads': pdf_download,

'link': link,

'pdf_url': pdf_url,  # 新增PDF链接字段

'issue_url': issue_url

}

# 下载PDF文件

if pdf_url:

pdf_path = download_pdf(pdf_url, article_data)

article_data['pdf_path'] = pdf_path if pdf_path else ""

articles.append(article_data)

except Exception as e:

print(f"解析文章时出错 [{issue_url}]: {str(e)}")

continue

print(f"成功获取 [{issue_url}] 的 {len(articles)} 篇文章")

return articles

except Exception as e:

print(f"获取文章列表时出错 [{issue_url}]: {str(e)}")

return []

def remove_duplicate_articles(articles):

"""去除重复文章，基于标题、作者和DOI的组合"""

print("\n开始去重处理...")

unique_articles = []

seen_articles = defaultdict(int)

duplicate_count = 0

for article in articles:

# 创建唯一标识：标题+作者+DOI的组合

unique_id = f"{article['title']}_{article['authors']}_{article['doi']}"

if unique_id not in seen_articles:

seen_articles[unique_id] += 1

unique_articles.append(article)

else:

duplicate_count += 1

print(f"发现重复文章: {article['title']} (作者: {article['authors']}, DOI: {article['doi']})")

print(f"去重完成: 原始文章数 {len(articles)}, 去重后 {len(unique_articles)}, 发现 {duplicate_count} 篇重复文章")

return unique_articles

def crawl_all_articles(output_file='dalian_ocean_university_journal.csv'):

"""爬取所有文章并保存到CSV文件（包含PDF下载）"""

issue_urls = generate_dual_format_urls()

print(f"总共需要爬取 {len(issue_urls)} 个期刊URL（含备选格式）")

all_articles = []

total_articles = 0

success_count = 0

with ThreadPoolExecutor(max_workers=5) as executor:

future_to_url = {

executor.submit(get_articles_with_retry, url): url

for url in issue_urls

}

for future in as_completed(future_to_url):

url = future_to_url[future]

try:

articles = future.result()

if articles:

all_articles.extend(articles)

total_articles += len(articles)

success_count += 1

print(f"进度: {success_count}/{len(issue_urls)} 期，共 {total_articles} 篇文章")

except Exception as e:

print(f"处理 {url} 时发生异常: {str(e)}")

# 去重处理

if all_articles:

all_articles = remove_duplicate_articles(all_articles)

# 保存到CSV文件

keys = all_articles[0].keys()

with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:

writer = csv.DictWriter(f, fieldnames=keys)

writer.writeheader()

writer.writerows(all_articles)

print(f"所有文章已保存到 {output_file}，共 {len(all_articles)} 篇")

else:

print("未获取到任何文章")

if __name__ == "__main__":

# 测试双格式生成

test_url = "https://xuebao.dlou.edu.cn/CN/Y2025/V40/I2"

print("\n测试最新一期:")

articles = get_articles_with_retry(test_url)

print(f"获取到 {len(articles)} 篇文章")

if articles:

print("\n测试文章样例:")

print(f"标题: {articles[0]['title']}")

print(f"作者: {articles[0]['authors']}")

print(f"PDF链接: {articles[0]['pdf_url']}")

# 全量爬取（取消注释以运行）

crawl_all_articles()

3. 爬取PubMed检索结果

import requests

from bs4 import BeautifulSoup

import csv

import time

from urllib.parse import urljoin

BASE_URL = "https://pubmed.ncbi.nlm.nih.gov/"

SEARCH_URL = "https://pubmed.ncbi.nlm.nih.gov/?term=Ruditapes+pathway"

def get_page(url):

"""获取页面内容"""

headers = {

'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'

}

try:

response = requests.get(url, headers=headers)

response.raise_for_status()

return response.text

except requests.RequestException as e:

print(f"Error fetching page: {e}")

return None

def parse_article(article):

"""解析单篇文章信息"""

title = article.find('a', class_='docsum-title').get_text(strip=True)

authors = article.find('span', class_='docsum-authors').get_text(strip=True)

citation = article.find('span', class_='docsum-journal-citation')

journal = citation.get_text(strip=True) if citation else ""

pmid = article.find('span', class_='docsum-pmid').get_text(strip=True)

snippet = article.find('div', class_='full-view-snippet')

abstract = snippet.get_text(strip=True) if snippet else ""

return {

'Title': title,

'Authors': authors,

'Journal': journal,

'PMID': pmid,

'Abstract': abstract

}

def get_article_details(pmid):

"""获取文章详情页的更多信息"""

detail_url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"

html = get_page(detail_url)

if not html:

return {}

soup = BeautifulSoup(html, 'html.parser')

details = {}

# 获取DOI

doi = soup.find('span', class_='identifier doi')

if doi:

details['DOI'] = doi.find('a').get_text(strip=True)

# 获取关键词

keywords = []

mesh_tags = soup.find('div', id='mesh-terms')

if mesh_tags:

keywords = [tag.get_text(strip=True) for tag in mesh_tags.find_all('button', class_='keyword-actions-trigger')]

details['Keywords'] = '; '.join(keywords)

return details

def download_full_text(pmid):

"""尝试下载全文"""

detail_url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"

html = get_page(detail_url)

if not html:

return None

soup = BeautifulSoup(html, 'html.parser')

full_text_link = soup.find('a', class_='link-item', href=True)

if full_text_link and 'fulltext' in full_text_link['href'].lower():

full_text_url = urljoin(BASE_URL, full_text_link['href'])

response = requests.get(full_text_url)

if response.status_code == 200:

return response.content

return None

def save_to_csv(data, filename='pubmed_results.csv'):

"""保存数据到CSV"""

keys = data[0].keys() if data else []

with open(filename, 'w', newline='', encoding='utf-8') as f:

writer = csv.DictWriter(f, fieldnames=keys)

writer.writeheader()

writer.writerows(data)

def main():

all_articles = []

current_page = 1

has_next_page = True

while has_next_page:

print(f"Processing page {current_page}...")

url = f"{SEARCH_URL}&page={current_page}" if current_page > 1 else SEARCH_URL

html = get_page(url)

if not html:

break

soup = BeautifulSoup(html, 'html.parser')

articles = soup.find_all('article', class_='full-docsum')

if not articles:

break

for article in articles:

article_data = parse_article(article)

pmid = article_data['PMID']

# 获取详情页信息

details = get_article_details(pmid)

article_data.update(details)

# 尝试下载全文

full_text = download_full_text(pmid)

if full_text:

with open(f"fulltext_{pmid}.pdf", 'wb') as f:

f.write(full_text)

article_data['FullText'] = f"fulltext_{pmid}.pdf"

else:

article_data['FullText'] = "Not available"

all_articles.append(article_data)

time.sleep(1)  # 礼貌爬取

# 检查是否有下一页

next_button = soup.find('button', class_='next-page-btn')

has_next_page = next_button and not next_button.has_attr('disabled')

current_page += 1

# 保存结果

if all_articles:

save_to_csv(all_articles)

print(f"Saved {len(all_articles)} articles to pubmed_results.csv")

else:

print("No articles found.")

if __name__ == "__main__":

main()
```

## 附图

爬取结果的两张截图（原文图 1、图 2）：

![图 1 爬取到的期刊全文文件列表（节选）](media/pp-fig02.png)

*图 1 爬取到的期刊全文文件列表（节选）*

![图 2 元数据表字段结构（节选）](media/pp-fig03.png)

*图 2 元数据表字段结构（节选）*
