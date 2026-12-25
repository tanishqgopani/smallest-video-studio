      /* ---------- 3D planet (user ref 3): thick glossy ball pieces split along cube edges, a ring orbiting through ---------- */
      const GLS = 1200, GLU = 320;                 // GL canvas px, px per world unit (ball radius = 1)
      let PL = null;
      function initPlanet() {
        const T = window.THREE;
        const renderer = new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
        renderer.setPixelRatio(1); renderer.setSize(GLS, GLS, false); renderer.setClearColor(0x000000, 0);
        renderer.outputColorSpace = T.SRGBColorSpace; renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
        const scene = new T.Scene();
        const pm = new T.PMREMGenerator(renderer);
        scene.environment = pm.fromScene(new window.RoomEnvironment(), 0.04).texture;
        const half = (GLS / 2) / GLU, dist = 7, fov = 2 * Math.atan(half / dist) * 180 / Math.PI;
        const cam = new T.PerspectiveCamera(fov, 1, 0.1, 50); cam.position.set(0, 0, dist); cam.lookAt(0, 0, 0);
        const key = new T.DirectionalLight(0xffffff, 2.2); key.position.set(-3, 4, 5); scene.add(key);
        const fill = new T.DirectionalLight(0xdbe8ff, 0.9); fill.position.set(4, -1, 3); scene.add(fill);
        const rim = new T.DirectionalLight(0xffffff, 1.2); rim.position.set(2, 3, -4); scene.add(rim);
        scene.add(new T.AmbientLight(0xffffff, 0.35));
        const mat = new T.MeshPhysicalMaterial({ color: 0x2b6cf0, roughness: 0.3, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.12, envMapIntensity: 0.9 });
        const ball = new T.Group(); scene.add(ball);
        const SG = 0.88, NE = 5, RB = 0.8, BEV = 0.1, TH = 0.22, NR = 22, NM = 140;
        for (let k = 0; k < 3; k++) for (const s of [-1, 1]) {
          const a = (k + 1) % 3, b = (k + 2) % 3, pos = [], rows = [];
          for (let i = 0; i <= NR; i++) rows.push([i / NR, 1]);
          for (let j = 1; j <= NR; j++) rows.push([1 - j / NR, 0]);
          for (const [rho, top] of rows) {
            let L, r;
            if (rho <= RB) { L = rho; r = top ? 1 : 1 - TH; }
            else { const th = (rho - RB) / (1 - RB) * Math.PI / 2; L = RB + (1 - RB) * Math.sin(th); r = top ? 1 - BEV * (1 - Math.cos(th)) : 1 - TH + BEV * (1 - Math.cos(th)); }
            for (let m = 0; m < NM; m++) {
              const ph = (m / NM) * 2 * Math.PI, c = Math.cos(ph), sn = Math.sin(ph), nn = Math.pow(Math.pow(Math.abs(c), NE) + Math.pow(Math.abs(sn), NE), 1 / NE);
              const p = [0, 0, 0]; p[k] = s; p[a] = SG * L * c / nn; p[b] = SG * L * sn / nn;
              const len = Math.hypot(p[0], p[1], p[2]); pos.push(p[0] / len * r, p[1] / len * r, p[2] / len * r);
            }
          }
          const idx = [];
          for (let q = 0; q < rows.length - 1; q++) for (let m = 0; m < NM; m++) {
            const A = q * NM + m, B = q * NM + (m + 1) % NM, C = (q + 1) * NM + m, D = (q + 1) * NM + (m + 1) % NM;
            idx.push(A, C, B, B, C, D);
          }
          const geo = new T.BufferGeometry(); geo.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals();
          // make the top surface face outward
          const n = geo.attributes.normal, pi = Math.round(NR * 0.4) * NM;
          if (n.getX(pi) * pos[pi * 3] + n.getY(pi) * pos[pi * 3 + 1] + n.getZ(pi) * pos[pi * 3 + 2] < 0) { for (let i = 0; i < idx.length; i += 3) { const tmp = idx[i + 1]; idx[i + 1] = idx[i + 2]; idx[i + 2] = tmp; } geo.setIndex(idx); geo.computeVertexNormals(); }
          ball.add(new T.Mesh(geo, mat));
        }
        const ringG = new T.Group(); scene.add(ringG);
        const ring = new T.Mesh(new T.TorusGeometry(1.62, 0.062, 40, 260), mat); ringG.add(ring);
        PL = { T, renderer, scene, cam, ball, ringG, ring };
      }
      function drawOrb(t, g) {
        const al = K(t, [[0.5, 0], [0.74, 1, "io"], [1.0, 1], [1.15, 0.45, "io"], [1.3, 0.25, "io"], [1.45, 0.3], [1.6, 0.85], [1.75, 1], [3.085, 1], [3.09, 0]]);
        if (al <= 0 || !PL) return;
        const cx = K(t, [[0.4, 1020], [1.0, 1010], [1.5, 990, "io"], [1.7, 965, "out"], [3.1, 961]]);
        const cy = K(t, [[0.35, 1240], [0.8, 1010, "out2"], [1.0, 940], [1.15, 900, "io"], [1.2, 880], [1.5, 760], [1.7, 640, "out2"], [1.9, 600, "out2"], [2.2, 590, "out2"], [3.05, 585]]);
        const R0 = K(t, [[0.4, 330], [1.0, 325], [1.5, 280, "io"], [1.7, 245, "out"], [2.0, 225, "out"], [3.05, 220]]);
        const blur = K(t, [[0.4, 2.6], [0.6, 1.2], [1.0, 1.2], [1.08, 6, "in2"], [1.15, 11], [1.3, 14], [1.5, 16], [1.65, 14], [1.8, 9, "out2"], [1.92, 5], [2.05, 2.5, "out2"], [2.15, 0.6], [3.05, 0.6]]);
        const e = ENVs(g), R = R0 * (1 + 0.04 * e);
        // ball turns; the ring keeps its tilt and slowly precesses (ref: ring low-left to high-right, in front of the lower half)
        PL.ball.rotation.set(0.42 + 0.06 * Math.sin(t * 0.9), -0.75 + t * 0.45, 0.18, "XYZ");
        PL.ringG.rotation.set(0, 0, 0.36 + 0.03 * Math.sin(t * 0.8));
        PL.ring.rotation.set(1.28, 0.1 * Math.sin(t * 0.7), 0);
        PL.renderer.render(PL.scene, PL.cam);
        const D = GLS * R / GLU;
        ob.clearRect(0, 0, W, H);
        ob.drawImage(PL.renderer.domElement, cx - D / 2, cy - D / 2, D, D);
        const dfk = K(t, [[1.42, 0], [1.6, 1]]);
        if (dfk < 1) {   // sinks into the light band's pale core while rising
          ob.save(); ob.globalCompositeOperation = "destination-in";
          const fg = ob.createLinearGradient(0, BANDYC - 330, 0, BANDYC - 170);
          fg.addColorStop(0, "rgba(0,0,0,1)"); fg.addColorStop(1, `rgba(0,0,0,${dfk})`);
          ob.fillStyle = fg; ob.fillRect(0, 0, W, H); ob.restore();
        }
        X.save(); X.globalAlpha = al; X.filter = blur > 0.3 ? `blur(${blur.toFixed(2)}px)` : "none"; X.drawImage(OB, 0, 0); X.restore();
      }
