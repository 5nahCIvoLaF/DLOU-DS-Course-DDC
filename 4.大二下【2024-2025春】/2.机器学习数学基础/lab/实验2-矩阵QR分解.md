实验目的：

1. 学习并掌握矩阵的QR分解基本原理

2. 应用矩阵的QR分解原理构建线性回归模型

3. 优化模型以提升预测效果

实验原理：

### 1. 矩阵的QR分解

QR分解是将一个矩阵A分解为一个正交矩阵Q和一个上三角矩阵R的过程，如公式1所示

$$
A = QR
$$

下面介绍利用施密特（Gram-Schmidt）正交化进行QR分解的方法。假设A是一个m×n的矩阵，其列向量为a1,a2,…,an，则施密特正交化过程如下。

首先，按公式2对q1进行初始化，

$$
q_1 = \frac{a_1}{\|a_1\|}
$$

其中，∥a1∥是向量a1的范数（通常是欧几里得范数）。

接着，对于k=2,3,…,n，按公式3-4进行计算，

$$
v_k = a_k - \sum_{i=1}^{k-1}\left(q_i^{T} a_k\right) q_i
$$

$$
q_k = \frac{v_k}{\|v_k\|}
$$

其中，vk是从ak中减去其在前面所有正交向量q1,q2,…,qk−1上的投影后的结果。

接着，利用得到的结果，构造正交矩阵Q和上三角矩阵R。正交矩阵Q的列向量是q1,q2,…,qn，上三角矩阵按公式5进行构造。

$$
r_{ij} = \begin{cases} q_i^{T} a_j & \text{if } i \le j \\ 0 & \text{if } i > j \end{cases}
$$

其中，rij是上三角矩阵Q的元素。

### 2. 最小二乘估计方法

最小二乘估计方法是一种基于误差平方和最小化的参数估计方法。该方法计算简单、易于理解，是对线性统计模型进行参数估计的基本方法。下面对该方法进行介绍。

假设有如公式6所示的线性模型，

$$
y_i = \beta_0 + \beta_1 x_{i1} + \beta_2 x_{i2} + \cdots + \beta_n x_{in} + \varepsilon_i
$$

其中，yi是观测值，xi1,xi2,…,xin是自变量，β0,β1,…,βn是待估计的参数，ϵi是误差项。

最小二乘法的目标是找到一组参数，使得误差平方和最小，如公式7所示。

![exp2 截图](media/exp2-p07.gif)

为求解参数，首先构建设计矩阵X和观测向量y，如公式8-9所示。

$$
X = \begin{bmatrix} 1 & x_{11} & x_{12} & \cdots & x_{1n} \\ 1 & x_{21} & x_{22} & \cdots & x_{2n} \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 1 & x_{m1} & x_{m2} & \cdots & x_{mn} \end{bmatrix}
$$

$$
y = \begin{bmatrix} y_1 \\ y_2 \\ \vdots \\ y_m \end{bmatrix}
$$

通过求解如公式10所示的正规方程（用于求解未知参数的代数方程组，其方程式数目正好等于未知参数的个数）可以得到参数估计值（公式11）。

$$
X^{T} X \hat{\beta} = X^{T} y
$$

$$
\hat{\beta} = \left(X^{T} X\right)^{-1} X^{T} y
$$

应当指出，这里假设XTX是可逆的，即满秩。

实验设备：

电脑

实验内容及步骤：

## 1 实验准备

### 1.1 数据准备

本文选取波士顿房价数据集（Boston Housing Dataset）作为基准数据用于模型的构建与验证。该数据集作为经典回归分析样本，包含13个特征变量及目标房价指标，具有显著的领域代表性与研究可重复性特征。

数据由指导老师提供。

为后续使用方便，将下发的txt文件转换为csv文件，并赋给了列名（特征名），csv文件命名为BostonHousingDataset.csv。转换方法从略。

### 1.2 环境准备

#### 1.2.1 手动实现模型

本文采用Numpy和Pandas库作为手动实现模型的方法，这些库可以使用代码1来安装。

```python
pip install numpy pandas
```

*代码1*

#### 1.2.2 简洁实现模型

本文采用Scikit-learn库作为模型的简洁实现方法。Scikit-learn库（https://scikit-learn.org/stable）是一个用于机器学习的开源Python库，基于SciPy（Scientific Python）构建，提供了各种简单易用且高效的工具来解决数据分析和建模问题。它被广泛应用于数据科学、人工智能和研究领域。

该库可以使用代码2进行安装。

```python
pip install scikit-learn
```

*代码2*

#### 1.2.3 数据可视化

本文部分内容涉及数据可视化和作图。本文采用Matplotlab和Seaborn进行数据可视化的实现。

Matplotlib是数据可视化库，支持跨平台运行，能基于NumPy的ndarray数组绘制精美的2D图像。它的语法简单易懂，代码清晰，让开发者可以轻松地将数据转化为直观的可视化图表。

Seaborn是建立在Matplotlib基础上的数据可视化库，并与Python中的pandas数据结构紧密结合。可视化是Seaborn的核心部分，有助于直观的理解数据。

以上库可以使用代码3进行安装。

```python
pip install matplotlib seaborn
```

*代码3*

## 2 线性回归模型构建

### 2.1 数据分析

本节对波士顿房价数据进行简要分析。

#### 2.1.1 数据概况

波士顿房价数据集（Boston Housing Dataset）是一个经典的机器学习数据集，通常用于回归任务。该数据集包含波士顿地区房屋的各种特征以及房价中位数。表1展示了波士顿房价数据集的列名及其含义。

| 列名 | 含义 |
| --- | --- |
| CRIM | 城镇人均犯罪率 |
| ZN | 住宅用地超过25,000平方英尺的比例 |
| INDUS | 城镇非零售商用土地的比例 |
| CHAS | 查尔斯河虚拟变量 |
| NOX | 一氧化氮浓度（每1000万份） |
| RM | 每栋住宅的平均房间数 |
| AGE | 1940年之前建成的自住单位的比例 |
| DIS | 到五个波士顿就业中心的加权距离 |
| RAD | 径向高速公路的可达性指数 |
| TAX | 每10,000美元的全值财产税率 |
| PTRATIO | 城镇师生比例 |
| B | 1000(Bk-0.63)2，其中Bk是城镇中黑人的比例 |
| （续表） |  |
| LSTAT | 低收入人群的比例 |
| MEDV（目标变量） | 自住房屋的中位数价格（以千美元计） |

*表1*

#### 2.1.2 特征分布情况

下面选择部分变量进行特征分布分析，并绘制如图1所示的特征分布图。选择的变量有犯罪率（CRIM）、平均房间数（RM）、低收入人群比例（LSTAT）以及房价中位数（MEDV）。

![exp2 截图](media/exp2-p12.gif)

*图1 部分特征的特征分布图*

特征分布通常会反映出数据的整体情况，不同特征的分布情况表示了不同的含义。如城镇人均犯罪率表现出右偏分布，表明大部分地区的犯罪率较低，但少数地区犯罪率较高。这一特征是影响房价的重要因素之一，高犯罪率的地区通常房价较低。

### 2.2 模型构建

本节进行模型构建的手动实现。

#### 2.2.1 库导入和数据准备

首先，通过import语句来导入Numpy和Scipy库，如代码4所示。

```python
import numpy as np
import pandas as pd
```

*代码4*

接着进行数据准备。使用pd.read导入数据集，如代码5所示。

```text
df = pd.read_csv('BostonHousingDataset.csv')
```

*代码5*

模型的目标变量应当是数据集的最后一列（MEDV，房价中位数），其余列均作为特征（即构成了特征矩阵）。于是可以分割数据集，如代码6所示。

```text
X = df.iloc[:, :-1].values  # 特征矩阵
y = df.iloc[:, -1].values   # 目标变量
```

*代码6*

#### 2.2.2 数据预处理

为了使得数据集适用于QR分解，需要添加截距项（偏置项）到特征矩阵，如代码7所示。

```text
X_b = np.c_[np.ones((X.shape[0], 1)), X]
```

*代码7*

#### 2.2.3 应用QR分解

接着，对扩展后的特征矩阵X_b应用QR分解，如代码8所示。

```text
Q, R = np.linalg.qr(X_b)
```

*代码8*

#### 2.2.4 求解线性回归参数

接下来求解线性回归参数，即解正规方程。Numpy库提供了用于解正规方程的函数（np.linalg.solve），这里直接使用之，见代码9。

```text
theta = np.linalg.solve(R, Q.T.dot(y))
```

*代码9*

#### 2.2.5 预测和评估

接下来应用模型进行预测和对模型进行评估。代码10利用模型预测得到y_pred（预测结果）变量，以供后续评估模型。

```text
y_pred = X_b.dot(theta)
```

*代码10*

本文采用均方误差（Mean Squared Error, MSE）进行模型评估。MSE是衡量预测模型性能的一种常用指标，特别是在回归问题中。MSE计算的是预测值与真实值之间差异的平方的平均值。MSE的值越小，表示模型的预测效果越好，即预测值越接近真实值。MSE可以由公式12计算得出。

$$
\mathrm{MSE} = \frac{1}{n}\sum_{i=1}^{n}\left(y_i - \hat{y}_i\right)^2
$$

$\hat{y}_i$

模型评估的实现方法如代码11所示。

```text
mse = np.mean((y - y_pred) ** 2)
```

*代码11*

运行代码4-11，得出模型的MSE值为21.895。

### 2.3 线性回归的简洁实现

本节使用scikit-learn进行线性回归模型的简洁实现，如代码12所示。

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
# 读入数据
df = pd.read_csv('BostonHousingDataset.csv')
X = df.iloc[:, :-1].values  # 特征矩阵
y = df.iloc[:, -1].values   # 目标变量（房价中位数 MEDV）
# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
# 创建线性回归模型
model = LinearRegression()
# 训练模型
model.fit(X_train, y_train)
# 使用模型进行预测
y_pred = model.predict(X_test)
# 计算均方误差（MSE）
mse = mean_squared_error(y_test, y_pred)
```

*代码12*

这个实现方法显然更为简洁，主要体现在该方法无需手动设计算法，使用预置好的函数进行建模即可。

该方法实现的线性回归模型的MSE为24.291，与手动实现的MSE略有不同，这是由于算法的差别导致的。应当指出，线性回归算法中的参数求解有多种实现方式，如梯度下降，最小二乘法等。Scikit-learn使用的就是最小二乘法进行参数求解。

### 2.4 其他评估方法

除了MSE，还有很多可以用于模型评估的方法。这里介绍一种直观的方法，即散点图。散点图（Scatter Plot）是一种通过二维坐标系展示数据点分布的可视化工具，横轴（X轴）和纵轴（Y轴）分别代表两个变量的值。在模型评估中，散点图被用于直观呈现预测值（Y值）与真实值（X值）之间的关系，帮助分析模型的性能表现。

图2展示了线性回归（简洁实现）模型的预测结果散点图。

![exp2 截图](media/exp2-p15.gif)

*图2 线性回归模型预测结果散点图*

其中的红色虚线代表y=x，即预测结果与实际数据相同。

为了量化散点图中预测值与真实值的拟合程度，这里引入R2指标（计算方式从略），其取值范围为[0, 1]，值越接近1，表示模型拟合效果越好。如图2右下角所示，该模型的R2为0.67。

## 3 更加精确

### 3.1 本章引言

自古以来，精确地预测未来一直是人们的向往。机器学习作为一种“新技术”，对这种向往无疑有很大的积极作用，人们使用这种技术及其衍生的更先进的技术，已在很多领域的各类预测中取得了显著的成效。

本章内容主要对模型结构进行修改，以提高预测精度。

### 3.2 随机森林回归

随机森林回归是一种集成学习方法，通过构建多个决策树并将它们的预测结果进行平均，以提高回归模型的准确性和稳定性。它结合了多个弱学习器（决策树）的优势，减少了过拟合的风险，并能够处理高维数据和非线性关系。

随机森林模型的详细原理不在本文的讨论范围内。但为了便于行文，这里简要介绍随机森林算法的一个重要公式。

假设随机森林由T棵决策树组成，每棵树的预测结果为ht(X)，其中X是输入特征向量，则随机森林的最终预测结果可以由公式13计算得出。

$$
\hat{y} = \frac{1}{T}\sum_{t=1}^{T} h_t(X)
$$

$\hat{y}$

### 3.3 代码实现

将线性回归模型改为随机森林回归模型，同样使用scikit-learn库进行简洁实现，使用默认的超参数，如代码13所示。

```python
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
import pandas as pd
# 读入数据
df = pd.read_csv('BostonHousingDataset.csv')
# 假设数据集的最后一列是目标变量（房价中位数 MEDV），其余列是特征
# 如果列名已知且有序，可以直接使用列名；否则，这里假设最后一列是目标变量
X = df.iloc[:, :-1].values  # 特征矩阵
y = df.iloc[:, -1].values   # 目标变量（房价中位数 MEDV）
# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
# 创建随机森林回归模型
model = RandomForestRegressor(n_estimators=100, random_state=42)
# 训练模型
model.fit(X_train, y_train)
# 使用模型进行预测
y_pred = model.predict(X_test)
# 计算均方误差（MSE）
mse = mean_squared_error(y_test, y_pred)
# 输出结果
print("测试集的均方误差（MSE）:", mse)
```

*代码13*

运行代码13，得到MSE为7.902，精度较线性回归模型有较大提升。同样地，图3给出该模型的模型预测散点图，包含R2值。

$$
\min_{\beta_0,\beta_1,\ldots,\beta_n}\sum_{i=1}^{m}\left(y_i - \left(\beta_0 + \beta_1 x_{i1} + \beta_2 x_{i2} + \cdots + \beta_n x_{in}\right)\right)^{2}
$$

*图3 随机森林模型预测结果散点图*

可以看到，该模型的预测精度比线性回归模型有显著提升。

实验数据及结果分析：（可以附件形式附后）

### 1. 实验数据

| 模型 | MSE | R2 |
| --- | --- | --- |
| 线性回归（手动实现） | 21.895 | 0.74 |
| 线性回归（简洁实现） | 24.291 | 0.67 |
| 随机森林回归 | 7.902 | 0.89 |

*表2 各模型评估指标*

### 2. 结果分析

线性回归的手动实现和简洁实现方法的模型预测效果基本一致，随机森林回归模型预测效果优于线性回归。

**实验结论：**  
本实验使用手动和简洁两种方式对线性回归模型进行了实现，并实现了随机森林模型。  
将两种模型用于波士顿房价的预测，随机森林模型的效果好于线性回归模型。

**实验心得：**（心得体会及改进意见）  
线性回归模型算法简单，易于实现，但效果欠佳；随机森林模型效果较好，但模型复杂度高，计算量大。未来将探索更多模型，平衡计算和效果，达到更高的水平。
