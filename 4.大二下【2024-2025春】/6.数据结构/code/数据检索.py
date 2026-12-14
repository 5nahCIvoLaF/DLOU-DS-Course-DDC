from flask import Flask, jsonify, request, render_template
from flask_sqlalchemy import SQLAlchemy

# 初始化 Flask 应用
app = Flask(__name__)
from flask_cors import CORS
CORS(app)  # 允许所有域名访问

# 配置数据库连接 (替换为你的实际数据库信息)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@localhost:3306/数据结构'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化 SQLAlchemy
db = SQLAlchemy(app)

# 定义 pfu_genome 数据模型
class PfuGenome(db.Model):
    __tablename__ = 'pfu_genome'
    id = db.Column(db.Integer, primary_key=True)  # 假设有一个主键 id
    # 根据实际表结构添加其他字段
    id = db.Column(db.String(255), primary_key=True)  # 注意类型改为 String
    sequence = db.Column(db.Text)  # 文本类型字段
    # 继续添加其他列...

    def to_dict(self):
        return {
            'id': self.id,
            'sequence': self.sequence
        }

@app.route('/')
def home():
    return jsonify({
        'message': 'Welcome to the API! Use /get-pfu-genome to fetch data.',
        'status': 'success'
    })

# 定义路由，用于获取 pfu_genome 表的数据
@app.route('/get-pfu-genome', methods=['GET'])
def get_pfu_genome():
    try:
        # 查询 pfu_genome 表的所有数据
        query_result = PfuGenome.query.all()
        # 将查询结果转换为字典列表
        data = [item.to_dict() for item in query_result]
        return jsonify({'status': 'success', 'data': data})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})
# @app.route('/')
# def index():
#     return render_template('index.html')

# 运行 Flask 应用
if __name__ == '__main__':
    app.run(debug=True)