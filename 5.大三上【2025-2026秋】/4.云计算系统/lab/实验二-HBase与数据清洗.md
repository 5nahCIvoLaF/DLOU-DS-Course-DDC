实验目的：

1. 完成MapReduce综合应用案例—电信数据清洗

2. 完成MapReduce综合应用案例—招聘数据清洗

实验原理：

## 1 HBase简述

本章对HBase进行简要讲解。

### 1.1 概述

HBase是一个分布式的、面向列的开源数据库，该技术来源于Fay Chang所撰写的Google论文“Bigtable：一个结构化数据的分布式存储系统”。就像Bigtable利用了Google文件系统（File System）所提供的分布式数据存储一样，HBase在Hadoop之上提供了类似于Bigtable的能力。

HBase是Apache的Hadoop项目的子项目。HBase不同于一般的关系数据库，它是一个适合于非结构化数据存储的数据库。另一个不同的是HBase基于列的而不是基于行的模式[1]。

### 1.2 结构介绍

HBase–Hadoop Database，是一个高可靠性、高性能、面向列、可伸缩的分布式存储系统，利用HBase技术可在廉价PC Server上搭建起大规模结构化存储集群。

与FUJITSU Cliq等商用大数据产品不同，HBase是Google Bigtable的开源实现，类似Google Bigtable利用GFS作为其文件存储系统，HBase利用Hadoop HDFS作为其文件存储系统；Google运行MapReduce来处理Bigtable中的海量数据，HBase同样利用Hadoop MapReduce来处理HBase中的海量数据；Google Bigtable利用 Chubby作为协同服务，HBase利用Zookeeper作为对应。

图0.1描述了Hadoop EcoSystem中的各层系统。其中,HBase位于结构化存储层，Hadoop HDFS为HBase提供了高可靠性的底层存储支持，Hadoop MapReduce为HBase提供了高性能的计算能力，Zookeeper为HBase提供了稳定服务和failover机制。

![图0.1](media/cc2-fig01.png)

*图0.1*

实验设备：

电脑

实验内容及步骤：

## 第一章  电信数据清洗

### 1.1 实验目的

根据提示补充代码，对数据按照一定规则进行清洗。

数据所在位置：/user/test/input/a.txt

具体要求的文字内容较多，这里从略。

### 1.2 实验内容

#### 1.2.1 LogMR类

下面编写LogMR类的代码。这段代码的整体目标是：读取一个原始通话日志文件，通过查询数据库中的用户信息和基站地址信息，将日志中的电话号码和基站ID替换为真实的姓名和地址，并将处理后的结构化数据输出到HDFS。

首先导入相关的库，如代码1.1所示。

```java
import java.io.IOException;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.NullWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
```

*代码1.1*

其中，java.sql.*用于数据库连接和查询（Connection, Statement, ResultSet）；java.text.SimpleDateFormat用于格式化时间戳；java.util.*导入了集合框架中的Map和HashMap，用于在内存中缓存数据库数据；org.apache.hadoop.*导入了Hadoop MapReduce框架的核心类。

定义主类LogMR，包含Mapper内部类和main方法。

设置MyMapper 的成员变量，如代码1.2所示

```text
Map<String, String> userMap = new HashMap<>();
Map<String, String> addressMap = new HashMap<>();
SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
PhoneLog pl = new PhoneLog();
Text text = new Text();
```

*代码1.2*

其中，userMap是一个HashMap，用于缓存从数据库userphone表中查询到的数据；addressMap是另一个HashMap，用于缓存从数据库allregion表中查询到的数据；sdf是一个日期格式化工具；pl是PhoneLog类的一个实例；text是一个Text对象的实例。

接着编写setup方法，如代码1.3所示。

```text
@Override
protected void setup(Context context) throws IOException, InterruptedException {
    Connection connection = DBHelper.getConnection();
    try {
        Statement statement = connection.createStatement();
        String sql = "select * from userphone";
        ResultSet resultSet = statement.executeQuery(sql);
        while (resultSet.next()) {
            String phone = resultSet.getString(2);
            String trueName = resultSet.getString(3);
            userMap.put(phone, trueName);
        }
        String sql2 = "select * from allregion";
        ResultSet resultSetA = statement.executeQuery(sql2);
        while (resultSetA.next()) {
            String phone = resultSetA.getString(2);
            String trueName = resultSetA.getString(3);
            addressMap.put(phone, trueName);
        }
    } catch (SQLException e) {
        e.printStackTrace();
    }
}
```

*代码1.3*

setup方法在map方法执行之前被调用，每个Mapper任务只调用一次。

接着编写map方法，如代码1.4所示。

```text
@Override
protected void map(LongWritable key, Text value, Context context) throws IOException, InterruptedException {
    String str = value.toString();
    String[] split = str.split(",");
    if (split.length == 6) {
        String trueName1 = userMap.get(split[0]);
        String trueName2 = userMap.get(split[1]);
        String address1 = addressMap.get(split[4]);
        String address2 = addressMap.get(split[5]);
        long startTimestamp = Long.parseLong(split[2]);
        String startTime = sdf.format(startTimestamp * 1000);
        long endTimestamp = Long.parseLong(split[3]);
        String endTime = sdf.format(endTimestamp * 1000);
        long timeLen = endTimestamp - startTimestamp;
        pl.SetPhoneLog(trueName1, trueName2, split[0], split[1], startTime, endTime, timeLen, address1,
                address2);
        context.write(pl, NullWritable.get());
    }
}
```

*代码1.4*

map方法是Mapper的核心，它会被框架为输入文件的每一行调用一次。

接着编写主程序，如代码1.5所示。

```java
public static void main(String[] args) throws Exception {
    Configuration conf = new Configuration();
    Job job = Job.getInstance(conf);
    job.setJarByClass(LogMR.class);
    job.setMapperClass(MyMapper.class);
    job.setMapOutputKeyClass(PhoneLog.class);
    job.setMapOutputValueClass(NullWritable.class);
    job.setNumReduceTasks(0);
    Path inPath = new Path("/user/test/input/a.txt");
    Path out = new Path("/user/test/output");
    FileInputFormat.setInputPaths(job, inPath);
    FileOutputFormat.setOutputPath(job, out);
    job.waitForCompletion(true);
}
```

*代码1.5*

#### 1.2.2 DBHelper类

这个类的核心目标是提供一个简单、统一的方式来获取数据库连接，它使用了单例模式的思想来确保整个应用程序中只有一个数据库连接实例。

首先导入相关的类，并定义常量，如代码1.6所示。

```java
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
public class DBHelper {
    private static final String driver = "com.mysql.jdbc.Driver";
    private static final String url = "jdbc:mysql://localhost:3306/mydb?useUnicode=true&characterEncoding=UTF-8";
    private static final String username = "root";// 数据库的用户名
    private static final String password = "123123";
    private static Connection conn = null; // 声明数据库连接对象
}
```

*代码1.6*

创建静态代码块用于加载数据库驱动，如代码1.7所示。

```text
static {
    try {
        Class.forName(driver);
    } catch (Exception ex) {
        ex.printStackTrace();
    }
}
```

*代码1.7*

编写getConnection方法以实现单例模式，如代码1.8所示。

```text
public static Connection getConnection() {
    if (conn == null) {
        try {
            conn = DriverManager.getConnection(url, username, password);
        } catch (SQLException e) {
            e.printStackTrace();
        } // 连接数据库
        return conn;
    }
    return conn;
}
```

*代码1.8*

其中，if (conn == null)是单例模式的检查点，当这个方法第一次被调用时，静态变量conn的值是null，所以if条件成立；当连接已经创建后，conn就不再是null，if条件不成立，方法会直接返回已存在的连接。

#### 1.2.3 PhoneLog类

这个类是 Hadoop MapReduce 作业中一个关键的自定义数据类型，它封装了一条完整的通话记录信息。为了让Hadoop能够高效地处理这个类，它实现了特定的接口。

首先定义类成员变量，以及导入相关的库，如代码1.9所示。

```java
import java.io.DataInput;
import java.io.DataOutput;
import java.io.IOException;
import org.apache.hadoop.io.Writable;
import org.apache.hadoop.io.WritableComparable;
public class PhoneLog implements WritableComparable<PhoneLog> {
    private String userA;
    private String userB;
    private String userA_Phone;
    private String userB_Phone;
    private String startTime;
    private String endTime;
    private Long timeLen;
    private String userA_Address;
private String userB_Address;
}
```

*代码1.9*

其中的成员变量定义了PhoneLog对象包含的所有字段，对应一条通话记录的详细信息，userA、userB是主叫和被叫用户的真实姓名；userA_Phone、userB_Phone是主叫和被叫的电话号码；startTime、endTime是通话开始和结束的时间字符串；timeLen是通话时长（长整型）；userA_Address、userB_Address是主叫和被叫的地址。

接着编写构造函数与Setter方法（从略），并编写write方法，如代码1.10所示。

```text
@Override
public void write(DataOutput out) throws IOException {
    out.writeUTF(userA);
    out.writeUTF(userB);
    out.writeUTF(userA_Phone);
    out.writeUTF(userB_Phone);
    out.writeUTF(startTime);
    out.writeUTF(endTime);
    out.writeLong(timeLen);
    out.writeUTF(userA_Address);
    out.writeUTF(userB_Address);
}
```

*代码1.10*

这是Writable接口要求实现的方法，用于将对象的状态序列化为字节流。

接着编写readFields方法，如代码1.11所示。

```text
@Override
public void readFields(DataInput in) throws IOException {
    userA = in.readUTF();
    userB = in.readUTF();
    userA_Phone = in.readUTF();
    userB_Phone = in.readUTF();
    startTime = in.readUTF();
    endTime = in.readUTF();
    timeLen = in.readLong();
    userA_Address = in.readUTF();
    userB_Address = in.readUTF();
}
```

*代码1.11*

接着编写toString方法和compareTo方法，用于实现字符串转换和比较逻辑，这部分代码较为常规，这里从略。

至此，代码即全部编写完成。

## 第二章  招聘数据清洗

### 2.1 实验目的

根据提示补充代码，对数据按照一定规则进行清洗。

数据说明如下：data.json；

数据所在位置：/root/data/data.json；

本实验的说明文字内容较多，此处从略。

### 2.2 实验内容

本实验是一编写代码的实验。下面对需要编写的三个类进行讲解。

#### 2.2.1 DBHelper类

本章实验所涉及的DBHelper类的逻辑和形式与1.2.2节完全相同，此处从略。

#### 2.2.2 JsonMap类

首先定义类和成员变量，如代码2.1所示。

```java
public class JsonMap extends Mapper<LongWritable, Text, NullWritable, Put> {
    Map<String, String> pro = new HashMap<String, String>();
    Put put;
}
```

*代码2.1（部分内容省略）*

其中，Put put;定义了一个Put类型的成员变量。在map方法中，它会被用来构建要写入HBase的数据行。

接着定义setup方法，这是一个MapReduce框架的生命周期方法。它会在map方法被调用之前执行，且每个Mapper任务只执行一次，如代码2.2所示。

```text
    @Override
    protected void setup(Context context) throws IOException, InterruptedException {
        Connection connection = DBHelper.getConnection();
        try {
            Statement statement = connection.createStatement();
            String sql = "select * from province";
            ResultSet resultSetA = statement.executeQuery(sql);
            while (resultSetA.next()) {
                String city_code = resultSetA.getString(1);
                String city_name = resultSetA.getString(2);
                pro.put(city_code, city_name);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
}
```

*代码2.2*

接着编写map方法，这是Mapper的核心逻辑，对输入的每一行数据都会调用一次，如代码2.3所示。

```text
    public void map(LongWritable key,Text value,Context context) throws IOException, InterruptedException {
        String line = value.toString();
        //解析json数据
        JSONObject jsonObject = JSONObject.parseObject(line);
        String[] data = new String[14];
        data[0] = jsonObject.getString("id");
        data[1] = jsonObject.getString("company_name");
        // ... 提取其他字段
        data[7] = jsonObject.getString("endDate");
        String salary=jsonObject.getString("salary");
        if (salary.contains("K-")) {
             Double a =Double.valueOf(salary.substring(0,salary.indexOf("K")));
             Double b =Double.valueOf(salary.substring(salary.indexOf("-")+1,salary.lastIndexOf("K")));
            data[5] = (a+b)/2+"";
        }else {
            data[5]="0";
        }
```

*代码2.3（部分省略）*

代码2.3所示的方法实现了在数据处理上的逻辑，并准备输出。

#### 2.2.3 JsonTest类

该类是整个ETL流程的入口。首先进行HBase表管理，如代码2.4所示。

```text
        Configuration config = HBaseConfiguration.create();
        //设置zookeeper的配置
        config.set("hbase.zookeeper.quorum", "127.0.0.1");
        Connection connection = ConnectionFactory.createConnection(config);
        Admin admin = connection.getAdmin();
        TableName tableName = TableName.valueOf("job");
        boolean isExists = admin.tableExists(tableName);
        if (!isExists) {
            // 创建表的逻辑
        } else {
            // 删除表再重建的逻辑
        }
```

*代码2.4*

接着实现MapReduce的作业配置与提交，如代码2.5所示。

```text
        Job job = Job.getInstance(config);
        job.setJarByClass(JsonTest.class);
        job.setMapperClass(JsonMap.class);
        job.setMapOutputKeyClass(NullWritable.class);
        //只有map没有reduce，所以设置reduce的数目为0
        job.setNumReduceTasks(0);
        //设置数据的输入路径,没有使用参数，直接在程序中写入HDFS的路径
        FileInputFormat.setInputPaths(job, new Path("/root/data/data.json"));
        //驱动函数
        TableMapReduceUtil.initTableReducerJob("job",null, job);
        TableMapReduceUtil.addDependencyJars(job);
        job.waitForCompletion(true);
```

*代码2.5*

这是整个驱动类的核心部分，负责配置和启动作业。其中，Job job = Job.getInstance(config);获取一个Job实例，并将包含了HBase连接信息的config对象传递给它。这样，作业中的Mapper就能访问HBase了；job.setJarByClass(JsonTest.class);用于“告诉”Hadoop框架，这个作业的所有代码（包括 JsonMap）都打包在包含JsonTest.class的JAR文件中。Hadoop会自动找到这个JAR并将其分发到集群的各个节点上运行。

至此即编写完成所有代码。

实验数据及结果分析：（可以附件形式附后）

实验依托头歌平台进行完成，可以通过头歌平台的评测结果以反映实验的结果。第一章的实验结果如下图所示。

![](media/cc2-fig02.png)

第二章的实验结果如下图所示。

![](media/cc2-fig03.png)

**实验结论：**  
完成了实验要求和实验目的。

**实验心得：**（心得体会及改进意见）  
对HBase的操作是较为陌生的领域，事实上对于除了Hadoop的领域都较为陌生。大数据处理技术多样，技术体系庞大，需要仔细研究学习。
