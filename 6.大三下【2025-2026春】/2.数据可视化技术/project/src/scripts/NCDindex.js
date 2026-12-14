var symptomName = last_month_day();

$(function(){
  init();
})

function init(){
  // 各区域销售分布
  var pieChart = echarts.init(document.getElementById('pieChart'));
  pieChart.setOption({
    color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6", "#FD6C88"],
    legend: {
        y: '260',
        x: 'center',
        textStyle: {
            color: '#ffffff',
        },
         data: ['华东地区', '华南地区', '华北地区', '西南地区', '西北地区'],
    },
    tooltip: {
        trigger: 'item',
        formatter: "{a}<br/>{b}<br/>{c}万元 ({d}%)"
    },
    calculable: false,
    series: [{
            name: '销售金额',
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
                    value: 4580,
                    name: '华东地区'
                },
                {
                    value: 3250,
                    name: '华南地区'
                },
                {
                    value: 2890,
                    name: '华北地区'
                },
                {
                    value: 1560,
                    name: '西南地区'
                },
                {
                    value: 1200,
                    name: '西北地区'
                }
            ]
        }
    ]
  });

  // 各区域销售趋势对比
  var lineChart = echarts.init(document.getElementById('lineChart'));
  lineChart.setOption({
    color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6", ],
    legend: {
        y: '260',
        x: 'center',
        textStyle: {
            color: '#ffffff',
        },
         data: ['华东地区', '华南地区', '华北地区', '西南地区'],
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
        }
    ],
    xAxis: [{
            type: 'category',
            data: ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'],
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
        }
    ],
    grid: {
        left: '5%',
        right: '5%',
        bottom: '20%',
        containLabel: true
    },
    series: [{
            name: '华东地区',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    lineStyle: {
                        shadowColor: 'rgba(0,0,0,0.4)'
                    }
                }
            },
            data: [320, 350, 380, 420, 450, 480, 510, 540, 580, 620, 680, 720]
        },
        {
            name: '华南地区',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    lineStyle: {
                        shadowColor: 'rgba(0,0,0,0.4)'
                    }
                }
            },
            data: [280, 310, 340, 380, 420, 460, 500, 550, 600, 650, 720, 780]
        },
        {
            name: '华北地区',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    lineStyle: {
                        shadowColor: 'rgba(0,0,0,0.4)'
                    }
                }
            },
            data: [180, 200, 220, 250, 280, 310, 350, 390, 430, 480, 530, 580]
        },
        {
            name: '西南地区',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    lineStyle: {
                        shadowColor: 'rgba(0,0,0,0.4)'
                    }
                }
            },
            data: [85, 95, 110, 125, 140, 160, 180, 200, 220, 250, 280, 320]
        }
    ]
  });

  // 各部门核心指标分析
  var histogramChart = echarts.init(document.getElementById('histogramChart'));
  histogramChart.setOption({
    color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6", ],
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
        data: ['营收(万元)', '利润(万元)', '成本(万元)', '人均产值(万元)'],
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
            data: [4250, 1380, 2850, 52]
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
            data: [3680, 1120, 2280, 68]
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
            data: [2580, 820, 1580, 48]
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
            data: [2070, 522, 2028, 42]
        }
    ]
  });

  // 各部门月度增长率对比
  var lineChart2 = echarts.init(document.getElementById('lineChart2'));
  lineChart2.setOption({
    color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6", ],
    legend: {
        y: '260',
        x: 'center',
        textStyle: {
            color: '#ffffff',
        },
         data: ['研发部', '销售部', '市场部', '运营部'],
    },
    calculable: false,
    tooltip: {
        trigger: 'item',
        formatter: "{a}<br/>{b}<br/>{c}%"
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
                    return value + "%";
                },
            },
            splitLine: {
                lineStyle: {
                    width: 0,
                    type: 'solid'
                }
            }
        }
    ],
    xAxis: [{
            type: 'category',
            data: ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'],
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
        }
    ],
    grid: {
        left: '5%',
        right: '5%',
        bottom: '20%',
        containLabel: true
    },
    series: [{
            name: '研发部',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    lineStyle: {
                        shadowColor: 'rgba(0,0,0,0.4)'
                    }
                }
            },
            data: [15, 12, 18, 22, 20, 25, 28, 26, 30, 32, 35, 38]
        },
        {
            name: '销售部',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    lineStyle: {
                        shadowColor: 'rgba(0,0,0,0.4)'
                    }
                }
            },
            data: [20, 18, 25, 28, 30, 32, 35, 38, 40, 42, 45, 48]
        },
        {
            name: '市场部',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    lineStyle: {
                        shadowColor: 'rgba(0,0,0,0.4)'
                    }
                }
            },
            data: [12, 15, 18, 20, 22, 25, 28, 30, 32, 35, 38, 40]
        },
        {
            name: '运营部',
            type: 'line',
            smooth: true,
            itemStyle: {
                normal: {
                    lineStyle: {
                        shadowColor: 'rgba(0,0,0,0.4)'
                    }
                }
            },
            data: [8, 10, 12, 15, 18, 20, 22, 25, 28, 30, 32, 35]
        }
    ]
  });

  // 各部门季度目标达成率
  var histogramChart2 = echarts.init(document.getElementById('histogramChart2'));
  histogramChart2.setOption({
    color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6", ],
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
            },
            formatter: function(value) {
                return value + "%";
            },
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
        data: ['研发部', '销售部', '市场部', '运营部', '财务部', '人力资源部'],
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
            data: [78, 82, 75, 72, 85, 80]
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
            data: [82, 85, 80, 78, 88, 82]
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
            data: [85, 88, 82, 80, 90, 85]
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
            data: [88, 85, 85, 85, 92, 88]
        }
    ]
  });

  // 业务类型占比分析
  var pieChart2 = echarts.init(document.getElementById('pieChart2'));
  pieChart2.setOption({
    color: ["#87cefa", "#ff7f50", "#32cd32", "#da70d6", "#ffd700", "#9370db"],
    legend: {
        y: '260',
        x: 'center',
        textStyle: {
            color: '#ffffff',
        },
         data: ['产品销售', '服务收入', '技术咨询', '项目合作', '技术服务', '其他业务'],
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
                    value: 850,
                    name: '技术服务'
                },
                {
                    value: 370,
                    name: '其他业务'
                }
            ]
        }
    ]
  });

  // 成本结构分析
  var pieChart3 = echarts.init(document.getElementById('pieChart3'));
  pieChart3.setOption({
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
            name: '成本类型',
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
        }
    ]
  });
}

function last_month_day() {
    var now = new Date();
    var year = now.getFullYear();
    var months = [];
    for (var i = 1; i <= 12; i++) {
        months.push(year + '年' + (i < 10 ? '0' + i : i) + '月');
    }
    return months;
}
