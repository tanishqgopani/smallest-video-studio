/* Halftone / dot-matrix pass over a canvas (WebGL). Seek-safe: pure function of the source canvas and amt.
   const ht = Halftone.create(srcCanvas, dstCanvas, { cell: 6 });   // dst is 1920x1080, src any size (e.g. the 960x540 GradientBG canvas)
   ht.draw(1)   // 1 = full dot matrix, 0 = the plain source
   Dots are dark-ish perforations over the gradient: radius grows with luminance, colour is the cell's colour. */
(function (g) {
  const VS = "attribute vec2 a;varying vec2 uv;void main(){uv=a*0.5+0.5;gl_Position=vec4(a,0.,1.);}";
  const FS = `precision highp float;varying vec2 uv;uniform sampler2D tex;uniform vec2 R;uniform float CELL;uniform float AMT;
    void main(){
      vec2 px=uv*R; vec2 cell=floor(px/CELL); vec2 f=fract(px/CELL)-0.5; vec2 cuv=(cell+0.5)*CELL/R;
      vec3 c=texture2D(tex,cuv).rgb; vec3 s=texture2D(tex,uv).rgb;
      float l=dot(c,vec3(.299,.587,.114)); float r=mix(.20,.54,pow(clamp(l*1.25,0.,1.),.7));
      float d=smoothstep(r,r-.16,length(f));
      vec3 h=c*mix(.42,1.16,d);
      gl_FragColor=vec4(mix(s,h,AMT),1.); }`;
  function create(src, dst, o) {
    o = o || {}; const gl = dst.getContext("webgl", { preserveDrawingBuffer: true, antialias: false });
    const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
    const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p); gl.useProgram(p);
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const a = gl.getAttribLocation(p, "a"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    const tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    const U = (n) => gl.getUniformLocation(p, n);
    return { draw(amt) {
      gl.viewport(0, 0, dst.width, dst.height);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, src);
      gl.uniform2f(U("R"), dst.width, dst.height); gl.uniform1f(U("CELL"), o.cell || 6); gl.uniform1f(U("AMT"), amt === undefined ? 1 : amt);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); } };
  }
  g.Halftone = { create };
})(window);
