实验目的：

1. 配置Java JDK和Hadoop开发环境。（第一章）

2. 学习和使用HDFS的基本命令和高级命令。（第二章）

3. 使用Hadoop命令来操作分布式文件系统。（第三章）

4. 使用HDFS的Java接口进行文件操作。（第三章）

实验原理：

## 1 配置系统环境变量

### 1.1 系统环境变量的基本概念

环境变量(environment variables)一般是指在操作系统中用来指定操作系统运行环境的一些参数。

在编写代码的链接环节，操作者不需要关心所链接的动态静态库在哪里，但是也可以链接成功，生成可执行程序，原因就是有相关环境变量帮助编译器进行查找。

环境变量通常具有某些特殊用途，其在系统当中通常具有全局特性。

### 1.2 Java环境变量

JDK安装好之后，还需要在配置JAVA_HOME、path、classpath这三个环境变量才能正确地搭建Java的开发环境。

### 1.3 Hadoop环境变量

与Java类似，Hadoop在安装后也需要配置系统环境变量以正确搭建环境。

Hadoop的环境变量一般为HADOOP_HOME和HADOOP_CONFIG_DIR。

## 2 SSH免密登录

### 2.1 基本概念

SSH免密登录（Passwordless SSH Login）是指在使用SSH（Secure Shell）协议远程登录到另一台主机时，无需输入密码即可完成身份验证和登录。这是通过公钥认证机制实现的。

具体的实现方式在实验操作中详细介绍，这里从略。下面介绍为什么要在配置Hadoop时配置SSH免密登录。

### 2.2 配置免密登录的原因

Hadoop是一个分布式系统，通常由一个NameNode（主节点）和多个DataNode（从节点）组成。在集群启动、停止或管理过程中，主节点需要频繁通过SSH远程执行命令到各个从节点，例如启动/停止DataNode、NodeManager等服务、分发配置文件或软件包、执行集群状态检查脚本等。

如果没有配置免密登录，每次启动/停止集群都需要手动输入密码，无法自动化。且Hadoop 的启动脚本（如start-dfs.sh、start-yarn.sh）依赖无交互式SSH，如果需要密码，脚本会卡住或失败。

所以配置SSH免密登录是必要的。

## 3 Hadoop配置文件

本章节介绍Hadoop的6个基本配置文件。

### 3.1 hadoop-env.sh和yarn-env.sh 配置文件

这两个文件主要用于配置所使用Java的路径，这里不做赘述。

### 3.2 core-site.xml配置文件

core-site.xml是Hadoop Core的核心配置文件，主要负责定义HDFS和MapReduce组件的基础I/O参数，直接影响文件系统访问与网络通信功能，适用于本地模式及分布式部署环境。

### 3.3 hdfs-site.xml配置文件

hdfs-site.xml是Hadoop分布式文件系统的配置文件，用于设置HDFS的相关参数。HDFS是Hadoop体系中的数据存储管理基础，为应用程序提供高吞吐量、高伸缩性和高容错性的数据访问。

在hdfs-site.xml中可以设置HDFS的副本数、块大小、数据块存储位置等关键参数。

### 3.4 mapred-site.xml配置文件

mapred-site.xml是Hadoop数据处理模块的配置文件。MapReduce是Hadoop中的数据处理框架，可以将大规模数据处理任务分解为多个小任务，并在集群中的各个节点上并行执行。

在mapred-site.xml中可以设置MapReduce作业的相关参数，如JobTracker的地址和端口号、任务的并发度等。

### 3.5 yarn-site.xml配置文件

yarn-site.xml是Hadoop作业调度和资源管理平台的配置文件，负责任务的调度和集群资源的管理。YARN（Yet Another Resource Negotiator）是Hadoop 2.0引入的新资源管理器，负责集群资源的分配和任务的调度。

在yarn-site.xml中可以设置YARN的资源分配策略、调度器类型、节点管理器配置等参数。

实验设备：

电脑

头歌实训平台

实验内容及步骤：

## 第一章  Hadoop开发环境搭建

### 1.1 JavaJDK的配置

#### 1.1.1 实验要求

本节实验的主要目标是配置Java JDK环境。

#### 1.1.2 实验操作

首先创建/app路径，之后的软件都将安装在该路径下，如代码1所示。

```bash
mkdir /app
```

*代码1*

切换到/opt目录下，解压JDK并将其移动到/app目录下，如代码2所示。

```bash
tar -zxvf jdk-8u171-linux-x64.tar.gz
mv jdk1.8.0_171/ /app
```

*代码2*

解压好JDK之后还需要在环境变量中配置JDK，才可以使用，接下来配置JDK。输入代码3以编辑配置文件。

```text
vim /etc/profile
```

*代码3*

在打开的文件中输入如图1所示的内容。

![图1 （头歌平台样例）](media/cc1-fig01.png)

*图1 （头歌平台样例）*

输入并保存退出后，输入代码4以使配置好的环境变量生效。

```bash
source /etc/profile
```

*代码4*

到这里即配置好了Java JDK环境。可以使用代码5以验证环境正确配置。

```text
java -version
```

*代码5*

运行代码5的结果如图2所示，即验证了环境正确配置。

![图2](media/cc1-fig02.png)

*图2*

### 1.2 Hadoop安装与伪分布式集群搭建

#### 1.2.1 实验要求

本节实验的主要目标是安装配置Hadoop开发环境。

#### 1.2.2 实验操作

首先切换到/opt目录下，解压Hadoop的压缩包，然后将解压好的文件移动到/app目录下，如代码6所示。

```bash
tar -zxvf hadoop-3.1.0.tar.gz -C /app
```

*代码6*

切换到app目录下，修改hadoop文件夹的名字，如代码7所示。

```text
mv hadoop-3.1.0/ hadoop3.1
```

*代码7*

接下来设置SSH免密登录。

使用代码8生成无密码密钥对，询问保存路径直接输入回车，生成密钥对：id_rsa和id_rsa.pub，默认存储在~/.ssh目录下。

```bash
ssh-keygen -t rsa -P ''
```

*代码8*

接着把id_rsa.pub追加到授权的key中，如代码9所示。

```text
cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys
```

*代码9*

修改权限，如代码10所示。

```text
chmod 600 ~/.ssh/authorized_keys
```

*代码10*

接着需要启用RSA认证，启动公钥私钥配对认证方式，编辑相关配置文件，如代码11所示。

```text
vim /etc/ssh/sshd_config
```

*代码11*

修改ssh配置，将文件中匹配的内容调整为图3所示的内容。

![图3](media/cc1-fig03.png)

*图3*

重启SSH即完成了配置。在头歌平台中是无需重启的，重启SSH会导致系统重置（疑似）。

接下来修改Hadoop的配置文件。首先进入Hadoop目录，如代码12所示。

```bash
cd /app/hadoop3.1/etc/hadoop/
```

*代码12*

编辑hadoop-env.sh，在文件中插入代码13。

```bash
export JAVA_HOME=/app/jdk1.8.0_171
```

*代码13*

编辑yarn-env.sh，在文件中插入代码14。

```bash
export JAVA_HOME=/app/jdk1.8.0_171
```

*代码14*

接下来进行core-site.xml的配置。编辑文件，在文件末尾的configuration标签中添加如图4所示的代码。

![图4](media/cc1-fig04.png)

*图4*

配置hdfs-site.xml，类似地，在configuration标签中添加如图5所示的代码。

![图5](media/cc1-fig05.png)

*图5*

其中，replication指的是副本数量，本实验的情形为单节点，所以是1。

配置mapred-site.xml，在configuration标签中添加如图6所示的代码。

![图6](media/cc1-fig06.png)

*图6*

配置yarn-site.xml，在configuration标签中添加如图7所示的代码。

![图7](media/cc1-fig07.png)

*图7*

上文在配置文件中配置了一些文件夹路径，现在来创建它们。在/usr/hadoop/目录下使用hadoop用户操作，建立tmp、hdfs/name、hdfs/data目录，执行如代码15所示的命令。

```bash
mkdir -p /usr/hadoop/tmp
mkdir /usr/hadoop/hdfs
mkdir /usr/hadoop/hdfs/data
mkdir /usr/hadoop/hdfs/name
```

*代码15*

接着，把Hadoop配置到环境变量中，打开环境变量（代码3），输入如图8所示的内容。

![图8](media/cc1-fig08.png)

*图8*

到此即配置好了Hadoop的配置文件和环境变量。

在使用Hadoop之前，需要格式化一些hadoop的基本信息，如代码16所示。

```text
hadoop namenode -format
```

*代码16*

接下来启动Hadoop，但是此时会提示权限不足，所以转而进行权限的修改。

在/hadoop3.1/sbin路径下，将start-dfs.sh，stop-dfs.sh两个文件顶部添加图9所示的参数。

![图9](media/cc1-fig09.png)

*图9*

在start-yarn.sh，stop-yarn.sh顶部添加图10所示的参数。

![图10](media/cc1-fig10.png)

*图10*

此时就可以使用代码17以启动Hadoop了，启动后输入jps命令，显示的结果如图11所示，即为正确启动。

```text
start-dfs.sh
```

*代码17*

![图11](media/cc1-fig11.png)

*图11*

## 第二章  大数据平台运维-HDFS实战

### 2.1 HDFS基础命令实战

#### 2.1.1 实验目标

本节实验目标为应用HDFS的基本命令以完成若干基本操作。

#### 2.1.2 实验操作

首先启动HDFS（代码17），使用代码18以查看命令的帮助文档。

```bash
hdfs  dfs  -help
```

*代码18*

使用ls命令以显示目录信息，如代码19所示。

```bash
hdfs dfs -ls /
```

*代码19*

使用mkdir命令以在HDFS上创建目录。应用此命令，在根目录的user文件夹下创建stu01文件夹，如代码20所示。

```bash
hdfs dfs -mkdir  /user/stu01
```

*代码20*

使用ls命令查看，可以看到出现了stu01文件夹。

使用put命令以上传Linux系统中的文件到HDFS文件系统的指定目录。接下来应用此命令。

首先使用vi命令在linux本地编辑一份数据文件，如代码21所示。

```text
vi stu01.txt
```

*代码21*

输入代码22所示的内容。

```text
234
5678
Hadoop
```

*代码22*

将创建的stu01.txt文件上传到HDFS上，使用代码23所示的命令。

```bash
hdfs  dfs  -put  stu01.txt  /user/stu01
```

*代码23*

使用cat命令以显示文件内容，应用此命令，如代码24所示，查看stu01.txt的内容。

```bash
hdfs  dfs  -cat  /user/stu01/stu01.txt
```

*代码24*

使用text命令以字符形式打印一个文件的内容，如代码25所示。

```bash
hdfs  dfs -text  /user/stu01/stu01.txt
```

*代码25*

使用cp命令从 hdfs 的一个路径拷贝 hdfs 的另一个路径。应用此命令，查看HDFS上的根目录下的内容，如代码26所示。

```bash
hdfs  dfs  -ls  /
```

*代码26*

查看HDFS上的/user/stu01下的内容，如代码27所示。

```bash
hdfs  dfs  -ls  /user/stu01
```

*代码27*

将/user/stu01下的stu01.txt拷贝到根目录下，如代码28所示。

```bash
hdfs  dfs  -cp  /user/stu01/stu01.txt  /
```

*代码28*

再次查看HDFS上的根目录下的内容，如代码29所示。

```bash
hdfs  dfs  -ls  /
```

*代码29*

使用mv命令从hdfs的一个路径拷贝hdfs的另一个路径。应用该命令，在HDFS上面创建一个新的目录，如代码30所示。

```bash
hdfs  dfs  -mkdir  /user/stu02
```

*代码30*

将根目录下的stu01.txt移动到/user/stu02下，如代码31所示。

```bash
hdfs  dfs  -mv  /stu01.txt  /user/stu02
```

*代码31*

查看HDFS上的根目录下的内容，如代码32所示。

```bash
hdfs  dfs  -ls  /
```

*代码32*

使用rm命令以删除hdfs文件或文件夹。应用此命令，将HDFS上面的/user/stu01/stu01.txt文件删除，如代码33所示。

```bash
hdfs  dfs  -rm  /user/stu01/stu01.txt
```

*代码33*

将HDFS上面的/user/stu01/文件夹删除，如代码34所示。

```bash
hdfs  dfs  -rm  -r  /user/stu01
```

*代码34*

### 2.2 HDFS高级命令实战

#### 2.2.1 实验目标

本节实验的主要目标是对HDFS高级命令进行学习和简单应用。

#### 2.2.2 实验操作

HDFS服务已启动，无需重复启动。

使用moveFromLocal 命令从本地剪切粘贴到HDFS。应用此命令，使用vi命令在linux本地先创建一个数据文件stu01_2.txt，如代码35所示。

```text
vi stu01_2.txt
```

*代码35*

将该文件从本地剪切粘贴到hdfs，如代码36所示。

```bash
hdfs  dfs  -mkdir /user/stu01/
hdfs  dfs  -moveFromLocal  stu01_2.txt /user/stu01/
```

*代码36*

查看HDFS上面的文件，如代码37所示。

```bash
hdfs  dfs  -ls  /user/stu01/
```

*代码37*

查看文件的内容，如代码38所示。

```bash
hdfs  dfs  -cat  /user/stu01/stu01_2.txt
```

*代码38*

可以看到和我们写入的内容一致，而且本地中也没有了该文件，该文件已经被剪切到了HDFS上面。

使用appendToFile命令以追加一个文件到已经存在的文件末尾。应用此命令，首先查看本地stu01.txt文件的内容，如代码39所示。

```text
vi stu01.txt
```

*代码39*

查看HDFS上面的stu01_2.txt文件的内容，如代码40所示。

```bash
hdfs  dfs  -cat  /user/stu01/stu01_2.txt
```

*代码40*

将本地stu01.txt文件的内容追加写到HDFS上面的stu01_2.txt文件中，如代码41所示。

```bash
hdfs  dfs  -appendToFile  stu01.txt  /user/stu01/stu01_2.txt
```

*代码41*

再次查看HDFS上面的stu01_2.txt文件的内容，如代码42所示。

```bash
hdfs  dfs  -cat  /user/stu01/stu01_2.txt
```

*代码42*

使用get命令从hdfs下载文件到本地。应用此命令，将stu01_2.txt文件下载到本地，如代码43所示。

```bash
hdfs  dfs  -get  /user/stu01/stu01_2.txt  .
```

*代码43*

## 第三章  分布式文件系统HDFS

### 3.1 HDFS的基本操作

#### 3.1.1 实验目的

使用Hadoop命令来操作分布式文件系统。

在命令行中启动Hadoop，进行如下操作步骤。

1.在HDFS中创建/usr/output/文件夹；

2.在本地创建hello.txt文件并添加内容：“HDFS的块比磁盘的块大，其目的是为了最小化寻址开销。”；

3.将hello.txt上传至HDFS的/usr/output/目录下；

4.删除HDFS的/user/hadoop目录；

5.将Hadoop上的文件hello.txt从HDFS复制到本地/usr/local目录。

#### 3.1.2 实验操作

首先启动Hadoop，代码从略。

进行步骤1，使用代码44在HDFS中创建/usr/output/文件夹。

```bash
hdfs dfs -mkdir -p /usr/output
```

*代码44*

进行步骤2，在本地创建hello.txt文件并添加内容：“HDFS的块比磁盘的块大，其目的是为了最小化寻址开销。”利用代码45创建文件并写入内容。

```text
echo "HDFS的块比磁盘的块大，其目的是为了最小化寻址开销。" > hello.txt
```

*代码45*

进行步骤3，将hello.txt上传至HDFS的/usr/output/目录下，使用代码46。

```bash
hdfs dfs -put hello.txt /usr/output/
```

*代码46*

进行步骤4，删除HDFS的/user/hadoop目录，使用代码47。

```bash
hdfs dfs -rm -r /user/hadoop
```

*代码47*

进行步骤5，将Hadoop上的文件hello.txt从HDFS复制到本地/usr/local目录，使用代码48。

```bash
hdfs dfs -get /usr/output/hello.txt /usr/local/
```

*代码48*

到此即完成了实验目的。

### 3.2 HDFS-JAVA接口之读取文件

#### 3.2.1 实验目的

使用HDFS的Java接口进行文件的读写，文件uri地址为hdfs://localhost:9000/user/hadoop/task.txt。

在右侧代码编辑区中编写代码实现如下功能：

使用FSDataInputStream获取HDFS的/user/hadoop/目录下的task.txt的文件内容，并输出。

#### 3.2.2 实验操作

代码49给出了实验所需的代码。

```text
URI uri = URI.create("hdfs://localhost:9000/user/hadoop/task.txt");
    Configuration config = new Configuration();
    FileSystem fs = FileSystem.get(uri, config);
    InputStream in = null;
    try {
        in = fs.open(new Path(uri));
        IOUtils.copyBytes(in, System.out, 2048, false);
    } catch (Exception e) {
        IOUtils.closeStream(in);
}
```

*代码49*

代码49是使用Hadoop的HDFS客户端API从HDFS中读取一个文件的内容，并将其输出到控制台（标准输出）。

其中，Configuration是Hadoop的配置类，用于加载core-site.xml、hdfs-site.xml等配置文件；fs.open(new Path(uri))用于打开HDFS上指定路径的文件，返回一个FSDataInputStream（继承自InputStream）。

### 3.3 HDFS-JAVA接口之上传文件

#### 3.3.1 实验目的

本实验的目的是使用HDFS API上传文件至集群。

在代码编辑区和命令行中，编写代码与脚本进行如下步骤。

1.在/develop/input/目录下创建hello.txt文件，并输入如下数据：

迢迢牵牛星，皎皎河汉女。

纤纤擢素手，札札弄机杼。

终日不成章，泣涕零如雨。

河汉清且浅，相去复几许？

盈盈一水间，脉脉不得语。

《迢迢牵牛星》

2.使用FSDataOutputStream对象将文件上传至HDFS的/user/tmp/目录下，并打印进度。

#### 3.3.2 实验操作

步骤1与3.1的操作基本一致，这里不作展开，主要给出步骤2的操作。

步骤2所需要的代码如代码50所示。

```text
File localPath = new File("/develop/input/hello.txt");
        String hdfsPath = "hdfs://localhost:9000/user/tmp/hello.txt";
        InputStream in = new BufferedInputStream(new FileInputStream(localPath));
        Configuration config = new Configuration();
        FileSystem fs = FileSystem.get(URI.create(hdfsPath), config);
        long fileSize = localPath.length() > 65536 ? localPath.length() / 65536 : 1;
        FSDataOutputStream out = fs.create(new Path(hdfsPath), new Progressable() {
            long fileCount = 0;
            public void progress() {
                System.out.println("总进度" + (fileCount / fileSize) * 100 + "%");
                fileCount++;
            }
        });
        IOUtils.copyBytes(in, out, 2048, true);
```

*代码50*

这段代码比较长，我们可以分几个部分来理解它：定义本地文件和HDFS目标路径；打开本地文件输入流；初始化Hadoop配置和文件系统对象；创建HDFS输出流。

### 3.4 HDFS-JAVA接口之删除文件

#### 3.4.1 实验目的

本实验的目的是删除HDFS中的文件和文件夹。

在代码区填充代码，实现如下功能：

删除HDFS的/user/hadoop/目录（空目录）；

删除HDFS的/tmp/test/目录（非空目录）；

列出HDFS根目录下所有的文件和文件夹；

列出HDFS下/tmp/的所有文件和文件夹。

#### 3.4.2 实验操作

实验所需的代码如代码51所示。

```text
String uri = "hdfs://localhost:9000/";
        String path1 = "hdfs://localhost:9000/tmp";
        String path2 = "hdfs://localhost:9000/user/hadoop";
        String path3 = "hdfs://localhost:9000/tmp/test";
        String path4 = "hdfs://localhost:9000/usr";
        Configuration config = new Configuration();
        FileSystem fs = FileSystem.get(URI.create(uri),config);
        fs.delete(new Path(path2),true);
        fs.delete(new Path(path3),true);
        fs.delete(new Path(path4),true);
        Path[] paths = {new Path(uri),new Path(path1)};
        FileStatus[] status = fs.listStatus(paths);
        Path[] listPaths = FileUtil.stat2Paths(status);
        for(Path path: listPaths){
            System.out.println(path);
        }
```

*代码51*

到此即完成了实验操作。

实验数据及结果分析：（可以附件形式附后）

实验的结果由头歌平台的实验评测结果表示。

第一章的实验结果如下图所示。

![图 第一章评测结果](media/cc1-fig12.png)

*图 第一章评测结果*

第二章的实验结果如下图所示。

![图 第二章评测结果](media/cc1-fig13.png)

*图 第二章评测结果*

第三章的实验结果如下图所示。

![图 第三章评测结果](media/cc1-fig14.png)

*图 第三章评测结果*

**实验结论：**  
完成了实验要求和目标。

**实验心得：**（心得体会及改进意见）  
在进行实验的过程中，平台中的提示文字有几处错误，有些时候会影响操作。在建议平台内容改进的同时，也要增强自己的判断能力，不完全依赖于平台所给出的答案。
