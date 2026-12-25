// 데스크 차트용 조각 (Apache ECharts 6.1.0). npx vite build -c tools/chartlib/desk.config.js
import {init, use} from 'echarts/core';
import {BarChart, LineChart} from 'echarts/charts';
import {AxisPointerComponent, DataZoomInsideComponent, DataZoomSliderComponent, GridComponent} from 'echarts/components';
import {LabelLayout} from 'echarts/features';
import {SVGRenderer} from 'echarts/renderers';
use([BarChart, LineChart, GridComponent, AxisPointerComponent, DataZoomInsideComponent, DataZoomSliderComponent, LabelLayout, SVGRenderer]);
window.NomonDesk = {init};
