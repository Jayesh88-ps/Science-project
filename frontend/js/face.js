const face = document.getElementById("face");

export function startTalking() {
  face.classList.add("talking");
}

export function stopTalking() {
  face.classList.remove("talking");
}
