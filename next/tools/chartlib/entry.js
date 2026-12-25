// 그래프 프로그램(Apache ECharts)에서 쓰는 조각만 모아 따로 한 파일로. 실적 탭을 열 때만 불러와요. echarts 6.1.0 (npm i --no-save echarts@6.1.0 뒤에)  npx vite build -c tools/chartlib/vite.config.js
import {init, use} from 'echarts/core';
import {BarChart, LineChart} from 'echarts/charts';
import {AxisPointerComponent, GridComponent} from 'echarts/components';
import {SVGRenderer} from 'echarts/renderers';
use([BarChart, LineChart, GridComponent, AxisPointerComponent, SVGRenderer]);
window.NomonChart = {init};
