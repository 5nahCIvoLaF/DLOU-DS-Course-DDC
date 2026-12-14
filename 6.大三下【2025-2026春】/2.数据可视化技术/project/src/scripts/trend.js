var symptomName = last_year_month();

$(function(){
  init();
})

function init(){
  var myColor = ['#1089E7', '#F57474', '#56D0E3', '#F8B448', '#8B78F6'];

  // 主要业务类型
  var histogramChart1 = echarts.init(document.getElementById('histogramChart1'));
  histogramChart1.setOption({
     color: ['#5bc0de'],
     grid: {
         left: '5%',
         right: '5%',
         bottom: '5%',
         containLabel: true
     },
     tooltip: {
        trigger: 'item',
        formatter: "{a}<br/>{b}<br/>{c}万元"
    },
     calculable: true,
     xAxis: [{
         type: 'category',
         data: ['产品销售', '服务收入', '技术咨询', '项目合作', '技术服务', '其他业务'],
         axisLine: {
              lineStyle: {
                  color: '#5bc0de'
              },
          },
          axisLabel: {
            interval: 0,
            rotate: 40,
              textStyle: {
                  color: '#fff'
              }
          }
     }],
     yAxis: [{
         type: 'value',
         axisLine: {
             lineStyle: {
                 color: '#5bc0de'
             },
         },
         splitLine: {
             "show": false
         },
         axisLabel: {
             textStyle: {
                 color: '#fff'
             },
             formatter: function(value) {
                 return value + "万";
             },
         },
     }],
     series: [{
         name: '业务类型',
         type: 'bar',
         barWidth: 20,
         data: [5280, 3850, 2180, 1050, 850, 220],
     }],
  });

  // 主要费用支出
  var histogramChart2 = echarts.init(document.getElementById('histogramChart2'));
  histogramChart2.setOption({
     color: ['#FD6C88'],
     grid: {
         left: '5%',
         right: '5%',
         bottom: '10%',
         containLabel: true
     },
     tooltip: {
        trigger: 'item',
        formatter: "{a}<br/>{b}<br/>{c}万元"
    },
     calculable: true,
     yAxis: [{
         type: 'category',
         data: ['人力成本', '运营成本', '营销成本', '研发成本', '行政成本'],
         axisLine: {
              lineStyle: {
                  color: '#FD6C88'
              },
          },
          axisLabel: {
              textStyle: {
                  color: '#fff'
              }
          }
     }],
     xAxis: [{
         type: 'value',
         axisLine: {
             lineStyle: {
                 color: '#FD6C88'
             },
         },
         splitLine: {
             "show": false
         },
         axisLabel: {
             textStyle: {
                 color: '#fff'
             },
             formatter: function(value) {
                 return value + "万";
             },
         },
     }],
     series: [{
         name: '费用支出',
         type: 'bar',
         barWidth: 20,
         data: [3200, 1850, 1580, 1250, 580],
     }],
  });

  // 业务趋势
  var lineChart1 = echarts.init(document.getElementById('lineChart1'));
  lineChart1.setOption({
    title: {
       text: '业务趋势',
       textStyle: {
          fontSize: 16,
          color: '#ff7f50'
       },
    },
    color: ["#ff7f50"],
    grid: {
        left: '15%',
        right: '5%',
        bottom: '15%',
    },
    tooltip: {
         trigger: 'item',
         formatter: "{a}<br/>{b}<br/>{c}万元"
     },
    calculable: true,
        yAxis: [{
            type: 'value',
            axisLine: {
                lineStyle: {
                    color: '#ff7f50'
                },
            },
            splitLine: {
                "show": false
            },
            axisLabel: {
                textStyle: {
                    color: '#fff'
                },
                formatter: function(value) {
                    return value + "万";
                },
            },
        }],
        xAxis: [{
            type: 'category',
            data: symptomName,
            boundaryGap: false,
            axisLine: {
                lineStyle: {
                    color: '#ff7f50'
                },
            },
            splitLine: {
                "show": false
            },
            axisLabel: {
                textStyle: {
                    color: '#fff'
                },
                formatter: function(value) {
                    return value + "";
                },
            },
        }],
    series: [{
            name: '业务金额',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    areaStyle: {
                        type: 'default'
                    }
                }
            },
            data: [920, 1050, 1280, 1350, 1520, 1680, 1820, 1980, 2150, 2280, 2450, 2580]
        },
    ]
  });

  // 部门贡献排行
  var histogramChart3 = echarts.init(document.getElementById('histogramChart3'));
  histogramChart3.setOption({
    grid: {
        top: '12%',
        left: '30%'
    },
     xAxis: {
         show: false
     },
     yAxis: [{
         show: true,
         data: ['研发部', '销售部', '市场部', '人力资源部', '财务部', '运营部'],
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
         data: [4250, 3680, 2580, 1120, 580, 370],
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
         data: [4250, 3680, 2580, 1120, 580, 370],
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
         data: [100, 100, 100, 100, 100, 100],
         barWidth: 15,
         itemStyle: {
             normal: {
                 color: 'none',
                 borderColor: '#00c1de',
                 borderWidth: 1,
                 barBorderRadius: 15,
             }
         }
     }, ]
  });

  // 利润趋势
  var lineChart2 = echarts.init(document.getElementById('lineChart2'));
  lineChart2.setOption({
    title: {
       text: '利润趋势',
       textStyle: {
          fontSize: 16,
          color: '#32cd32'
      },
      x: "center"
    },
    color: ["#32cd32"],
    grid: {
        left: '15%',
        right: '5%',
        bottom: '25%',
    },
    tooltip: {
         trigger: 'item',
         formatter: "{a}<br/>{b}<br/>{c}万元"
     },
    calculable: true,
        yAxis: [{
            type: 'value',
            axisLine: {
                lineStyle: {
                    color: '#32cd32'
                },
            },
            splitLine: {
                "show": false
            },
            axisLabel: {
                textStyle: {
                    color: '#fff'
                },
                formatter: function(value) {
                    return value + "万";
                },
            },
        }],
        xAxis: [{
            type: 'category',
            data: symptomName,
            boundaryGap: false,
            axisLine: {
                lineStyle: {
                    color: '#32cd32'
                },
            },
            splitLine: {
                "show": false
            },
            axisLabel: {
                textStyle: {
                    color: '#fff'
                },
                formatter: function(value) {
                    return value + "";
                },
            },
        }],
    series: [{
            name: '利润金额',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    areaStyle: {
                        type: 'default'
                    }
                }
            },
            data: [280, 310, 340, 380, 420, 480, 550, 620, 680, 750, 820, 880]
        },
    ]
  });

  // 业务板块分布
  var pieChart1 = echarts.init(document.getElementById('pieChart1'));
  pieChart1.setOption({
    color: ["#32cd32", "#ff7f50", "#87cefa", "#FD6C88", "#4b5cc4", "#faff72"],
    tooltip: {
      trigger: 'item',
      formatter: "{a}<br/>{b}<br/>{c}万元"
    },
    calculable: true,
    series: [{
         name: '业务金额',
         type: 'pie',
         radius: [30, 110],
         center: ['50%', '50%'],
         roseType: 'area',
         x: '50%',
         sort: 'ascending',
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
                 value: 850,
                 name: '技术服务'
             },
             {
                 value: 220,
                 name: '其他业务'
             },
         ]
     }]
  });

  // 成本类型分布
  var pieChart2 = echarts.init(document.getElementById('pieChart2'));
  pieChart2.setOption({
       color: ['#87cefa', '#FD6C88', '#ff7f50', '#32cd32', '#ffd700', '#9370db'],
       tooltip: {
           trigger: 'item',
           formatter: "{a}<br/>{b}<br/>{c}万元 ({d}%)"
       },
       series: [{
           type: 'pie',
           center: ['50%', '50%'],
           radius: [55, 95],
           x: '0%',
           data: [{
                   name: '人力成本',
                   value: 3200
               },
               {
                   name: '运营成本',
                   value: 1850
               },
               {
                   name: '营销成本',
                   value: 1580
               },
               {
                   name: '研发成本',
                   value: 1250
               },
               {
                   name: '行政成本',
                   value: 580
               },
               {
                   name: '其他成本',
                   value: 278
               },
           ]
       }, ],
  })
}

function last_year_month() {
    var now = new Date();
    var year = now.getFullYear();
    var months = [];
    for (var i = 1; i <= 12; i++) {
        months.push(year + '-' + (i < 10 ? '0' + i : i));
    }
    return months;
}
