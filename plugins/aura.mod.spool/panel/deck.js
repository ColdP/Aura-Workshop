const byId = id => document.getElementById(id)
const line = byId("line")
const marks = byId("marks")
const strings = {
  zh: ["＋ 打点", "点时间码回听。最多保留最近 6 个点，换曲或关闭后清空。", "上一首", "播放或暂停", "下一首", "播放进度"],
  en: ["＋ Mark", "Tap a time to replay. The last six marks clear on track change or close.", "Previous", "Play or pause", "Next", "Position"],
  ja: ["＋ マーク", "時刻をタップして聞き直します。直近の 6 件は曲の変更時や終了時に消えます。", "前の曲", "再生または一時停止", "次の曲", "再生位置"]
}
let state, scrubbing = false
const stamp = ms => Math.floor(ms / 60000) + ":" + String(Math.floor(ms / 1000) % 60).padStart(2, "0")
line.oninput = () => {
  scrubbing = true
  byId("pos").textContent = stamp(line.value)
}
line.onpointercancel = () => { scrubbing = false }
line.onchange = () => {
  scrubbing = false
  location.href = "aura-mod://seek/" + line.value
}
byId("mark").onclick = () => {
  if (!state || !state.duration) return
  const link = document.createElement("a")
  link.textContent = stamp(state.position)
  link.href = "aura-mod://seek/" + state.position
  marks.prepend(link)
  if (marks.children.length > 6) marks.lastChild.remove()
}
window.addEventListener("message", event => {
  const s = JSON.parse(event.data)
  if (s.type !== "aura.state") return
  if (!state || s.track !== state.track) {
    marks.replaceChildren()
    scrubbing = false
  }
  state = s
  const text = strings[s.language] || strings.zh
  document.documentElement.lang = s.language
  byId("mark").textContent = text[0]
  byId("hint").textContent = text[1]
  const controls = ["prev", "toggle", "next", "line"]
  controls.forEach((id, index) => byId(id).setAttribute("aria-label", text[index + 2]))
  byId("title").textContent = s.title
  byId("artist").textContent = [s.artist, s.album].filter(Boolean).join("  /  ")
  byId("end").textContent = stamp(Math.max(0, s.duration))
  byId("toggle").textContent = s.playing ? "Ⅱ" : "▶"
  document.body.classList.toggle("running", s.playing)
  byId("mark").disabled = line.disabled = s.duration <= 0
  if (!scrubbing) {
    line.max = Math.max(s.duration, 0)
    line.value = s.position
    byId("pos").textContent = stamp(s.position)
  }
  for (const a of byId("rates").children) a.classList.toggle("on", parseFloat(a.textContent) === s.speed)
})
