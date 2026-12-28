import {defineConfig} from 'vite';import path from 'path';import fs from 'fs';
// The site is served straight from the repository root: index.html and js/ are build output, a/ holds the assets.
const top=path.resolve(import.meta.dirname,'..');
export default defineConfig(({command})=>{const OUT=process.env.OUT;if(command==='build'&&!OUT)fs.rmSync(path.join(top,'js'),{recursive:true,force:true});const V=Date.now().toString(36);if(command==='build'){if(OUT)fs.mkdirSync(OUT,{recursive:true});fs.writeFileSync(path.join(OUT||top,'v.txt'),V)};return {base:'./',define:{__V__:JSON.stringify(V),__BIN__:!!process.env.BIN},cacheDir:process.env.VC||undefined,publicDir:command==='serve'?top:false,build:{outDir:OUT||top,emptyOutDir:false,assetsDir:'js',target:'es2022',chunkSizeWarningLimit:3000}}});
