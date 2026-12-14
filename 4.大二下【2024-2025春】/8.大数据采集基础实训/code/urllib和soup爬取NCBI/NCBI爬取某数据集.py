import os
import urllib.request
from bs4 import BeautifulSoup


def download_geo_dataset(accession_number):
    # 构建GEO查询URL
    geo_url = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={accession_number}"

    try:
        # 获取GEO页面内容
        with urllib.request.urlopen(geo_url) as response:
            html_content = response.read()

        # 使用BeautifulSoup解析HTML
        soup = BeautifulSoup(html_content, 'html.parser')

        # 查找下载链接
        download_link = None
        for a_tag in soup.find_all('a'):
            if '/geo/download/' in a_tag.get('href', '') and 'format=file' in a_tag.get('href', ''):
                download_link = 'https://www.ncbi.nlm.nih.gov' + a_tag['href']
                break

        if download_link:
            print(f"找到下载链接: {download_link}")

            # 获取文件名
            filename = os.path.basename(download_link.split('acc=')[1].split('&')[0] + '.txt')

            # 下载文件到根目录
            print(f"正在下载文件到: {filename}")
            urllib.request.urlretrieve(download_link, filename)
            print("下载完成!")
            return filename
        else:
            print("未找到下载链接")
            return None

    except Exception as e:
        print(f"发生错误: {e}")
        return None


# 使用示例
if __name__ == "__main__":
    accession = "GSE158435"
    downloaded_file = download_geo_dataset(accession)

    if downloaded_file:
        print(f"文件已下载到: {os.path.abspath(downloaded_file)}")
    else:
        print("下载失败")
