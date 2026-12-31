import {defineConfig} from 'vite';
export default defineConfig({publicDir: false, build: {outDir: 'public/lib', emptyOutDir: false, rolldownOptions: {input: 'tools/chartlib/entry.js', output: {format: 'iife', entryFileNames: 'chart.js'}}}});
