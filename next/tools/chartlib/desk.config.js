import {defineConfig} from 'vite';
export default defineConfig({publicDir: false, build: {outDir: 'public/lib', emptyOutDir: false, rolldownOptions: {input: 'tools/chartlib/desk.js', output: {format: 'iife', entryFileNames: 'chart-desk.js'}}}});
