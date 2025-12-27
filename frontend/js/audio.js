import { sendAudio } from "./api.js";
import { startTalking, stopTalking } from "./face.js";

const recordBtn = document.getElementById("recordBtn");
const statusBar = document.getElementById("status-bar");

let mediaRecorder;
let audioChunks = [];

recordBtn.onclick = async () => {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);

    audioChunks = [];
    mediaRecorder.start();
    statusBar.textContent = "🎙️ Listening...";

    mediaRecorder.ondataavailable = e => audioChunks.push(e.data);

    setTimeout(() => {
      mediaRecorder.requestData();
      mediaRecorder.stop();
    }, 4000);

    mediaRecorder.onstop = async () => {
      statusBar.textContent = "🤖 Thinking...";
      startTalking();

      const audioBlob = new Blob(audioChunks, { type: "audio/webm" });
      await sendAudio(audioBlob);

      stopTalking();
      statusBar.textContent = "🎙️ Press Speak";
    };
  } catch (error) {
    console.error('Error accessing microphone:', error);
    alert('Microphone access denied or error: ' + error.message);
  }
};
