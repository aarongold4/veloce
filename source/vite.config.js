import {defineConfig} from 'vite';import path from 'path';import fs from 'fs';
// The site is served straight from the repository root: index.html and js/ are build output, a/ holds the assets.
const top=path.resolve(import.meta.dirname,'..');
export default defineConfig(({command})=>{if(command==='build')fs.rmSync(path.join(top,'js'),{recursive:true,force:true});const V=Date.now().toString(36);if(command==='build')fs.writeFileSync(path.join(top,'v.txt'),V);return {base:'./',define:{__V__:JSON.stringify(V)},cacheDir:process.env.VC||undefined,publicDir:command==='serve'?top:false,build:{outDir:top,emptyOutDir:false,assetsDir:'js',target:'es2022',chunkSizeWarningLimit:3000}}});
