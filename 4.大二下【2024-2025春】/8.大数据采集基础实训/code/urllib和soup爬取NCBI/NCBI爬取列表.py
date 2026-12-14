import time
import csv
from urllib.request import urlopen, Request
from bs4 import BeautifulSoup
from random import uniform
from urllib.parse import urlencode

# 设置请求头模拟浏览器访问
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}


def scrape_geo_data():
    base_params = {
        'view': 'series',
        'tax': '9606',
        'zsort': 'date',
        'display': '500'  # 修改为每页显示500条
    }
    base_url = "https://www.ncbi.nlm.nih.gov/geo/browse/?" + urlencode(base_params)

    total_records = 0
    max_records = 500

    # 创建CSV文件并写入表头
    with open('../geo_series_data.csv', 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow([
            'Accession', 'Title', 'Series Type(s)', 'Organism(s)',
            'Samples', 'GDS', 'Supplementary', 'Contact', 'Release Date'
        ])

        current_page = 1
        while total_records < max_records:
            # 构建当前页URL
            if current_page > 1:
                page_params = base_params.copy()
                page_params['page'] = str(current_page)
                url = "https://www.ncbi.nlm.nih.gov/geo/browse/?" + urlencode(page_params)
            else:
                url = base_url

            print(f"正在爬取第 {current_page} 页: {url}")

            try:
                # 随机延迟2-5秒，模拟人类操作
                time.sleep(uniform(2, 5))

                # 发送请求
                req = Request(url, headers=headers)
                response = urlopen(req)
                html = response.read().decode('utf-8')
                soup = BeautifulSoup(html, 'html.parser')

                # 找到数据表格
                table = soup.find('table', {'id': 'geo_data'})
                if not table:
                    print("未找到数据表格，可能已到达最后一页")
                    break

                # 提取表格行数据(跳过表头和过滤信息行)
                rows = table.find_all('tr')[2:]  # 跳过表头和过滤信息行

                if not rows:
                    print("没有找到数据行，爬取完成")
                    break

                # 处理每一行数据
                for row in rows:
                    if total_records >= max_records:
                        break

                    cols = row.find_all('td')
                    if len(cols) < 9:  # 确保有足够的列
                        continue

                    # 提取各列数据
                    accession = cols[0].get_text(strip=True)
                    title = cols[1].get_text(strip=True)

                    # 处理系列类型(可能有多个)
                    series_types = []
                    for li in cols[2].find_all('li'):
                        series_types.append(li.get_text(strip=True))
                    series_types_str = "; ".join(series_types)

                    # 处理物种(可能有多个)
                    organisms = []
                    for li in cols[3].find_all('li'):
                        organisms.append(li.get_text(strip=True).replace('Homo sapiens', '').strip())
                    organisms_str = "; ".join(filter(None, organisms))

                    samples = cols[4].get_text(strip=True)
                    gds = cols[5].get_text(strip=True)

                    # 处理补充数据
                    suppl = []
                    for li in cols[6].find_all('li'):
                        suppl.append(li.get_text(strip=True))
                    suppl_str = "; ".join(suppl)

                    contact = cols[7].get_text(strip=True)
                    release_date = cols[8].get_text(strip=True)

                    # 写入CSV
                    writer.writerow([
                        accession, title, series_types_str, organisms_str,
                        samples, gds, suppl_str, contact, release_date
                    ])

                    total_records += 1
                    print(f"已爬取 {total_records} 条记录: {accession}")

                # 检查是否已达到目标数量或没有更多数据
                if total_records >= max_records:
                    break

                # 检查是否有下一页
                next_page = soup.find('span', {'class': 'next'})
                if not next_page or not next_page.find('a'):
                    print("没有下一页了，爬取完成")
                    break

                current_page += 1

            except Exception as e:
                print(f"爬取第 {current_page} 页时出错: {str(e)}")
                break

    print(f"爬取完成，共获取 {total_records} 条记录，已保存到 geo_series_data.csv")


if __name__ == "__main__":
    scrape_geo_data()
