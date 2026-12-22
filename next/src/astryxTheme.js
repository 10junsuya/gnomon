// Astryx 부품에 노몬(Cobalt + 검은 판) 모양을 입힌 테마. 부품을 쓰는 화면에서만 불러온다.
import {defineTheme} from '@astryxdesign/core/theme';
import {neutralTheme} from '@astryxdesign/theme-neutral';
export const nomonTheme = defineTheme({
  name: 'nomon',
  extends: neutralTheme,
  typography: {
    body: {family: 'IBM Plex Sans KR', fallbacks: 'system-ui, sans-serif'},
    heading: {family: 'Familjen Grotesk', fallbacks: "'IBM Plex Sans KR', system-ui, sans-serif"},
  },
  radius: {base: 6, multiplier: 1},
  tokens: {
    '--color-accent': ['#2261d8', '#2261d8'],
    '--color-on-accent': ['#f8fafd', '#f8fafd'],
    '--color-text-accent': ['#1c4fb8', '#1c4fb8'],
    '--color-background-body': ['#f8fafd', '#f8fafd'],
    '--color-background-surface': ['#f8fafd', '#f8fafd'],
    '--color-background-popover': ['#fdfeff', '#fdfeff'],
    '--color-background-card': ['#fdfeff', '#fdfeff'],
    '--color-background-muted': ['#f0f3f8', '#f0f3f8'],
    '--color-text-primary': ['#171c2b', '#171c2b'],
    '--color-text-secondary': ['#414a5c', '#414a5c'],
    '--color-border': ['#dfe3ea', '#dfe3ea'],
    '--color-border-control': ['#677084', '#677084'],
    '--color-info': ['#2261d8', '#2261d8'],
    '--color-info-muted': ['#e6eefc', '#e6eefc'],
    '--color-on-info-muted': ['#171c2b', '#171c2b'],
    '--color-border-info': ['#b9cdf5', '#b9cdf5'],
    '--color-icon-info': ['#2261d8', '#2261d8'],
    '--color-text-info': ['#1c4fb8', '#1c4fb8'],
    '--color-overlay': ['rgba(23, 28, 43, 0.55)', 'rgba(23, 28, 43, 0.55)'],
  },
});
export const colorModes = ['light'];
