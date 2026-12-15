'use strict';
/* One mesh, one texture, shared vertices. No cropped or detached hand layers. */
(() => {
  const wrap = document.querySelector('.avatar-wrap');
  if (!wrap) return;
  const image = wrap.querySelector('.avatar-portrait');
  const canvas = wrap.querySelector('.avatar-motion');
  const button = document.querySelector('.wave-button');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  let gl, program, wave, count, ready = false, frame = 0, generation = 0;
  function stop() {
    generation++;
    cancelAnimationFrame(frame);
    wrap.classList.remove('wave-active');
  }
  function shader(type, source) {
    const result = gl.createShader(type);
    gl.shaderSource(result, source);
    gl.compileShader(result);
    if (!gl.getShaderParameter(result, gl.COMPILE_STATUS)) {
      gl.deleteShader(result);
      throw new Error('Avatar shader unavailable');
    }
    return result;
  }
  function initialize() {
    if (ready || motion.matches || !image.complete || !image.naturalWidth) return ready;
    try {
      gl = canvas.getContext('webgl', {alpha:true, premultipliedAlpha:false, antialias:true});
      if (!gl) return false;
      const vertex = shader(gl.VERTEX_SHADER, `
        attribute vec2 aUV;
        uniform float uWave;
        varying vec2 vUV;
        void main(){
          vUV=aUV;
          // The hand region is isolated spatially, not cut from the image.
          // Both sides taper smoothly and the displacement vanishes at the wrist.
          float xMask=smoothstep(0.045,0.14,aUV.x)*(1.0-smoothstep(0.25,0.343,aUV.x));
          float wrist=1.0-smoothstep(0.27,0.57,aUV.y);
          float dx=0.028*uWave*xMask*wrist;
          gl_Position=vec4((aUV.x+dx)*2.0-1.0,1.0-aUV.y*2.0,0.0,1.0);
        }`);
      const fragment = shader(gl.FRAGMENT_SHADER, `
        precision mediump float;
        varying vec2 vUV;
        uniform sampler2D uTexture;
        void main(){ gl_FragColor=texture2D(uTexture,vUV); }`);
      program=gl.createProgram();
      gl.attachShader(program,vertex); gl.attachShader(program,fragment);
      gl.linkProgram(program);
      if(!gl.getProgramParameter(program,gl.LINK_STATUS)) throw new Error('Avatar renderer unavailable');
      gl.deleteShader(vertex); gl.deleteShader(fragment);
      gl.useProgram(program);
      const steps=64, verts=[], indices=[];
      for(let y=0;y<=steps;y++) for(let x=0;x<=steps;x++) verts.push(x/steps,y/steps);
      for(let y=0;y<steps;y++) for(let x=0;x<steps;x++){
        const a=y*(steps+1)+x,b=a+1,c=a+steps+1,d=c+1;
        indices.push(a,c,b,b,c,d);
      }
      const vertexBuffer=gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER,vertexBuffer);
      gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(verts),gl.STATIC_DRAW);
      const uv=gl.getAttribLocation(program,'aUV');
      gl.enableVertexAttribArray(uv); gl.vertexAttribPointer(uv,2,gl.FLOAT,false,0,0);
      const indexBuffer=gl.createBuffer();
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,indexBuffer);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(indices),gl.STATIC_DRAW);
      count=indices.length;
      const texture=gl.createTexture();
      gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);
      gl.uniform1i(gl.getUniformLocation(program,'uTexture'),0);
      wave=gl.getUniformLocation(program,'uWave');
      gl.viewport(0,0,canvas.width,canvas.height);
      gl.clearColor(0,0,0,0);
      if(gl.getError()!==gl.NO_ERROR) return false;
      ready=true;button.hidden=false;
      return true;
    } catch (_) { stop(); return false; }
  }
  function play(){
    if(motion.matches || !initialize()) return;
    stop();
    const token=generation, start=performance.now(), duration=1750;
    const draw=now=>{
      if(token!==generation || motion.matches || !ready){stop();return;}
      const t=Math.min(1,(now-start)/duration);
      const amount=Math.sin(Math.PI*t)*Math.sin(5*Math.PI*t);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform1f(wave,amount);
      gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_SHORT,0);
      if(gl.isContextLost()){ready=false;button.hidden=true;stop();return;}
      wrap.classList.add('wave-active');
      if(t<1) frame=requestAnimationFrame(draw); else stop();
    };
    frame=requestAnimationFrame(draw);
  }
  canvas.addEventListener('webglcontextlost',event=>{event.preventDefault();ready=false;button.hidden=true;stop();});
  canvas.addEventListener('webglcontextrestored',()=>{if(initialize()) button.hidden=motion.matches;});
  button.addEventListener('click',play);
  motion.addEventListener('change',()=>{stop();button.hidden=motion.matches||!initialize();});
  function welcome(){if(initialize())setTimeout(play,500);}
  if(image.complete) welcome(); else image.addEventListener('load',welcome,{once:true});
})();
