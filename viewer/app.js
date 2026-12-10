import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const $ = (id) => document.getElementById(id);
const canvas = $("scene"),
  container = $("viewport");
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  preserveDrawingBuffer: true,
});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.background = new THREE.Color("#242b31");
scene.fog = new THREE.Fog("#242b31", 9, 25);
const camera = new THREE.PerspectiveCamera(35, 1, 0.005, 100);
camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxDistance = 15;
controls.minDistance = 0.35;
controls.maxPolarAngle = Math.PI / 2 - 0.02;
const pmrem = new THREE.PMREMGenerator(renderer);
const room = new RoomEnvironment();
scene.environment = pmrem.fromScene(room, 0.04).texture;
room.dispose();
pmrem.dispose();
scene.add(new THREE.HemisphereLight("#ffffff", "#9ea68f", 1.2));
const key = new THREE.DirectionalLight("#fff8e9", 1.7);
key.position.set(-2, -3, 7);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -5;
key.shadow.camera.right = 5;
key.shadow.camera.top = 5;
key.shadow.camera.bottom = -5;
key.shadow.normalBias = 0.002;
scene.add(key);
const fill = new THREE.DirectionalLight("#d9e9f2", 1.1);
fill.position.set(1, 4, 3);
scene.add(fill);
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(80, 80),
  new THREE.MeshStandardMaterial({
    color: "#343d43",
    roughness: 0.84,
    metalness: 0.02,
  }),
);
ground.position.z = -0.0003;
ground.receiveShadow = true;
scene.add(ground);
const gridGroup = new THREE.Group();
scene.add(gridGroup);
function segments(vertices, color, opacity = 1) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(vertices, 3));
  return new THREE.LineSegments(
    geo,
    new THREE.LineBasicMaterial({ color, transparent: opacity < 1, opacity }),
  );
}
const fine = [],
  major = [];
for (let i = -40; i <= 80; i++) {
  const a = i * 0.25;
  const out = i % 4 === 0 ? major : fine;
  out.push(a, -8, 0.0007, a, 8, 0.0007, -10, a, 0.0007, 20, a, 0.0007);
}
gridGroup.add(
  segments(fine, "#a7b39b", 0.34),
  segments(major, "#8f9f85", 0.48),
);

function label(text, pos, size = 0.07, color = "#b1c0ca", bg = null) {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 128;
  const ctx = c.getContext("2d");
  if (bg) {
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 512, 128);
  }
  ctx.font = "600 52px -apple-system, sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillStyle = color;
  ctx.fillText(text, 256, 64);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: tex,
      depthWrite: false,
      transparent: true,
    }),
  );
  s.position.copy(pos);
  s.scale.set(size * 4, size, 1);
  return s;
}
const axes = new THREE.Group();
scene.add(axes);
axes.add(
  segments([-0.5, -0.43, 0.004, 4.5, -0.43, 0.004], "#bf8071"),
  segments([-0.38, -1, 0.004, -0.38, 1.1, 0.004], "#8bb285"),
  segments([-0.38, -0.43, 0, -0.38, -0.43, 0.65], "#8fb9d9"),
);
for (let i = -1; i <= 18; i++) {
  const x = i * 0.25,
    len = i % 4 === 0 ? 0.045 : 0.023;
  axes.add(segments([x, -0.43 - len, 0.004, x, -0.43 + len, 0.004], "#ba8e7c"));
  if (i % 2 === 0)
    axes.add(
      label(
        `${x.toFixed(1)}`,
        new THREE.Vector3(x, -0.53, 0.02),
        0.052,
        "#d4a191",
      ),
    );
}
for (let i = -4; i <= 4; i++) {
  const y = i * 0.25;
  axes.add(segments([-0.4, y, 0.005, -0.36, y, 0.005], "#8bb285"));
  if (i % 2 === 0 && i !== 0)
    axes.add(
      label(y.toFixed(1), new THREE.Vector3(-0.5, y, 0.025), 0.044, "#a4c7a0"),
    );
}
for (let i = 1; i <= 6; i++) {
  const z = i * 0.1;
  axes.add(segments([-0.4, -0.43, z, -0.36, -0.43, z], "#8fb9d9"));
  if (i % 2 === 0)
    axes.add(
      label(z.toFixed(1), new THREE.Vector3(-0.49, -0.43, z), 0.04, "#8fb9d9"),
    );
}
axes.add(
  new THREE.ArrowHelper(
    new THREE.Vector3(1, 0, 0),
    new THREE.Vector3(4.5, -0.43, 0.004),
    0.15,
    "#bf8071",
    0.07,
    0.04,
  ),
);
axes.add(
  new THREE.ArrowHelper(
    new THREE.Vector3(0, 1, 0),
    new THREE.Vector3(-0.38, 1.1, 0.004),
    0.12,
    "#8bb285",
    0.06,
    0.035,
  ),
);
axes.add(
  new THREE.ArrowHelper(
    new THREE.Vector3(0, 0, 1),
    new THREE.Vector3(-0.38, -0.43, 0.65),
    0.1,
    "#8fb9d9",
    0.05,
    0.03,
  ),
);
axes.add(
  label("X / m", new THREE.Vector3(4.7, -0.43, 0.055), 0.045, "#ad6957"),
  label("Y / m", new THREE.Vector3(-0.38, 1.3, 0.04), 0.045, "#698d61"),
  label("Z / m", new THREE.Vector3(-0.38, -0.43, 0.84), 0.045, "#8fb9d9"),
);
const origin = label(
  "START / 0.00 m",
  new THREE.Vector3(0, 0.39, 0.035),
  0.04,
  "#adbdc8",
);
scene.add(origin);

let bundle,
  specs = [],
  rigs = new Map(),
  primary = "final",
  time = 0,
  playing = false,
  last = performance.now(),
  speed = 1,
  learn = [];
const colors = [
  "#b1a9c2",
  "#a7a4c5",
  "#9dadd0",
  "#7eb3d1",
  "#74bbc3",
  "#7bb89e",
  "#98bc83",
  "#c5ae78",
  "#c1a084",
  "#a8b580",
  "#81a06c",
  "#d5e6ef",
];
const checked = new Set(["untrained", "pilot_200000", "pilot_400000", "final"]);
const displacementLine = segments(
  [0, -0.29, 0.013, 0, -0.29, 0.013],
  "#426442",
);
scene.add(displacementLine);
const locator = label(
  "COM",
  new THREE.Vector3(0, -0.32, 0.09),
  0.045,
  "#b5cad9",
  "#29343f",
);
scene.add(locator);

function rigFrom(template, spec, index) {
  const root = template.clone(true);
  const base = root.getObjectByProperty("name", "base"),
    lid = root.getObjectByProperty("name", "lid");
  if (!base || !lid) throw Error("模型缺少 base/lid 物理节点");
  const meshes = [];
  root.traverse((o) => {
    if (o.isMesh) {
      o.material = Array.isArray(o.material)
        ? o.material.map((m) => m.clone())
        : o.material.clone();
      o.castShadow = true;
      o.receiveShadow = true;
      meshes.push(o);
    }
  });
  scene.add(root);
  const positions = spec.frames.flatMap((f) => [f[14], f[15], 0.003]);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  const trail = new THREE.Line(
    geo,
    new THREE.LineBasicMaterial({
      color: colors[index],
      transparent: true,
      opacity: 0.68,
    }),
  );
  scene.add(trail);
  return { root, base, lid, meshes, trail, spec, index };
}
function updateMaterials() {
  for (const [id, rig] of rigs) {
    const main = id === primary;
    const visible = main || ($("ghost-mode").checked && checked.has(id));
    rig.root.visible = visible;
    rig.trail.visible = visible;
    rig.root.renderOrder = main ? 0 : 2;
    for (const o of rig.meshes) {
      o.castShadow = main;
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) {
        if (!m.userData.original) m.userData.original = m.color.clone();
        m.color.copy(
          main ? m.userData.original : new THREE.Color(colors[rig.index]),
        );
        m.transparent = !main;
        m.opacity = main ? 1 : 0.17;
        m.depthWrite = main;
        m.polygonOffset = !main;
        m.polygonOffsetFactor = main ? 0 : 2;
        m.polygonOffsetUnits = main ? 0 : 2;
        if (m.name.includes("Powered-off")) {
          m.envMapIntensity = 0.04;
          m.metalness = 0.85;
          m.roughness = 0.22;
        }
        m.wireframe = $("wireframe").checked;
        m.needsUpdate = true;
      }
    }
    rig.trail.material.opacity = main ? 0.9 : 0.45;
  }
  $("policy-label").textContent =
    specs.find((s) => s.id === primary)?.label || "";
  $("mode-label").textContent = $("ghost-mode").checked
    ? "GHOST COMPARISON"
    : "SINGLE POLICY";
  renderCards();
}
function renderCards() {
  $("milestones").replaceChildren();
  specs.forEach((s, i) => {
    const btn = document.createElement("div");
    btn.className = "milestone" + (s.id === primary ? " active" : "");
    btn.style.setProperty("--stage-color", colors[i]);
    btn.setAttribute("role", "button");
    btn.tabIndex = 0;
    btn.innerHTML = `<span class="tag">${s.steps === 0 ? "INITIAL POLICY" : `${(s.steps / 1000).toFixed(0)}K STEPS`}</span><b>${s.label}</b><span class="metric">${s.displacement >= 0 ? "+" : ""}${s.displacement.toFixed(3)} m</span><input class="check" type="checkbox" aria-label="叠加${s.label}虚影" ${checked.has(s.id) ? "checked" : ""}><span class="stripe"></span>`;
    const select = () => {
      primary = s.id;
      updateMaterials();
      drawLearning();
    };
    btn.addEventListener("click", (e) => {
      if (e.target.tagName !== "INPUT") select();
    });
    btn.addEventListener("keydown", (e) => {
      if (e.key === "Enter") select();
    });
    btn.querySelector("input").addEventListener("change", (e) => {
      e.target.checked ? checked.add(s.id) : checked.delete(s.id);
      updateMaterials();
    });
    $("milestones").append(btn);
  });
  renderLeaderboard();
}
function renderLeaderboard() {
  const shown = specs
    .filter(
      (s) => s.id === primary || ($("ghost-mode").checked && checked.has(s.id)),
    )
    .sort((a, b) => b.displacement - a.displacement);
  $("leaderboard").replaceChildren(
    ...shown.map((s) => {
      const node = document.createElement("div");
      node.className = "leader";
      node.style.setProperty("--stage-color", colors[specs.indexOf(s)]);
      node.innerHTML = `<i></i><span>${s.label}</span>${s.id === primary ? "<small>实体</small>" : ""}<b>${s.displacement >= 0 ? "+" : ""}${s.displacement.toFixed(3)} m</b>`;
      return node;
    }),
  );
}
function sample(s, t) {
  const f = Math.min(t / s.dt, s.frames.length - 1),
    i = Math.floor(f);
  return {
    a: s.frames[i],
    b: s.frames[Math.min(i + 1, s.frames.length - 1)],
    u: f - i,
  };
}
const qA = new THREE.Quaternion(),
  qB = new THREE.Quaternion();
function pose(obj, a, b, u, p, q) {
  obj.position.set(
    a[p] + (b[p] - a[p]) * u,
    a[p + 1] + (b[p + 1] - a[p + 1]) * u,
    a[p + 2] + (b[p + 2] - a[p + 2]) * u,
  );
  qA.set(a[q + 1], a[q + 2], a[q + 3], a[q]);
  qB.set(b[q + 1], b[q + 2], b[q + 3], b[q]);
  obj.quaternion.slerpQuaternions(qA, qB, u);
}
let oldFocus = 0;
function updateState() {
  for (const rig of rigs.values()) {
    const { a, b, u } = sample(rig.spec, time);
    pose(rig.base, a, b, u, 0, 3);
    pose(rig.lid, a, b, u, 7, 10);
    rig.trail.geometry.setDrawRange(
      0,
      Math.max(2, Math.floor(time / rig.spec.dt) + 1),
    );
    const mainRig = rigs.get(primary);
    if (mainRig && rig.spec.id !== primary) {
      const mainSample = sample(mainRig.spec, time).a;
      rig.root.visible =
        $("ghost-mode").checked &&
        checked.has(rig.spec.id) &&
        Math.abs(a[17] - mainSample[17]) > 0.045;
    }
  }
  const s = specs.find((s) => s.id === primary);
  if (!s) return;
  const { a, b, u } = sample(s, time);
  const val = (i) => a[i] + (b[i] - a[i]) * u;
  const dx = val(17);
  $("clock").textContent = time.toFixed(2).padStart(5, "0");
  $("scrub").value = time;
  $("distance").textContent = `${dx >= 0 ? "+" : ""}${dx.toFixed(3)}`;
  $("hinge").textContent = `${val(18).toFixed(1)}°`;
  $("torque").textContent = `${val(19).toFixed(2)} Nm`;
  const start = s.frames[0][14],
    x = val(14);
  displacementLine.geometry.attributes.position.setXYZ(0, start, -0.29, 0.013);
  displacementLine.geometry.attributes.position.setXYZ(1, x, -0.29, 0.013);
  displacementLine.geometry.attributes.position.needsUpdate = true;
  locator.position.set(x, -0.3, 0.055);
  const delta = x - oldFocus;
  if ($("follow").checked) {
    camera.position.x += delta;
    controls.target.x += delta;
  }
  oldFocus = x;
  updateAnalysis(s, time, val);
}
function setView(view) {
  const x = $("follow").checked ? oldFocus : 0.18;
  let target = new THREE.Vector3(x, 0, 0.07),
    pos;
  if (view === "side") {
    pos = new THREE.Vector3(x, -1.9, 0.2);
  } else if (view === "top") {
    pos = new THREE.Vector3(x, -0.001, 2.1);
  } else if (view === "all") {
    target.set(1.25, 0, 0.07);
    pos = new THREE.Vector3(1.65, -2.2, 1.05);
    $("follow").checked = false;
  } else {
    pos = new THREE.Vector3(x + 0.65, -0.95, 0.64);
  }
  controls.target.copy(target);
  camera.position.copy(pos);
  controls.update();
  for (const id of ["persp", "side", "top", "all"])
    $(`view-${id}`).classList.toggle("active", id === view);
  $("view-status").textContent =
    `${{ side: "Side view", top: "Top view", all: "Full trajectory", persp: "Perspective" }[view]} · Z-up · 米制`;
}
function resize() {
  const w = container.clientWidth,
    h = container.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(container);
function drawLearning() {
  const c = $("learning-chart"),
    ctx = c.getContext("2d"),
    w = c.width,
    h = c.height;
  ctx.clearRect(0, 0, w, h);
  ctx.strokeStyle = "#354650";
  ctx.lineWidth = 1;
  for (let k = 0; k < 3; k++) {
    ctx.beginPath();
    ctx.moveTo(0, 20 + k * 70);
    ctx.lineTo(w, 20 + k * 70);
    ctx.stroke();
  }
  ctx.beginPath();
  learn.forEach(([x, y], i) => {
    const px = (x / 1003520) * w,
      py = h - 15 - ((y + 5) / 21) * (h - 30);
    i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
  });
  ctx.strokeStyle = "#a4c3d5";
  ctx.lineWidth = 4;
  ctx.stroke();
  const s = specs.find((s) => s.id === primary);
  if (s) {
    ctx.setLineDash([7, 5]);
    ctx.strokeStyle = "#cf8056";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo((s.steps / 1003520) * w, 0);
    ctx.lineTo((s.steps / 1003520) * w, h);
    ctx.stroke();
    ctx.setLineDash([]);
  }
}
let analysisStamp = "";
function analysisPlot(
  id,
  points,
  xrange,
  yrange,
  color,
  labels,
  steps = false,
) {
  const c = $(id),
    ctx = c.getContext("2d"),
    w = c.width,
    h = c.height,
    L = 58,
    R = w - 16,
    T = 12,
    B = h - 45;
  ctx.clearRect(0, 0, w, h);
  ctx.font = "18px monospace";
  ctx.strokeStyle = "#35434c";
  ctx.fillStyle = "#8ba1b0";
  ctx.lineWidth = 1;
  for (let k = 0; k < 3; k++) {
    const y = T + ((B - T) * k) / 2;
    ctx.beginPath();
    ctx.moveTo(L, y);
    ctx.lineTo(R, y);
    ctx.stroke();
    ctx.textAlign = "right";
    ctx.fillText(
      (yrange[1] - ((yrange[1] - yrange[0]) * k) / 2).toFixed(0),
      L - 8,
      y + 6,
    );
  }
  ctx.textAlign = "left";
  ctx.fillText(xrange[0].toFixed(1), L, B + 24);
  ctx.textAlign = "right";
  ctx.fillText(xrange[1].toFixed(1), R, B + 24);
  ctx.textAlign = "center";
  ctx.fillText(labels[0], (L + R) / 2, h - 3);
  const px = (x) => L + ((x - xrange[0]) / (xrange[1] - xrange[0])) * (R - L),
    py = (y) => B - ((y - yrange[0]) / (yrange[1] - yrange[0])) * (B - T);
  ctx.save();
  ctx.beginPath();
  ctx.rect(L, T, R - L, B - T);
  ctx.clip();
  ctx.beginPath();
  points.forEach(([x, y], i) => {
    if (!i) ctx.moveTo(px(x), py(y));
    else {
      if (steps) ctx.lineTo(px(x), py(points[i - 1][1]));
      ctx.lineTo(px(x), py(y));
    }
  });
  ctx.lineWidth = 2.4;
  ctx.strokeStyle = color;
  ctx.stroke();
  if (points.length) {
    const [x, y] = points.at(-1);
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(px(x), py(y), 4, 0, 2 * Math.PI);
    ctx.fill();
  }
  ctx.restore();
  ctx.fillStyle = "#9caebc";
  ctx.textAlign = "left";
  ctx.fillText(labels[1], L + 5, T + 17);
}
function updateAnalysis(s, t, val) {
  const stamp = `${s.id}/${Math.floor(t * 25)}`;
  if (stamp === analysisStamp) return;
  analysisStamp = stamp;
  const i = Math.min(Math.floor(t / s.dt), s.frames.length - 1),
    prior = s.frames[Math.max(0, i - 1)],
    f = s.frames[i];
  const velocity = i ? (f[17] - prior[17]) / s.dt : 0,
    omega = i ? (f[18] - prior[18]) / s.dt : 0;
  $("state-table").innerHTML = [
    ["t_sim [s]", t.toFixed(3)],
    ["v_x [m/s]", velocity.toFixed(4)],
    ["z_COM [m]", val(16).toFixed(4)],
    ["dθ/dt [deg/s]", omega.toFixed(2)],
    ["W_abs [J]", val(20).toFixed(2)],
    ["P_abs,est [W]", Math.abs((val(19) * omega * Math.PI) / 180).toFixed(2)],
  ]
    .map(([k, v]) => `<tr><td>${k}</td><td>${v}</td></tr>`)
    .join("");
  const begin = Math.max(0, i - 100),
    rows = s.frames.slice(begin, i + 1),
    start = Math.max(0, t - 4),
    end = Math.max(4, t);
  analysisPlot(
    "angle-chart",
    rows.map((f, j) => [(begin + j) * s.dt, f[18]]),
    [start, end],
    [-25, 145],
    "#a4c9df",
    ["t / s", "θ / deg"],
  );
  analysisPlot(
    "torque-chart",
    rows.map((f, j) => [(begin + j) * s.dt, f[19]]),
    [start, end],
    [-3.2, 3.2],
    "#d9b78f",
    ["t / s", "τ / Nm"],
    true,
  );
  analysisPlot(
    "phase-chart",
    rows.map((f, j) => {
      const k = begin + j;
      return [f[18], k ? (f[18] - s.frames[k - 1][18]) / s.dt : 0];
    }),
    [-25, 145],
    [-2500, 2500],
    "#adc6a3",
    ["θ / deg", "dθ/dt / deg/s"],
  );
}
const gizmo = $("gizmo"),
  gctx = gizmo.getContext("2d");
function drawGizmo() {
  gctx.clearRect(0, 0, 150, 150);
  const inv = camera.quaternion.clone().invert();
  const dirs = [
    [new THREE.Vector3(1, 0, 0), "X", "#bf8071"],
    [new THREE.Vector3(0, 1, 0), "Y", "#8bb285"],
    [new THREE.Vector3(0, 0, 1), "Z", "#8fb9d9"],
  ];
  for (const [v, t, color] of dirs) {
    v.applyQuaternion(inv);
    const x = 75 + v.x * 46,
      y = 75 - v.y * 46;
    gctx.beginPath();
    gctx.moveTo(75, 75);
    gctx.lineTo(x, y);
    gctx.strokeStyle = color;
    gctx.lineWidth = 3;
    gctx.stroke();
    gctx.beginPath();
    gctx.arc(x, y, 14, 0, Math.PI * 2);
    gctx.fillStyle = color;
    gctx.fill();
    gctx.fillStyle = "white";
    gctx.font = "bold 15px sans-serif";
    gctx.textAlign = "center";
    gctx.textBaseline = "middle";
    gctx.fillText(t, x, y);
  }
}
function setPlaying(value) {
  playing = value;
  $("play").textContent = playing ? "Ⅱ" : "▶";
}
$("play").onclick = () => setPlaying(!playing);
$("restart").onclick = () => {
  time = 0;
  updateState();
};
$("scrub").oninput = (e) => {
  time = +e.target.value;
  updateState();
};
$("speed").onchange = (e) => (speed = +e.target.value);
for (const v of ["persp", "side", "top", "all"])
  $(`view-${v}`).onclick = () => setView(v);
$("ghost-mode").onchange = updateMaterials;
$("wireframe").onchange = updateMaterials;
$("grid").onchange = (e) => (gridGroup.visible = e.target.checked);
window.addEventListener("keydown", (e) => {
  if (["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName)) return;
  if (e.code === "Space") {
    e.preventDefault();
    setPlaying(!playing);
  }
  if (e.code === "KeyR") {
    time = 0;
  }
});
$("simulate").onclick = async () => {
  const btn = $("simulate");
  btn.disabled = true;
  $("runtime-status").textContent = "正在加载策略，在本机运行 20 秒物理仿真…";
  try {
    const response = await fetch("/api/simulate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id: primary }),
    });
    if (!response.ok) throw Error(await response.text());
    const s = await response.json();
    const i = specs.findIndex((v) => v.id === s.id);
    specs[i] = s;
    rigs.get(s.id).spec = s;
    const rig = rigs.get(s.id);
    rig.trail.geometry.dispose();
    rig.trail.geometry = new THREE.BufferGeometry().setAttribute(
      "position",
      new THREE.Float32BufferAttribute(
        s.frames.flatMap((f) => [f[14], f[15], 0.003]),
        3,
      ),
    );
    time = 0;
    updateMaterials();
    setPlaying(true);
    $("runtime-status").textContent = "本机重新计算完成 · 正在回放新轨迹";
    $("health").textContent = "本地 MuJoCo 运行成功";
  } catch (e) {
    $("runtime-status").textContent =
      "请通过项目的“启动实验室.command”打开本地计算入口";
    console.error(e);
  } finally {
    btn.disabled = false;
  }
};

// Deterministic local export: 500 sampled states -> PNG frames -> FFmpeg / MP4.
// This keeps simulation time independent of browser or GPU rendering speed.
let exporting = false;
function exportPage(frame, timeValue) {
  const out = document.createElement("canvas");
  out.width = 1800;
  out.height = 1080;
  const c = out.getContext("2d");
  c.fillStyle = "#11171c";
  c.fillRect(0, 0, 1800, 1080);
  const text = (x, y, s, size = 18, color = "#bccedb") => {
    c.font = `${size}px monospace`;
    c.fillStyle = color;
    c.fillText(s, x, y);
  };
  c.strokeStyle = "#4c626f";
  c.lineWidth = 1;
  c.strokeRect(15, 15, 1770, 1050);
  text(35, 48, "[ HINGE LAB ]  GHOST COMPARISON / EXPERIMENT 002", 23);
  text(
    35,
    76,
    "WORLD Z-UP | SI UNITS | SAME RESET / SAME RK4 PHYSICS | OFFLINE POSE REPLAY",
    14,
    "#7e9fb5",
  );
  text(1470, 47, `t = ${timeValue.toFixed(2)} s`, 22);
  c.drawImage(canvas, 24, 99, 1280, 720);
  c.strokeRect(24, 99, 1280, 720);
  text(40, 126, "[a] 3D VIEW / BLACK GLASS / WORLD AXES", 15, "#d5e6ef");
  text(
    40,
    795,
    "GRID = 0.25 m | X: RED  Y: GREEN  Z: BLUE | FIXED WORLD COORDINATES",
    14,
    "#c0d0dc",
  );
  const s = specs.find((s) => s.id === primary),
    { a, b, u } = sample(s, timeValue),
    val = (i) => a[i] + (b[i] - a[i]) * u;
  text(1330, 127, "[b] STATE / ACTIVE PPO", 17);
  const ii = Math.min(Math.floor(timeValue / s.dt), s.frames.length - 1),
    prev = s.frames[Math.max(0, ii - 1)];
  const omega = ii ? (s.frames[ii][18] - prev[18]) / s.dt : 0;
  const vx = ii ? (s.frames[ii][17] - prev[17]) / s.dt : 0;
  const fields = [
    ["dx_COM / m", val(17).toFixed(4)],
    ["v_COM,x / m/s", vx.toFixed(4)],
    ["z_COM / m", val(16).toFixed(4)],
    ["hinge / deg", val(18).toFixed(2)],
    ["dtheta/dt / deg/s", omega.toFixed(2)],
    ["torque / Nm", val(19).toFixed(3)],
    ["W_abs / J", val(20).toFixed(2)],
  ];
  fields.forEach(([k, v], j) => {
    text(1330, 168 + 33 * j, k, 16, "#809fb3");
    c.textAlign = "right";
    text(1750, 168 + 33 * j, v, 18);
    c.textAlign = "left";
  });
  text(1330, 440, "[c] CHECKPOINTS / dx(t)", 17);
  specs
    .filter((s) => s.id === primary || checked.has(s.id))
    .forEach((s, j) => {
      const f = sample(s, timeValue).a;
      const i = specs.indexOf(s);
      text(
        1330,
        480 + 35 * j,
        `${s.steps === 0 ? "initial" : (s.steps / 1000).toFixed(0) + "k"} ${s.id === primary ? "[SOLID]" : "[GHOST]"}`,
        16,
        colors[i],
      );
      c.textAlign = "right";
      text(
        1750,
        480 + 35 * j,
        `${f[17] >= 0 ? "+" : ""}${f[17].toFixed(3)} m`,
        17,
        colors[i],
      );
      c.textAlign = "left";
    });
  text(1330, 690, "n_act=1   n_dof=7", 16, "#92acbe");
  text(1330, 720, "mass=1.24 kg  mu=0.65", 16, "#92acbe");
  text(1330, 750, "PPO seed=7 / one lineage", 16, "#92acbe");
  text(1330, 780, "No external root force.", 15, "#728c9e");
  const plots = [
    ["angle-chart", "[d] HINGE ANGLE / deg"],
    ["torque-chart", "[e] TORQUE / Nm"],
    ["phase-chart", "[f] PHASE PORTRAIT"],
  ];
  plots.forEach(([id, label], j) => {
    const x = 32 + j * 583;
    text(x, 850, label, 16);
    c.drawImage($(id), x, 863, 565, 170);
  });
  text(
    35,
    1050,
    "25 fps / REAL SIMULATION TIME | v, dtheta/dt: finite difference at 40 ms | original checkpoints retained",
    14,
    "#7896aa",
  );
  return out;
}
$("capture").onclick = async () => {
  if (exporting) return;
  exporting = true;
  setPlaying(false);
  const savedFollow = $("follow").checked;
  const savedSpeed = speed;
  const savedPointerEvents = document.querySelector("main").style.pointerEvents;
  document.querySelector("main").style.pointerEvents = "none";
  const btn = $("capture");
  btn.disabled = true;
  const job = String(Date.now());
  $("recording").hidden = false;
  try {
    const status = await fetch("/api/status");
    if (!status.ok) throw Error("请从本机启动入口运行");
    setView("all");
    renderer.setPixelRatio(1);
    renderer.setSize(1280, 720, false);
    camera.aspect = 1280 / 720;
    camera.updateProjectionMatrix();
    for (let i = 0; i < 500; i++) {
      time = i / 25;
      updateState();
      controls.update();
      renderer.render(scene, camera);
      const image = exportPage(i, time);
      const blob = await new Promise((resolve) =>
        image.toBlob(resolve, "image/png"),
      );
      const res = await fetch(
        `/api/render-frame/${job}/${String(i).padStart(4, "0")}`,
        {
          method: "POST",
          headers: { "Content-Type": "image/png" },
          body: blob,
        },
      );
      if (!res.ok) throw Error(await res.text());
      $("recording").textContent =
        `[EXPORT] frame ${i + 1}/500 | ${((100 * (i + 1)) / 500).toFixed(0)}%`;
      if (i % 10 === 0) await new Promise((resolve) => setTimeout(resolve, 0));
    }
    $("recording").textContent = "[ENCODE] FFmpeg / H.264…";
    const response = await fetch(`/api/render-finish/${job}`, {
      method: "POST",
    });
    if (!response.ok) throw Error(await response.text());
    const result = await response.json();
    $("runtime-status").innerHTML =
      `导出完成：<a href="${result.url}" target="_blank">打开 20 s Ghost MP4</a>`;
    $("health").textContent = "MP4 导出完成 · 1800×1080 / 25 fps";
  } catch (e) {
    $("runtime-status").textContent = `导出失败：${e.message}`;
    console.error(e);
  } finally {
    exporting = false;
    document.querySelector("main").style.pointerEvents = savedPointerEvents;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    resize();
    $("follow").checked = savedFollow;
    speed = savedSpeed;
    btn.disabled = false;
    $("recording").hidden = true;
  }
};

async function init() {
  const [data, glb, curve] = await Promise.all([
    fetch("data/progress.json").then((r) => r.json()),
    new GLTFLoader().loadAsync("assets/macbook_black.glb"),
    fetch("data/learning.json").then((r) => r.json()),
  ]);
  bundle = data;
  specs = bundle.checkpoints;
  learn = curve;
  specs.forEach((s, i) => rigs.set(s.id, rigFrom(glb.scene, s, i)));
  updateMaterials();
  drawLearning();
  setView("persp");
  resize();
  updateState();
  $("loading").style.display = "none";
  $("health").textContent = `${specs.length} 个阶段已就绪`;
  try {
    const res = await fetch("/api/status");
    if (res.ok) {
      const status = await res.json();
      if (status.live) $("health").textContent = "本地计算入口就绪";
    }
  } catch {}
  // Controlled integration hooks make screenshots / deterministic exports inspectable.
  window.hingeLab = {
    seek: (t) => {
      time = Math.max(0, Math.min(20, t));
      updateState();
    },
    select: (id) => {
      if (rigs.has(id)) {
        primary = id;
        updateMaterials();
      }
    },
    view: setView,
    getState: () => ({
      time,
      primary,
      playing,
      ghosts: [...checked],
      checkpoints: specs.length,
    }),
    getRenderer: () => renderer,
  };
}
init().catch((e) => {
  $("loading").textContent = `载入失败：${e.message}`;
  console.error(e);
});
function animate(now) {
  const dt = Math.min((now - last) / 1000, 0.1);
  last = now;
  if (!exporting) {
    if (playing) {
      time += dt * speed;
      if (time >= 20) {
        time = 20;
        if ($("loop").checked) time = 0;
        else setPlaying(false);
      }
    }
    updateState();
    controls.update();
    renderer.render(scene, camera);
    drawGizmo();
  }
  requestAnimationFrame(animate);
}
requestAnimationFrame(animate);
