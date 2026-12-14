import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.http import HtmlResponse, Request
import time
import random
import webbrowser
import os
from urllib.parse import urlparse


class QQMailSpider(scrapy.Spider):
    name = 'qq_mail'
    allowed_domains = ['mail.qq.com']

    # 登录配置
    LOGIN_CHECK_INTERVAL = 5  # 检查间隔(秒)
    MAX_LOGIN_WAIT = 300  # 最大等待时间(秒)

    custom_settings = {
        'DOWNLOAD_DELAY': random.uniform(2, 5),
        'CONCURRENT_REQUESTS': 1,
        'COOKIES_ENABLED': True,
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
        'LOG_LEVEL': 'INFO',
        'FEEDS': {
            'qq_mail.json': {
                'format': 'json',
                'encoding': 'utf8',
                'indent': 4,
                'overwrite': True
            }
        },
        'ITEM_PIPELINES': {
            '__main__.ValidationPipeline': 300
        }
    }

    def __init__(self):
        self.login_start_time = None
        self.is_logged_in = False
        self.cookies_processed = False

    def start_requests(self):
        """启动登录流程"""
        self.login_start_time = time.time()

        # 使用特殊URL确保总是显示登录界面
        login_url = "https://mail.qq.com/cgi-bin/logout"

        self.logger.info(f"请确保已退出QQ邮箱登录状态，即将打开: {login_url}")
        webbrowser.open(login_url)

        # 检查登录状态的请求
        yield Request(
            url="https://mail.qq.com",
            callback=self.check_login_status,
            dont_filter=True,
            meta={'handle_httpstatus_all': True}
        )

    def check_login_status(self, response):
        """检查登录状态"""
        current_time = time.time()

        # 检查是否超时
        if current_time - self.login_start_time > self.MAX_LOGIN_WAIT:
            self.logger.error("登录等待超时")
            return

        # 检查是否已登录
        logged_in = self._is_logged_in(response)
        if logged_in:
            if not self.cookies_processed:
                self.logger.info("检测到登录成功，处理Cookies...")
                self.cookies_processed = True
                # 保存Cookies供后续请求使用
                self.cookies = response.headers.getlist('Set-Cookie')

            self.is_logged_in = True
            self.logger.info("开始爬取邮件...")
            yield from self.start_crawling(response)
            return

        # 未登录则继续等待
        self.logger.info(f"等待登录中...已等待{int(current_time - self.login_start_time)}秒")
        time.sleep(self.LOGIN_CHECK_INTERVAL)

        yield Request(
            url=response.url,
            callback=self.check_login_status,
            dont_filter=True,
            meta={'handle_httpstatus_all': True}
        )

    def _is_logged_in(self, response):
        """更稳健的登录状态检测方法"""
        try:
            # 检查登录框是否存在
            login_frame = response.css('iframe#login_frame, div.login-box').get()
            if login_frame:
                return False

            # 检查收件箱元素是否存在
            inbox_elements = response.css('div.frame-middle, div.mail-list-page, div.toolbar-title').get()
            return inbox_elements is not None

        except Exception as e:
            self.logger.warning(f"登录状态检测出错: {str(e)}")
            return False

    def start_crawling(self, response):
        """开始爬取邮件"""
        # 获取收件箱URL
        inbox_url = self._get_inbox_url(response)

        yield Request(
            url=inbox_url,
            callback=self.parse_inbox,
            headers={'Cookie': self.cookies} if hasattr(self, 'cookies') else None,
            meta={'handle_httpstatus_all': True}
        )

    def _get_inbox_url(self, response):
        """从响应中获取收件箱URL"""
        # 尝试从页面中提取收件箱链接
        inbox_link = response.css('a[href*="mail.qq.com/cgi-bin"]::attr(href)').get()
        return inbox_link if inbox_link else "https://mail.qq.com/cgi-bin/frame_html"

    def parse_inbox(self, response: HtmlResponse):
        """解析收件箱邮件"""
        self.logger.info("解析收件箱页面...")

        # 调试用：保存页面内容
        self._save_debug_info(response)

        # 邮件条目选择器
        mail_entries = response.css('div.mail-list-page-item, li.mailListItem, li.msgList')

        if not mail_entries:
            self.logger.error("无法定位邮件列表，可能页面结构已变更")
            return

        for idx, mail in enumerate(mail_entries[:20], 1):  # 限制处理数量
            try:
                yield {
                    'mail_id': mail.attrib.get('data-mailid', f'unknown_{idx}').strip(),
                    'subject': self._extract_text(mail, ['span.mail-subject', 'span.subject']),
                    'sender': self._extract_text(mail, ['span.cmp-account-nick', 'span.from a']),
                    'date': self._extract_text(mail, ['span.mail-time', 'span.date span']),
                    'preview': (self._extract_text(mail, ['div.mail-digest', 'div.content p.txt'])[
                                :200] + '...').strip(),
                    'index': idx
                }
            except Exception as e:
                self.logger.error(f"处理邮件{idx}时出错: {str(e)}")

    def _extract_text(self, element, selectors):
        """从多个可能的选择器中提取文本"""
        for selector in selectors:
            text = element.css(f'{selector}::text').get()
            if text and text.strip():
                return text.strip()
        return ''

    def _save_debug_info(self, response):
        """保存调试信息"""
        debug_dir = 'debug'
        os.makedirs(debug_dir, exist_ok=True)

        with open(f'{debug_dir}/page.html', 'w', encoding='utf-8') as f:
            f.write(response.text)


class ValidationPipeline:
    """数据验证管道"""

    def process_item(self, item, spider):
        if 'error' in item:
            spider.logger.warning(f"无效数据: {item['error']}")
            return None

        required_fields = ('subject', 'mail_id')
        for field in required_fields:
            if not item.get(field):
                spider.logger.warning(f"缺失必要字段: {field}")
                return None

        return item


if __name__ == '__main__':
    # 清除可能存在的旧Cookies
    if os.path.exists('debug/page.html'):
        os.remove('debug/page.html')

    process = CrawlerProcess()
    process.crawl(QQMailSpider)
    process.start()
