$(function(){
  init();
})

function init(){
  var myColor = ['#1089E7', '#F57474', '#56D0E3', '#F8B448', '#8B78F6'];

  // 各部门营收贡献（万元）
  var histogramChart1 = echarts.init(document.getElementById('histogramChart1'));
  histogramChart1.setOption({
     grid: {
         top: '20%',
         left: '32%'
     },
     xAxis: {
         show: false
     },
     yAxis: [{
         show: true,
         data: ['研发部', '销售部', '市场部', '人力资源部'],
         inverse: true,
         axisLine: {
             show: false
         },
         splitLine: {
             show: false
         },
         axisTick: {
             show: false
         },
         axisLabel: {
             color: '#fff',
             formatter: (value, index) => {
                 return [
                     `{lg|${index+1}}  ` + '{title|' + value + '} '
                 ].join('\n')
             },
             rich: {
                 lg: {
                     backgroundColor: '#339911',
                     color: '#fff',
                     borderRadius: 15,
                     align: 'center',
                     width: 15,
                     height: 15
                 },
             }
         },
     }, {
         show: true,
         inverse: true,
         data: [4250, 3680, 2580, 1120],
         axisLabel: {
             textStyle: {
                 fontSize: 12,
                 color: '#fff',
             },
         },
         axisLine: {
             show: false
         },
         splitLine: {
             show: false
         },
         axisTick: {
             show: false
         },
     }],
     series: [{
         name: '万元',
         type: 'bar',
         yAxisIndex: 0,
         data: [4250, 3680, 2580, 1120],
         barWidth: 15,
         itemStyle: {
             normal: {
                 barBorderRadius: 20,
                 color: function(params) {
                     var num = myColor.length;
                     return myColor[params.dataIndex % num]
                 },
             }
         },
         label: {
             normal: {
                 show: true,
                 position: 'inside',
                 formatter: '{c}万'
             }
         },
     }, {
         name: '框',
         type: 'bar',
         yAxisIndex: 1,
         barGap: '-100%',
         data: [100, 100, 100, 100],
         barWidth: 15,
         itemStyle: {
             normal: {
                 color: 'none',
                 borderColor: '#00c1de',
                 borderWidth: 3,
                 barBorderRadius: 15,
             }
         }
     }, ]
  });

  // 各部门成本支出（万元）
  var histogramChart2 = echarts.init(document.getElementById('histogramChart2'));
  histogramChart2.setOption({
     grid: {
         top: '20%',
         left: '32%'
     },
     xAxis: {
         show: false
     },
     yAxis: [{
         show: true,
         data: ['研发部', '销售部', '市场部', '人力资源部'],
         inverse: true,
         axisLine: {
             show: false
         },
         splitLine: {
             show: false
         },
         axisTick: {
             show: false
         },
         axisLabel: {
             color: '#fff',
             formatter: (value, index) => {
                 return [
                     `{lg|${index+1}}  ` + '{title|' + value + '} '
                 ].join('\n')
             },
             rich: {
                 lg: {
                     backgroundColor: '#339911',
                     color: '#fff',
                     borderRadius: 15,
                     align: 'center',
                     width: 15,
                     height: 15
                 },
             }
         },
     }, {
         show: true,
         inverse: true,
         data: [2850, 2280, 1580, 720],
         axisLabel: {
             textStyle: {
                 fontSize: 12,
                 color: '#fff',
             },
         },
         axisLine: {
             show: false
         },
         splitLine: {
             show: false
         },
         axisTick: {
             show: false
         },
     }],
     series: [{
         name: '万元',
         type: 'bar',
         yAxisIndex: 0,
         data: [2850, 2280, 1580, 720],
         barWidth: 15,
         itemStyle: {
             normal: {
                 barBorderRadius: 20,
                 color: function(params) {
                     var num = myColor.length;
                     return myColor[params.dataIndex % num]
                 },
             }
         },
         label: {
             normal: {
                 show: true,
                 position: 'inside',
                 formatter: '{c}万'
             }
         },
     }, {
         name: '框',
         type: 'bar',
         yAxisIndex: 1,
         barGap: '-100%',
         data: [100, 100, 100, 100],
         barWidth: 15,
         itemStyle: {
             normal: {
                 color: 'none',
                 borderColor: '#00c1de',
                 borderWidth: 3,
                 barBorderRadius: 15,
             }
         }
     }, ]
  });

  // 季度营收对比（万元）
  var lineChart1 = echarts.init(document.getElementById('lineChart1'));
  lineChart1.setOption({
     color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6"],
     legend: {
         y: '260',
         x: 'center',
         textStyle: {
             color: '#ffffff',
         },
         data: ['Q1', 'Q2', 'Q3', 'Q4'],
     },
     calculable: false,
     tooltip: {
         trigger: 'item',
         formatter: "{a}<br/>{b}<br/>{c}万元"
     },
     yAxis: [{
         type: 'value',
         axisLine: {
             onZero: false,
             lineStyle: {
                 color: '#034c6a'
             },
         },
         axisLabel: {
             textStyle: {
                 color: '#fff'
             },
             formatter: function(value) {
                 return value + "万";
             },
         },
         splitLine: {
             lineStyle: {
                 width: 0,
                 type: 'solid'
             }
         }
     }],
     xAxis: [{
         type: 'category',
         data: ['1月', '2月', '3月'],
         axisLine: {
             lineStyle: {
                 color: '#034c6a'
             },
         },
         splitLine: {
             "show": false
         },
         axisLabel: {
             textStyle: {
                 color: '#fff'
             },
         },
     }],
     grid: {
         left: '5%',
         right: '5%',
         bottom: '20%',
         containLabel: true
     },
     series: [{
             name: 'Q1',
             type: 'line',
             smooth: true,
             data: [850, 920, 1050]
         },
         {
             name: 'Q2',
             type: 'line',
             smooth: true,
             data: [1120, 1250, 1380]
         },
         {
             name: 'Q3',
             type: 'line',
             smooth: true,
             data: [1420, 1560, 1680]
         },
         {
             name: 'Q4',
             type: 'line',
             smooth: true,
             data: [1820, 1980, 2150]
         }
     ]
  });

  // 季度利润趋势（万元）
  var lineChart2 = echarts.init(document.getElementById('lineChart2'));
  lineChart2.setOption({
     color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6"],
     legend: {
         y: '260',
         x: 'center',
         textStyle: {
             color: '#ffffff',
         },
         data: ['Q1', 'Q2', 'Q3', 'Q4'],
     },
     calculable: false,
     tooltip: {
         trigger: 'item',
         formatter: "{a}<br/>{b}<br/>{c}万元"
     },
     yAxis: [{
         type: 'value',
         axisLine: {
             onZero: false,
             lineStyle: {
                 color: '#034c6a'
             },
         },
         axisLabel: {
             textStyle: {
                 color: '#fff'
             },
             formatter: function(value) {
                 return value + "万";
             },
         },
         splitLine: {
             lineStyle: {
                 width: 0,
                 type: 'solid'
             }
         }
     }],
     xAxis: [{
         type: 'category',
         data: ['Q1', 'Q2', 'Q3', 'Q4'],
         axisLine: {
             lineStyle: {
                 color: '#034c6a'
             },
         },
         splitLine: {
             "show": false
         },
         axisLabel: {
             textStyle: {
                 color: '#fff'
             },
         },
     }],
     grid: {
         left: '5%',
         right: '5%',
         bottom: '20%',
         containLabel: true
     },
     series: [{
             name: 'Q1',
             type: 'line',
             smooth: true,
             data: [280, 310, 340, 380]
         },
         {
             name: 'Q2',
             type: 'line',
             smooth: true,
             data: [350, 400, 450, 520]
         },
         {
             name: 'Q3',
             type: 'line',
             smooth: true,
             data: [420, 480, 550, 620]
         },
         {
             name: 'Q4',
             type: 'line',
             smooth: true,
             data: [580, 680, 780, 880]
         }
     ]
  });

  // 利润率分析（%）
  var histogramChart3 = echarts.init(document.getElementById('histogramChart3'));
  histogramChart3.setOption({
     color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6"],
     legend: {
         y: '250',
         x: 'center',
         data: ['研发部', '销售部', '市场部', '运营部'],
         textStyle: {
             color: '#ffffff',
         }
     },
     calculable: false,
     grid: {
         left: '5%',
         right: '5%',
         bottom: '20%',
         containLabel: true
     },
     tooltip: {
         trigger: 'axis',
         axisPointer: {
             type: 'shadow'
         }
     },
     xAxis: [{
         type: 'value',
         axisLabel: {
             show: true,
             textStyle: {
                 color: '#fff'
             }
         },
         splitLine: {
             lineStyle: {
                 color: ['#f2f2f2'],
                 width: 0,
                 type: 'solid'
             }
         }
     }],
     yAxis: [{
         type: 'category',
         data: ['Q1', 'Q2', 'Q3', 'Q4'],
         axisLabel: {
             show: true,
             textStyle: {
                 color: '#fff'
             }
         },
         splitLine: {
             lineStyle: {
                 width: 0,
                 type: 'solid'
             }
         }
     }],
     series: [{
             name: '研发部',
             type: 'bar',
             stack: '总量',
             itemStyle: {
                 normal: {
                     label: {
                         show: true,
                         position: 'insideRight'
                     }
                 }
             },
             data: [32, 34, 36, 38]
         },
         {
             name: '销售部',
             type: 'bar',
             stack: '总量',
             itemStyle: {
                 normal: {
                     label: {
                         show: true,
                         position: 'insideRight'
                     }
                 }
             },
             data: [28, 30, 32, 35]
         },
         {
             name: '市场部',
             type: 'bar',
             stack: '总量',
             itemStyle: {
                 normal: {
                     label: {
                         show: true,
                         position: 'insideRight'
                     }
                 }
             },
             data: [35, 38, 40, 42]
         },
         {
             name: '运营部',
             type: 'bar',
             stack: '总量',
             itemStyle: {
                 normal: {
                     label: {
                         show: true,
                         position: 'insideRight'
                     }
                 }
             },
             data: [40, 42, 45, 48]
         }
     ]
  });

  // 人均效能（万元/人）
  var histogramChart4 = echarts.init(document.getElementById('histogramChart4'));
  histogramChart4.setOption({
     color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6"],
     legend: {
         y: '250',
         x: 'center',
         data: ['Q1', 'Q2', 'Q3', 'Q4'],
         textStyle: {
             color: '#ffffff',
         }
     },
     calculable: false,
     grid: {
         left: '5%',
         right: '5%',
         bottom: '20%',
         containLabel: true
     },
     tooltip: {
         trigger: 'axis',
         axisPointer: {
             type: 'shadow'
         }
     },
     xAxis: [{
         type: 'value',
         axisLabel: {
             show: true,
             textStyle: {
                 color: '#fff'
             }
         },
         splitLine: {
             lineStyle: {
                 color: ['#f2f2f2'],
                 width: 0,
                 type: 'solid'
             }
         }
     }],
     yAxis: [{
         type: 'category',
         data: ['研发部', '销售部', '市场部', '运营部'],
         axisLabel: {
             show: true,
             textStyle: {
                 color: '#fff'
             }
         },
         splitLine: {
             lineStyle: {
                 width: 0,
                 type: 'solid'
             }
         }
     }],
     series: [{
             name: 'Q1',
             type: 'bar',
             stack: '总量',
             itemStyle: {
                 normal: {
                     label: {
                         show: true,
                         position: 'insideRight'
                     }
                 }
             },
             data: [15, 18, 12, 8]
         },
         {
             name: 'Q2',
             type: 'bar',
             stack: '总量',
             itemStyle: {
                 normal: {
                     label: {
                         show: true,
                         position: 'insideRight'
                     }
                 }
             },
             data: [18, 22, 15, 10]
         },
         {
             name: 'Q3',
             type: 'bar',
             stack: '总量',
             itemStyle: {
                 normal: {
                     label: {
                         show: true,
                         position: 'insideRight'
                     }
                 }
             },
             data: [22, 26, 18, 12]
         },
         {
             name: 'Q4',
             type: 'bar',
             stack: '总量',
             itemStyle: {
                 normal: {
                     label: {
                         show: true,
                         position: 'insideRight'
                     }
                 }
             },
             data: [28, 32, 22, 15]
         }
     ]
  });

  // 业务类型占比
  var pieChart1 = echarts.init(document.getElementById('pieChart1'));
  pieChart1.setOption({
     color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6", "#ffd700"],
     legend: {
         y: '260',
         x: 'center',
         textStyle: {
             color: '#ffffff',
         },
         data: ['产品销售', '服务收入', '技术咨询', '项目合作', '其他业务'],
     },
     tooltip: {
         trigger: 'item',
         formatter: "{a}<br/>{b}<br/>{c}万元 ({d}%)"
     },
     calculable: false,
     series: [{
         name: '业务类型',
         type: 'pie',
         radius: ['40%', '70%'],
         center: ['50%', '45%'],
         itemStyle: {
             normal: {
                 label: {
                     show: false
                 },
                 labelLine: {
                     show: false
                 }
             },
             emphasis: {
                 label: {
                     show: true,
                     position: 'center',
                     textStyle: {
                         fontSize: '20',
                         fontWeight: 'bold'
                     }
                 }
             }
         },
         data: [{
                 value: 5280,
                 name: '产品销售'
             },
             {
                 value: 3850,
                 name: '服务收入'
             },
             {
                 value: 2180,
                 name: '技术咨询'
             },
             {
                 value: 1050,
                 name: '项目合作'
             },
             {
                 value: 220,
                 name: '其他业务'
             }
         ]
     }]
  });

  // 成本结构分布
  var pieChart2 = echarts.init(document.getElementById('pieChart2'));
  pieChart2.setOption({
     color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6", "#ffd700", "#9370db"],
     legend: {
         y: '260',
         x: 'center',
         textStyle: {
             color: '#ffffff',
         },
         data: ['人力成本', '运营成本', '营销成本', '研发成本', '行政成本', '其他成本'],
     },
     tooltip: {
         trigger: 'item',
         formatter: "{a}<br/>{b}<br/>{c}万元 ({d}%)"
     },
     calculable: false,
     series: [{
         name: '费用组成',
         type: 'pie',
         radius: ['40%', '70%'],
         center: ['50%', '45%'],
         itemStyle: {
             normal: {
                 label: {
                     show: false
                 },
                 labelLine: {
                     show: false
                 }
             },
             emphasis: {
                 label: {
                     show: true,
                     position: 'center',
                     textStyle: {
                         fontSize: '20',
                         fontWeight: 'bold'
                     }
                 }
             }
         },
         data: [{
                 value: 3200,
                 name: '人力成本'
             },
             {
                 value: 1850,
                 name: '运营成本'
             },
             {
                 value: 1580,
                 name: '营销成本'
             },
             {
                 value: 1250,
                 name: '研发成本'
             },
             {
                 value: 580,
                 name: '行政成本'
             },
             {
                 value: 278,
                 name: '其他成本'
             }
         ]
     }]
  });
}
