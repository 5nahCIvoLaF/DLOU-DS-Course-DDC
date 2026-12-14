import scrapy
import time
import random
import logging
from urllib.parse import urljoin
from fake_useragent import UserAgent
from scrapy.crawler import CrawlerProcess
from scrapy.exporters import CsvItemExporter
from scrapy.utils.log import configure_logging
from scrapy.settings import Settings

# === 1. 强制显示控制台输出 ===
configure_logging(install_root_handler=True)
logging.getLogger('scrapy').setLevel(logging.WARNING)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler()]
)

print("【初始化】爬虫脚本开始加载")  # 验证脚本加载


# === 2. 增强版中间件和管道 ===
class RandomUserAgentMiddleware:
    def __init__(self):
        self.ua = UserAgent()

    def process_request(self, request, spider):
        ua = self.ua.random
        request.headers['User-Agent'] = ua
        spider.logger.info(f"使用UserAgent: {ua}")


class CsvExportPipeline:
    def open_spider(self, spider):
        print("【管道】CSV文件已创建")  # 验证管道加载
        self.file = open('bus_lines.csv', 'wb')
        self.exporter = CsvItemExporter(self.file, encoding='utf-8-sig')
        self.exporter.start_exporting()

    def process_item(self, item, spider):
        spider.logger.info(f"抓取到数据: {item['line_name']}")
        return item


# === 3. 强化日志的爬虫类 ===
class BusCategorySpider(scrapy.Spider):
    name = 'bus_category_spider'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        print("【爬虫】实例化完成")  # 验证爬虫初始化

    def start_requests(self):
        print("【爬虫】开始生成初始请求")
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse, errback=self.errback)

    def errback(self, failure):
        self.logger.error(f"请求失败: {failure.value}")

    def parse(self, response):
        self.logger.info(f"成功获取分类页: {response.url}")


# === 4. 显式配置设置 ===
def create_settings():
    settings = Settings()
    settings.setmodule('scrapy.settings.default_settings')

    settings.set('USER_AGENT', 'Mozilla/5.0')
    settings.set('DOWNLOAD_DELAY', 2)
    settings.set('CONCURRENT_REQUESTS', 1)  # 降低并发量

    # 强制开启所有日志输出
    settings.set('LOG_LEVEL', 'DEBUG')
    settings.set('LOG_STDOUT', True)

    return settings


# === 5. 强化启动流程 ===
if __name__ == '__main__':
    print("【主程序】开始执行")

    try:
        process = CrawlerProcess(create_settings())
        process.crawl(BusCategorySpider)
        print("【主程序】爬虫已启动")
        process.start()
    except Exception as e:
        print(f"【错误】主程序崩溃: {str(e)}")
    finally:
        print("【主程序】执行结束")
