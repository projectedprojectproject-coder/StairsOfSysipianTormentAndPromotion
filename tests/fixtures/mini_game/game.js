// 리팩토링 하네스 시험용 작은 게임: 프레임마다 일수가 줄고, 키를 누르면 오른다 (window.__stairs 계약만 흉내)
const CONFIG = { dayStep: 0.02, stepDays: 1 };
const T = window.__stairs = { ready: false, screen: "title", floor: 1, rank: "사원", hearts: 3, days: 30, score: 0, steps: 0, maxMult: 1 };
let last = performance.now();
function updatePlay(dt) {
  T.days = Math.max(0, T.days - CONFIG.dayStep);
  if (T.days === 0) T.screen = "result";
}
function frame(now) { const dt = (now - last) / 1000; last = now; if (T.screen === "play") updatePlay(dt); requestAnimationFrame(frame); }
addEventListener("keydown", (e) => {
  if (e.code === "Enter") T.screen = T.screen === "title" ? "lobby" : "play";
  if (e.code === "ArrowLeft" || e.code === "ArrowRight") { T.steps += 1; T.score += 10; T.days = Math.min(30, T.days + CONFIG.stepDays); }
});
T.ready = true; requestAnimationFrame(frame);
